# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated v21 candidate ROM on top of installed v20.

Applies two surgical UI improvements on top of v20:
  1. Clamps battle spell/skill/item description window Y inside the screen for
     party slots 3-6 (ov0 0x02176288 -> 0x023D1F40 in sec[7] spare tail), so
     no line is ever cut off at the top edge.
  2. Colours all 134 scaling & damage-rate tags in vivid golden yellow
     (<PLTT=13>...<PLTT=15>) in both French and English (data/prm/actexp.gp2),
     built cleanly from v19's pristine actexp.gp2.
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
import party6_desc_window_fix as desc_fix
import party6_lot1_fixes as lot1
import party6_skill_descriptions as skill_desc

ACTIVE_V20_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V20_SHA256 = "484ac2bb272ed80571b671cb083dc9f299d1f57f9e0519aed19a172a55c23b92"
PRISTINE_ACTEXP_ROM = ROOT / "build" / "rollback" / "Dragon Quest IX - Water Mod v19.nds"
OUT_DIR = ROOT / "build" / "party6" / "v21_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v21 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"
MIN_FREE_BYTES = 5 * 1024**3


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    assert ACTIVE_V20_ROM.exists() and PRISTINE_ACTEXP_ROM.exists()
    v20_sha = sha256_file(ACTIVE_V20_ROM)
    assert v20_sha == EXPECTED_V20_SHA256, f"Expected v20 SHA {EXPECTED_V20_SHA256}, got {v20_sha}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert shutil.disk_usage(OUT_DIR.anchor).free - 300 * 1024**2 >= MIN_FREE_BYTES

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V20_ROM))
    pristine = ndspy.rom.NintendoDSRom.fromFile(str(PRISTINE_ACTEXP_ROM))
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)
    overlays = rom.loadArm9Overlays()

    # 1. Place DESC_BOX_CLAMP into sec7 empty tail (0x023D1F40..0x023D1FE8)
    sec7 = next(s for s in arm9.sections if s.ramAddress == lot1.BASE)
    sec7_data = bytearray(sec7.data)
    pieces = desc_fix.compiled()
    for addr, code in pieces:
        off = addr - lot1.BASE
        assert not any(sec7_data[off : off + len(code)]), f"sec7 @ 0x{addr:08X} not empty!"
        sec7_data[off : off + len(code)] = code
    sec7.data = bytes(sec7_data)
    rom.arm9 = arm9.save(compress=True)

    # 2. Patch overlay0 0x02176288
    ov0_buf = bytearray(overlays[0].data)
    for mod, at, new_b, old_b, label in desc_fix.patches():
        assert mod == "overlay0"
        off = at - overlays[0].ramAddress
        actual = bytes(ov0_buf[off : off + len(new_b)])
        assert actual == old_b, f"Mismatch at {label}: {actual.hex()} != {old_b.hex()}"
        ov0_buf[off : off + len(new_b)] = new_b
    overlays[0].data = bytes(ov0_buf)
    rom.files[overlays[0].fileID] = overlays[0].save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    # 3. Rebuild data/prm/actexp.gp2 with golden-yellow (<PLTT=13>...<PLTT=15>) formulas (FR + EN)
    new_actexp, desc_info = skill_desc.build_actexp_gp2(pristine.getFileByName("data/prm/actexp.gp2"))
    rom.setFileByName("data/prm/actexp.gp2", new_actexp)

    rom.saveToFile(str(OUT_ROM))
    assert sha256_file(ACTIVE_V20_ROM) == EXPECTED_V20_SHA256
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_sha256": EXPECTED_V20_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "desc_window_clamp": {hex(a): len(c) for a, c in pieces},
        "skill_descriptions_yellow": {k: v for k, v in desc_info.items() if k != "samples"},
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
