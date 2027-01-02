"""Build 155: the quest markers over people's heads are speech bubbles now, all new.

The game shows a small speech bubble with a smile over people you can talk to. These look like that one, and
have the same colours and signs as the markers on the maps. A quest you can do again has a new quest's bubble,
but its sign is white and there's a small R. Only the four markers in quest_mk.spr change. The other five
pictures there, the scroll for recipes and the sparkle for loot, stay exactly as they are.

The maps have small ones with the same colours. Where there's more than one new quest on the world map, the
sign is their number.

Build 165: the ones over people's heads move up and down with the game's own, see move(). The scroll is at the top
of its bookshelf, see scrolls(). The pictures are still those of Build 155."""
import struct

import ndspy.narc

from modifiers import STATE

ICONS, MARKERS = "data/bin/icon.nsarc", "quest_mk.spr"
SIZE, COUNT, TOP = 24, 9, 2    # A picture's size, how many there are, and the empty rows above a bubble

# "k" is the outline, "w" the white edge, and "1", "2" and "3" are light, normal and dark
BUBBLE = """
........kkkkkkkk........
......kkwwwwwwwwkk......
....kkww11222222wwkk....
...kww111222222222wwk...
..kw1111222222222222wk..
..kw1112222222222222wk..
.kw112222222222222222wk.
.kw122222222222222222wk.
.kw222222222222222222wk.
.kw222222222222222223wk.
.kw222222222222222233wk.
..kw2222222222222333wk..
..kw2222222222223333wk..
...kww222222222333wwk...
....kkwwww2222wwwwkk....
......kkkw222wwkkk......
........kw222wk.........
........kw22wk..........
........kw2wk...........
........kwwk............
.........kk.............""".split()

# "g" is gold and "o" its dark side. The dark tone goes around them.
NEW = "gggo gggo gggo gggo .go. .go. .... gggo gggo"
ACCEPTED = ".gggggo. ggo..ggo ggo..ggo ....ggo. ...ggo.. ...go... ........ ...ggo.. ...ggo.."
READY = ".......ggo ......ggo. go...ggo.. ggo.ggo... .ggggo.... ..ggo..... ...o......"
# The badge in the corner for a quest you can do again, "r" is red. Its column and row in the picture.
AGAIN, CORNER = ".kkkkkk. krrrrrrk krwwwrrk krwrrwrk krwwwrrk krwrwrrk krwrrwrk krrrrrrk .kkkkkk.", (16, 0)

COLOURS = (    # Red, green and blue from 0 to 31. The first is see-through.
    (31, 0, 31), (2, 2, 4), (31, 31, 31), (31, 28, 12), (4, 18, 31), (11, 26, 31),
    (22, 30, 31), (30, 20, 5), (23, 15, 31), (17, 7, 25), (11, 3, 18), (2, 9, 25),
    (16, 28, 14), (5, 20, 8), (1, 12, 5), (31, 4, 5))
TONES = {"k": 1, "w": 2, "g": 3, "o": 7, "r": 15}
STATES = (    # In the order of quest_mk.spr: the sign, its column and row, and the light, normal and dark tone
    (NEW, 10, 4, (5, 4, 11)),           # A new quest
    (ACCEPTED, 8, 4, (8, 9, 10)),       # One you've accepted
    (READY, 7, 5, (12, 13, 14)),        # One you can hand in
    (NEW.replace("g", "w").replace("o", "w"), 10, 4, (5, 4, 11), AGAIN))     # One you can do again

# The maps' bubbles, 16 dots wide and high
SMALL = """
................
................
...kkkkkkkk.....
..kwwwwwwwwk....
.kw11112222wk...
.kw12222222wk...
.kw22222222wk...
.kw22222222wk...
.kw22222222wk...
.kw22222223wk...
.kw22223333wk...
..kwwwwwwwwk....
...kkkwwkkk.....
.....kwwk.......
......kk........
................""".split()
SMALL_NEW = "..gg.. ..gg.. ..gg.. ..gg.. ...... ..gg.."
SMALL_SIGNS = (    # In the order of STATES, with the column and row in the picture
    (SMALL_NEW, 4, 4), (".gggg. gg..gg ...gg. ..gg.. ...... ..gg..", 4, 4),
    (".....g ....gg g..gg. gggg.. .gg...", 4, 5), (SMALL_NEW.replace("g", "w"), 4, 4))
