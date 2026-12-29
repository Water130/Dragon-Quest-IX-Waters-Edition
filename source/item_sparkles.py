"""Build 156: a row in the Modifiers menu turns off the sparkle over pots, barrels and wardrobes with an item, walls
hide it now, and it lines up better with wardrobes, where it was below the middle or next to them.

This is Build 62's loop again, see history/party6_sparkle.py, in the same place. It draws a flat picture, which was in
front of everything. The picture gets the depth of its place in the room now, a little closer to the camera so that
its own pot doesn't hide it."""
import modifiers
from modifiers import STATE
from quest_markers import FILE, QMARK, connect, translator
from euro152 import col

SPARKLES = 16                               # The row's number in modifiers147.c
START, END = 0x02788800, 0x02788A00         # Where Build 62 put its loop, up to the next code
CLOSER = 0xC00                              # How much closer to the camera, in 1/4096 of the map's unit
MIDDLE = 0xA00                              # From the floor up to where the other wardrobes have their place
# For a wardrobe on a room's left or right side: how far back to it, nearer to the front, and closer to the camera
SIDE, NEAR, CLOSER_SIDE = 0x600, 0xC00, 0x1000
# The row and its choices, and a description for each choice. English and French are in modifiers147.c.
TEXT = {
    "en": ("Item Sparkles|On|Off",
           "Pots, barrels and wardrobes with an item sparkle.|Pots, barrels and wardrobes don<1>t sparkle."),
    "de": ("Funkeln|An|Aus",
           "Krüge, Fässer und Schränke mit Inhalt funkeln.|Krüge, Fässer und Schränke funkeln nicht."),
    "it": ("Luccichio|Sì|No",
           "Vasi, barili e armadi con oggetti luccicano.|Vasi, barili e armadi non luccicano."),
    "es": ("Destellos|Sí|No",
           "Vasijas, barriles y armarios con objetos brillan.|Vasijas, barriles y armarios no brillan."),
}
LOOP = f"""
    ldr r0,={STATE:#x}
    ldrb r0,[r0,#{SPARKLES}]           @ The row in Modifiers
    cmp r0,#1
    beq done
    ldr r7,=0x02108e90            @ The room's chests, pots and so on
    ldrh r4,[r7,#8]
    ldr r10,[r7,#4]
    cmp r4,#64
    bhi done
  loop:
    cmp r4,#0
    beq done
    lsr r0,r10,#23
    cmp r0,#4
    tsteq r10,#3                  @ In the main memory, and in step
    bne done
    sub r4,r4,#1
    ldrh r0,[r10,#4]
    ldrh r1,[r10,#2]
    tst r0,#12                    @ It can hold something, and it does
    cmpne r1,#0
    beq next
    and r9,r0,#0x70
    sub r0,r9,#0x10               @ A pot, a barrel or a wardrobe
    cmp r0,#0x20
    bhi next
    ldrh r2,[r10]
    cmp r2,#700
    bhs next
    sub r1,r7,#0x5c0
    add r2,r2,#0x700
    add r2,r2,#0x9e
    bl 0x0206dfc0                 @ Already taken?
    cmp r0,#0
    bne next
    ldr r0,=0x02780e8c            @ Which picture. Each place starts at another time.
    ldr r1,[r0]
    ldrh r0,[r10]
    add r1,r1,r0,lsl #4
    add r1,r1,r0
    sub r1,r1,#5
    and r1,r1,#63
    mov r5,#5
    cmp r1,#24
    movlo r5,#8
    cmp r1,#18
    movlo r5,#6
    cmp r1,#13
    movlo r5,#7
    cmp r1,#5
    movlo r5,#6
    cmp r9,#0x30
    bne loose
    ldr r0,=0x020fb45c            @ A wardrobe is an object of the room
    mov r1,#5
    ldrh r2,[r10,#6]
    bl 0x0201e854
    cmp r0,#0
    beq next
    ldrh r1,[r0,#0x30]
    ldrh r2,[r10]
    cmp r1,r2
    bne next
    ldrb r11,[r0,#0x21]           @ Which way you look at it: 0x32 up, 0x19 right, 0x4b left
    ldr r1,[r0,#0xc]              @ Its height is the floor's in some rooms, its middle's in others
    mov r9,#0xc00
    cmp r1,#0x100
    addlt r9,r9,#{MIDDLE}
    b coords
  loose:
    mov r0,r10
    mov r11,#0
    cmp r9,#0x10
    moveq r9,#0x800
    movne r9,#0xb00
  coords:
    add r0,r0,#8
    ldm r0,{{r1-r3}}
    cmp r11,#0x19                 @ The place is in front of the door. Seen from the side that's next to it.
    addeq r1,r1,#{SIDE}
    addeq r3,r3,#{NEAR}
    cmp r11,#0x4b
    subeq r1,r1,#{SIDE}
    addeq r3,r3,#{NEAR}
    add r2,r2,r9
    add r0,sp,#8
    stm r0,{{r1-r3}}
    mov r0,r6
    add r1,sp,#8
    mov r2,sp
    add r3,sp,#4
    bl 0x0202ec94                 @ Where that is on the screen
    cmp r0,#0
    bne next
    ldr r9,=0x0210a018            @ The camera's projection, its view is behind that
    add r0,sp,#8
    add r1,r9,#0x44
    mov r2,r0
    bl 0x020c2044
    ldr r1,[sp,#0x10]             @ How far away it is
    ldr r0,[r9,#0x38]
    rsb r1,r1,#0
    sub r1,r1,#{CLOSER}
    tst r11,#1
    subne r1,r1,#{CLOSER_SIDE}
    bl 0x020c2c04                 @ Divides
    ldr r3,[r9,#0x28]
    sub r3,r3,r0
    lsl r3,r3,#10                 @ As deep as something at that distance
    ldr r1,[sp]
    ldr r2,[sp,#4]
    sub r1,r1,#12
    sub r2,r2,#12
    lsl r1,r1,#12
    lsl r2,r2,#12
    mov r0,#1
    str r0,[r8,#0x74]
    str r5,[r8,#0x70]
    mov r0,r8
    bl 0x0203a47c
    mov r0,r8
    mov r1,#1
    bl 0x020473d8
  next:
    ldr r10,[r10,#0x14]
    b loop
  done:
    b 0x027809c4
    .ltorg
"""


