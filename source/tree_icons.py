"""Build 160: the icon of the vocation is left of its own tree's name, on the Abilities and Traits pages of Attributes.

The code that puts the small icons beside the moves on these pages sees the names of the trees too. A name's text number
gives its place in the game's list of trees, and the game's table of vocations says whose tree it is. Weapons, shields
and fisticuffs belong to nobody there, so they have no icon. The picture is the one beside the names in the field.

It's drawn into the page itself, which the game clears for every page. The icons have more colours than the text, so
their tiles use two sets of their own, with the text's colours in them for the letters in the same tiles. The game has
one set for all tiles of a page, the normal one or the one for pages nobody can use, and writes it to the screen's tiles
all the time. After that the tiles with an icon get theirs back, until the title of the next page is drawn.
"""
import struct

FILE, BASE = "water/qmark.bin", 0x02780000          # Where the file is in memory
LOADED = 0x027AFFFC, 0x64000000                     # This number is there while it is
MOVES, NO_ICON = 0x02790660, 0x027906C8             # In the code for the moves' icons, and where it goes on without one
NAME, NAME_END = 0x02790440, 0x02790600             # Three free places between and after the parts of that code
TILES, COLOURS, COLOURS_END = 0x027906E0, 0x027907C0, 0x02790800
DRAW, DRAW_END = 0x02790AA4, 0x02790C00
ASK, ASK_END = 0x027B7FE0, 0x027B8000               # Behind the Transmog code, TM_CODE2_BASE140 in mod.py. It's always in memory.
TREES = 0x020EE758                                  # The game's five trees of each vocation, its own is the last
ICONS, SETS = 0x027B3900, 5                         # mod.ICONS145, and the first of two sets nothing uses in Attributes
MENU, ORDER = 4, 0x0216FE90                         # The menu's overlay, and its list of the trees as the pages show them
WINDOWS, CALL, COPY = 23, 0x021F8170, 0x0204C900    # Where a window's tiles are written to the screen's
SHOW = 0x0204B0F8                                   # Sends the screen's tiles at once, before the page with the icon is there
OPEN, SIZE = 0x023D9FFC, 0x00160020                 # 4 is Attributes, and its window has 32 x 22 tiles
FIRST, COUNT = 0x19F, 26                            # The first tree's text number
# The text's background is 1 in both sets, its grey 3 and its white 15. The icons' own 1 is 2 here, their 3 is the
# background, and their 2 is 14. The Minstrel has pink for 9 to 11, the Gladiator is the only one with black.
INKS = (0, 0x18C6, 0x739C, 0x3DEF, 0x4631, 0x6318, 0x08AA, 0x1152, 0x265A, 0x09D5, 0x16DC, 0x3F9F, 0x65A6, 0x7EF0, 0x2228, 0x7FFF)
PINKS, BLACK, SECOND = (0x2091, 0x351C, 0x567F), 0, (6, 7)
MOVED = 0x1E20

