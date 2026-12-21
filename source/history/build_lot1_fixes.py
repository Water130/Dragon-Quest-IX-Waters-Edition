# Historical Water’s Edition patch source. See README.md in this directory.
"""Build isolated Lot 1 candidate ROM on top of installed v16 (read-only).

Never modifies the active v16 ROM or user saves.
Verifies:
  - >= 5 GiB free disk space before and after build
  - Installed v16 SHA-256 unchanged before and after build
  - Exact before-byte signature match for every single patch
  - All 12 water/btl{1..6}_{fr,en}.bin battle bundles rebuilt with the updated
    party6_battle_separation.py (preserving v16 parchment + exp_gauges + exp_bonus)
  - Palette leak fixes updated in arm9 sec[3] (party6_runtime destroy +
    party6_battle_guest CLEANUP/ROLLBACK) and sec[4] (party6_palette_pool INIT)
  - New 8 KiB resident section sec[7] at 0x023D0000..0x023D2000 + ArenaHi updated
"""
import hashlib
import json
import pathlib
import shutil
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "vendor"))
sys.path.insert(0, str(ROOT / "tools"))

import ndspy.code
import ndspy.rom
import party6_battle_bundle as battle_bundle
import party6_battle_guest as battle_guest
import party6_lot1_fixes as lot1
import party6_palette_pool as palette_pool

ACTIVE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V16_SHA256 = "75005ab35b1f60e3b8f5e6aeb6678dbd07888ec5452519d1b815cc17603c003a"
OUT_DIR = ROOT / "build" / "party6" / "lot1_fixes"
OUT_ROM = OUT_DIR / "Dragon Quest IX - Lot1 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"
MIN_FREE_BYTES = 5 * 1024**3


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_free_space(path: pathlib.Path, extra_needed: int = 0) -> int:
    free = shutil.disk_usage(path.anchor).free
    assert free - extra_needed >= MIN_FREE_BYTES, (
        f"Insufficient disk space: {free / 1024**3:.2f} GiB free"
    )
    return free


def patch_slice(buf: bytearray, base: int, addr: int, new: bytes, old: bytes, label: str):
    off = addr - base
    assert 0 <= off and off + len(new) <= len(buf), (label, hex(addr), hex(base), len(buf))
    actual = bytes(buf[off : off + len(new)])
    assert actual == old, f"Mismatch at {label} (0x{addr:08X}): actual={actual.hex()} expected={old.hex()}"
    buf[off : off + len(new)] = new


def update_section_region(sec_data: bytearray, sec_base: int, target_addr: int, new_bytes: bytes, slot_size: int, label: str):
    assert len(new_bytes) <= slot_size, (label, len(new_bytes), slot_size)
    off = target_addr - sec_base
    assert 0 <= off and off + slot_size <= len(sec_data), (label, hex(target_addr), hex(sec_base))
    sec_data[off : off + len(new_bytes)] = new_bytes
    if len(new_bytes) < slot_size:
        sec_data[off + len(new_bytes) : off + slot_size] = bytes(slot_size - len(new_bytes))


