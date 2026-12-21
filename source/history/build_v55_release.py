# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v55 candidate ROM on top of installed v54:
  Add 3-state side-quest markers (Blue '!' = available, Purple '?' = in progress,
  Green '✓' = ready to turn in) visible both at a distance above quest-giver NPCs
  in the 3D field AND on the top-screen 2D minimap across all 5 minimap modes.

  Zero ArenaHi regression (ArenaHi stays 0x023D1000, boot heap floor stays 0x0012D0F4):
    1) Add `quest_mk.spr` (3-frame 24x24 4bpp sprite) into `data/bin/icon.nsarc`.
    2) Add standalone 4 KiB `water/qmark.bin` (linked at 0x02700000 in unused 8 MiB RAM).
    3) Place tiny 8 MiB loader + 5 relays in 4 verified unused trailing zero pads of sec[4].
    4) Patch arm9:0x02023D84 (DrawMinimapChests epilogue) and 4 hook points in ov17.
"""
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.append(str(ROOT / "vendor"))

import ndspy.code
import ndspy.narc
import ndspy.rom
import party6_quest_markers as pqm
from build_v42_release import add_narc_files_fixed
from install_party6 import sha

BASE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V54_SHA256 = "a041fa2a48ec66f0215b735a55b243b54bdd2cf0f1efe22b136217c839355642"
OUT_DIR = ROOT / "build" / "party6" / "v55_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v55 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"


def apply_patches(buf: bytearray, base: int, patches: list[tuple[int, bytes, bytes]], label: str) -> None:
    for addr, expected, new_bytes in patches:
        assert len(expected) == len(new_bytes), (label, hex(addr), len(expected), len(new_bytes))
        off = addr - base
        cur = bytes(buf[off : off + len(expected)])
        assert cur == expected, f"{label} mismatch at {addr:#x}: got {cur.hex()}, expected {expected.hex()}"
        buf[off : off + len(new_bytes)] = new_bytes


def add_rom_file(rom: ndspy.rom.NintendoDSRom, folder_name: str, file_name: str, data: bytes) -> None:
    full = f"{folder_name}/{file_name}"
    try:
        rom.setFileByName(full, data)
        return
    except ValueError:
        pass
    sub = rom.filenames.subfolder(folder_name)
    assert sub is not None, f"Folder {folder_name!r} not found in ROM FNT"
    # Insert at end of folder's contiguous file ID range
    fid = sub.firstID + len(sub.files)
    rom.files.insert(fid, data)
    sub.files.append(file_name)
    # Shift firstID of any other folder whose firstID >= fid
    def shift(f, skip):
        if f is not skip and f.firstID >= fid:
            f.firstID += 1
        for _, child in f.folders:
            shift(child, skip)
    shift(rom.filenames, sub)
    # Also shift any ARM9/ARM7 overlay table fileIDs >= fid if any (none in DQ9 since overlays are IDs 0..34)
    assert rom.getFileByName(full) == data, "ROM file insert verification failed!"


def main() -> None:
    base_sha = sha(BASE_ROM)
    assert base_sha == EXPECTED_V54_SHA256, f"Expected installed v54 ({EXPECTED_V54_SHA256}), got {base_sha}"

    rom = ndspy.rom.NintendoDSRom.fromFile(str(BASE_ROM))

    # 1. Build and insert `quest_mk.spr` into `data/bin/icon.nsarc`
    icon_narc_bytes = rom.getFileByName("data/bin/icon.nsarc")
    icon_narc = ndspy.narc.NARC(icon_narc_bytes)
    fuki_q_bytes = icon_narc.getFileByName("fuki_com_q.spr")
    quest_spr_bytes = pqm.build_spr_bytes(fuki_q_bytes)
    new_icon_narc = add_narc_files_fixed(icon_narc_bytes, {"quest_mk.spr": quest_spr_bytes})
    chk_narc = ndspy.narc.NARC(new_icon_narc)
    assert chk_narc.getFileByName("quest_mk.spr") == quest_spr_bytes
    assert chk_narc.getFileByName("fuki_com_q.spr") == fuki_q_bytes
    rom.setFileByName("data/bin/icon.nsarc", new_icon_narc)

    # 2. Build standalone `water/qmark.bin` (4 KiB at 0x02700000) & sec[4] relays
    qmark_bytes, entries = pqm.build_qmark_bin()
    sec4_pieces, relays = pqm.build_sec4_relays(entries)
    arm9_patches, ov17_patches = pqm.get_patches(relays)

    add_rom_file(rom, "water", "qmark.bin", qmark_bytes)
    assert rom.getFileByName("water/qmark.bin") == qmark_bytes
    # Verify existing water/ files intact!
    assert len(rom.getFileByName("water/walk6.bin")) > 0
    assert len(rom.getFileByName("water/btl6_fr.bin")) > 0

    # 3. Patch ARM9 sec[0] & sec[4] (ZERO ArenaHi / section count change!)
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress, rom.arm9CodeSettingsPointerAddress)
    sec0 = bytearray(arm9.sections[0].data)
    assert struct.unpack_from("<I", sec0, 0x020C861C - arm9.sections[0].ramAddress)[0] == 0x023D1000
    assert struct.unpack_from("<I", sec0, 0x02012D94 - arm9.sections[0].ramAddress)[0] == 0x0012D0F4
    apply_patches(sec0, arm9.sections[0].ramAddress, arm9_patches, "arm9")
    arm9.sections[0].data = bytes(sec0)

    sec4 = next(s for s in arm9.sections if s.ramAddress == 0x023D5000)
    sec4_buf = bytearray(sec4.data)
    for addr, blob in sec4_pieces:
        off = addr - sec4.ramAddress
        assert all(b == 0 for b in sec4_buf[off : off + len(blob)]), f"sec4 slot {addr:#x} not zero!"
        sec4_buf[off : off + len(blob)] = blob
    sec4.data = bytes(sec4_buf)
    rom.arm9 = arm9.save(compress=False)

    # 4. Patch ov17
    overlays = rom.loadArm9Overlays()
    ov17 = overlays[17]
    ov17_buf = bytearray(ov17.data)
    apply_patches(ov17_buf, ov17.ramAddress, ov17_patches, "ov17")
    ov17.data = bytes(ov17_buf)
    rom.files[ov17.fileID] = ov17.save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(OUT_ROM))
    cand_sha = sha(OUT_ROM)

    manifest = dict(
        installed=False,
        base_sha256=base_sha,
        candidate_rom=str(OUT_ROM),
        candidate_sha256=cand_sha,
        arena_hi="0x023D1000",
        qmark_base=hex(pqm.QMARK_BASE),
        qmark_size=pqm.QMARK_SIZE,
        qmark_code_bytes=entries["_code_bytes"],
        entries={k: hex(v) for k, v in entries.items() if not k.startswith("_")},
        sec4_relays={k: hex(v) for k, v in relays.items()},
        icon_nsarc_added="quest_mk.spr",
        quest_spr_bytes=len(quest_spr_bytes),
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