CODE = {
    NAME: f"""cmp r2,#0; beq {NO_ICON}
        push {{r0-r10,lr}}; ldr r4,[r0,#0xD4]; add r4,r4,#0x80; cmp r2,#20; beq name
        mov r6,#0x7E; old: ldrh r5,[r4,r6]; bic r5,r5,#0xF000; strh r5,[r4,r6]; subs r6,r6,#2; bpl old
        out: pop {{r0-r10,lr}}; b {NO_ICON}
        name: ldrh r5,[r5,#0x38]; sub r5,r5,#{FIRST & 0xFF00}; sub r5,r5,#{FIRST & 0xFF}; cmp r5,#{COUNT}; bhs out
        ldr r6,={ORDER}; ldr r5,[r6,r5,lsl #2]; ldr r6,={TREES + 4}; mov r7,#12
        vocation: add r8,r7,r7,lsl #2; ldrb r8,[r6,r8]; cmp r8,r5; beq found; subs r7,r7,#1; bne vocation; b out
        found: subs r1,r1,#16; bmi out
        mov r5,#{SETS << 12}; cmp r7,#{SECOND[0]}; cmpne r7,#{SECOND[1]}; addeq r5,r5,#0x1000
        lsr r8,r1,#3; add r9,r1,#11
        new: add r3,r4,r8,lsl #1; ldrh r2,[r3]; orr r2,r2,r5; strh r2,[r3]; ldrh r2,[r3,#0x40]; orr r2,r2,r5
        strh r2,[r3,#0x40]; add r8,r8,#1; cmp r8,r9,lsr #3; bls new
        bl {DRAW}; ldr r0,[sp]; bl {TILES + 4}; ldr r0,[sp]; ldr r0,[r0,#4]; mov r1,#0; bl {SHOW}; b out""",
    TILES: f"""b all
        push {{r4,lr}}; ldr r1,[r0,#0xD4]; ldr r2,[r0,#4]; cmp r1,#0; cmpne r2,#0; ldrne r2,[r2,#0x14]; cmpne r2,#0
        popeq {{r4,pc}}; add r1,r1,#0x80; add r2,r2,#0x80; mov r3,#0x7E
        tile: ldrh ip,[r1,r3]; cmp ip,#{SETS << 12}; blo next; ldrh r4,[r2,r3]; eor r4,r4,ip; lsls r4,r4,#20; strheq ip,[r2,r3]
        next: subs r3,r3,#2; bpl tile; pop {{r4,pc}}
        all: push {{r0,lr}}; bl {COPY}; pop {{r0,lr}}; ldr r1,={OPEN}; ldr r1,[r1]; cmp r1,#4; bxne lr
        ldr r1,[r0,#0xA8]; ldr r2,={SIZE}; cmp r1,r2; bxne lr; b {TILES + 4}""",
    ASK: f"ldr ip,={LOADED[0]}; ldr ip,[ip]; cmp ip,#{LOADED[1]}; bne {COPY}; b {TILES}",
    COLOURS: struct.pack("<32H", *INKS, *INKS[:9], *PINKS, *INKS[12:14], BLACK, INKS[15]),
    DRAW: f"""push {{lr}}; ldr r4,[r0,#8]; add r4,r4,#0x800; ldr r6,={ICONS}; add r6,r6,r7,lsl #7; mov r7,#0
        row: and r2,r7,#8; add r9,r6,r2,lsl #3; and r2,r7,#7; ldr r8,[r9,r2,lsl #2]!; ldr r9,[r9,#32]
        add r2,r7,#2; and r5,r2,#8; and r2,r2,#7; add r2,r4,r2,lsl #2; add r5,r2,r5,lsl #7; mov r3,r1
        pixel: ands r2,r8,#15; beq next; cmp r2,#4; ldrlo r10,={MOVED}; lsllo r2,r2,#2; lsrlo r2,r10,r2; andlo r2,r2,#15
        bic r0,r3,#7; and lr,r3,#7; lsl lr,lr,#2; mov r10,#15
        ldr ip,[r5,r0,lsl #2]; bic ip,ip,r10,lsl lr; orr ip,ip,r2,lsl lr; str ip,[r5,r0,lsl #2]
        next: lsr r8,r8,#4; orr r8,r8,r9,lsl #28; lsr r9,r9,#4; add r3,r3,#1; sub r2,r3,r1; cmp r2,#12; bne pixel
        add r7,r7,#1; cmp r7,#12; bne row
        ldr r4,={COLOURS}; ldr r5,={0x05000400 + 32 * SETS}; mov r6,#0x3E
        colour: ldrh r7,[r4,r6]; strh r7,[r5,r6]; subs r6,r6,#2; bpl colour; pop {{pc}}""",
}


def apply(path, mod):
    assert ICONS == mod.ICONS145
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(path))
    overlays, arm9, data = rom.loadArm9Overlays(), bytearray(rom.arm9), bytearray(rom.getFileByName(FILE))
    menu, windows, trees = overlays[MENU], overlays[WINDOWS], arm9[TREES - 0x02000000:][:65]
    order = struct.unpack_from(f"<{COUNT}I", menu.data, ORDER - menu.ramAddress)
    assert sorted(order) == list(range(1, COUNT + 1)) and sorted(trees[9::5]) == list(range(15, COUNT + 1))
    resident = mod.AUTOLOAD7_BASE142 - mod._al7_file_off(arm9)[0]
    for at, end in ((NAME, NAME_END), (TILES, COLOURS), (COLOURS, COLOURS_END), (DRAW, DRAW_END), (ASK, ASK_END)):
        code, (part, base) = CODE[at] if at == COLOURS else mod.asm(CODE[at], at), (arm9, resident) if at == ASK else (data, BASE)
        assert len(code) <= end - at and not any(part[at - base:end - base]), hex(at)
        part[at - base:at - base + len(code)] = code
    mod._patch_buf142(data, BASE, MOVES, *(mod.asm(f"cmp r2,#21; blo {to}", MOVES) for to in (NO_ICON, NAME)), "icons of the trees")
    code = bytearray(windows.data)
    mod._patch_buf142(code, windows.ramAddress, CALL, *(mod.asm(f"bl {to}", CALL) for to in (COPY, ASK)), "tiles of the windows")
    windows.data = bytes(code)
    rom.files[windows.fileID] = windows.save(compress=windows.compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(overlays)
    rom.arm9 = bytes(arm9)
    rom.setFileByName(FILE, bytes(data))
    rom.saveToFile(str(path))
