# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated v28 candidate ROM on top of installed v27.

Adds Battle Skill Weapon Icons (<ICN=%d>) + Automatic Temporary Weapon Swap:
  1. Places Part A (<ICN=%d> tag handler + 14 native 12x12 1bpp weapon/shield/
     fisticuffs icons) into sec[4]'s empty tail 0x023D5D80..0x023D6000 and
     hooks arm9 0x0204DCE0 (zero ArenaHi impact, zero OAM sprites).
  2. Places Part B's two 28-byte ov25 playback trampolines + 8-byte hook vector
     into sec[7]'s empty tail 0x023D1DB0..0x023D1DF0 and patches ov25 0x021DB0E8
     & 0x021DEF30.
  3. Bumps battle bundle allocation cap 0xA000 -> 0xB000 (2 ARM9 instructions:
     sec[4] 0x023D5A3C & sec[3] 0x023DADA4) and rebuilds all 12
     water/btl{1..6}_{fr,en}.bin battle bundles with buffs=True, swap=True.
"""
import hashlib
import json
import pathlib
import shutil
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.append(str(ROOT / "vendor"))

from build_mod import asm
import ndspy.code
import ndspy.rom
import party6_battle_bundle as battle_bundle
import party6_lot1_fixes as lot1
import party6_weapon_auto_swap as swap_mod
import party6_weapon_skill_icons as icons_mod

ACTIVE_V27_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V27_SHA256 = "43ad2adce26793109a761bd81ad5e805d4b57921aef1a931469537798bf7fbac"
OUT_DIR = ROOT / "build" / "party6" / "v28_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v28 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"
MIN_FREE_BYTES = 5 * 1024**3


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_no_addeq_linker_collision():
    """Ensure no executable instruction in swap_mod has encoding 0x0280xxxx..0x028Axxxx."""
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_ARM
    md = Cs(CS_ARCH_ARM, CS_MODE_ARM)
    for at, code in swap_mod.compiled(battle_bundle.W):
        for off in range(0, len(code), 4):
            w = struct.unpack_from("<I", code, off)[0]
            if 0x02800000 <= w <= 0x028AFFFF:
                # Only legitimate literal pool pointers into W (0x028Axxxx) are allowed at the end!
                if w >= 0x028A0000:
                    continue
                ins = list(md.disasm(code[off : off + 4], at + off))
                raise AssertionError(
                    f"Linker address collision at 0x{at+off:08X}: 0x{w:08X} ({ins[0].mnemonic if ins else '?'})"
                )


def main():
    assert ACTIVE_V27_ROM.exists(), ACTIVE_V27_ROM
    base_sha = sha256_file(ACTIVE_V27_ROM)
    assert base_sha == EXPECTED_V27_SHA256, f"Expected v27 SHA {EXPECTED_V27_SHA256}, got {base_sha}"
    verify_no_addeq_linker_collision()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert shutil.disk_usage(OUT_DIR.anchor).free - 300 * 1024**2 >= MIN_FREE_BYTES

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V27_ROM))
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)
    overlays = rom.loadArm9Overlays()

    # 1. Place Part A (<ICN=%d> handler + 14 12x12 bitmaps) into sec[4] empty tail 0x023D5D80..0x023D6000
    sec4 = next(s for s in arm9.sections if s.ramAddress == 0x023D5000)
    sec4_data = bytearray(sec4.data)
    icon_pieces = icons_mod.compiled(rom)
    for addr, blob in icon_pieces:
        off = addr - 0x023D5000
        assert not any(sec4_data[off : off + len(blob)]), f"sec4 @ 0x{addr:08X} not empty!"
        sec4_data[off : off + len(blob)] = blob
    # Also bump battle bundle alloc size 0xA000 -> 0xB000 at sec4 0x023D5A3C
    off_cap4 = 0x023D5A3C - 0x023D5000
    assert bytes(sec4_data[off_cap4 : off_cap4 + 4]) == asm("mov r1, #0xA000", 0x023D5A3C)
    sec4_data[off_cap4 : off_cap4 + 4] = asm("mov r1, #0xB000", 0x023D5A3C)
    sec4.data = bytes(sec4_data)

    # 2. Bump battle bundle relocator cap 0xA000 -> 0xB000 at sec3 0x023DADA4
    sec3 = next(s for s in arm9.sections if s.ramAddress <= 0x023DADA4 < s.ramAddress + len(s.data))
    sec3_data = bytearray(sec3.data)
    off_cap3 = 0x023DADA4 - sec3.ramAddress
    assert bytes(sec3_data[off_cap3 : off_cap3 + 4]) == asm("cmp r8, #0xA000", 0x023DADA4)
    sec3_data[off_cap3 : off_cap3 + 4] = asm("cmp r8, #0xB000", 0x023DADA4)
    sec3.data = bytes(sec3_data)

    # 3. Place Part B ov25 trampolines into sec[7] empty tail 0x023D1DB0..0x023D1DF0
    sec7 = next(s for s in arm9.sections if s.ramAddress == lot1.BASE)
    sec7_data = bytearray(sec7.data)
    sec7_pieces = swap_mod.sec7_compiled()
    for addr, blob in sec7_pieces:
        off = addr - lot1.BASE
        assert not any(sec7_data[off : off + len(blob)]), f"sec7 @ 0x{addr:08X} not empty!"
        sec7_data[off : off + len(blob)] = blob
    sec7.data = bytes(sec7_data)

    # 4. Patch arm9 0x0204DCE0 (<ICN=%d> tag hook)
    sec0 = arm9.sections[0]
    sec0_data = bytearray(sec0.data)
    for mod, at, nb, ob, label in icons_mod.patches():
        assert mod == "arm9"
        off = at - sec0.ramAddress
        actual = bytes(sec0_data[off : off + len(nb)])
        assert actual == ob, f"Mismatch at {label}: {actual.hex()} != {ob.hex()}"
        sec0_data[off : off + len(nb)] = nb
    sec0.data = bytes(sec0_data)
    rom.arm9 = arm9.save(compress=True)

    # 5. Patch overlay25 playback swap hooks (0x021DB0E8, 0x021DEF30)
    ov25_buf = bytearray(overlays[25].data)
    for mod, at, nb, ob, label in swap_mod.rom_patches():
        assert mod == "overlay25"
        off = at - overlays[25].ramAddress
        actual = bytes(ov25_buf[off : off + len(nb)])
        assert actual == ob, f"Mismatch in ov25 @ 0x{at:08X} ({label}): {actual.hex()} != {ob.hex()}"
        ov25_buf[off : off + len(nb)] = nb
    overlays[25].data = bytes(ov25_buf)
    rom.files[overlays[25].fileID] = overlays[25].save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    # 6. Rebuild all 12 water/btl{1..6}_{fr,en}.bin battle bundles with buffs=True, swap=True
    bundle_manifest = {}
    for party_count in range(1, 7):
        for lang_name, lang_id in (("fr", 2), ("en", 1)):
            fname = f"water/btl{party_count}_{lang_name}.bin"
            old_data = rom.getFileByName(fname)
            new_data, info = battle_bundle.package(
                lang_id,
                party_count,
                exp_gauges=True,
                exp_bonus=True,
                top_aligned=True,
                parchment=True,
                buffs=True,
                swap=True,
            )
            assert new_data != old_data, f"Expected change in {fname}"
            rom.setFileByName(fname, new_data)
            bundle_manifest[fname] = {
                "old_bytes": len(old_data),
                "new_bytes": len(new_data),
                "headroom": 0xB000 - len(new_data),
            }

    rom.saveToFile(str(OUT_ROM))
    assert sha256_file(ACTIVE_V27_ROM) == EXPECTED_V27_SHA256
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_sha256": EXPECTED_V27_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "battle_bundle_cap": "0xB000",
        "part_a_icn_sec4": {hex(a): len(b) for a, b in icon_pieces},
        "part_b_ov25_sec7": {hex(a): len(b) for a, b in sec7_pieces},
        "battle_bundles_rebuilt": len(bundle_manifest),
        "bundles": bundle_manifest,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
