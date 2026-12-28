"""Build 155: the quest markers over people's heads are speech bubbles now, all new.

The game shows a small speech bubble with a smile over people you can talk to. These look like that one, and
have the same colours and signs as the markers on the maps. A quest you can do again has a new quest's bubble,
but its sign is white and there's a small R. Only the four markers in quest_mk.spr change. The other five
pictures there, the scroll for recipes and the sparkle for loot, stay exactly as they are."""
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


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    icons = ndspy.narc.NARC(rom.getFileByName(ICONS))
    old = icons.getFileByName(MARKERS)
    icons.setFileByName(MARKERS, markers(old))
    packed = icons.save()
    assert len(packed) == len(rom.getFileByName(ICONS))
    rom.setFileByName(ICONS, packed)
    rom.saveToFile(str(source))
