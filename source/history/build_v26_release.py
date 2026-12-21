# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated v26 candidate ROM on top of installed v25.

Applies 4 targeted polish & gameplay bugfixes (zero ArenaHi impact):
  1. Battle HUD level label alignment (`party6_battle_parchment.py`: `label_y = 14`,
     rebuilding all 12 `water/btl{1..6}_{fr,en}.bin` bundles) so `Niv.`/`Lv.` sits
     pixel-exact on the same baseline as the level digits on inactive rows too.
  2. Refined EXP bar pacing (`party6_exp_v20.py`: gain/28, +3 px/tick, 7-tick pause
     at 100%, 5-tick start delay, 52-tick SFX retrigger, plus pre-battle level safety
     loop in INIT so every level-up bar fills visibly even on multi-level gains).
  3. Ally 5 & 6 battle weapon/shield restoration (`ov0 0x021639b4`, `0x02163b90`) and
     equipment/VRAM/material loops (`ov17 0x0218f758`, `0x0218f79c`, `0x021901ac`).
  4. Enemy AoE group-shot ally visibility selectors (`ov0 0x0218177c`, `0x02181b4c`,
     `0x02181cbc`) and AoE 3D VFX orientation (`ov25 0x021e4314`, `0x021e4368`).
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
import party6_battle_bundle as battle_bundle
import party6_exp_v20 as exp_v20
import party6_lot1_fixes as lot1
import party6_v26_battle_fixes as v26_fixes

ACTIVE_V25_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V25_SHA256 = "3f47221c2bae5f9ded2ff3f8963af6a5629957cd443e4b4e3ff6e23ec6521b3f"
OUT_DIR = ROOT / "build" / "party6" / "v26_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v26 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"
MIN_FREE_BYTES = 5 * 1024**3


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    assert ACTIVE_V25_ROM.exists(), ACTIVE_V25_ROM
    base_sha = sha256_file(ACTIVE_V25_ROM)
    assert base_sha == EXPECTED_V25_SHA256, f"Expected v25 SHA {EXPECTED_V25_SHA256}, got {base_sha}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert shutil.disk_usage(OUT_DIR.anchor).free - 300 * 1024**2 >= MIN_FREE_BYTES

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V25_ROM))
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)
    overlays = rom.loadArm9Overlays()

    # 1. Update sec[5] (0x023D3000..0x023D4800) with refined EXP bar pacing & pre-level guard
    sec5 = next(s for s in arm9.sections if s.ramAddress == exp_v20.BASE)
    sec5_data = bytearray(sec5.data)
    exp_img = exp_v20.image()
    assert len(exp_img) == exp_v20.USED_SIZE
    sec5_data[: exp_v20.USED_SIZE] = exp_img
    sec5.data = bytes(sec5_data)

    # 2. Place 48-byte ov17 trampolines into sec[7] empty gap (0x023D1D80..0x023D1DB0)
    sec7 = next(s for s in arm9.sections if s.ramAddress == lot1.BASE)
    sec7_data = bytearray(sec7.data)
    tramps = v26_fixes.compiled()
    for addr, code in tramps:
        off = addr - lot1.BASE
        assert not any(sec7_data[off : off + len(code)]), f"sec7 @ 0x{addr:08X} not empty!"
        sec7_data[off : off + len(code)] = code
    sec7.data = bytes(sec7_data)
    rom.arm9 = arm9.save(compress=True)

    # 3. Apply in-place patches to overlay0, overlay17, overlay25
    by_ov = {}
    for mod, at, nb, ob, label in v26_fixes.patches():
        ov_id = int(mod.replace("overlay", ""))
        by_ov.setdefault(ov_id, []).append((at, nb, ob, label))

    applied_patches = {}
    for ov_id, items in sorted(by_ov.items()):
        buf = bytearray(overlays[ov_id].data)
        base = overlays[ov_id].ramAddress
        for at, nb, ob, label in items:
            off = at - base
            actual = bytes(buf[off : off + len(nb)])
            assert actual == ob, f"Mismatch in ov{ov_id} @ 0x{at:08X} ({label}): {actual.hex()} != {ob.hex()}"
            buf[off : off + len(nb)] = nb
        overlays[ov_id].data = bytes(buf)
        rom.files[overlays[ov_id].fileID] = overlays[ov_id].save(compress=False)
        applied_patches[f"overlay{ov_id}"] = len(items)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    # 4. Rebuild all 12 water/btl{1..6}_{fr,en}.bin battle bundles (aligned Niv./Lv. baseline)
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
            )
            assert new_data != old_data, f"Expected change in {fname}"
            rom.setFileByName(fname, new_data)
            bundle_manifest[fname] = {
                "old_bytes": len(old_data),
                "new_bytes": len(new_data),
                "headroom": 0x8000 - len(new_data),
            }

    rom.saveToFile(str(OUT_ROM))
    assert sha256_file(ACTIVE_V25_ROM) == EXPECTED_V25_SHA256
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_sha256": EXPECTED_V25_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "exp_bar_tuning": {
            "start_delay_ticks": 5,
            "ticks_normal_gain": 28,
            "max_px_per_tick": 3,
            "level_hold_ticks": 7,
            "retrigger_ticks": exp_v20.RETRIGGER_FRAMES,
            "pre_level_guard": True,
        },
        "sec7_trampolines": {hex(a): len(c) for a, c in tramps},
        "overlay_patches": applied_patches,
        "battle_bundles_rebuilt": len(bundle_manifest),
        "bundles": bundle_manifest,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
