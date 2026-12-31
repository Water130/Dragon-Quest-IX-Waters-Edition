"""Build 160: Sellma's shop knows characters 5 and 6 in a party of four or fewer too.

The page has its own list for a party of five or six. A smaller one used the game's list, which only has characters 1
to 4, so whoever else was in the party was missing under the items and when she asks who carries or wears what you
bought. Now it takes the party from the list the mod keeps. Their numbers are 233 and 234, so two places read them
without a sign.
"""
from pathlib import Path
import struct

from formats import Reader

OVERLAY = 4
EDITS = (
    # The game's own list, four at most. 0x023D53E8 gives everyone in the party and how many they are.
    (0x02158174, "add r1,sp,#4; mov r0,r5; bl 0x020114A4; mov r6,#0; add r4,sp,#4; ldr r1,[pc,#0xf4]; b 0x021581A4",
     "bl 0x023D53E8; mov r4,r0; mov r0,r1; cmp r0,#4; movhi r0,#4; ldr r1,[pc,#0xf4]; mov r6,#0"),
    (0x0215711C, "asrlt r0,r0,#24", "lsrlt r0,r0,#24"),     # Who is in the chosen row
    (0x02159B0C, "asr r0,r0,#24", "lsr r0,r0,#24"),         # Can anybody wear it?
)


def apply(path, asm):
    with Path(path).open("r+b") as f:
        r = Reader(f)
        table, = struct.unpack_from("<I", r.head, 0x50)
        f.seek(table + 32 * OVERLAY)
        number, ram, size, _, _, _, file, flags = struct.unpack("<8I", f.read(32))
        assert number == OVERLAY and not flags >> 24 & 1        # It isn't compressed
        start, end = r.spans[file]
        assert end - start == size
        for at, old, new in EDITS:
            old, new = asm(old, at), asm(new, at)
            assert len(old) == len(new)
            f.seek(start + at - ram)
            assert f.read(len(old)) == old, hex(at)
            f.seek(start + at - ram)
            f.write(new)
