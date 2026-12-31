"""Build 161: the sell list of the normal shops keeps its item pictures, in their own colours."""
import struct

# Which windows have item pictures. The sell list is 20 tiles high while you choose whose things or which kind, and
# 13 with the cursor in the equipment, where the pictures were missing.
MENU_FILE, MENU_BASE, HEIGHT = "water/qmark.bin", 0x02780000, 0x02790898
HEIGHT_OLD = "cmp r5,#20; bne 0x027908B4; ldr r1,[r1]; sub r1,r1,#3; clz r1,r1; lsr r2,r1,#5; b 0x027908D4"
HEIGHT_NEW = "cmp r5,#20; cmpne r5,#13; bne 0x027908B4; ldr r1,[r1]; cmp r1,#3; beq 0x027908D4; mov r0,r0"

# Blue and purple, the two colours of the pictures that the shops didn't have, normal and dimmed. Gold and grey were in
# their place. Sellma's shop has the same two since Build 158.
COLOURS_FILE, BLUE, PURPLE = "data/ani/bg_shop2.pac", 7, 12
COLOURS = {0x14BC: (0x7F0B, 0x6031), 0x14DC: (0x5E28, 0x6031)}


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    pictures = bytearray(rom.getFileByName(MENU_FILE))
    old, new = mod.asm(HEIGHT_OLD, HEIGHT), mod.asm(HEIGHT_NEW, HEIGHT)
    assert len(old) == len(new)
    mod._patch_buf142(pictures, MENU_BASE, HEIGHT, old, new, "item pictures in the sell list")
    rom.setFileByName(MENU_FILE, bytes(pictures))

    colours = bytearray(rom.getFileByName(COLOURS_FILE))
    for at, pair in COLOURS.items():
        for ink, was, colour in zip((BLUE, PURPLE), (0x031F, 0x5294), pair):
            assert struct.unpack_from("<H", colours, at + 2 * ink)[0] == was, hex(at)
            struct.pack_into("<H", colours, at + 2 * ink, colour)
    rom.setFileByName(COLOURS_FILE, bytes(colours))
    rom.saveToFile(str(source))
