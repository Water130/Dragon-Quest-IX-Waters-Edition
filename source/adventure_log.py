"""Build 161: the Adventure Log on the title screen, with the small vocation icons from the Abilities pages.

The icons were 12 pixels high like the rows, so they touched each other and long names ran under them. The new ones have
no tile and are ten pixels high at most. Name, icon, vocation and level got new places in the window for that. If someone
has no second vocation, its place is empty now, where it had dashes.

The window grows with the party and always starts at a whole tile, and with two or three characters the first row has a
little more room under it. The icons were counted up from the bottom, 12 pixels a row, which only fits four and six
characters. With the others they were 3 to 8 pixels too low. Now each one takes its height from a table.
"""
import struct

import ability_icons

FILE, BASE = "water/qmark.bin", 0x02780000
SIZES = 0x02791190                          # The window's first line and height in tiles, for one to six characters
MENU, MENU_BASE, MENU_LIMIT = 4, 0x021536E0, 0x021842A0    # The title screen's code. It has room up to the last one.
FIRST, ROW, EXTRA = 19, 12, {2: 2, 3: 1}    # Where the rows' names are in the window, set by the menu's code at 0x0216BCA0
HEIGHT = 10                                 # Of the icons. They start one pixel under the top of the name's line.
TOO_HIGH = {3: 8, 12: 5}                    # The Mage's and the Ranger's have eleven rows, these ones are left out.

MEMBERS = 0x027C7500                        # The vocations on the screen, r8 in the drawing code. r10 is how many people.
TABLE, TABLE_END = 0x027C6C40, 0x027C6C80   # Free, behind Water's step for the skills someone has
OLD_ICONS, ICONS = 0x027B3980, 0x027C2B60   # Water's icons, and where the drawing code has their address
SETS = 0x1C80, 0x600                        # Their colours were this far behind them, now they come right after them.
# r7 counts the icons, two for each character. The flags are still needed for the icon's colours.
CODE = (
    (0x027C2A1C, f"mov r3,#{SETS[0]}", f"mov r3,#{SETS[1]}"),
    (0x027C2AD4, "mov r6,#0xa3000", "add r6,r8,r10,lsl #3"),
    (0x027C2AF8, "mov r1,#0xaa000; moveq r1,#0x5a000", "mov r1,#0xb1000; moveq r1,#0x65000"),
    (0x027C2B0C, "rsb r1,r10,r7,lsr #1; add r1,r1,r1,lsl #1; add r1,r6,r1,lsl #14",
     f"add r2,r6,r7,lsr #1; ldrb r1,[r2,#{TABLE - 8 - MEMBERS}]; lsl r1,r1,#12"),
    (0x027C2B20, "moveq r1,#0xe", "movls r1,#0xe"),     # The first six vocations have one set of colours, before only the Minstrel
    (0x027C28E0, "mov r0,#0x2d", "mov r0,#0"),          # No dash instead of the second level
)
VOCATIONS = 0x027C30AC, 0x027C30E0          # Their short names, in French the second ones. The first of each was a dash.
LEVELS = (0x027C3037, b"Niv. "), (0x027C303D, {"en": b"Lv. ", "de": b"St. ", "it": b"Lv. ", "es": b"Nv. "})
# Too long for their place here: where the name's address is, and a shorter one. It goes behind the table.
SHORTER = {"en": (0x027C30E0 + 4 * 4, b"Art. mart", b"A. mart."), "it": (0x027C30AC + 4 * 1, b"Guerriero", b"Guerr.")}
# Name, vocation, level, second vocation and its level. "Niv." in French needs the most room, and that's in the English
# version too. In the others the levels are two pixels further right.
COLUMNS = (0x0216BCC0, 5, 4), (0x0216BCF8, 55, 66), (0x0216BD30, 95, 104), (0x0216BD68, 135, 142), (0x0216BDA0, 175, 180)
FURTHER = {"en": 0, "de": 2, "it": 2, "es": 2}

# The second vocations come from the characters' part of the save. The ones waiting at the inn are first there, then the
# party, but Water's code took the first ones for the party. The game's own code for the rest of the row starts with the
# number of people at the inn, which is 0x1D0C behind the characters. Characters 5 and 6 have their own place in the save.
SECOND, FOUND, NONE = 0x0216C268, 0x0216C2D0, 0x0216C334
SECOND_OLD = f"""
    add r1,r2,r6; ldrb r1,[r1,#8]
    cmp r1,#0xe9; addeq r0,r2,#0x20; beq {FOUND}; cmp r1,#0xea; addeq r0,r2,#0x26c; beq {FOUND}; cmp r1,#4; bhs {NONE}
    mov r1,#0; mov r3,#0
    count: cmp r3,r6; bhs native; add r8,r2,r3; ldrb r8,[r8,#8]; cmp r8,#4; addlo r1,r1,#1; add r3,r3,#1; b count
    mov r1,r6; cmp r1,#4; bhs {NONE}
    native: mov r8,#0; mov r3,#0x23c; mla r0,r1,r3,r0"""
SECOND_NEW = f"""
    add r3,r2,r6; ldrb r1,[r3,#8]
    cmp r1,#0xe9; addeq r0,r2,#0x20; beq {FOUND}; cmp r1,#0xea; addeq r0,r2,#0x26c; beq {FOUND}; cmp r1,#4; bhs {NONE}
    mov r1,#0
    count: cmp r3,r2; beq native; ldrb r12,[r3,#7]; sub r3,r3,#1; cmp r12,#4; addlo r1,r1,#1; b count
    mov r1,r6; cmp r1,#4; bhs {NONE}
    native: add r3,r0,#0x1d00; ldrb r3,[r3,#0xc]; add r1,r1,r3; mov r3,#0x23c; mla r0,r1,r3,r0"""
