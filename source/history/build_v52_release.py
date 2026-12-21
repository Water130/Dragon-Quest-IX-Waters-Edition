# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v52 release ROM cleanly on top of clean v51:
  1. Fix 'Soigner tous' / field healing soft-lock on 5th & 6th party members (IDs 233 & 234):
     - arm9:0x02053f8c..0x02053ff0 (in-place, 0 extra RAM): delegate party membership check
       to global 0x02086f00 (SIDE[0..count-1]), so battle exit (force=0) clears [actor+0x1b2]=0
       on IDs 233 & 234 instead of leaving them permanently marked 'in battle'.
     - overlay_017:0x02192594..0x021925dc (in-place): walk 0,1,2,3,233,234 when clearing
       [actor+0x1b2]=0 on map/field/abort transitions.
     - overlay_017:0x021c98f4..0x021c9950 (in-place): walk 0,1,2,3,233,234 when clearing
       matching battle IDs.
     - overlay_002:0x02167414 (in-place): Multiheal threshold beq -> bge for 4..6 injured allies.
  2. Fix post-level-up magenta box (#FF00FF) in Skill Allocation (overlay13) & vanished
     battle message text (overlay23) caused by stuck Main Engine WIN0 (DISPCNT_A bit 13):
     - overlay_013 (party6_skill_detail.py install & restore): defensively clear DISPCNT_A
       bit 13 (WIN0), [msg+0x1962] (useWinMask), and [msg+0x1964] (win0.en) on Main Engine.
     - water/btl{1..6}_{fr,en}.bin (party6_battle_bundle.py INITIALIZE): defensively clear
       DISPCNT_A bit 13, [msg+0x1962], and [msg+0x1964] at battle start.
  3. Fix latent EXP gauge A-button gate stale pointer (ov23:0x021f0a30):
     - Point party6_battle_rewards.py to party6_exp_v20.STATE (0x023D4710) instead of
       legacy party6_exp_gauges.STATE (0x023D4C00, which holds endgame balance ARM code).
"""
import json
import pathlib
import shutil
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.append(str(ROOT / "vendor"))

import ndspy.rom
import party6_battle_bundle as battle_bundle
import party6_exp_v20 as exp_v20
import party6_skill_detail as skill_detail
from build_mod import asm
from build_v32_release import verify_no_addeq_linker_collision
from install_party6 import sha
from unicorn import UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_ARM, Uc
from unicorn.arm_const import (
    UC_ARM_REG_LR,
    UC_ARM_REG_PC,
    UC_ARM_REG_R0,
    UC_ARM_REG_R1,
    UC_ARM_REG_R2,
    UC_ARM_REG_SP,
)

ACTIVE_V51_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V51_SHA256 = "832af5a17b2b645d45207fb83f946cd8b6cfb27e7cef0de1940a2a0adebd1ff3"
OUT_DIR = ROOT / "build" / "party6" / "v52_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - Water Mod v52.nds"
MIN_FREE_BYTES = 5 * 1024**3


def build_arm9_set_battle_id() -> bytes:
    """In-place replacement for arm9:0x02053f8c..0x02053ff0 (104 bytes total)."""
    code = asm(
        """
        push  {r4, r5, r6, lr}
        mov   r6, r0
        mov   r5, r1
        movs  r4, r2
        bne   store
        bl    0x0200f398
        bl    0x02010838
        cmp   r0, #0
        popeq {r4, r5, r6, pc}
        ldrsh r1, [r6, #4]
        bl    0x02086f00
        cmp   r0, #0
        popeq {r4, r5, r6, pc}
      store:
        add   r0, r6, #0x100
        strh  r5, [r0, #0xb2]
        pop   {r4, r5, r6, pc}
        """,
        0x02053F8C,
    )
    assert len(code) <= 104, len(code)
    pad_nops = (104 - len(code)) // 4
    return code + (asm("nop", 0x02053F8C) * pad_nops)


def build_ov17_clear_all() -> bytes:
    """In-place replacement for ov17:0x02192594..0x021925dc (76 bytes total)."""
    code = asm(
        """
        push  {r3, r4, r5, r6, r7, lr}
        bl    0x0200f398
        mov   r6, r0
        mov   r7, #0
      loop:
        mov   r0, r6
        mov   r1, r7
        bl    0x0200fe00
        cmp   r0, #0
        movne r1, #0
        movne r2, #1
        blne  0x02053f8c
        cmp   r7, #3
        moveq r7, #233
        addne r7, r7, #1
        cmp   r7, #235
        blt   loop
        pop   {r3, r4, r5, r6, r7, pc}
        """,
        0x02192594,
    )
    assert len(code) <= 76, len(code)
    pad_nops = (76 - len(code)) // 4
    return code + (asm("nop", 0x02192594) * pad_nops)


def build_ov17_clear_matching() -> bytes:
    """In-place replacement for ov17:0x021c98f4..0x021c9950 (96 bytes total)."""
    code = asm(
        """
        push  {r4, r5, r6, r7, r8, lr}
        mov   r8, r0
        mov   r7, r1
        bl    0x0200f398
        mov   r5, r0
        mov   r6, #0
      loop:
        mov   r0, r5
        mov   r1, r6
        bl    0x0200ff2c
        cmp   r0, #0
        beq   next
        add   r1, r0, #0x100
        ldrh  r1, [r1, #0xb2]
        cmp   r8, r1
        moveq r1, #0
        moveq r2, r7
        bleq  0x02053f8c
      next:
        cmp   r6, #3
        moveq r6, #233
        addne r6, r6, #1
        cmp   r6, #235
        blt   loop
        pop   {r4, r5, r6, r7, r8, pc}
        """,
        0x021C98F4,
    )
    assert len(code) <= 96, len(code)
    pad_nops = (96 - len(code)) // 4
    return code + (asm("nop", 0x021C98F4) * pad_nops)


def run_unicorn_tests(
    arm9_fn: bytes,
    ov17_all: bytes,
    ov17_match: bytes,
    ov13_code: list[tuple[int, bytes]],
    ov13_entries: dict[str, int],
) -> dict:
    """Verify all new ARM patches natively in Unicorn."""
    STOP = 0x023F0000
    STACK = 0x03007000
    party_ids = {0, 1, 2, 3, 233, 234}

    uc = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    uc.mem_map(0x02000000, 0x00400000)
    uc.mem_map(0x03000000, 0x00010000)
    uc.mem_map(0x04000000, 0x00001000)
    uc.mem_map(0x05000000, 0x00001000)

    uc.mem_write(0x02053F8C, arm9_fn)
    uc.mem_write(0x02192594, ov17_all)
    uc.mem_write(0x021C98F4, ov17_match)
    for addr, blob in ov13_code:
        uc.mem_write(addr, blob)

    # Create mock actor structs at 0x02300000 + idx * 0x200
    actors = {}
    for idx, aid in enumerate((0, 1, 2, 3, 233, 234, 99)):
        ptr = 0x02300000 + idx * 0x200
        actors[aid] = ptr
        uc.mem_write(ptr + 4, struct.pack("<h", aid))
        uc.mem_write(ptr + 0x1B2, struct.pack("<H", 0x42))

    def stub(u, addr, size, _):
        if addr == 0x0200F398:
            u.reg_write(UC_ARM_REG_R0, 0x02310000)
        elif addr == 0x02010838:
            u.reg_write(UC_ARM_REG_R0, 0x02311000)
        elif addr == 0x02086F00:
            aid = u.reg_read(UC_ARM_REG_R1)
            u.reg_write(UC_ARM_REG_R0, 1 if aid in party_ids else 0)
        elif addr in (0x0200FE00, 0x0200FF2C):
            aid = u.reg_read(UC_ARM_REG_R1)
            u.reg_write(UC_ARM_REG_R0, actors.get(aid, 0))
        u.reg_write(UC_ARM_REG_PC, u.reg_read(UC_ARM_REG_LR))

    for s in (0x0200F398, 0x02010838, 0x02086F00, 0x0200FE00, 0x0200FF2C):
        uc.hook_add(UC_HOOK_CODE, stub, begin=s, end=s)

    def call(fn, *args):
        uc.reg_write(UC_ARM_REG_SP, STACK)
        uc.reg_write(UC_ARM_REG_LR, STOP)
        for i, v in enumerate(args):
            uc.reg_write(UC_ARM_REG_R0 + i, v)
        uc.emu_start(fn, STOP, count=20000)
        assert uc.reg_read(UC_ARM_REG_PC) == STOP, hex(uc.reg_read(UC_ARM_REG_PC))
        assert uc.reg_read(UC_ARM_REG_SP) == STACK

    # 1. Test arm9:0x02053f8c with force=0 on all 6 party IDs + non-party ID 99
    for aid in (0, 1, 2, 3, 233, 234, 99):
        call(0x02053F8C, actors[aid], 0, 0)
        got = struct.unpack("<H", uc.mem_read(actors[aid] + 0x1B2, 2))[0]
        expected = 0 if aid in party_ids else 0x42
        assert got == expected, (aid, got, expected)

    # 2. Test ov17:0x02192594 clears all 6 party IDs
    for aid in party_ids:
        uc.mem_write(actors[aid] + 0x1B2, struct.pack("<H", 0x77))
    call(0x02192594)
    for aid in party_ids:
        got = struct.unpack("<H", uc.mem_read(actors[aid] + 0x1B2, 2))[0]
        assert got == 0, ("ov17_all", aid, got)

    # 3. Test ov17:0x021c98f4 clears only matching battle ID across all 6 party IDs
    for aid in (0, 1, 233):
        uc.mem_write(actors[aid] + 0x1B2, struct.pack("<H", 0x55))
    for aid in (2, 3, 234):
        uc.mem_write(actors[aid] + 0x1B2, struct.pack("<H", 0x99))
    call(0x021C98F4, 0x55, 0)
    for aid in (0, 1, 233):
        assert struct.unpack("<H", uc.mem_read(actors[aid] + 0x1B2, 2))[0] == 0
    for aid in (2, 3, 234):
        assert struct.unpack("<H", uc.mem_read(actors[aid] + 0x1B2, 2))[0] == 0x99

    # 4. Test ov13 install & restore clear WIN0 on Main Engine (eng=0) and leave Sub Engine (eng=1) intact
    ctl = 0x02320000
    msg = 0x02330000
    uc.mem_write(0x0210781C, struct.pack("<I", msg))
    for phase_name, fn in (("install", ov13_entries["install"]), ("restore", ov13_entries["restore"])):
        # Main Engine (eng=0): WIN0 bit 13, useWinMask, win0.en all cleared
        uc.mem_write(ctl + 0x64, bytes([0]))
        uc.mem_write(0x04000000, struct.pack("<I", 0x00013D18))
        uc.mem_write(msg + 0x1962, bytes([1, 0, 1]))
        call(fn, ctl)
        dc = struct.unpack("<I", uc.mem_read(0x04000000, 4))[0]
        assert dc == 0x00011D18, (phase_name, hex(dc))
        assert bytes(uc.mem_read(msg + 0x1962, 3)) == b"\x00\x00\x00", phase_name

        # Sub Engine (eng=1): Main Engine DISPCNT_A untouched
        uc.mem_write(ctl + 0x64, bytes([1]))
        uc.mem_write(0x04000000, struct.pack("<I", 0x00013D18))
        uc.mem_write(msg + 0x1962, bytes([1, 0, 1]))
        call(fn, ctl)
        dc = struct.unpack("<I", uc.mem_read(0x04000000, 4))[0]
        assert dc == 0x00013D18, (phase_name, "sub_touched", hex(dc))

    return {
        "arm9_02053f8c": "PASS (6 party IDs cleared with force=0; non-party preserved)",
        "ov17_02192594": "PASS (all 6 party IDs cleared)",
        "ov17_021c98f4": "PASS (matching battle ID cleared across all 6; non-matching preserved)",
        "ov13_win0_clear": "PASS (install & restore clear DISPCNT_A bit 13 + msg+0x1962/+0x1964 on Main Engine only)",
    }


def main():
    assert ACTIVE_V51_ROM.exists(), ACTIVE_V51_ROM
    base_sha = sha(ACTIVE_V51_ROM)
    assert base_sha == EXPECTED_V51_SHA256, f"Expected clean v51 SHA {EXPECTED_V51_SHA256}, got {base_sha}"
    assert shutil.disk_usage(ROOT).free - 300 * 1024**2 >= MIN_FREE_BYTES, "Insufficient free disk space"

    verify_no_addeq_linker_collision()

    arm9_fn = build_arm9_set_battle_id()
    ov17_all = build_ov17_clear_all()
    ov17_match = build_ov17_clear_matching()
    ov13_code, ov13_patches = skill_detail.build()

    unicorn_report = run_unicorn_tests(arm9_fn, ov17_all, ov17_match, ov13_code, skill_detail.ENTRY)
    print("UNICORN:", json.dumps(unicorn_report, indent=2))

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V51_ROM))

    # 1. Patch arm9:0x02053f8c..0x02053ff0
    arm9 = rom.loadArm9()
    sec0 = arm9.sections[0]
    off_fn = 0x02053F8C - sec0.ramAddress
    orig_hdr = bytes(sec0.data[off_fn : off_fn + 16])
    expected_hdr = asm("push {r4,r5,r6,lr}; mov r6,r0; mov r5,r1; mov r4,r2", 0x02053F8C)
    assert orig_hdr == expected_hdr, ("Unexpected arm9:0x02053f8c prologue", orig_hdr.hex())
    d0 = bytearray(sec0.data)
    d0[off_fn : off_fn + len(arm9_fn)] = arm9_fn
    sec0.data = bytes(d0)
    rom.arm9 = arm9.save()

    # 2. Patch overlay_002, overlay_013, overlay_017
    ovs = rom.loadArm9Overlays()

    # overlay_002:0x02167414 (Multiheal beq -> bge for 4..6 injured allies)
    ov2 = ovs[2]
    d2 = bytearray(ov2.data)
    off_mh = 0x02167414 - ov2.ramAddress
    assert bytes(d2[off_mh : off_mh + 4]) == asm("beq 0x02167424", 0x02167414), d2[off_mh : off_mh + 4].hex()
    d2[off_mh : off_mh + 4] = asm("bge 0x02167424", 0x02167414)
    ov2.data = bytes(d2)
    rom.files[ov2.fileID] = ov2.save(compress=ov2.compressed)

    # overlay_013: re-apply updated party6_skill_detail (with Main Engine WIN0 clear)
    ov13 = ovs[13]
    d13 = bytearray(ov13.data)
    # Zero only party6_skill_detail's code region (0x2187ee0..BACKUP 0x21883e0) before rewriting
    sd_start = skill_detail.BASE - ov13.ramAddress
    sd_backup = skill_detail.BACKUP - ov13.ramAddress
    d13[sd_start:sd_backup] = bytes(sd_backup - sd_start)
    for addr, blob in ov13_code:
        off = addr - ov13.ramAddress
        d13[off : off + len(blob)] = blob
    for _, addr, new_bytes, _ in ov13_patches:
        off = addr - ov13.ramAddress
        d13[off : off + len(new_bytes)] = new_bytes
    ov13.data = bytes(d13)
    rom.files[ov13.fileID] = ov13.save(compress=ov13.compressed)

    # overlay_017: clear loops 0x02192594 and 0x021c98f4
    ov17 = ovs[17]
    d17 = bytearray(ov17.data)
    off_all = 0x02192594 - ov17.ramAddress
    assert bytes(d17[off_all : off_all + 8]) == asm("push {r3,r4,r5,r6,r7,lr}; bl 0x0200f398", 0x02192594)
    d17[off_all : off_all + len(ov17_all)] = ov17_all
    off_mat = 0x021C98F4 - ov17.ramAddress
    assert bytes(d17[off_mat : off_mat + 12]) == asm("push {r4,r5,r6,r7,r8,lr}; mov r8,r0; mov r7,r1", 0x021C98F4)
    d17[off_mat : off_mat + len(ov17_match)] = ov17_match
    ov17.data = bytes(d17)
    rom.files[ov17.fileID] = ov17.save(compress=ov17.compressed)

    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)

    # 3. Rebuild all 12 water/btl{1..6}_{fr,en}.bin (fixes ov23:0x021f0a30 STATE + INITIALIZE WIN0 clear)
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
            assert new_data != old_data, fname
            assert len(new_data) <= 0xB000, (fname, len(new_data))
            assert struct.pack("<I", exp_v20.STATE) in new_data, (fname, "missing exp_v20.STATE")
            assert struct.pack("<I", 0x023D4C00) not in new_data, (fname, "stale 0x023D4C00 still present")
            rom.setFileByName(fname, new_data)
            bundle_manifest[fname] = {
                "old_bytes": len(old_data),
                "new_bytes": len(new_data),
                "headroom": 0xB000 - len(new_data),
            }

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(OUT_ROM))
    out_sha = sha(OUT_ROM)

    manifest = {
        "version": "v52",
        "source_rom": str(ACTIVE_V51_ROM),
        "source_sha256": base_sha,
        "output_rom": str(OUT_ROM),
        "output_sha256": out_sha,
        "installed": False,
        "unicorn": unicorn_report,
        "bundles": bundle_manifest,
        "changes": [
            "arm9:0x02053f8c in-place fix: use 0x02086f00 (SIDE 1..6) so battle exit clears [actor+0x1b2]=0 on IDs 233 & 234 (fixes Soigner tous soft-lock & field healing)",
            "ov17:0x02192594 & 0x021c98f4 in-place fix: walk 0,1,2,3,233,234 when clearing [actor+0x1b2]",
            "ov02:0x02167414: Multiheal threshold beq -> bge for 4..6 injured allies",
            "ov13:party6_skill_detail install & restore + water/btl*.bin INITIALIZE: defensively clear Main Engine WIN0 (DISPCNT_A bit 13), [msg+0x1962], and [msg+0x1964] (fixes post-level-up magenta box & vanished battle text)",
            "ov23:0x021f0a30 in all 12 water/btl*.bin: fix EXP gauge A-button gate pointer 0x023D4C00 -> 0x023D4710 (party6_exp_v20.STATE)",
        ],
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"BUILT v52: {OUT_ROM}")
    print(f"SHA-256:   {out_sha}")
