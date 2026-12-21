# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated v22 candidate ROM on top of installed v21.

Changes formula & scaling highlight colour from yellow (<PLTT=13>) to crisp
sky blue (<PLTT=7>, RGB(88,192,248) active / RGB(64,136,184) dimmed in the
unused entry 7 slot of DQ9's UI text palettes) across both FR & EN.
"""
import hashlib
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.append(str(ROOT / "vendor"))

import ndspy.rom
import party6_skill_descriptions as skill_desc

ACTIVE_V21_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V21_SHA256 = "7029dc4b10965ce11603f341071042d1f4494019937a8b42b7fb9bd3b38e2c77"
VANILLA_ROM = pathlib.Path(
    r"inputs/clean.nds"
)
OUT_DIR = ROOT / "build" / "party6" / "v22_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v22 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"
MIN_FREE_BYTES = 5 * 1024**3


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    assert ACTIVE_V21_ROM.exists() and VANILLA_ROM.exists()
    v21_sha = sha256_file(ACTIVE_V21_ROM)
    assert v21_sha == EXPECTED_V21_SHA256, f"Expected v21 SHA {EXPECTED_V21_SHA256}, got {v21_sha}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert shutil.disk_usage(OUT_DIR.anchor).free - 300 * 1024**2 >= MIN_FREE_BYTES

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V21_ROM))
    vanilla = ndspy.rom.NintendoDSRom.fromFile(str(VANILLA_ROM))

    # 1. Patch UI text palettes: unused entry 7 (0x40FF) -> crisp sky blue (0x7F0B / 0x5E28)
    patched_pals = skill_desc.patch_blue_text_palette(rom)

    # 2. Rebuild actexp.gp2 from pristine vanilla with <PLTT=7>...<PLTT=15> (FR + EN)
    new_actexp, desc_info = skill_desc.build_actexp_gp2(vanilla.getFileByName("data/prm/actexp.gp2"))
    rom.setFileByName("data/prm/actexp.gp2", new_actexp)

    rom.saveToFile(str(OUT_ROM))
    assert sha256_file(ACTIVE_V21_ROM) == EXPECTED_V21_SHA256
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_sha256": EXPECTED_V21_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "blue_palette_entry": 7,
        "blue_rgb555_active": "0x7F0B",
        "blue_rgb555_dimmed": "0x5E28",
        "patched_palette_files": patched_pals,
        "skill_descriptions_blue": {k: v for k, v in desc_info.items() if k != "samples"},
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
