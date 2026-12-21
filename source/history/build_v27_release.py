# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated v27 candidate ROM on top of installed v26.

Adds Hybrid DQ11-style Battle Buffs Display (BG3_B, 0 OAM cost, zero ArenaHi impact):
  1. Bumps battle bundle dynamic allocation cap from 0x8000 to 0xA000 (2 ARM9
     instructions: sec[4] 0x023D5A3C and sec[3] 0x023DADA4).
  2. Rebuilds all 12 water/btl{1..6}_{fr,en}.bin battle bundles linking
     party6_battle_buffs.py (always-on 8x8 colour-coded micro-icons on every card
     + SELECT toggleable bilingual FR/EN detailed Buff Inspector with remaining
     turns for all 6 allies and active enemies).
"""
import hashlib
import json
import pathlib
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.append(str(ROOT / "vendor"))

from build_mod import asm
import ndspy.code
import ndspy.rom
import party6_battle_bundle as battle_bundle

ACTIVE_V26_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V26_SHA256 = "42b184ec16c7d543dee6ce30de2555c2481ee51c5298d7292f4bd9c2d74a3665"
OUT_DIR = ROOT / "build" / "party6" / "v27_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v27 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"
MIN_FREE_BYTES = 5 * 1024**3


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    assert ACTIVE_V26_ROM.exists(), ACTIVE_V26_ROM
    base_sha = sha256_file(ACTIVE_V26_ROM)
    assert base_sha == EXPECTED_V26_SHA256, f"Expected v26 SHA {EXPECTED_V26_SHA256}, got {base_sha}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert shutil.disk_usage(OUT_DIR.anchor).free - 300 * 1024**2 >= MIN_FREE_BYTES

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V26_ROM))
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)

    # 1. Bump battle bundle cap 0x8000 -> 0xA000 in sec[4] & sec[3]
    cap_patches = [
        (0x023D5A3C, asm("mov r1, #0xA000", 0x023D5A3C), asm("mov r1, #0x8000", 0x023D5A3C)),
        (0x023DADA4, asm("cmp r8, #0xA000", 0x023DADA4), asm("cmp r8, #0x8000", 0x023DADA4)),
    ]
    for at, nb, ob in cap_patches:
        sec = next(s for s in arm9.sections if s.ramAddress <= at < s.ramAddress + len(s.data))
        buf = bytearray(sec.data)
        off = at - sec.ramAddress
        actual = bytes(buf[off : off + 4])
        assert actual == ob, f"Mismatch at 0x{at:08X}: {actual.hex()} != {ob.hex()}"
        buf[off : off + 4] = nb
        sec.data = bytes(buf)
    rom.arm9 = arm9.save(compress=True)

    # 2. Rebuild all 12 water/btl{1..6}_{fr,en}.bin battle bundles with buffs=True
    bundle_manifest = {}
    for party_count in range(1, 7):
        for lang_name, lang_id in (("fr", 2), ("en", 1)):
            fname = f"water/btl{party_count}_{lang_name}.bin"
            old_data = rom.getFileByName(fname)
            new_data, info = battle_bundle.package(
                lang_id,
                party_count,
                exp_gauges=True,
                exp_bonus=True,
                top_aligned=True,
                parchment=True,
                buffs=True,
            )
            assert new_data != old_data, f"Expected change in {fname}"
            rom.setFileByName(fname, new_data)
            bundle_manifest[fname] = {
                "old_bytes": len(old_data),
                "new_bytes": len(new_data),
                "headroom": 0xA000 - len(new_data),
            }

    rom.saveToFile(str(OUT_ROM))
    assert sha256_file(ACTIVE_V26_ROM) == EXPECTED_V26_SHA256
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_sha256": EXPECTED_V26_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "battle_bundle_cap": "0xA000",
        "dq11_battle_buffs_bg3": True,
        "battle_bundles_rebuilt": len(bundle_manifest),
        "bundles": bundle_manifest,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
