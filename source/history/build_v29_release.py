# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated v29 candidate ROM on top of installed v28.

Refines Battle Skill Weapon Icons (<ICN=%d>) in sec[4] (0x023D5D70..0x023D6000):
  - Compact 8x8 1bpp icons (down from 12x12) with crisp silhouettes for all 14 trees.
  - Vertically centered on the 6px battle text line (`py = cursor_y + 2 + dy`,
    center `cursor_y + 5.5` matching capitals `cursor_y + 3..8`, 4px row gap).
  - Compact 10px horizontal advance (8px icon + 2px gap), giving +3px extra room
    for skill names.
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
import party6_weapon_skill_icons as icons_mod

ACTIVE_V28_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V28_SHA256 = "e0a2d8f4fdfe0c2dd3101b9187fe93e9fb8c4664b0e28cfac234a00aadfe06f8"
OUT_DIR = ROOT / "build" / "party6" / "v29_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v29 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"
MIN_FREE_BYTES = 5 * 1024**3


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    assert ACTIVE_V28_ROM.exists(), ACTIVE_V28_ROM
    base_sha = sha256_file(ACTIVE_V28_ROM)
    assert base_sha == EXPECTED_V28_SHA256, f"Expected v28 SHA {EXPECTED_V28_SHA256}, got {base_sha}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert shutil.disk_usage(OUT_DIR.anchor).free - 300 * 1024**2 >= MIN_FREE_BYTES

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V28_ROM))
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)

    sec4 = next(s for s in arm9.sections if s.ramAddress == 0x023D5000)
    sec4_data = bytearray(sec4.data)
    # Clear previous v28 <ICN=%d> region (0x023D5D70..0x023D6000) cleanly
    start_off = icons_mod.BASE - 0x023D5000
    end_off = icons_mod.LIMIT - 0x023D5000
    sec4_data[start_off:end_off] = bytes(end_off - start_off)

    icon_pieces = icons_mod.compiled()
    for addr, blob in icon_pieces:
        off = addr - 0x023D5000
        sec4_data[off : off + len(blob)] = blob
    sec4.data = bytes(sec4_data)
    rom.arm9 = arm9.save(compress=True)

    rom.saveToFile(str(OUT_ROM))
    assert sha256_file(ACTIVE_V28_ROM) == EXPECTED_V28_SHA256
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_sha256": EXPECTED_V28_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "icon_size": "8x8",
        "icon_y_offset": "+2 (center y+5.5 == capital center y+5.5)",
        "icon_x_advance": 10,
        "part_a_icn_sec4": {hex(a): len(b) for a, b in icon_pieces},
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
