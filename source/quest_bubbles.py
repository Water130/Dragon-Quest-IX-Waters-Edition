"""Build 155: the quest markers over people's heads are speech bubbles now, all new.

The game shows a small speech bubble with a smile over people you can talk to. These look like that one, and
have the same colours and signs as the markers on the maps. A quest you can do again has a new quest's bubble,
but its sign is white and there's a small R. Only the four markers in quest_mk.spr change. The other five
pictures there, the scroll for recipes and the sparkle for loot, stay exactly as they are.

The maps have small ones with the same colours. Where there's more than one new quest on the world map, the
sign is their number.

Build 170: the ones over people's heads move up and down with the game's own, see move()."""
import struct

import ndspy.narc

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
BOB, SCROLLS, STEP, STEP_END = 0x02780854, 0x0278097C, 0x02780CE0, 0x02780E00    # The last two are an empty place behind it
COUNTER, SHELVES = 0x02780E8C, 0x02784240
TURN = 0x0204725C    # Takes a picture's animation one step further when it's time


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
    happens for the markers too, and they're as high as its step. So all of them move together with the game's own. The
    scroll had the same counter as the markers and keeps it."""
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    data = bytearray(rom.getFileByName(MAP_FILE))
    height = "lsr r0,r0,#4; and r0,r0,#3; cmp r0,#3; moveq r0,#1; rsb r9,r0,#0"
    step = asm(f"ldr r0,={COUNTER}; ldr r0,[r0]; {height}; ldr r10,={SHELVES}; bx lr", STEP)
    assert STEP + len(step) <= STEP_END
    for at, before, after in (
            (BOB, asm("ldr r0,[r11,#12]; " + height, BOB),
             asm(f"add r0,r8,#0x88; bl {TURN}; ldr r0,[r8,#{0x88 + 0x70}]; cmp r0,#3; moveq r0,#1; sub r9,r0,#2", BOB)),
            (SCROLLS, struct.pack("<I", 0xE59FA058), asm(f"bl {STEP}", SCROLLS)),
            (STEP, bytes(len(step)), step)):
        mod._patch_buf142(data, MAP_BASE, at, before, after, "quest bubbles")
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