SMALL_AGAIN = "kkkkkkk krrrrrk krwwrrk krwrwrk krwwrrk krwrwrk kkkkkkk", (9, 0)
NUMBERS = (    # 2 to 9, and "+" for more
    "ggg ..g ggg g.. ggg", "ggg ..g ggg ..g ggg", "g.g g.g ggg ..g ..g", "ggg g.. ggg ..g ggg", "ggg g.. ggg g.g ggg",
    "ggg ..g .g. .g. .g.", "ggg g.g ggg g.g ggg", "ggg g.g ggg ..g ggg", "... .g. ggg .g. ...")
# Build 116's pictures: four for all maps with their colours, and ten of a "!" with a number for the world map
MAP_FILE, MAP_BASE = "water/qmark.bin", 0x02780000
MAPS, MAP_COLOURS, NUMBERED = 0x02784000, 0x02780E00, 0x0278A2AC
PLACES = (0x02784200, 4), (0x0278A7AC, 10)      # For each one, how far it's moved, its size and its tiles

# The code that draws the bubbles and the scroll, from history/party6_quest_markers.py. It counted for itself and took
# 16 steps of a counter for each pixel, so the bubbles were slower than the game's own.
BOB, COUNTED = 0x02780854, "lsr r0,r0,#4; and r0,r0,#3; cmp r0,#3; moveq r0,#1; rsb r9,r0,#0"
LISTED, RAISED, END = 0x02780CE0, 0x02780D80, 0x02780E00     # An empty place behind it
SCROLLS, SHELVES, SPARKLES = 0x0278097C, 0x02784240, 0x02788800     # Takes the list of bookshelves, and what comes after them
DRAWN, LEFT_OUT = 0x02780924, 0x0278096C    # Before a picture is drawn, and behind that
OWN, HIGHER = 0x110, 28     # Where the game's own "!" is behind the markers' picture, and how many pixels a scroll is higher now
BOOKSHELVES = 25            # The row's number in modifiers147.c
TURN = 0x0204725C    # Takes a picture's animation one step further when it's time
HIDE, HIDDEN = 0x02780784, 0x027807B8    # Where the game's own bubble is left out, and its end
SAME_PLACE, SAME_PLACE_END, NEAR = 0x027AC2C0, 0x027AC400, 0x400     # An empty place in the same file, and a quarter of a unit
MARKED, PEOPLE, PERSON = 0x02780E80, 0x0203CF5C, 0x0203DF88    # The list of markers, and how the game finds a person


def picture(sign, left, top, tones, badge=""):
    tones = TONES | dict(zip("123", tones))
    rows = [[tones.get(dot, 0) for dot in row] for row in BUBBLE]
    dots = {(left + x, top + y): dot for y, row in enumerate(sign.split()) for x, dot in enumerate(row) if dot != "."}
    for x, y in dots:
        for a, b in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1), (x + 1, y + 1)):
            if BUBBLE[b][a] in "123":
                rows[b][a] = tones["3"]
    for (x, y), dot in dots.items():
        rows[y][x] = tones[dot]
    rows = [[0] * SIZE for _ in range(TOP)] + rows
    rows += [[0] * SIZE for _ in range(SIZE - len(rows))]
    for y, row in enumerate(badge.split()):
        for x, dot in enumerate(row):
            if dot != ".":
                rows[CORNER[1] + y][CORNER[0] + x] = tones[dot]
    assert len(rows) == SIZE and all(len(row) == SIZE for row in rows)
    return rows


def small(sign, left, top, tones, badge="", corner=(0, 0)):
    """One for the maps: four blocks of 8 x 8 dots, two dots a byte."""
    tones = TONES | dict(zip("123", tones))
    rows = [[tones.get(dot, 0) for dot in row] for row in SMALL]
    dots = {(left + x, top + y): dot for y, row in enumerate(sign.split()) for x, dot in enumerate(row) if dot != "."}
    for x, y in dots if "g" in sign else ():
        for a, b in ((x + 1, y), (x, y + 1)):
            if SMALL[b][a] in "123":
                rows[b][a] = tones["3"]
    dots |= {(corner[0] + x, corner[1] + y): dot for y, row in enumerate(badge.split()) for x, dot in enumerate(row)}
    for (x, y), dot in dots.items():
        rows[y][x] = tones[dot]
    return bytes(rows[top + y][left + x] | rows[top + y][left + x + 1] << 4
                 for top in (0, 8) for left in (0, 8) for y in range(8) for x in range(0, 8, 2))


