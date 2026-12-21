# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated v35 candidate ROM on top of installed v34.

Fixes BGM stopping after using Save Anywhere (Divers -> Sauvegarder / Misc. ->
Save Game): removes the leftover `bl 0x0209c688` (BGM_FadeOut 60f) call at
ov002:0x0216A288 that belonged to vanilla Quick Save's quit-to-title fade.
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

ACTIVE_V34_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V34_SHA256 = "b073fa07fdad1487bc17c0abe3d453464846afa7c55214a3600e8bfde21799c3"
OUT_DIR = ROOT / "build" / "party6" / "v35_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v35 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"
MIN_FREE_BYTES = 5 * 1024**3


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    assert ACTIVE_V34_ROM.exists(), ACTIVE_V34_ROM
    base_sha = sha256_file(ACTIVE_V34_ROM)
    assert base_sha == EXPECTED_V34_SHA256, f"Expected v34 SHA {EXPECTED_V34_SHA256}, got {base_sha}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    assert shutil.disk_usage(OUT_DIR.anchor).free - 300 * 1024**2 >= MIN_FREE_BYTES

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V34_ROM))
    overlays = rom.loadArm9Overlays()

    ov2_buf = bytearray(overlays[2].data)
    at = 0x0216A288
    off = at - overlays[2].ramAddress
    old_b = asm("bl 0x0209c688", at)
    new_b = asm("nop", at)
    actual = bytes(ov2_buf[off : off + 4])
    assert actual == old_b, f"Mismatch at ov2 0x{at:08X}: {actual.hex()} != {old_b.hex()}"
    ov2_buf[off : off + 4] = new_b
    overlays[2].data = bytes(ov2_buf)
    rom.files[overlays[2].fileID] = overlays[2].save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    rom.saveToFile(str(OUT_ROM))
    assert sha256_file(ACTIVE_V34_ROM) == EXPECTED_V34_SHA256
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_sha256": EXPECTED_V34_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "ov002_patch": {"addr": hex(at), "old": "bl 0x0209c688 (BGM_FadeOut)", "new": "nop"},
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
