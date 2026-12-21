# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated v32 candidate ROM on top of installed v31.

Upgrades v28's Automatic Temporary Weapon Swap so the character ALSO visibly
holds the real 3D weapon model + texture (including dual Claws, Spears, Bows,
Axes, Wands, etc. across all 6 allies 0..3, 233, 234) during the auto-swapped
skill animation, and immediately restores the original 3D weapon model right
after the action finishes!

Zero ArenaHi impact, zero ARM9/overlay changes — rebuilds only the 12
`water/btl{1..6}_{fr,en}.bin` battle bundles inside the existing 0xB000 cap.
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

import ndspy.rom
import party6_battle_bundle as battle_bundle
import party6_weapon_auto_swap as swap_mod

ACTIVE_V31_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V31_SHA256 = "8867adb1e196520f4996ad073341a73103c4d2d622ccaaa36c22fd45ac3ca1eb"
OUT_DIR = ROOT / "build" / "party6" / "v32_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v32 candidate.nds"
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
                if w >= 0x028A0000:
                    continue
                ins = list(md.disasm(code[off : off + 4], at + off))
                raise AssertionError(
                    f"Linker address collision at 0x{at+off:08X}: 0x{w:08X} ({ins[0].mnemonic if ins else '?'})"
                )


def main():
    assert ACTIVE_V31_ROM.exists(), ACTIVE_V31_ROM
    base_sha = sha256_file(ACTIVE_V31_ROM)
    assert base_sha == EXPECTED_V31_SHA256, f"Expected v31 SHA {EXPECTED_V31_SHA256}, got {base_sha}"
    verify_no_addeq_linker_collision()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert shutil.disk_usage(OUT_DIR.anchor).free - 300 * 1024**2 >= MIN_FREE_BYTES

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V31_ROM))

    bundle_manifest = {}
    for party_count in range(1, 7):
        for lang_name, lang_id in (("fr", 2), ("en", 1)):
            fname = f"water/btl{party_count}_{lang_name}.bin"
            old_data = rom.getFileByName(fname)
            new_data, _ = battle_bundle.package(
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
            assert len(new_data) <= 0xB000, (fname, len(new_data))
            rom.setFileByName(fname, new_data)
            bundle_manifest[fname] = {
                "old_bytes": len(old_data),
                "new_bytes": len(new_data),
                "headroom": 0xB000 - len(new_data),
            }

    rom.saveToFile(str(OUT_ROM))
    assert sha256_file(ACTIVE_V31_ROM) == EXPECTED_V31_SHA256
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_sha256": EXPECTED_V31_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "battle_bundle_cap": "0xB000",
        "battle_bundles_rebuilt": len(bundle_manifest),
        "bundles": bundle_manifest,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
