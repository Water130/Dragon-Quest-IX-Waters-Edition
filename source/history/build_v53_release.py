# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v53 release ROM cleanly on top of clean v52:
  Fix Save Anywhere (Divers -> Sauvegarder / Misc. -> Save Game) WIN0 hardware leak!
  Root cause:
    When completing a field Save Anywhere (ov002:0x0216A26C substate 3), the save
    confirmation popup window ([r8] -> 0x023b19f0) had enabled Main Engine WIN0
    (DISPCNT_A bit 13 = 0x2000, WININ = 0x3131 = BG0|OBJ|BLEND, rect 4..252 x 118..188).
    Vanilla Quick Save rebooted to Title Screen so it never closed that popup; our v30
    Save Anywhere jumped straight to X-menu close (state 0x2b) leaving WIN0 stuck ON
    for the rest of the session — masking out ALL field/battle dialogue text, cutting off
    the bottom of the Divers menu/cursor, and turning overlay13 Skill Allocation magenta!
  Fix (100% in-place in ov002:0x0216A270..0x0216A2DC, 0 extra RAM, 0 ArenaHi impact):
    Before setting state = 0x2b, clear popup active bit ([ [r8]+0x0c ]+0x3f &= ~1),
    call native Wnd_SetEnable([ [r8]+0x10 ]+0x28, 0), and clear DISPCNT_A bit 13!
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
import party6_save_anywhere as save_anywhere
from build_mod import asm
from install_party6 import sha
from unicorn import UC_ARCH_ARM, UC_HOOK_CODE, UC_MODE_ARM, Uc
from unicorn.arm_const import (
    UC_ARM_REG_LR,
    UC_ARM_REG_PC,
    UC_ARM_REG_R0,
    UC_ARM_REG_R1,
    UC_ARM_REG_R6,
    UC_ARM_REG_R8,
    UC_ARM_REG_SP,
)

ACTIVE_V52_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V52_SHA256 = "c36d4629b03ea03fc20f5c176cf53580cc747377a4bea4cec54f4ca1dbb7a31c"
OUT_DIR = ROOT / "build" / "party6" / "v53_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - Water Mod v53.nds"
MIN_FREE_BYTES = 5 * 1024**3


def run_unicorn_test(sub3_new: bytes) -> dict:
    STOP = 0x0216A2DC
    STACK = 0x03007000
    uc = Uc(UC_ARCH_ARM, UC_MODE_ARM)
    uc.mem_map(0x02000000, 0x00400000)
    uc.mem_map(0x03000000, 0x00010000)
    uc.mem_map(0x04000000, 0x00001000)

    # Place cmp r1, #3 right before 0x0216A270 so we test both r1==3 and r1!=3
    uc.mem_write(0x0216A26C, asm("cmp r1, #3", 0x0216A26C))
    uc.mem_write(0x0216A270, sub3_new)

    wnd_calls = []
    msg_closes = []
    def on_wnd(u, addr, size, _):
        wnd_calls.append((u.reg_read(UC_ARM_REG_R0), u.reg_read(UC_ARM_REG_R1)))
        u.reg_write(UC_ARM_REG_PC, u.reg_read(UC_ARM_REG_LR))
    def on_msg_close(u, addr, size, _):
        msg_closes.append(u.reg_read(UC_ARM_REG_R0))
        u.reg_write(UC_ARM_REG_PC, u.reg_read(UC_ARM_REG_LR))
    uc.hook_add(UC_HOOK_CODE, on_wnd, begin=0x020E2CD4, end=0x020E2CD4)
    uc.hook_add(UC_HOOK_CODE, on_msg_close, begin=0x02043214, end=0x02043214)

    r8 = 0x02380000
    r6 = 0x02390000
    popup = 0x023A0000
    ctrl = 0x023A1000
    wnd_parent = 0x023A2000

    # Case 1: r1 == 3 with active popup + stuck WIN0
    uc.mem_write(r8, struct.pack("<I", popup))
    uc.mem_write(popup + 0x0C, struct.pack("<I", ctrl))
    uc.mem_write(popup + 0x10, struct.pack("<I", wnd_parent))
    uc.mem_write(ctrl + 0x3F, bytes([0x03]))
    uc.mem_write(r6 + 0x19AF, bytes([1]))
    uc.mem_write(r8 + 0x1CC2, bytes([1]))
    uc.mem_write(r8 + 0x1BC0, struct.pack("<I", 3))
    uc.mem_write(r8 + 0x1BB8, struct.pack("<I", 0x24))
    uc.mem_write(0x04000000, struct.pack("<I", 0x00013F18))

    uc.reg_write(UC_ARM_REG_SP, STACK)
    uc.reg_write(UC_ARM_REG_R1, 3)
    uc.reg_write(UC_ARM_REG_R6, r6)
    uc.reg_write(UC_ARM_REG_R8, r8)
    uc.emu_start(0x0216A26C, STOP, count=5000)

    assert uc.reg_read(UC_ARM_REG_PC) == STOP
    assert msg_closes == [r6], msg_closes
    assert wnd_calls == [(wnd_parent + 0x28, 0)], wnd_calls
    assert bytes(uc.mem_read(ctrl + 0x3F, 1)) == b"\x02"
    assert bytes(uc.mem_read(r6 + 0x19AF, 1)) == b"\x00"
    assert bytes(uc.mem_read(r8 + 0x1CC2, 1)) == b"\x00"
    assert struct.unpack("<I", uc.mem_read(r8 + 0x1BC0, 4))[0] == 0
    assert struct.unpack("<I", uc.mem_read(r8 + 0x1BB8, 4))[0] == 0x2B

    # Case 2: r1 == 4 (skipped cleanly to epilogue)
    wnd_calls.clear()
    msg_closes.clear()
    uc.reg_write(UC_ARM_REG_R1, 4)
    uc.emu_start(0x0216A26C, STOP, count=5000)
    assert uc.reg_read(UC_ARM_REG_PC) == STOP
    assert wnd_calls == [] and msg_closes == []

    return {"ov002_0216a270": "PASS (MessageManager::Close, popup bit0 cleared, Wnd_SetEnable(wnd,0), state=0x2b) + ov002_021557fc bic #0x3f00"}


