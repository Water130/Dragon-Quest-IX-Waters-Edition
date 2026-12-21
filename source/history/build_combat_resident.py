# Historical Water’s Edition patch source. See README.md in this directory.
"""v13 candidate: fix menu/battle code overlap, retaining all v12 features."""
import shutil, struct
from build_mod import ROOT
from install_party6 import TARGET, sha, write
import ndspy.rom, ndspy.code
import party6_combat_resident as fix

OLD = '2182894264c2c6b7bc47bff783e6cdd0c6c9b2c87b9725a4bf56fdfd5cf0ffea'
OUT = ROOT / 'build/party6/combat_resident'
ROM = OUT / 'Dragon Quest IX - Combat resident.nds'


def main():
    assert sha(TARGET) == OLD
    assert shutil.disk_usage(ROOT).free - 2 * TARGET.stat().st_size > 5 * 1024**3
    OUT.mkdir(exist_ok=True)
    source = ndspy.rom.NintendoDSRom(TARGET.read_bytes())
    rom = ndspy.rom.NintendoDSRom(TARGET.read_bytes())
    main = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)
    overlays = rom.loadArm9Overlays()
    payload, patches, linker, authored = fix.build()
    assert all(fix.BASE + fix.SIZE <= s.ramAddress or
               fix.BASE >= s.ramAddress + len(s.data) + s.bssSize for s in main.sections)
    root = main.sections[0]
    assert struct.unpack_from('<I', root.data, 0xC861C)[0] == fix.BASE + fix.SIZE
    struct.pack_into('<I', root.data, 0xC861C, fix.BASE)
    main.sections.append(ndspy.code.MainCodeFile.Section(payload, fix.BASE, 0))
    ov = overlays[0]
    assert ov.ramAddress + len(ov.data) == fix.OLD_END and ov.bssSize == 0
    # Account for every byte removed; never discard an unrecognised addition.
    expected = bytearray(fix.OLD_END - fix.OLD_START)
    for at, code in authored:
        off = at - fix.OLD_START
        assert off >= 0 and not any(expected[off:off+len(code)])
        expected[off:off+len(code)] = code
    assert bytes(ov.data[fix.OLD_START-ov.ramAddress:]) == expected
    proof = []
    for ident, at, new, old in patches:
        data = overlays[ident].data
        off = at - overlays[ident].ramAddress
        assert bytes(data[off:off+len(old)]) == old, (ident, hex(at))
        data[off:off+len(new)] = new
        proof.append(dict(overlay=ident, address=hex(at), before=old.hex(), after=new.hex()))
    # Restore the native overlay-0 boundary and BSS, keeping group 1 independent.
    native_end = fix.OLD_START - 128
    assert not any(ov.data[native_end-ov.ramAddress:fix.OLD_START-ov.ramAddress])
    ov.data = ov.data[:native_end-ov.ramAddress]
    ov.bssSize = 128
    for ident in (0, 24):
        rom.files[overlays[ident].fileID] = overlays[ident].save(compress=False)
    import party6_battle_bundle as bundle
    bundle_files = []
    for language, number in (('fr', 2), ('en', 1)):
        for count in range(1, 7):
            path = f'water/btl{count}_{language}.bin'
            fid = rom.filenames.idOf(path)
            previous, _ = bundle.package(number, count, exp_gauges=True, exp_bonus=True)
            assert source.files[fid] == previous
            data, info = bundle.package(number, count, exp_gauges=True, exp_bonus=True, top_aligned=True)
            rom.files[fid] = data
            if count == 6:
                assert data == previous, 'The accepted six-card layout must remain identical'
            elif data != previous:
                bundle_files.append(fid)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)
    rom.arm9 = main.save(compress=True)
    rom.saveToFile(ROM)
    check = ndspy.rom.NintendoDSRom(ROM.read_bytes())
    assert check.arm7 == source.arm7
    changed = [i for i, (a, b) in enumerate(zip(source.files, check.files)) if a != b]
    assert changed == sorted([0, 24, *bundle_files])
    checked = check.loadArm9Overlays()
    assert checked[0].ramAddress + len(checked[0].data) + checked[0].bssSize == checked[7].ramAddress
    for ident in range(7, 15):
        assert source.files[ident] == check.files[ident]
    sources = ('party6_combat_resident.py', 'build_combat_resident.py',
               'party6_battle_bundle.py', 'party6_battle_ui_vanilla_roomier_probe.py',
               'party6_arm_linker.py', *(m.__name__+'.py' for m in fix.MODULES))
    write(OUT/'manifest.json', dict(sha256=sha(ROM), source_sha256=OLD, output=str(ROM),
        resident_range=[hex(fix.BASE), hex(fix.BASE+fix.SIZE)],
        root_heap_cost_bytes=fix.SIZE, packed_bytes=linker.length,
        native_overlay0_boundary_restored=True, menu_overlays_unchanged=True,
        battle_cards_top_aligned=True, six_card_bundles_unchanged=True,
        exp_bonus_and_gauges_preserved=True, save_format_unchanged=True,
        patches=proof, changed_files=changed,
        relocated_pieces=[dict(old=hex(at), new=hex(linker.address(at)), bytes=len(code)) for at, code in authored],
        source_modules={n:sha(ROOT/'tools'/n) for n in sources}))
    print('BUILT', sha(ROM), 'resident bytes', linker.length, 'reservation', fix.SIZE, flush=True)