def maps(data):
    pictures = [small(*sign, state[3], *(SMALL_AGAIN if len(state) > 4 else ()))
                for sign, state in zip(SMALL_SIGNS, STATES)]
    numbers = [pictures[0], *(small(sign, 5, 5, STATES[0][3]) for sign in NUMBERS)]
    colours = struct.pack("<16H", *(r | g << 5 | b << 10 for r, g, b in COLOURS))
    # Maps of towns and other places only load the pictures if this part of the first one isn't there yet
    assert any(pictures[0][0x14:0x18])
    for at, new in ((MAPS, b"".join(pictures)), (MAP_COLOURS, colours), (NUMBERED, b"".join(numbers))):
        data[at - MAP_BASE:at - MAP_BASE + len(new)] = new
    for at, count in PLACES:        # One dot to the right, so the bubble's middle is on the place
        for i in range(at - MAP_BASE, at - MAP_BASE + 8 * count, 8):
            assert data[i:i + 4] == b"\0\0\0\x40"
            data[i + 2] = 1


def markers(old):
    """Each picture is made of a few parts: where one goes, its size, and its pixels, two a byte."""
    data = bytearray(old)
    assert struct.unpack_from("<H", data)[0] == COUNT
    at = 4
    for number in range(COUNT):
        width, height, parts = struct.unpack_from("<2HI", data, at)
        assert (width, height) == (SIZE, SIZE)
        at += 8
        new = picture(*STATES[number]) if number < len(STATES) else None
        for _ in range(parts):
            left, top, wide, high = struct.unpack_from("<4H", data, at)
            wide, high, at = 8 << wide, 8 << high, at + 8
            for y in range(high):
                for x in range(0, wide, 2):
                    if new:
                        data[at] = new[top + y][left + x] | new[top + y][left + x + 1] << 4
                    at += 1
    assert struct.unpack_from("<I", data, at)[0] == len(COLOURS)
    struct.pack_into("<16H", data, at + 4, *(r | g << 5 | b << 10 for r, g, b in COLOURS))
    return bytes(data)


def move(source, mod):
    """The game's speech bubble has four steps: up, one pixel lower, two pixels lower, one pixel lower. Its picture comes right
    after the markers' in memory (r8), and the game only takes it a step further while it's over somebody. Now that
    happens for the markers too, and they're as high as its step. So all of them move together with the game's own."""
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    data = bytearray(rom.getFileByName(MAP_FILE))
    mod._patch_buf142(data, MAP_BASE, BOB, asm(f"ldr r0,[r11,#12]; {COUNTED}", BOB), asm(
        f"add r0,r8,#0x88; bl {TURN}; ldr r0,[r8,#{0x88 + 0x70}]; cmp r0,#3; moveq r0,#1; sub r9,r0,#2", BOB), "quest bubbles")
    rom.setFileByName(MAP_FILE, bytes(data))
    rom.saveToFile(str(source))


