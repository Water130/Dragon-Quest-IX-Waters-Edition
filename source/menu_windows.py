"""Build 166: two windows with six characters.

Tactics shows the vocation icon of characters 5 and 6, and everybody's icon is the one from the cards, in its colours. The
icon's function left when the number was negative, which is how this window reads 233 and 234, so the last icon stayed. Its
colour set, number 7, is also the Colour button of character 234 while the window is open. The icon now borrows set 13, which
nothing else uses there, and gives it back on closing.

In the shops, the rows under Attack and Defence are 2 pixels further down with five or six characters. The first one touched
the line under the title."""
from pathlib import Path
import struct

from battle_popup import _table
from formats import Reader
from modifiers import _section

CODE, END = 0x02181A80, 0x02181BD0      # Empty, between the data and the end mark of party6_field_tactics.py
KEPT = END - 40                         # The icon's place while set 13 is borrowed, or 0. Then its number, and the old colours
OWNED = 0x02181A60                      # If that code has borrowed sets for the buttons
COLOURS = 0x027B5600                    # Two sets for the cards, from build_v92.py. The first one is the Minstrel's
INKS = (0x7C1F, 0x739C, 0, 0x18C6, 0x4631, 0x6318, 0x08AA, 0x1152, 0x265A, 0x09D5, 0x16DC, 0x3F9F, 0x65A6, 0x7EF0, 0x2228, 0x6554)
PINKS = 0x2091, 0x351C, 0x567F          # Its numbers 9 to 11
SET = 13
ROWS = 0x02180FEC                       # The list of rows in party6_shop_ui.py: old and new label, how many, first line, distance
COLUMNS = ((0, 61, 28), (1, 65, 34), (2, 69, 40), (3, 73, 46), (4, 77, 52), (6, 337, 325), (7, 341, 331))
FROM, TO = 14, 16


def _tactics(asm, icons):
    palette = 0x05000200 + 32 * SET
    show = asm(f"""
        push {{r4,lr}}; ldr r4,={KEPT}
        ldr r0,[r4]; cmp r0,#0; bne colours
        str r5,[r4]; ldrh r0,[r5,#4]; strh r0,[r4,#4]
        bic r0,r0,#0xf000; orr r0,r0,#{SET << 12}; strh r0,[r5,#4]
        add r0,r4,#8; ldr r1,={palette}; bl copy
      colours:
        ldr r0,={palette}; ldr r1,={COLOURS}; cmp r6,#6; addne r1,r1,#32; bl copy
        pop {{r4,pc}}
        .ltorg
      copy:
        mov r2,#16
      next:
        ldrh r3,[r1],#2; strh r3,[r0],#2; subs r2,r2,#1; bne next
        bx lr""", CODE)
    close = CODE + len(show)
    copy = close - 24
    code = show + asm(f"""
        push {{r4,lr}}; ldr r4,={KEPT}
        ldr r1,[r4]; cmp r1,#0; beq done
        ldrh r0,[r4,#4]; strh r0,[r1,#4]; mov r0,#0; str r0,[r4]
        ldr r0,={palette}; add r1,r4,#8; bl {copy}
      done:
        ldr r0,={OWNED}; pop {{r4,pc}}
        .ltorg""", close)
    assert show[-24:-20] == asm("mov r2,#16", 0) and CODE + len(code) <= KEPT
    yield CODE, bytes(END - CODE), code + bytes(END - CODE - len(code))
    icon = f"mov r1,#{icons & 0xFFF00000}; add r1,r1,#{icons & 0xFF000}; add r1,r1,#{icons & 0xFFF}; add r1,r1,r6,lsl #7"
    for at, old, new in (
        (0x021619B8, "movs r6,r0", "mvns r6,r0"),       # Nobody is -1, and only that
        (0x021619C4, "popmi {r4,r5,r6,pc}", "popeq {r4,r5,r6,pc}"),
        (0x021619CC, "mov r1,r6", "mvn r1,r6"),
        (0x02161A28, "lsl r0,r6,#2; add r0,r0,#0x28; and r0,r0,#0xff; bl 0x020421C0; mov r1,r0", f"bl {CODE}; {icon}"),
        (0x02180F68, "ldr r0,[pc,#0x40]", f"bl {close}"),       # Both ways to close it
        (0x02180FC8, "ldr r0,[pc,#0x40]", f"bl {close}"),
    ):
        yield at, asm(old, at), asm(new, at)


def _shops():
    for row, old, new in COLUMNS:
        yield ROWS + 8 * row, struct.pack("<HH4B", old, new, 6, FROM, 10, 0), struct.pack("<HH4B", old, new, 6, TO, 10, 0)


def apply(path, mod):
    arm9 = bytes(mod.ndspy.rom.NintendoDSRom.fromFile(str(path)).arm9)
    part, = (base for base, length, _ in _table(arm9)[2] if base <= COLOURS < base + length)
    sets = struct.unpack_from("<32H", arm9, _section(arm9, part) + COLOURS - part)
    assert sets == (*INKS[:9], *PINKS, *INKS[12:], *INKS) and mod.ICON145 == 128
    with Path(path).open("r+b") as f:
        r = Reader(f)
        table, = struct.unpack_from("<I", r.head, 0x50)
        for overlay, edits in (2, _tactics(mod.asm, mod.ICONS145)), (3, _shops()):
            f.seek(table + 32 * overlay)
            number, ram, size, _, _, _, file, flags = struct.unpack("<8I", f.read(32))
            assert number == overlay and not flags >> 24 & 1        # It isn't compressed
            start, end = r.spans[file]
            assert end - start == size
            for at, old, new in edits:
                assert len(old) == len(new), hex(at)
                f.seek(start + at - ram)
                assert f.read(len(old)) == old, hex(at)
                f.seek(start + at - ram)
                f.write(new)
