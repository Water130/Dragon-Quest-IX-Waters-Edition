# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated v34 candidate ROM on top of installed v33.

Fixes Allies 5 & 6 (233, 234) remaining visible during cutscenes, story events,
NPC dialogue/shop/inn/church conversations, Alltrades Abbey solo scenes,
Zoom/Evac/Starflight launches, map transitions/warps, ladders, and ship boarding.

Zero ArenaHi impact, zero battle-bundle rebuilds — pure ARM9 + sec[4] + ov1 + ov3 + ov17.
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
import party6_cutscene_visibility as vis_fix

ACTIVE_V33_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V33_SHA256 = "1a68fbecb1a5990ffedcf5669f50645b931e3591202b5a0816b477a896460b6d"
OUT_DIR = ROOT / "build" / "party6" / "v34_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v34 candidate.nds"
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
    assert ACTIVE_V33_ROM.exists(), ACTIVE_V33_ROM
    base_sha = sha256_file(ACTIVE_V33_ROM)
    assert base_sha == EXPECTED_V33_SHA256, f"Expected v33 SHA {EXPECTED_V33_SHA256}, got {base_sha}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert shutil.disk_usage(OUT_DIR.anchor).free - 300 * 1024**2 >= MIN_FREE_BYTES

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V33_ROM))
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)
    overlays = rom.loadArm9Overlays()

    # 1. Place helpers & stubs into verified all-zero sec[4] gaps
    sec4 = next(s for s in arm9.sections if s.ramAddress == 0x023D5000)
    sec4_data = bytearray(sec4.data)
    sec4_pieces = vis_fix.sec4_compiled()
    for addr, blob in sec4_pieces:
        off = addr - 0x023D5000
        assert not any(sec4_data[off : off + len(blob)]), f"sec4 @ 0x{addr:08X} not empty!"
        sec4_data[off : off + len(blob)] = blob
    sec4.data = bytes(sec4_data)

    # 2. Patch ARM9 sec[0]
    sec0 = arm9.sections[0]
    sec0_data = bytearray(sec0.data)
    arm9_applied = apply_patch_list(sec0_data, sec0.ramAddress, vis_fix.arm9_patches(), "arm9")
    sec0.data = bytes(sec0_data)
    rom.arm9 = arm9.save(compress=True)

    # 3. Patch ov1, ov3, ov17
    ov_applied = {}
    for oid, builder in (
        (1, lambda orig, base: vis_fix.ov1_patches(orig, base)),
        (3, lambda orig, base: vis_fix.ov3_patches()),
        (17, lambda orig, base: vis_fix.ov17_patches(orig, base)),
    ):
        orig = bytes(overlays[oid].data)
        buf = bytearray(orig)
        ov_applied[f"overlay{oid}"] = apply_patch_list(buf, overlays[oid].ramAddress, builder(orig, overlays[oid].ramAddress), f"overlay{oid}")
        overlays[oid].data = bytes(buf)
        rom.files[overlays[oid].fileID] = overlays[oid].save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    rom.saveToFile(str(OUT_ROM))
    assert sha256_file(ACTIVE_V33_ROM) == EXPECTED_V33_SHA256
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_sha256": EXPECTED_V33_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "sec4_pieces": {hex(a): len(b) for a, b in sec4_pieces},
        "arm9_patches": arm9_applied,
        **ov_applied,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
