# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v39 candidate ROM on top of installed v38:
  - Boost Sage (vocation 10 -> data/prm/level10.bin) Magical Mending (stat 7) smoothly
    from Lv 1..99 to 300 (tracking Priest's 400 curve at 75%: 14 -> 69 -> 157 -> 300),
    keeping Magical Might at 300 (300/300 dual caster).
  - Boost Sommité (Luminary, vocation 11 -> data/prm/level11.bin) Magical Might (stat 6)
    smoothly from Lv 1..99 to 270 (tracking Priest/Paladin's 270 curve: 12 -> 51 -> 134 -> 270),
    eliminating the low vanilla 5..19 early-game curve.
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
EXPECTED_V38_SHA256 = "48b15df0a273efaa4028e9ce8e8a0afe7f87991d289c528b378e47eff6ebeb25"
OUT_DIR = ROOT / "build" / "party6" / "v39_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v39 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"


def read_stat(rom, vid, stat_idx):
    return [
        r["values"][stat_idx]
        for r in tagged(bytes(rom.getFileByName(f"data/prm/level{vid}.bin")))["records"]
        if r["tag"] == 102
    ]


def write_stat_curve(rom, vid, stat_idx, new_curve):
    path = f"data/prm/level{vid}.bin"
    raw = bytearray(rom.getFileByName(path))
    rows = [r for r in tagged(bytes(raw))["records"] if r["tag"] == 102]
    assert len(rows) == 99 and len(new_curve) == 99

    samples = {}
    prev = 0
    for lv, (row, val) in enumerate(zip(rows, new_curve), 1):
        assert val >= prev, (vid, stat_idx, lv, val, prev)
        prev = val
        off = row["offset"] + 8 + stat_idx * 4
        assert struct.unpack_from("<I", raw, off)[0] == row["values"][stat_idx]
        struct.pack_into("<I", raw, off, val)
        if lv in (1, 5, 10, 20, 30, 50, 75, 99):
            samples[f"lv{lv}"] = dict(before=row["values"][stat_idx], after=val)

    decoded = [r["values"] for r in tagged(bytes(raw))["records"] if r["tag"] == 102]
    for row, dec in zip(rows, decoded):
        for s_idx in range(11):
            if s_idx != stat_idx:
                assert dec[s_idx] == row["values"][s_idx]
    assert decoded[-1][stat_idx] == new_curve[-1]
    rom.setFileByName(path, bytes(raw))
    return samples


def main():
    base_sha = sha(BASE_ROM)
    assert base_sha == EXPECTED_V38_SHA256, f"Base ROM SHA mismatch: {base_sha} != {EXPECTED_V38_SHA256}"

    rom = ndspy.rom.NintendoDSRom.fromFile(str(BASE_ROM))
    priest_mending = read_stat(rom, 2, 7)  # Lv1=18 .. Lv99=400
    priest_might = read_stat(rom, 2, 6)    # Lv1=12 .. Lv99=270
    assert priest_mending[-1] == 400 and priest_might[-1] == 270

    # Sage Magical Mending: 75% of Priest (300/400) smoothly across Lv 1..99
    sage_mending_new = [round(v * 300 / 400) for v in priest_mending]
    assert sage_mending_new[-1] == 300

    # Sommité Magical Might: same smooth 270 curve as Priest/Paladin (12..270)
    luminary_might_new = list(priest_might)
    assert luminary_might_new[-1] == 270

    sage_samples = write_stat_curve(rom, 10, 7, sage_mending_new)
    luminary_samples = write_stat_curve(rom, 11, 6, luminary_might_new)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(OUT_ROM))
    cand_sha = sha(OUT_ROM)

    manifest = dict(
        installed=False,
        base_sha256=base_sha,
        candidate_rom=str(OUT_ROM),
        candidate_sha256=cand_sha,
        sage_magical_mending=sage_samples,
        luminary_magical_might=luminary_samples,
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
