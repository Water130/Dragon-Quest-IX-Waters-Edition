# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated Lot 2 candidate ROM on top of installed v17 (read-only).

Never modifies the active v17 ROM or user saves.
Applies on top of v17:
  1. Lot 2 resident helpers inside existing 4 KiB page sec[7] (0x023D1880..0x023D1E00).
  2. ov0 0x0217356C + sec[4] 0x023D5AFC (defer REG_DISPCNT_SUB until battle bundle finishes).
  3. sec[3] world_hud.DISPATCH (0x023DFF08): skip draw/upload during PRE_BATTLE instead of
     falling back to the vanilla 4-card renderer over our 6-name top bar.
  4. sec[3] tactics RESIDENT (0x023D6700, 0x023D6780): allow 5-member & 6-member parties
     (cmp ip, #4; bls native) to edit allies 5 & 6 custom colours.
  5. Rebuild overlay2 field_hud payload (0x0216E3C0), overlay3 walk_hud payload (0x02180D40),
     and water/walk6.bin to sync all 6 characters' live custom menu colours.
  6. Rebuild all 12 water/btl{1..6}_{fr,en}.bin battle bundles with dynamic per-row custom
     colours in BG palettes 6..13.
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
import party6_field_hud as field_hud
import party6_field_hud_rom as field_hud_rom
import party6_field_tactics as field_tactics
import party6_lot1_fixes as lot1
import party6_lot2_fixes as lot2
import party6_walk_hud as walk_hud
import party6_world_hud as world_hud

ACTIVE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V17_SHA256 = "df5591b6de7604978586665855bd6c5f1b8265f2fd1ed436af28ae8c21fe34d1"
OUT_DIR = ROOT / "build" / "party6" / "lot2_fixes"
OUT_ROM = OUT_DIR / "Dragon Quest IX - Lot2 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"
MIN_FREE_BYTES = 5 * 1024**3


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def patch_slice(buf: bytearray, base: int, addr: int, new: bytes, old: bytes, label: str):
    off = addr - base
    assert 0 <= off and off + len(new) <= len(buf), (label, hex(addr), hex(base), len(buf))
    actual = bytes(buf[off : off + len(new)])
    assert actual == old, f"Mismatch at {label} (0x{addr:08X}): actual={actual.hex()} expected={old.hex()}"
    buf[off : off + len(new)] = new


def update_region(buf: bytearray, base: int, addr: int, new: bytes, slot_size: int, label: str):
    assert len(new) <= slot_size, (label, len(new), slot_size)
    off = addr - base
    assert 0 <= off and off + slot_size <= len(buf), (label, hex(addr), hex(base))
    buf[off : off + len(new)] = new
    if len(new) < slot_size:
        buf[off + len(new) : off + slot_size] = bytes(slot_size - len(new))


def main():
    assert ACTIVE_ROM.exists(), f"Missing active ROM: {ACTIVE_ROM}"
    v17_sha = sha256_file(ACTIVE_ROM)
    assert v17_sha == EXPECTED_V17_SHA256, f"Expected v17 SHA {EXPECTED_V17_SHA256}, got {v17_sha}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    free_before = shutil.disk_usage(OUT_DIR.anchor).free
    assert free_before - 300 * 1024**2 >= MIN_FREE_BYTES

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_ROM))
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress)
    overlays = rom.loadArm9Overlays()

    sec0 = bytearray(arm9.sections[0].data)
    sec3 = next(s for s in arm9.sections if s.ramAddress == 0x023D6000)
    sec4 = next(s for s in arm9.sections if s.ramAddress == 0x023D5000)
    sec7 = next(s for s in arm9.sections if s.ramAddress == lot1.BASE)
    sec3_data = bytearray(sec3.data)
    sec4_data = bytearray(sec4.data)
    sec7_data = bytearray(sec7.data)

    # 1. Verify spare tail 0x023D1880..0x023D1E00 in sec7 is clean zeroed padding
    assert not any(sec7_data[lot2.BASE - lot1.BASE : lot2.LIMIT - lot1.BASE]), "sec7 Lot 2 region not empty!"
    lot2_pieces = lot2.compiled()
    for addr, code in lot2_pieces:
        off = addr - lot1.BASE
        sec7_data[off : off + len(code)] = code

    # 2. Apply Lot 2 code patches (ov0 REG_DISPCNT_SUB defer + sec4 flush)
    ov_bufs = {}
    for mod, at, new_b, old_b, purpose in lot2.patches():
        if mod == "sec4":
            patch_slice(sec4_data, sec4.ramAddress, at, new_b, old_b, purpose)
        elif mod.startswith("overlay"):
            ov_id = int(mod[len("overlay"):])
            if ov_id not in ov_bufs:
                ov_bufs[ov_id] = bytearray(overlays[ov_id].data)
            patch_slice(ov_bufs[ov_id], overlays[ov_id].ramAddress, at, new_b, old_b, purpose)
        else:
            raise AssertionError(mod)

    # 3. Update world_hud.DISPATCH in sec3 (skip instead of falling back to 4-card vanilla HUD)
    world_pieces = dict(world_hud.compiled())
    disp_code = world_pieces[world_hud.DISPATCH]
    update_region(sec3_data, sec3.ramAddress, world_hud.DISPATCH, disp_code, world_hud.SLOTS[world_hud.DISPATCH], "world_hud.DISPATCH")

    # 4. Update tactics RESIDENT in sec3 (0x023D6700 & 0x023D6780: support 5-member AND 6-member parties)
    tactics_code, _ = field_tactics.build()
    for addr, code in tactics_code:
        if field_tactics.RESIDENT <= addr < field_tactics.RESIDENT + field_tactics.RESIDENT_SIZE:
            update_region(sec3_data, sec3.ramAddress, addr, code, 0x80, f"tactics.RESIDENT@0x{addr:08x}")

    sec3.data = bytes(sec3_data)
    sec4.data = bytes(sec4_data)
    sec7.data = bytes(sec7_data)
    rom.arm9 = arm9.save(compress=True)

    # 5. Surgically update ONLY field_hud_rom.initializer() at BASE+0x1C00 in overlay2
    #    (preserving any other code carved into spare gaps of overlay2!).
    ov2_buf = ov_bufs.setdefault(2, bytearray(overlays[2].data))
    ov2_base = overlays[2].ramAddress
    g2_off = (field_hud_rom.BASE + field_hud.SIZE - 16) - ov2_base
    assert bytes(ov2_buf[g2_off : g2_off + 16]) == field_hud.GUARD, "Unexpected ov2 field_hud guard"
    new_ov2_init = field_hud_rom.initializer()
    assert len(new_ov2_init) <= 0x3C0, len(new_ov2_init)
    update_region(ov2_buf, ov2_base, field_hud_rom.BASE + 0x1C00, new_ov2_init, 0x3C0, "ov2 field_hud.initializer")

    # 6. Surgically update ONLY walk_hud +0xE00 (0x02181B40, 0x200 bytes) in overlay3
    #    (preserving church/service menu code carved into 0x02180E48..0x02180FFF!)
    #    and rebuild standalone water/walk6.bin cleanly.
    ov3_buf = ov_bufs.setdefault(3, bytearray(overlays[3].data))
    ov3_base = overlays[3].ramAddress
    g3_off = (walk_hud.BASE + walk_hud.SIZE - 16) - ov3_base
    assert bytes(ov3_buf[g3_off : g3_off + 16]) == walk_hud.GUARD, "Unexpected ov3 walk_hud guard"
    walk_pieces = dict(walk_hud.compiled(bytes(sec0)))
    new_ov3_init = walk_pieces[walk_hud.BASE + 0xE00]
    update_region(ov3_buf, ov3_base, walk_hud.BASE + 0xE00, new_ov3_init, 0x200, "ov3 walk_hud.+0xE00")

    new_walk6, walk6_info = world_hud.package(rom, bytes(sec0))
    rom.setFileByName("water/walk6.bin", new_walk6)

    for ov_id, data in ov_bufs.items():
        overlays[ov_id].data = bytes(data)
        rom.files[overlays[ov_id].fileID] = overlays[ov_id].save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    # 7. Rebuild all 12 water/btl{1..6}_{fr,en}.bin battle bundles (dynamic per-row custom colours)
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
                "sha256": hashlib.sha256(new_data).hexdigest(),
            }

    rom.saveToFile(str(OUT_ROM))

    assert sha256_file(ACTIVE_ROM) == EXPECTED_V17_SHA256, "Active v17 ROM was modified!"
    free_after = shutil.disk_usage(OUT_DIR.anchor).free
    assert free_after >= MIN_FREE_BYTES
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_rom": str(ACTIVE_ROM),
        "base_sha256": EXPECTED_V17_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "free_gib_after": round(free_after / 1024**3, 2),
        "lot2_helpers": {hex(a): len(c) for a, c in lot2_pieces},
        "patched_overlays": sorted(ov_bufs.keys()),
        "walk6": walk6_info,
        "bundles": bundle_manifest,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "base_untouched": True,
        "free_gib": manifest["free_gib_after"],
        "lot2_helpers": manifest["lot2_helpers"],
        "patched_overlays": manifest["patched_overlays"],
        "walk6_bytes": walk6_info["bytes"],
        "min_bundle_headroom": min(v["headroom"] for v in bundle_manifest.values()),
    }, indent=2))