def scrolls(source, mod):
    """The marker at a bookshelf with a recipe you don't know yet counted like the ones for quests. Now it moves with them,
    and it's at the top of the shelf, not in front of the one who stands there, or lower if the picture ends there. It goes
    away while the game shows its own "!" there. Modifiers has a row that turns all of them off, see alchemy_page.py."""
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    data = bytearray(rom.getFileByName(MAP_FILE))
    listed = asm(f"""
        ldr r0, ={STATE + BOOKSHELVES}
        ldrb r0, [r0]
        cmp r0, #1
        beq {SPARKLES}                  @ Off, on to the next pictures
        ldr r10, ={SHELVES}
        bx lr
        .ltorg
    """, LISTED)
    raised = asm(f"""
        mov r0, #1
        cmp r5, #5                      @ The one at a bookshelf, r1 and r2 are its place on the screen
        bxne lr
        mov r3, r2
        sub r2, r2, #{HIGHER}
        add r12, r9, #2
        cmp r2, r12                     @ Not above the picture, but never lower than it was
        movlt r2, r12
        cmp r2, r3
        movgt r2, r3
        ldrb r3, [r8, #0xA9D]
        cmp r3, #3                      @ The game's own "!", not further than its picture is wide and high
        bxne lr
        ldr r3, [r8, #{OWN + 0x1C}]
        sub r3, r3, r1, lsl #12
        add r3, r3, #{SIZE << 12}
        cmp r3, #{2 * SIZE << 12}
        bxhs lr
        ldr r3, [r8, #{OWN + 0x20}]
        sub r3, r3, r2, lsl #12
        add r3, r3, #{SIZE << 12}
        cmp r3, #{2 * SIZE << 12}
        bxhs lr
        b {LEFT_OUT}
    """, RAISED)
    assert LISTED + len(listed) <= RAISED and RAISED + len(raised) <= END
    for at, before, after in (
            (SCROLLS, struct.pack("<I", 0xE59FA058), asm(f"bl {LISTED}", SCROLLS)),
            (DRAWN, asm("mov r0,#1", DRAWN), asm(f"bl {RAISED}", DRAWN)),
            (LISTED, bytes(len(listed)), listed), (RAISED, bytes(len(raised)), raised)):
        mod._patch_buf142(data, MAP_BASE, at, before, after, "recipe markers")
    rom.setFileByName(MAP_FILE, bytes(data))
    rom.saveToFile(str(source))


def hide(source, mod):
    """The game's own bubble isn't drawn over somebody with a marker. That was decided by the person's number, but some
    people are there twice at the same place, like Erinn at the inn in Stornway after the ending. The marker is for one
    of them and the game's bubble for the other, so both were drawn into each other. Now it's their place that counts:
    less than a quarter of a unit apart, which two different people never are, and on the same floor."""
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    data = bytearray(rom.getFileByName(MAP_FILE))
    code = asm(f"""
        push {{r5-r8}}
        mov r7, r0
        bl {PEOPLE}
        mov r6, r0
        ldr r8, ={MARKED}
        ldr r5, [r8, #8]
        add r8, r8, #16
    again:
        ldrh r1, [r8], #4
        mov r0, r6
        bl {PERSON}
        cmp r0, #0
        beq next
        ldr r1, [r0, #0x24]
        ldr r2, [r7, #0x24]
        sub r1, r1, r2
        add r1, r1, #{NEAR}
        cmp r1, #{2 * NEAR}
        ldrlo r1, [r0, #0x2C]
        ldrlo r2, [r7, #0x2C]
        sublo r1, r1, r2
        addlo r1, r1, #{NEAR}
        cmplo r1, #{2 * NEAR}
        ldrlo r1, [r0, #0x28]           @ The height
        ldrlo r2, [r7, #0x28]
        sublo r1, r1, r2
        addlo r1, r1, #{4 * NEAR}
        cmplo r1, #{8 * NEAR}
        movlo r4, #0
        blo done
    next:
        subs r5, r5, #1
        bne again
    done:
        pop {{r5-r8}}
        b {HIDDEN}
        .ltorg
    """, SAME_PLACE)
    assert SAME_PLACE + len(code) <= SAME_PLACE_END
    for at, before, after in (
            (HIDE, asm("ldr r0,[r0,#8]", HIDE), asm(f"b {SAME_PLACE}", HIDE)),
            (SAME_PLACE, bytes(len(code)), code)):
        mod._patch_buf142(data, MAP_BASE, at, before, after, "game's own bubble")
    rom.setFileByName(MAP_FILE, bytes(data))
    rom.saveToFile(str(source))


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    icons = ndspy.narc.NARC(rom.getFileByName(ICONS))
    old = icons.getFileByName(MARKERS)
    icons.setFileByName(MARKERS, markers(old))
    packed = icons.save()
    assert len(packed) == len(rom.getFileByName(ICONS))
    rom.setFileByName(ICONS, packed)
    data = bytearray(rom.getFileByName(MAP_FILE))
    maps(data)
    rom.setFileByName(MAP_FILE, bytes(data))
    rom.saveToFile(str(source))
