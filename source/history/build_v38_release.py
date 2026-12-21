# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v38 candidate ROM on top of installed v37:
  - Scale Troubadour (Minstrel, vocation 6 -> data/prm/level6.bin) MP closely to
    Priest (level2.bin) across all levels 1..99, reaching 270 MP at Lv 99.
  - Scale Sommité (Luminary, vocation 11 -> data/prm/level11.bin) MP closely to
    Priest (level2.bin) across all levels 1..99, reaching 300 MP at Lv 99.
"""
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "vendor"))

import ndspy.rom
from inspect_rom import tagged
from install_party6 import sha

BASE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V37_SHA256 = "75a8951b60f51ab917acb077a2712eed287b5e8386cfc78dd70f95aff7ac4812"
OUT_DIR = ROOT / "build" / "party6" / "v38_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v38 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"
TARGETS = {
    6: ("Troubadour", 270),
    11: ("Sommité", 300),
}


def patch_mp_scaled_to_priest(rom, priest_mp, vid, target_lv99):
    path = f"data/prm/level{vid}.bin"
    raw = bytearray(rom.getFileByName(path))
    rows = [r for r in tagged(bytes(raw))["records"] if r["tag"] == 102]
    assert len(rows) == 99

    priest_lv99 = priest_mp[-1]
    assert priest_lv99 == 315
    samples = {}
    prev = 0
    for lv, (row, p_mp) in enumerate(zip(rows, priest_mp), 1):
        new_mp = round(p_mp * target_lv99 / priest_lv99)
        assert new_mp >= prev, (vid, lv, new_mp, prev)
        prev = new_mp
        off = row["offset"] + 8 + 9 * 4
        assert struct.unpack_from("<I", raw, off)[0] == row["values"][9]
        struct.pack_into("<I", raw, off, new_mp)
        if lv in (1, 5, 7, 8, 10, 20, 30, 50, 75, 99):
            samples[f"lv{lv}"] = dict(before=row["values"][9], after=new_mp, priest=p_mp)

    decoded = [r["values"] for r in tagged(bytes(raw))["records"] if r["tag"] == 102]
    for row, dec in zip(rows, decoded):
        for s_idx in range(11):
            if s_idx != 9:
                assert dec[s_idx] == row["values"][s_idx]
    assert decoded[-1][9] == target_lv99
    rom.setFileByName(path, bytes(raw))
    return samples


def main():
    base_sha = sha(BASE_ROM)
    assert base_sha == EXPECTED_V37_SHA256, f"Base ROM SHA mismatch: {base_sha} != {EXPECTED_V37_SHA256}"

    rom = ndspy.rom.NintendoDSRom.fromFile(str(BASE_ROM))
    priest_mp = [
        r["values"][9]
        for r in tagged(bytes(rom.getFileByName("data/prm/level2.bin")))["records"]
        if r["tag"] == 102
    ]

    changes = {}
    for vid, (name, target) in TARGETS.items():
        changes[name] = patch_mp_scaled_to_priest(rom, priest_mp, vid, target)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(OUT_ROM))
    cand_sha = sha(OUT_ROM)

    manifest = dict(
        installed=False,
        base_sha256=base_sha,
        candidate_rom=str(OUT_ROM),
        candidate_sha256=cand_sha,
        mp_curves=changes,
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
