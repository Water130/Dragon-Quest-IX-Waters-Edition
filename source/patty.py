"""Build 156: characters keep their second vocation at Patty's.

The mod keeps it in the last two bytes of 0x54 to 0x57 in someone's saved data. The original game doesn't use those two
and leaves them out when it copies someone from the party to Patty's list or back. Now it copies all four, in place.
"""
from pathlib import Path
import struct

from formats import Reader

GAME = 0x02000000
PLACE = 0x02086900
OLD = "ldrh r0,[r12,#0x54]; mov r4,#9; strh r0,[lr,#0x54]"
NEW = "ldr r0,[r12,#0x54]; mov r4,#9; str r0,[lr,#0x54]"


def apply(path, asm):
    with Path(path).open("r+b") as f:
        start, _, ram, length = struct.unpack_from("<4I", Reader(f).head, 32)
        old, new = asm(OLD, PLACE), asm(NEW, PLACE)
        assert ram == GAME and len(old) == len(new) and PLACE - GAME + len(old) <= length
        f.seek(start + PLACE - GAME)
        assert f.read(len(old)) == old, hex(PLACE)
        f.seek(start + PLACE - GAME)
        f.write(new)