def main():
    assert ACTIVE_ROM.exists(), f"Missing active ROM: {ACTIVE_ROM}"
    v16_sha_before = sha256_file(ACTIVE_ROM)
    assert v16_sha_before == EXPECTED_V16_SHA256, (
        f"Active ROM SHA-256 mismatch: {v16_sha_before} != {EXPECTED_V16_SHA256}"
    )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    check_free_space(OUT_DIR, extra_needed=300 * 1024 * 1024)

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_ROM))
    arm9 = rom.loadArm9()
    overlays = rom.loadArm9Overlays()

    # 1. Verify existing v16 ArenaHi == 0x023D2000 and no section at 0x023D0000
    sec0 = bytearray(arm9.sections[0].data)
    sec0_base = arm9.sections[0].ramAddress
    assert all(s.ramAddress != lot1.BASE for s in arm9.sections), "0x023D0000 already occupied"
    patch_slice(
        sec0,
        sec0_base,
        0x020C861C,
        struct.pack("<I", lot1.BASE),
        struct.pack("<I", 0x023D2000),
        "ArenaHi 0x023D2000 -> 0x023D0000",
    )

    # 2. Update palette-leak fixes inside existing resident sections (sec[3] & sec[4])
    sec3 = next(s for s in arm9.sections if s.ramAddress == 0x023D6000)
    sec4 = next(s for s in arm9.sections if s.ramAddress == 0x023D5000)
    sec3_data = bytearray(sec3.data)
    sec4_data = bytearray(sec4.data)

    # 2a. party6_palette_pool INIT (0x023D5000, slot 0x100)
    pool_pieces = dict(palette_pool.compiled())
    init_code = pool_pieces[palette_pool.INIT]
    update_section_region(sec4_data, sec4.ramAddress, palette_pool.INIT, init_code, 0x100, "palette_pool.INIT")

    # 2b. party6_battle_guest CLEANUP (0x023DC684) & ROLLBACK (0x023DD228)
    guest_pieces = dict(battle_guest.compiled())
    for label, addr in (("guest.CLEANUP", battle_guest.CLEANUP), ("guest.ROLLBACK", battle_guest.ROLLBACK)):
        code = guest_pieces[addr]
        update_section_region(sec3_data, sec3.ramAddress, addr, code, battle_guest.SLOTS[addr], label)

    # 3. Compile Lot 1 resident section (0x023D0000..0x023D2000) and apply code patches
    lot1_payload, lot1_patches, lot1_layout = lot1.build_section()
    assert len(lot1_payload) == lot1.SIZE
    arm9.sections.append(ndspy.code.MainCodeFile.Section(lot1_payload, lot1.BASE, 0))

    ov_bufs = {}
    for mod, at, new_b, old_b, purpose in lot1_patches:
        if mod == "arm9":
            patch_slice(sec0, sec0_base, at, new_b, old_b, purpose)
        elif mod == "sec3":
            patch_slice(sec3_data, sec3.ramAddress, at, new_b, old_b, purpose)
        else:
            assert mod.startswith("overlay"), mod
            ov_id = int(mod[len("overlay"):])
            if ov_id not in ov_bufs:
                ov_bufs[ov_id] = bytearray(overlays[ov_id].data)
            patch_slice(ov_bufs[ov_id], overlays[ov_id].ramAddress, at, new_b, old_b, purpose)

    sec3.data = bytes(sec3_data)
    sec4.data = bytes(sec4_data)

    arm9.sections[0].data = bytes(sec0)
    rom.arm9 = arm9.save(compress=True)
    for ov_id, data in ov_bufs.items():
        overlays[ov_id].data = bytes(data)
        rom.files[overlays[ov_id].fileID] = overlays[ov_id].save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    # 4. Rebuild all 12 water/btl{1..6}_{fr,en}.bin battle bundles (updating separation hook)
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
            assert new_data != old_data, f"Expected separation hook change in {fname}"
            rom.setFileByName(fname, new_data)
            bundle_manifest[fname] = {
                "old_bytes": len(old_data),
                "new_bytes": len(new_data),
                "sha256": hashlib.sha256(new_data).hexdigest(),
            }

    rom.saveToFile(str(OUT_ROM))

    # 5. Final integrity checks
    v16_sha_after = sha256_file(ACTIVE_ROM)
    assert v16_sha_after == EXPECTED_V16_SHA256, "Active ROM was modified!"
    free_after = check_free_space(OUT_DIR)
    out_sha = sha256_file(OUT_ROM)

    manifest = {
        "installed": False,
        "base_rom": str(ACTIVE_ROM),
        "base_sha256": EXPECTED_V16_SHA256,
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "free_gib_after": round(free_after / 1024**3, 2),
        "lot1_section": lot1_layout["_meta"],
        "resident_updates": {
            "palette_pool.INIT": {"addr": hex(palette_pool.INIT), "bytes": len(init_code)},
            "runtime.destroy_hook": {"addr": "0x023dc600", "stub": hex(lot1_layout["runtime_destroy_release_descs"][0])},
            "guest.CLEANUP": {"addr": hex(battle_guest.CLEANUP), "bytes": len(guest_pieces[battle_guest.CLEANUP])},
            "guest.ROLLBACK": {"addr": hex(battle_guest.ROLLBACK), "bytes": len(guest_pieces[battle_guest.ROLLBACK])},
        },
        "patched_overlays": sorted(ov_bufs.keys()),
        "bundles": bundle_manifest,
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({
        "candidate_rom": str(OUT_ROM),
        "candidate_sha256": out_sha,
        "base_untouched": v16_sha_after == EXPECTED_V16_SHA256,
        "free_gib": manifest["free_gib_after"],
        "lot1_section": manifest["lot1_section"],
        "resident_updates": manifest["resident_updates"],
        "patched_overlays": manifest["patched_overlays"],
        "bundles_rebuilt": len(bundle_manifest),
    }, indent=2))
