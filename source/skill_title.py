"""Build 156: the L and R buttons on the skill point page have the window's background after a level up too.

Build 149 clears the tiles behind them. That's right in the field, where the windows are see-through. The window after
a battle is solid, so the background was visible there. The DS's other graphics engine draws that page, which the
buttons' colours already check, and the tiles get the window's own colour then.
"""
from pathlib import Path

from formats import Reader

FILE, BASE = "water/qmark.bin", 0x02780000    # Where the file is in memory
SOLID = "ldr r1,=0x04000304; ldrh r1,[r1]; tst r1,#0x8000; ldrne r1,=0x22222222; moveq r1,#0"


def apply(path, mod):
    start, code = mod.PAINT149
    assert code.count("mov r1,#0;") == 1
    old, new = mod.asm(code, start), mod.asm(code.replace("mov r1,#0;", SOLID + ";"), start)
    assert start + len(new) <= mod.TILES149[0]
    with Path(path).open("r+b") as f:
        r = Reader(f)
        at, end = r.spans[r.fs.idOf(FILE)]
        at += start - BASE
        assert at + len(new) <= end
        f.seek(at)
        assert f.read(len(new)) == old.ljust(len(new), b"\0"), "L and R buttons"
        f.seek(at)
        f.write(new)
