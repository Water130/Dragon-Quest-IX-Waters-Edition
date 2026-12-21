# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated v33 candidate ROM on top of installed v32.

Adds all 6 party member colored dots ("pastilles") on the top-screen field
minimap (indoors, outdoors, dungeons, grottos, ship, and world map):
  - Pure ARM9 + sec[4] (0x023D5420..0x023D5600 & 0x023D5770..0x023D5880).
  - Zero overlay changes, zero battle-bundle rebuilds, zero ArenaHi impact.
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
import party6_minimap_dots as mm_dots

ACTIVE_V32_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V32_SHA256 = "88ce3b81a7d4b4653f983479a4216ea2098eda7abef4ba80c661dda023f4aefe"
OUT_DIR = ROOT / "build" / "party6" / "v33_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v33 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"
MIN_FREE_BYTES = 5 * 1024**3


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    assert ACTIVE_V32_ROM.exists(), ACTIVE_V32_ROM
    base_sha = sha256_file(ACTIVE_V32_ROM)
    assert base_sha == EXPECTED_V32_SHA256, f"Expected v32 SHA {EXPECTED_V32_SHA256}, got {base_sha}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert shutil.disk_usage(OUT_DIR.anchor).free - 300 * 1024**2 >= MIN_FREE_BYTES

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V32_ROM))
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)

    # 1. Place stubs & 6x6 cluster table into verified free gaps of sec[4]
    sec4 = next(s for s in arm9.sections if s.ramAddress == 0x023D5000)
    sec4_data = bytearray(sec4.data)
    sec4_pieces = mm_dots.sec4_compiled()
    for addr, blob in sec4_pieces:
        off = addr - 0x023D5000
        assert not any(sec4_data[off : off + len(blob)]), f"sec4 @ 0x{addr:08X} not empty!"
        sec4_data[off : off + len(blob)] = blob
    sec4.data = bytes(sec4_data)

    # 2. Apply all 17 ARM9 sec[0] patches
    sec0 = arm9.sections[0]
    sec0_orig = bytes(sec0.data)
    sec0_data = bytearray(sec0_orig)
    applied = []
    for at, nb, ob, label in mm_dots.arm9_patches(sec0_orig):
        off = at - sec0.ramAddress
        actual = bytes(sec0_data[off : off + len(nb)])
        assert actual == ob, f"Mismatch in arm9 @ 0x{at:08X} ({label}): {actual.hex()} != {ob.hex()}"
        sec0_data[off : off + len(nb)] = nb
        applied.append({"addr": hex(at), "bytes": len(nb), "label": label})
    sec0.data = bytes(sec0_data)
    rom.arm9 = arm9.save(compress=True)

    rom.saveToFile(str(OUT_ROM))
    assert sha256_file(ACTIVE_V32_ROM) == EXPECTED_V32_SHA256
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_sha256": EXPECTED_V32_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "sec4_pieces": {hex(a): len(b) for a, b in sec4_pieces},
        "arm9_patches": applied,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
