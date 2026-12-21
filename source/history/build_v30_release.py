# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated v30 candidate ROM on top of installed v29.

Adds Permanent Save Anywhere (Divers -> Sauvegarder / Misc. -> Save):
  1. Places Save Anywhere ARM9 hooks + 1-byte RAM flag into sec[4]'s unused
     tail 0x023D5F10..0x023D6000 (zero ArenaHi impact).
  2. Patches ARM9 save/load exact-position hooks + widens legacy Bank 0->Bank 1
     copy 0x6FE4 -> 0x74E4.
  3. Patches ov002 (Field X-menu Quick Save) to write permanently to both banks
     (`flags=0x20, isQuickSave=0`) and cleanly close back to field without
     quitting to the Title Screen.
  4. Patches ov004 ("Continue your adventure") to resume at the exact saved map,
     XYZ, facing, local flags, and grotto state (`bootMode=5`) without deleting
     the save.
  5. Updates bilingual FR + EN menu/dialog strings in data/bin/menu/str_tm.gp2.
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
import party6_save_anywhere as save_any

ACTIVE_V29_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V29_SHA256 = "2be6744538b979bf2e19f241e7f2f40d466dec808d79bef9ce9a8f83420d3d49"
OUT_DIR = ROOT / "build" / "party6" / "v30_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v30 candidate.nds"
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
    assert ACTIVE_V29_ROM.exists(), ACTIVE_V29_ROM
    base_sha = sha256_file(ACTIVE_V29_ROM)
    assert base_sha == EXPECTED_V29_SHA256, f"Expected v29 SHA {EXPECTED_V29_SHA256}, got {base_sha}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert shutil.disk_usage(OUT_DIR.anchor).free - 300 * 1024**2 >= MIN_FREE_BYTES

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V29_ROM))
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)
    overlays = rom.loadArm9Overlays()

    # 1. Place Save Anywhere hooks into sec[4] empty tail 0x023D5F10..0x023D6000
    sec4 = next(s for s in arm9.sections if s.ramAddress == 0x023D5000)
    sec4_data = bytearray(sec4.data)
    sec4_pieces = save_any.sec4_compiled()
    for addr, blob in sec4_pieces:
        off = addr - 0x023D5000
        assert not any(sec4_data[off : off + len(blob)]), f"sec4 @ 0x{addr:08X} not empty!"
        sec4_data[off : off + len(blob)] = blob
    sec4.data = bytes(sec4_data)

    # 2. Patch ARM9 sec[0]
    sec0 = arm9.sections[0]
    sec0_data = bytearray(sec0.data)
    arm9_applied = apply_patch_list(sec0_data, sec0.ramAddress, save_any.arm9_patches(), "arm9")
    sec0.data = bytes(sec0_data)
    rom.arm9 = arm9.save(compress=True)

    # 3. Patch overlay 2 (Field X-menu Quick Save -> Permanent Save Anywhere)
    ov2_buf = bytearray(overlays[2].data)
    ov2_applied = apply_patch_list(ov2_buf, overlays[2].ramAddress, save_any.ov002_patches(), "overlay2")
    overlays[2].data = bytes(ov2_buf)
    rom.files[overlays[2].fileID] = overlays[2].save(compress=False)

    # 4. Patch overlay 4 (Title Screen Continue -> exact position bootMode=5)
    ov4_buf = bytearray(overlays[4].data)
    ov4_applied = apply_patch_list(ov4_buf, overlays[4].ramAddress, save_any.ov004_patches(), "overlay4")
    overlays[4].data = bytes(ov4_buf)
    rom.files[overlays[4].fileID] = overlays[4].save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    # 5. Update bilingual FR + EN strings in data/bin/menu/str_tm.gp2
    orig_str_tm = rom.getFileByName("data/bin/menu/str_tm.gp2")
    new_str_tm = save_any.build_str_tm_gp2(orig_str_tm)
    assert new_str_tm != orig_str_tm
    rom.setFileByName("data/bin/menu/str_tm.gp2", new_str_tm)

    rom.saveToFile(str(OUT_ROM))
    assert sha256_file(ACTIVE_V29_ROM) == EXPECTED_V29_SHA256
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_sha256": EXPECTED_V29_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "sec4_hooks": {hex(a): len(b) for a, b in sec4_pieces},
        "arm9_patches": arm9_applied,
        "ov002_patches": ov2_applied,
        "ov004_patches": ov4_applied,
        "str_tm_gp2_bytes": {"old": len(orig_str_tm), "new": len(new_str_tm)},
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