# Saves without Water's part start at the next to last line, which is two places further up now.
WITHOUT, WITHOUT_AT = (0x0216C23C, 0x0216C24C, 0x0216C258, 0x0216C264), (0x0216C2B8, 0x0216C2B0)
# The questions before a log is deleted are in the same place as the log. When one opens, no characters are on the screen.
# The menu counts them again when it comes back.
QUESTION, GAME = 0x0216E880, 0x0200F398
HIDE = f"ldr r1,={MEMBERS + 16}; mov r0,#0; str r0,[r1]; b {GAME}; .ltorg"


def heights(sizes):
    """Eight places for each size of the party"""
    rows = bytearray(48)
    for count in range(1, 7):
        for row in range(count):
            top = 8 * sizes[2 * count - 2] + FIRST + ROW * row + (EXTRA.get(count, 0) if row else 0)
            rows[8 * count - 8 + row] = top + 1
    return bytes(rows)


def icons():
    """The twelve icons as sprites of 16 x 16, then their two sets of colours"""
    found = ability_icons.icons()
    for number, rows in enumerate(found, 1):
        if number in TOO_HIGH:
            del rows[TOO_HIGH[number]]
        assert len(rows) <= HEIGHT
    sets = [sorted(set("".join(row for rows in part for row in rows)) - {"."}) for part in (found[:6], found[6:])]
    data = bytearray()
    for number, rows in enumerate(found):
        letters, tiles = "." + "".join(sets[number // 6]), bytearray(128)
        for y, row in enumerate(rows, (HEIGHT - len(rows)) // 2):
            for x, letter in enumerate(row):
                tiles[(y // 8 * 2 + x // 8) * 32 + y % 8 * 4 + x % 8 // 2] |= letters.index(letter) << 4 * (x & 1)
        data += tiles
    for letters in sets:
        data += struct.pack("<16H", 0, *(ability_icons.COLOURS[letter] for letter in letters), *[0] * (15 - len(letters)))
    return bytes(data)


def apply(source, mod, language):
    language = "en" if language == "fr" else language       # The same version
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, overlays = bytearray(rom.arm9), rom.loadArm9Overlays()
    menu, base = bytearray(overlays[MENU].data), mod.AUTOLOAD7_BASE142 - mod._al7_file_off(arm9)[0]

    def patch(part, start, at, old, new):
        assert len(old) == len(new)
        mod._patch_buf142(part, start, at, old, new, "adventure log")

    # The icons go behind the title screen's code. They're only drawn while that's in memory.
    menu += bytes(-len(menu) % 4)
    place, pictures = MENU_BASE + len(menu), icons()
    menu += pictures
    hide = MENU_BASE + len(menu)
    menu += mod.asm(HIDE, hide)
    patch(menu, MENU_BASE, QUESTION, mod.asm(f"bl {GAME}", QUESTION), mod.asm(f"bl {hide}", QUESTION))
    assert overlays[MENU].ramAddress == MENU_BASE and not overlays[MENU].bssSize and MENU_BASE + len(menu) <= MENU_LIMIT
    assert len(pictures) == SETS[1] + 64
    assert all(any(pictures[at:at + 4]) for at in (8, 44, 1440))     # If these are on the screen, they aren't copied again
    patch(arm9, base, ICONS, struct.pack("<I", OLD_ICONS), struct.pack("<I", place))

    table = heights(struct.unpack_from("<12h", rom.getFileByName(FILE), SIZES - BASE))
    if language in SHORTER:
        at, old, new = SHORTER[language]
        name, = struct.unpack_from("<I", arm9, at - base)
        assert arm9[name - base:name - base + len(old) + 1] == old + b"\0"
        patch(arm9, base, at, struct.pack("<I", name), struct.pack("<I", TABLE + len(table)))
        table += new + b"\0"
    assert TABLE + len(table) <= TABLE_END
    patch(arm9, base, TABLE, bytes(len(table)), table)
    for at, old, new in CODE:
        patch(arm9, base, at, mod.asm(old, at), mod.asm(new, at))
    for at, old, new in COLUMNS:
        further = FURTHER[language] if at in (0x0216BD30, 0x0216BDA0) else 0
        patch(menu, MENU_BASE, at, mod.asm(f"mov r0,#{old}", at), mod.asm(f"mov r0,#{new + further}", at))
    patch(menu, MENU_BASE, SECOND, mod.asm(SECOND_OLD, SECOND), mod.asm(SECOND_NEW, SECOND))
    for at in WITHOUT:
        patch(menu, MENU_BASE, at, *(mod.asm(f"bne {to}", at) for to in WITHOUT_AT))
    for at, text in LEVELS:                 # Without the space before the number, like in the original
        text = text if isinstance(text, bytes) else text[language]
        patch(arm9, base, at, text + b"\0", text[:-1] + b"\0\0")
    for at in VOCATIONS:
        name, = struct.unpack_from("<I", arm9, at - base)
        assert arm9[name - base:name - base + 2] == b"-\0"
        patch(arm9, base, at, struct.pack("<I", name), struct.pack("<I", name + 1))

    rom.arm9 = bytes(arm9)
    overlays[MENU].data = bytes(menu)
    overlays[MENU].ramSize = len(menu)
    rom.files[overlays[MENU].fileID] = overlays[MENU].save(compress=overlays[MENU].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(overlays)
    rom.saveToFile(str(source))
