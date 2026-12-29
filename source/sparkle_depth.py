"""Build 157: pots, furniture and low walls right in front of a container hide its item sparkle too.

Build 156 drew the sparkle closer to the camera so that its own container doesn't hide it, but that was too close.
Pots and barrels are standing pictures as far away as their foot, so a place above it is in front of them already and
they need nothing. Wardrobes have a real front and need 0.875 of the map's unit. On a room's left or right side the
sparkle also sits higher and further onto the wardrobe, on its top edge, instead of 1.75 closer to the camera. Only
the one in M02M04 still has it right beside it.
"""
from item_sparkles import START
from quest_markers import FILE, QMARK

EDITS = (
    # The place of a wardrobe on the left (0x4b) or right side (0x19)
    ("cmp r11,#0x19; addeq r1,r1,#0x600; addeq r3,r3,#0xc00; cmp r11,#0x4b; subeq r1,r1,#0x600; addeq r3,r3,#0xc00",
     "cmp r11,#0x4b; subeq r1,r1,#0x1000; cmpne r11,#0x19; addeq r1,r1,#0x800; addeq r2,r2,#0x800; subeq r3,r3,#0x200"),
    # How much closer to the camera: r11 is 0 for pots and barrels
    ("sub r1,r1,#0xc00; tst r11,#1; subne r1,r1,#0x1000",
     "cmp r11,#0; subne r1,r1,#0xe00; mov r0,r0"),
)


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    data = bytearray(rom.getFileByName(FILE))
    for old, new in EDITS:
        old, new = mod.asm(old, START), mod.asm(new, START)
        at = data.index(old, START - QMARK)
        assert at < START - QMARK + 0x200 and data.count(old) == 1 and len(new) == len(old)
        data[at:at + len(old)] = new
    rom.setFileByName(FILE, bytes(data))
    rom.saveToFile(str(source))