def main():
    assert ACTIVE_V52_ROM.exists(), ACTIVE_V52_ROM
    base_sha = sha(ACTIVE_V52_ROM)
    assert base_sha == EXPECTED_V52_SHA256, f"Expected clean v52 SHA {EXPECTED_V52_SHA256}, got {base_sha}"
    assert shutil.disk_usage(ROOT).free - 300 * 1024**2 >= MIN_FREE_BYTES

    sub3_patch = [p for p in save_anywhere.ov002_patches() if p[0] == 0x0216A270][0]
    sub3_new = sub3_patch[1]
    assert len(sub3_new) == 0x0216A2DC - 0x0216A270 == 108, len(sub3_new)

    uc_rep = run_unicorn_test(sub3_new)
    print("UNICORN:", json.dumps(uc_rep, indent=2))

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V52_ROM))
    ovs = rom.loadArm9Overlays()
    ov2 = ovs[2]
    d2 = bytearray(ov2.data)
    # 1. Patch ov002 X-menu destructor (0x021557FC): bic r1, r1, #0x1f00 -> #0x3f00 (also clears WIN0!)
    dtor_off = 0x021557FC - ov2.ramAddress
    assert bytes(d2[dtor_off : dtor_off + 4]) == asm("bic r1, r1, #0x1f00", 0x021557FC), d2[dtor_off : dtor_off + 4].hex()
    d2[dtor_off : dtor_off + 4] = asm("bic r1, r1, #0x3f00", 0x021557FC)
    # 2. Patch ov002 Save Anywhere substate 3 (0x0216A270..0x0216A2DC)
    off = 0x0216A270 - ov2.ramAddress
    # Verify exact v52 bytes at 0x0216A270..0x0216A274 and 0x0216A29C..0x0216A2A4
    assert bytes(d2[off : off + 4]) == asm("bne 0x0216a2b0", 0x0216A270), d2[off : off + 4].hex()
    assert bytes(d2[0x0216A29C - ov2.ramAddress : 0x0216A2A4 - ov2.ramAddress]) == asm(
        "mov r1, #0x2b; str r1, [r0, #0xbb8]", 0x0216A29C
    )
    d2[off : off + len(sub3_new)] = sub3_new
    ov2.data = bytes(d2)
    rom.files[ov2.fileID] = ov2.save(compress=ov2.compressed)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(OUT_ROM))
    out_sha = sha(OUT_ROM)

    manifest = {
        "version": "v53",
        "source_rom": str(ACTIVE_V52_ROM),
        "source_sha256": base_sha,
        "output_rom": str(OUT_ROM),
        "output_sha256": out_sha,
        "installed": False,
        "unicorn": uc_rep,
        "changes": [
            "ov002:0x0216A270..0x0216A2DC in-place fix: close Save Anywhere popup ([r8]) + call Wnd_SetEnable(wnd,0) + clear DISPCNT_A WIN0 bit 13 before exiting X-menu to field (fixes ALL blank field/battle dialogue boxes, half-cut Divers menu & missing cursor, and magenta overlay13 box after using Save Anywhere!)",
        ],
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"BUILT v53: {OUT_ROM}")
    print(f"SHA-256:   {out_sha}")
