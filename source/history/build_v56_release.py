# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v56 candidate ROM on top of installed v55:
  Extend v55's 3-state side-quest markers so buildings, castles, inns, churches,
  shops, wells, dungeons, and multi-floor staircases ALSO display the highest-priority
  color-coded quest marker ('✓' Green > '!' Blue > '?' Purple) on the top-screen
  minimap from OUTSIDE (and across intermediate floors), covering all 60 parent maps,
  96 entrances, and 143 indoor/sub-map side quests across the entire game!

  Zero ArenaHi regression (ArenaHi stays 0x023D1000, boot heap floor stays 0x0012D0F4):
    1) Extract & serialize the complete outdoor->indoor quest table directly from the ROM.
    2) Replace `water/qmark.bin` with the upgraded 16 KiB payload (0x02700000..0x02704000).
    3) Update the sec[4] relays (same exact addresses as v55!) with v56 entry points
       and 16 KiB flush/guard size.
"""
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.append(str(ROOT / "vendor"))

import ndspy.code
import ndspy.rom
import party6_indoor_quests as piq
import party6_quest_markers as pqm
from install_party6 import sha

BASE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V55_SHA256 = "ca69f88587da96856fd142b8d6ceccbc1ba4ec632c54c2375ad656dbb522692a"
OUT_DIR = ROOT / "build" / "party6" / "v56_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v56 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"


def main() -> None:
    base_sha = sha(BASE_ROM)
    assert base_sha == EXPECTED_V55_SHA256, f"Expected installed v55 ({EXPECTED_V55_SHA256}), got {base_sha}"

    rom = ndspy.rom.NintendoDSRom.fromFile(str(BASE_ROM))

    # 1. Extract & serialize complete outdoor->indoor quest database directly from ROM
    parent_doors, _ = piq.extract_indoor_quest_db(rom)
    indoor_blob, indoor_stats = piq.serialize_indoor_table(parent_doors, pqm.DATA_INDOOR_DB)

    # 2. Build 16 KiB `water/qmark.bin` & updated sec[4] relays
    qmark_bytes, entries = pqm.build_qmark_bin(indoor_blob)
    sec4_pieces, relays = pqm.build_sec4_relays(entries)

    # Verify relay entry addresses match v55 (so arm9:0x02023D84 and ov17 hooks stay 100% valid!)
    assert relays == {
        "RELAY_UNLOAD": 0x023D5BC0,
        "RELAY_SUPPRESS": 0x023D5BD4,
        "RELAY_3D": 0x023D5BE8,
        "RELAY_MINIMAP": 0x023D59C0,
        "RELAY_LOAD": 0x023D5838,
    }, f"Relay addresses changed: {relays}"

    rom.setFileByName("water/qmark.bin", qmark_bytes)
    assert rom.getFileByName("water/qmark.bin") == qmark_bytes

    # 3. Update ARM9 sec[4] relays (ZERO ArenaHi / section count / ov17 change!)
    arm9 = ndspy.code.MainCodeFile(rom.arm9, rom.arm9RamAddress, rom.arm9CodeSettingsPointerAddress)
    sec0 = arm9.sections[0].data
    assert struct.unpack_from("<I", sec0, 0x020C861C - arm9.sections[0].ramAddress)[0] == 0x023D1000
    assert struct.unpack_from("<I", sec0, 0x02012D94 - arm9.sections[0].ramAddress)[0] == 0x0012D0F4

    sec4 = next(s for s in arm9.sections if s.ramAddress == 0x023D5000)
    sec4_buf = bytearray(sec4.data)
    for addr, blob in sec4_pieces:
        off = addr - sec4.ramAddress
        sec4_buf[off : off + len(blob)] = blob
    sec4.data = bytes(sec4_buf)
    rom.arm9 = arm9.save(compress=False)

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
        indoor_db_stats=indoor_stats,
        entries={k: hex(v) for k, v in entries.items() if not k.startswith("_")},
        sec4_relays={k: hex(v) for k, v in relays.items()},
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
