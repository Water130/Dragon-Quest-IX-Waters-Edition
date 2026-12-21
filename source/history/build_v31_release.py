# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated v31 candidate ROM on top of installed v30.

Fixes 6-party Battle Flee ("Fuir" / "Flee") softlock across ov0 & ov26:
  1. Places tiny shared 6-party steppers & SIDE party-list helpers into sec[4]
     unused gap 0x023D5350..0x023D5600 (zero ArenaHi impact).
  2. Patches ov0 Flee setup/cancel/controllable/reset functions (0x02180394,
     0x02180404, 0x0217F910, 0x0217F990, 0x0217FA60) so all 6 allies (0..3,
     233, 234) are set to Flee, cancelled, counted, and reset together.
  3. Patches ov26 Flee calculation (0x021DD3DC) and State 0x0B Flee playback/
     exit (0x021DB090) so all 6 allies participate in flee rolls, leader name,
     flee-success actor flags, and failed-flee state 0x66.
"""
import hashlib
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.append(str(ROOT / "vendor"))

import ndspy.code
import ndspy.rom
import party6_battle_flee_fix as flee_fix

ACTIVE_V30_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V30_SHA256 = "88091003f5a4b8aab44de38b0d8f1d12c68ee9d7beabbe46c2f87ac3fae51cc2"
OUT_DIR = ROOT / "build" / "party6" / "v31_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v31 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"
MIN_FREE_BYTES = 5 * 1024**3


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def apply_patch_list(buf: bytearray, ram_base: int, patch_list: list, mod_name: str):
    applied = []
    for at, nb, ob, label in patch_list:
        off = at - ram_base
        actual = bytes(buf[off : off + len(nb)])
        assert actual == ob, f"Mismatch in {mod_name} @ 0x{at:08X} ({label}): {actual.hex()} != {ob.hex()}"
        buf[off : off + len(nb)] = nb
        applied.append({"addr": hex(at), "bytes": len(nb), "label": label})
    return applied


def main():
    assert ACTIVE_V30_ROM.exists(), ACTIVE_V30_ROM
    base_sha = sha256_file(ACTIVE_V30_ROM)
    assert base_sha == EXPECTED_V30_SHA256, f"Expected v30 SHA {EXPECTED_V30_SHA256}, got {base_sha}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert shutil.disk_usage(OUT_DIR.anchor).free - 300 * 1024**2 >= MIN_FREE_BYTES

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V30_ROM))
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)
    overlays = rom.loadArm9Overlays()

    # 1. Place helpers into sec[4] unused gap 0x023D5350..0x023D5600
    sec4 = next(s for s in arm9.sections if s.ramAddress == 0x023D5000)
    sec4_data = bytearray(sec4.data)
    sec4_pieces = flee_fix.sec4_compiled()
    for addr, blob in sec4_pieces:
        off = addr - 0x023D5000
        assert not any(sec4_data[off : off + len(blob)]), f"sec4 @ 0x{addr:08X} not empty!"
        sec4_data[off : off + len(blob)] = blob
    sec4.data = bytes(sec4_data)
    rom.arm9 = arm9.save(compress=True)

    # 2. Patch overlay 0 (Battle UI Flee setup/cancel/count/select/reset)
    ov0_orig = bytes(overlays[0].data)
    ov0_buf = bytearray(ov0_orig)
    ov0_applied = apply_patch_list(
        ov0_buf,
        overlays[0].ramAddress,
        flee_fix.ov0_patches(ov0_orig, overlays[0].ramAddress),
        "overlay0",
    )
    overlays[0].data = bytes(ov0_buf)
    rom.files[overlays[0].fileID] = overlays[0].save(compress=False)

    # 3. Patch overlay 26 (Flee calc 0x021DD3DC & State 0x0B 0x021DB090)
    ov26_orig = bytes(overlays[26].data)
    ov26_buf = bytearray(ov26_orig)
    ov26_applied = apply_patch_list(
        ov26_buf,
        overlays[26].ramAddress,
        flee_fix.ov26_patches(ov26_orig, overlays[26].ramAddress),
        "overlay26",
    )
    overlays[26].data = bytes(ov26_buf)
    rom.files[overlays[26].fileID] = overlays[26].save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    rom.saveToFile(str(OUT_ROM))
    assert sha256_file(ACTIVE_V30_ROM) == EXPECTED_V30_SHA256
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_sha256": EXPECTED_V30_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "sec4_helpers": {hex(a): len(b) for a, b in sec4_pieces},
        "ov0_patches": ov0_applied,
        "ov26_patches": ov26_applied,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
