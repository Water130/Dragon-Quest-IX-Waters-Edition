"""Build 153: fix full party wipe revival and defeat checks for characters 5 and 6 (Issue #37).

Three in-place 4-member party loops are updated to call the mod's 6-member party-order helper
at 0x023D53E8 (which returns r0 = active party order, r1 = party count 1..6, and falls back to
vanilla 1..4 in multiplayer) with zero extra RAM and zero ROM repack:

  1. ARM9 @ 0x02010614 (church return after full party wipe — Issue #37):
     Previously looped only over gs[0x397C..0x397F] / gs[0x3980] (max 4), reviving members 1-4
     to full HP/MP while leaving members 5 and 6 (IDs 233 and 234) dead in church.
  2. ov023 @ 0x021ED92C (in-battle whole-party-dead check):
     Previously stopped at member 4 (party_struct + 0xF78 / 0xF7C), which could treat a battle as
     a party wipe when members 1-4 fell while members 5 or 6 were still alive.
  3. ov017 @ 0x021B7B18 (post-battle all-dead defeat counter):
     Previously stopped at member 4 (party_struct + 0xF78 / 0xF7C), falsely recording a party
     wipeout when members 1-4 fell while members 5 or 6 survived.
"""
from pathlib import Path
import struct

from formats import Reader

GAME = 0x02000000
HELPER = 0x023D53E8

ARM9_EDITS = (
    (0x02010654,
     "add r0,sl,r6; add r0,r0,#0x3000; ldrb r7,[r0,#0x97c]",
     f"bl {HELPER}; ldrb r7,[r0,r6]; mov r0,r0"),
    (0x020106E8,
     "ldrb r0,[r4,#0x980]; cmp r6,r0",
     f"bl {HELPER}; cmp r6,r1"),
)

OV17_EDITS = (
    (0x021B7B24,
     "add r0,r8,sl; ldrb r1,[r0,#0xf78]",
     f"bl {HELPER}; ldrb r1,[r0,sl]"),
    (0x021B7B50,
     "ldrb r0,[r8,#0xf7c]; cmp sl,r0",
     f"bl {HELPER}; cmp sl,r1"),
)

OV23_EDITS = (
    (0x021ED948,
     "add r0,r5,r6; ldrb r1,[r0,#0xf78]",
     f"bl {HELPER}; ldrb r1,[r0,r6]"),
    (0x021ED974,
     "ldrb r0,[r5,#0xf7c]; cmp r6,r0",
     f"bl {HELPER}; cmp r6,r1"),
)


def _patch_file(f, file_base: int, ram_base: int, length: int, edits, asm):
    for at, old_s, new_s in edits:
        old_b, new_b = asm(old_s, at), asm(new_s, at)
        assert len(old_b) == len(new_b), hex(at)
        off = at - ram_base
        assert 0 <= off and off + len(old_b) <= length, hex(at)
        pos = file_base + off
        f.seek(pos)
        got = f.read(len(old_b))
        assert got == old_b, (hex(at), got.hex(), old_b.hex())
        f.seek(pos)
        f.write(new_b)
        f.seek(pos)
        assert f.read(len(new_b)) == new_b, hex(at)


def apply(path, asm):
    with Path(path).open("r+b") as f:
        r = Reader(f)
        arm9_off, _, arm9_ram, arm9_len = struct.unpack_from("<4I", r.head, 32)
        assert arm9_ram == GAME
        _patch_file(f, arm9_off, arm9_ram, arm9_len, ARM9_EDITS, asm)

        ovt_off = struct.unpack_from("<I", r.head, 0x50)[0]
        for oid, edits in ((17, OV17_EDITS), (23, OV23_EDITS)):
            f.seek(ovt_off + oid * 32)
            _, base, sz, _, _, _, fid, attr = struct.unpack("<8I", f.read(32))
            assert not (attr & 0x1000000), (oid, hex(attr))
            start, stop = r.spans[fid]
            assert stop - start == sz, (oid, stop - start, sz)
            _patch_file(f, start, base, sz, edits, asm)
        f.flush()
