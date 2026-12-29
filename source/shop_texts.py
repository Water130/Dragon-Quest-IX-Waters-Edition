"""Build 157: the shops have room for their texts in all five languages.

To make room for six on the map the shop only gets 162 KB of memory instead of 200, so its parts were cut to what the
English and French shops use. The part with everything the shopkeeper says went from 10 KB to 6.5. All Italian texts,
three of the five Spanish ones and two of the five German ones are longer. They got no memory, so the shopkeeper
couldn't ask before the Yes and No. Buying waited forever for that question, and selling closed the shop without a
sale. The shop had 2 KB left over. The texts get 1.5 of it, which is enough for the longest ones (Italian, 7.5 KB).
"""
from pathlib import Path
import struct

from formats import Reader, archive

OVERLAY, BASE = 3, 0x021536E0
PARTS = 0x02180A90      # Sizes of the shop's parts after the one with the items. The first of these is for the texts
BEFORE = (0x1A00, 0x1E00, 0x400, 0x8800, 0x5000)
TEXTS = 0x2000          # With the items (0x15400), the rest and the shop itself (0x17A4) that's 0x285A4 of 0x28800
HEAD = 0x2C             # The game keeps 0x30 for itself, but doesn't load the first 4 bytes of the texts


def apply(path):
    with Path(path).open("r+b") as f:
        r = Reader(f)
        for n in range(5):
            for name, text in archive(r.getFileByName(f"data/bin/menu/str_s{n:02d}.gp2"))[1]:
                assert len(text) + HEAD <= TEXTS, f"{name} is too long for the shop"
        at, end = r.spans[OVERLAY]
        at += PARTS - BASE
        old = struct.pack("<5I", *BEFORE)
        assert at + len(old) <= end
        f.seek(at)
        assert f.read(len(old)) == old, "sizes of the shop's parts"
        f.seek(at)
        f.write(struct.pack("<I", TEXTS))
