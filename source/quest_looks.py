"""Build 170: a new look for the quest bubbles over people's heads.

They have the shape of the game's own speech bubble and the slanted "!" that it shows at the Adventure Log, in
the colours they had before. A quest you can do again has a new quest's bubble, but its sign is white and
there's a small R. The marker at a bookshelf with a recipe you don't know yet is a bubble too, with the scroll in it.
The bubbles on the maps don't change.

There are as many pictures as before, so they don't need more graphics memory."""
import quest_bubbles

# "k" is the outline, and "1", "2" and "3" are light, normal and dark
BUBBLE = """
........................
.........kkkkkk.........
......kkk333333kkk......
....kk331122222222kk....
...kk31112222222222kk...
...k3112222222222222k...
..k311222222222222222k..
..k222222222222222222k..
.k32222222222222222223k.
.k32222222222222222223k.
.k32222222222222222223k.
.k32222222222222222223k.
.k32222222222222222223k.
.k32222222222222222223k.
..k222222222222222233k..
..k222222222222222333k..
...k2222222222223333k...
...kk32222222223333kk...
....kk333222222233kk....
......kkkk22233kkk......
.........k223kk.........
.........k23k...........
.........k3k............
.........kk.............""".split()

# "g" is gold and "o" its dark side. The dark tone is a sign's shade.
NEW = """
....kkk..
...koookk
...kgggok
...kgggok
..kogggk.
..kgggk..
..kggok..
.kogok3..
.koook3..
.kkkk33..
kgggk3...
kogok3...
3kkk33...
..333...."""
ACCEPTED = """
...kkkkk...
..kogggok..
.kggggggok.
kgggoggggok
kgggokgggok
kogokkgggok
.kkkkgggok.
...kgggok..
..koggok3..
..kggok33..
..kkkkk3...
.kgggk33...
.kogok3....
.3kkk33....
..3333....."""
READY = """
..........kkk
.........kggk
........kggok
.kkk...kggok.
kgggk.kggok..
kogggkggok3..
.koggggok33..
..koggok33...
...kook33....
....kk33.....
....333......"""
# "w" is the paper, "b" what's written there and "r" the ribbon
RECIPE = """
..kkkkkkkkk.
.kwwwwwwwwwk
.kwkwwwwwwkk
..kkwbbbwwk.
...kwwwwwwk3
...kwbbbbwk3
...kwwwwwwk3
.kkkwbbwkkk3
kwwwwwwkrrrk
kwwwwwwkrrrk
.kkkkkkkkrk3
..3333333k33"""
# The badge in the corner for a quest you can do again, "r" is red. Its column and row in the picture.
AGAIN, CORNER = ".kkkkkk. krrrrrrk krwwwrrk krwrrwrk krwwwrrk krwrwrrk krwrrwrk krrrrrrk .kkkkkk.", (16, 0)
WHITE = str.maketrans("go", "w1")    # For its sign

# The colours are the ones in quest_bubbles.py, the sparkles use them too
TONES = {"k": 1, "w": 2, "g": 3, "b": 4, "o": 7, "r": 15}
STATES = (    # In the order of quest_mk.spr: the sign, its column and row, and the light, normal and dark tone
    (NEW, 7, 5, (5, 4, 11)),            # A new quest
    (ACCEPTED, 7, 4, (8, 9, 10)),       # One you've accepted
    (READY, 5, 7, (12, 13, 14)),        # One you can hand in
    (NEW.translate(WHITE), 7, 5, (5, 4, 11), AGAIN),     # One you can do again
    (RECIPE, 6, 5, (2, 3, 7)))          # A bookshelf with a new recipe


def draw(sign, left, top, tones, badge=""):
    """A bubble with its sign and badge, each pixel the number of its colour."""
    tones = TONES | dict(zip("123", tones))
    rows = [[tones.get(pixel, 0) for pixel in row] for row in BUBBLE]
    for part, column, line in (sign, left, top), (badge, *CORNER):
        for y, row in enumerate(part.split()):
            for x, pixel in enumerate(row):
                if pixel != ".":
                    rows[line + y][column + x] = tones[pixel]
    assert all(len(row) == len(rows) for row in rows)
    return rows


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    quest_bubbles.put_markers(rom, [draw(*state) for state in STATES])
    rom.saveToFile(str(source))