def _pairs(written, language):
    """The German, Italian or Spanish texts of Build 155's menu, with this row's behind them."""
    pairs = list(written["texts"])
    if not pairs:
        return pairs
    (names, tips), (new_names, new_tips) = ([col(text.split("|")) for text in TEXT[key]] for key in ("en", language))
    for last, old, new in (("Repeatable", names, new_names), ("Quests you can do again don<1>t", tips, new_tips)):
        found = [n for n, (english, _) in enumerate(pairs) if last.encode() in english]
        assert len(found) == 1
        english, ours = pairs[found[0]]
        pairs[found[0]] = english + old, ours + new
    return pairs


def apply(source, zig, work, mod, written, language):
    before, pairs = written, _pairs(written, language)
    written = modifiers.apply(source, zig, work, mod, 156, before, translator(pairs, language))
    written["texts"] = pairs
    written = connect(source, mod, written, before)

    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    data = bytearray(rom.getFileByName(FILE))
    start, end = START - QMARK, END - QMARK
    old, new = bytes(data[start:end]), mod.asm(LOOP, START)
    # Build 62's loop: it starts with the room's list and ends with its table of addresses
    assert old[:4] == mod.asm("ldr r0,[pc,#0x1b0]", START) and not any(old[0x1D0:]) and len(new) <= len(old)
    data[start:end] = new.ljust(len(old), b"\0")
    rom.setFileByName(FILE, bytes(data))
    rom.saveToFile(str(source))
    return written
