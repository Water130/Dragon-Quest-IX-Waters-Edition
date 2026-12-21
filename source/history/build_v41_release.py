# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v41 candidate ROM on top of installed v40:
  Fix momentary top-screen HUD tile corruption when opening (X) or closing (B)
  the field menu in both town/indoor maps (overlay 3) and the world map (water/walk6.bin):
    1. Align walk_hud's 6 compact name-bar VRAM destinations & OAM tile numbers
       with field_hud's 6 full-card name headers:
         row r left  (32x16, 0x100 B) -> field_hud.VRAM[r]         (0x800, 0xe00, 0x1400, 0x1a00, 0x2000, 0x3100)
         row r right (16x16, 0x80 B)  -> field_hud.VRAM[r] + 0x400 (0xc00, 0x1200, 0x1800, 0x1e00, 0x2400, 0x3500)
       Because walk_hud and field_hud draw bit-identical top 16px name headers at the exact
       same Sub-OBJ VRAM tile addresses, neither transition (X open or B close) can ever
       display mismatched tiles while hardware Sub-OAM switches between the two overlays.
    2. Remove the unnecessary per-card OS_WaitVBlankIntr() stall at ov2:0x0216F924
       (`bl 0x020c9830` -> `nop`) so the 6-card menu HUD builds without stalling 6 frames.
"""
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "vendor"))

import ndspy.code
import ndspy.rom
import party6_field_hud as field_hud
import party6_field_hud_rom as field_hud_rom
import party6_walk_hud as walk_hud
import party6_world_hud as world_hud
from build_mod import asm
from install_party6 import sha

BASE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V40_SHA256 = "b744de687859eb6f13dafa0b71e9516795501fb14dac8173e5c8be8b5335810c"
OUT_DIR = ROOT / "build" / "party6" / "v41_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v41 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"


def update_region(buf: bytearray, base: int, addr: int, data: bytes, limit: int, label: str) -> None:
    assert len(data) <= limit, f"{label}: {len(data)} > {limit}"
    off = addr - base
    buf[off : off + limit] = data + bytes(limit - len(data))


def main() -> None:
    base_sha = sha(BASE_ROM)
    assert base_sha == EXPECTED_V40_SHA256, f"Expected installed v40 ({EXPECTED_V40_SHA256}), got {base_sha}"

    rom = ndspy.rom.NintendoDSRom.fromFile(str(BASE_ROM))
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress, rom.arm9CodeSettingsPointerAddress)
    sec0 = bytes(arm9.sections[0].data)
    overlays = rom.loadArm9Overlays()

    # 1. Patch overlay 2: NOP the 6-VBlank stall at 0x0216F924 (`bl 0x020c9830` -> `mov r0, r0`)
    ov2 = overlays[2]
    ov2_buf = bytearray(ov2.data)
    g2_off = (field_hud_rom.BASE + field_hud.SIZE - 16) - ov2.ramAddress
    assert bytes(ov2_buf[g2_off : g2_off + 16]) == field_hud.GUARD, "Unexpected ov2 field_hud guard"
    wait_addr = field_hud_rom.BASE + 0x1564  # 0x0216F924
    w_off = wait_addr - ov2.ramAddress
    assert bytes(ov2_buf[w_off : w_off + 4]) == asm("bl 0x020c9830", wait_addr), (
        f"Unexpected instruction at {hex(wait_addr)}: {ov2_buf[w_off:w_off+4].hex()}"
    )
    ov2_buf[w_off : w_off + 4] = asm("mov r0, r0", wait_addr)
    ov2.data = bytes(ov2_buf)
    rom.files[ov2.fileID] = ov2.save(compress=False)

    # 2. Surgically update walk_hud in overlay 3 (preserving church/service code at 0x02180E48..0x02180FFF!)
    ov3 = overlays[3]
    ov3_buf = bytearray(ov3.data)
    g3_off = (walk_hud.BASE + walk_hud.SIZE - 16) - ov3.ramAddress
    assert bytes(ov3_buf[g3_off : g3_off + 16]) == walk_hud.GUARD, "Unexpected ov3 walk_hud guard"

    walk_pieces = dict(walk_hud.compiled(sec0))
    update_region(ov3_buf, ov3.ramAddress, walk_hud.BASE + 0xA00, walk_pieces[walk_hud.BASE + 0xA00], 0x200, "ov3 walk_hud.+0xA00")
    update_region(ov3_buf, ov3.ramAddress, walk_hud.BASE + 0xE00, walk_pieces[walk_hud.BASE + 0xE00], 0x200, "ov3 walk_hud.+0xE00")

    # Update walk_hud OAM descriptors (96 B) and DESTINATIONS (24 B) in overlay 3
    oam_bytes = bytearray(96)
    for row in range(6):
        pal = (0, 3, 2, 1, 9, 10)[row]
        for part in range(2):
            tile = walk_hud.VRAM[row] // 32 + (32 if part == 1 else 0)
            struct.pack_into(
                "<4H", oam_bytes, (row * 2 + part) * 8,
                0x4000 if part == 0 else 0,
                0x8000 if part == 0 else 0x4000,
                tile + (pal << 12),
                0x8080,
            )
    dest_bytes = struct.pack("<6I", *walk_hud.VRAM)
    update_region(ov3_buf, ov3.ramAddress, walk_hud.OAM, bytes(oam_bytes), 96, "ov3 walk_hud.OAM")
    update_region(ov3_buf, ov3.ramAddress, walk_hud.DESTINATIONS, dest_bytes, 24, "ov3 walk_hud.DESTINATIONS")

    ov3.data = bytes(ov3_buf)
    rom.files[ov3.fileID] = ov3.save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    # 3. Rebuild standalone water/walk6.bin (used on world map / overlay 0)
    new_walk6, walk6_info = world_hud.package(rom, sec0)
    rom.setFileByName("water/walk6.bin", new_walk6)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(OUT_ROM))
    cand_sha = sha(OUT_ROM)

    manifest = dict(
        installed=False,
        base_sha256=base_sha,
        candidate_rom=str(OUT_ROM),
        candidate_sha256=cand_sha,
        aligned_walk_vram=[hex(v) for v in walk_hud.VRAM],
        aligned_walk_vram_right=[hex(v + 0x400) for v in walk_hud.VRAM],
        ov2_waitvblank_nop=hex(wait_addr),
        walk6_info=walk6_info,
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
