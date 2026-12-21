# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated Lot 3 candidate ROM on top of installed v18 (read-only).

Combines on top of v18 (Lot 1 + Lot 2):
  1. Fisticuffs (Mains nues) skills usable even with a weapon equipped.
  2. Permanent stat seeds across vocation changes (100% retroactive, no save format change).
  3. Endgame Balance V3 + 2-18 MP ability costs + non-magical MP boost (from Lv2, Lv1 preserved)
     in clean 4 KiB section sec[8] at 0x023D0000..0x023D1000 (ArenaHi -> 0x023D0000,
     4 MiB boot heap floor 0x02012D94 adjusted by -4 KiB from 0x0012D0F4 to 0x0012C0F4).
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

import build_endgame_balance as eb_build
import ndspy.code
import ndspy.rom
import party6_endgame_balance as eb
import party6_lot1_fixes as lot1
import party6_lot3_features as lot3

ACTIVE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V18_SHA256 = "41907f8daa27b0016b412c9cc667d39d0388c6448d23f123e70aac38a6e6fed2"
OUT_DIR = ROOT / "build" / "party6" / "lot3_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - Lot3 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"
MIN_FREE_BYTES = 5 * 1024**3


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def patch_slice(buf: bytearray, base: int, addr: int, new: bytes, old: bytes, label: str):
    off = addr - base
    assert 0 <= off and off + len(new) <= len(buf), (label, hex(addr), hex(base), len(buf))
    actual = bytes(buf[off : off + len(new)])
    assert actual == old, f"Mismatch at {label} (0x{addr:08X}): actual={actual.hex()} expected={old.hex()}"
    buf[off : off + len(new)] = new


def main():
    assert ACTIVE_ROM.exists(), f"Missing active ROM: {ACTIVE_ROM}"
    v18_sha = sha256_file(ACTIVE_ROM)
    assert v18_sha == EXPECTED_V18_SHA256, f"Expected v18 SHA {EXPECTED_V18_SHA256}, got {v18_sha}"
    assert eb.BASE == 0x023D0000 and eb.SIZE == 0x1000

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    free_before = shutil.disk_usage(OUT_DIR.anchor).free
    assert free_before - 300 * 1024**2 >= MIN_FREE_BYTES

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_ROM))
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)
    overlays = rom.loadArm9Overlays()

    sec0 = bytearray(arm9.sections[0].data)
    sec0_base = arm9.sections[0].ramAddress
    sec7 = next(s for s in arm9.sections if s.ramAddress == lot1.BASE)
    sec7_data = bytearray(sec7.data)

    # 1. Reserve 0x023D0000..0x023D1000 for Endgame Balance V3 + MP rework
    assert all(s.ramAddress != eb.BASE for s in arm9.sections), "0x023D0000 already occupied"
    patch_slice(
        sec0, sec0_base, 0x020C861C,
        struct.pack("<I", eb.BASE), struct.pack("<I", 0x023D1000),
        "ArenaHi 0x023D1000 -> 0x023D0000",
    )
    patch_slice(
        sec0, sec0_base, 0x02012D94,
        struct.pack("<I", 0x0012C0F4), struct.pack("<I", 0x0012D0F4),
        "Boot heap floor 0x0012D0F4 -> 0x0012C0F4 (-4 KiB for Endgame Balance page)",
    )
    eb_payload = eb.payload()
    assert len(eb_payload) == eb.SIZE
    arm9.sections.append(ndspy.code.MainCodeFile.Section(eb_payload, eb.BASE, 0))

    # 2. Place Lot 3 permanent-seed helpers inside spare tail of sec7 (0x023D1B20..0x023D1E00)
    assert not any(sec7_data[lot3.BASE - lot1.BASE : lot3.LIMIT - lot1.BASE]), "sec7 Lot 3 region not empty!"
    lot3_pieces = lot3.compiled()
    for addr, code in lot3_pieces:
        off = addr - lot1.BASE
        sec7_data[off : off + len(code)] = code
    sec7.data = bytes(sec7_data)

    # 3. Apply Lot 3 patches (Fisticuffs + Permanent Stat Seeds) + all 21 Endgame Balance patches
    ov_bufs = {}
    sec_bufs = {s.ramAddress: bytearray(s.data) for s in arm9.sections if s.ramAddress != sec0_base}

    for mod, at, new_b, old_b, purpose in lot3.patches():
        if mod == "arm9":
            patch_slice(sec0, sec0_base, at, new_b, old_b, purpose)
        else:
            assert mod.startswith("overlay"), mod
            ov_id = int(mod[len("overlay"):])
            if ov_id not in ov_bufs:
                ov_bufs[ov_id] = bytearray(overlays[ov_id].data)
            patch_slice(ov_bufs[ov_id], overlays[ov_id].ramAddress, at, new_b, old_b, purpose)

    for mod, at, new_b, old_b in eb.patches():
        if mod is None:
            if sec0_base <= at < sec0_base + len(sec0):
                patch_slice(sec0, sec0_base, at, new_b, old_b, f"endgame arm9@0x{at:08x}")
            else:
                sec = next(s for s in arm9.sections if s.ramAddress <= at < s.ramAddress + len(s.data))
                patch_slice(sec_bufs[sec.ramAddress], sec.ramAddress, at, new_b, old_b, f"endgame sec@0x{at:08x}")
        else:
            if mod not in ov_bufs:
                ov_bufs[mod] = bytearray(overlays[mod].data)
            patch_slice(ov_bufs[mod], overlays[mod].ramAddress, at, new_b, old_b, f"endgame ov{mod}@0x{at:08x}")

    arm9.sections[0].data = bytes(sec0)
    for s in arm9.sections:
        if s.ramAddress in sec_bufs:
            s.data = bytes(sec_bufs[s.ramAddress])
    rom.arm9 = arm9.save(compress=True)

    for ov_id, data in ov_bufs.items():
        overlays[ov_id].data = bytes(data)
        rom.files[overlays[ov_id].fileID] = overlays[ov_id].save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    # 4. Apply Endgame Balance V3 natural stat curves & 2-18 MP ability/spell costs
    stat_paths, stat_evidence = eb_build.natural_stats(rom)
    mp_paths, mp_evidence = eb_build.mp_tables(rom)

    rom.saveToFile(str(OUT_ROM))

    assert sha256_file(ACTIVE_ROM) == EXPECTED_V18_SHA256, "Active v18 ROM was modified!"
    free_after = shutil.disk_usage(OUT_DIR.anchor).free
    assert free_after >= MIN_FREE_BYTES
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_rom": str(ACTIVE_ROM),
        "base_sha256": EXPECTED_V18_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "free_gib_after": round(free_after / 1024**3, 2),
        "endgame_balance_section": [hex(eb.BASE), hex(eb.BASE + eb.SIZE)],
        "lot3_helpers": {hex(a): len(c) for a, c in lot3_pieces},
        "patched_overlays": sorted(ov_bufs.keys()),
        "stat_files": stat_paths,
        "mp_files": mp_paths,
        "mp_changes_count": len(eb.MP_CHANGES),
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "base_untouched": True,
        "free_gib": manifest["free_gib_after"],
        "endgame_balance_section": manifest["endgame_balance_section"],
        "lot3_helpers": manifest["lot3_helpers"],
        "patched_overlays": manifest["patched_overlays"],
        "stat_files": len(stat_paths),
        "mp_files": len(mp_paths),
        "mp_changes": len(eb.MP_CHANGES),
    }, indent=2))
