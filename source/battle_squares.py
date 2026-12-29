"""Build 157: no more freeze in battles with seven enemies.

When somebody moves, the game lists the squares everyone stands on. The list has 12 places on the stack, enough for
four characters and eight enemies. Six characters and seven enemies are 13, and the last one overwrote the address of
the grid right behind the list. The list now uses 16 bytes of the same stack that are free since the paths moved.
"""
from pathlib import Path
import struct

from formats import Reader

OVERLAY = 25
EDITS = (
    (0x021E08DC, "addne r1,sp,#0xc0", "addne r1,sp,#0xe4"),     # Writes the list
    (0x021E08F8, "add r1,sp,#0xc0", "add r1,sp,#0xe4"),         # Hands it on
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
            assert len(old) == len(new) == 4
            f.seek(start + at - ram)
            assert f.read(4) == old, hex(at)
            f.seek(start + at - ram)
            f.write(new)
