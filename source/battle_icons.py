"""Build 149: the effect icons on the battle cards, one for every effect. See
native/battle_icons149.c for where they go.

The code takes the place of the old icons' code in water/btl*.bin and of the popup that Build 146
replaced. The pictures go where the old icons, the popup's font and its text were.

Build 150: they take turns, see native/battle_icons150.c. Only the code changes.
Build 151: the SELECT page shows them too, see native/effects151.c."""
import struct

BASE = 0x023B0000
DRAW, PALETTES, TILES, STATE = 0x2388, 0x3180, 0x3200, 0x3C40
STATE_AT, ORDER_AT = 0x25E0, 0x25D8    # Where the old code has the addresses of its state and the card order
TABLE, CODE = DRAW + 8, DRAW + 8 + 44
API = ("draw",)

# The game repaints colour 10 of this palette, so it isn't used.
COLOURS = dict(k=(8, 8, 16), w=(255, 255, 255), s=(176, 184, 200), y=(255, 224, 56), n=(136, 72, 24),
               x=(64, 192, 255), v=(255, 112, 24), o=(240, 136, 40), r=(248, 72, 32), m=(255, 88, 184),
               p=(168, 80, 240), g=(64, 216, 88), b=(72, 160, 255), c=(120, 232, 255))
INDEX = {".": 0} | {letter: i + 1 + (i > 8) for i, letter in enumerate(COLOURS)}

# The stats, by their place in the status. The arrow goes over the bottom right corner. The first
# seven have a second one for two stages, the others only go up, and all the way at once.
STATS = {
    0: ".....kkk ....kwwk ...kwwsk kkkwwsk. kyywsk.. .kyyk... knkyk... kk.kk...",    # Attack
    1: ".kkkkk.. kwssssk. ksonnsk. ksonnsk. ksnnnsk. .ksnk... ..ksk... ...kk...",    # Defence
    2: "....kkk. .kkkwwwk kwwwwwwk .kkwwwsk kwwwwsk. .kkwk... kwwsk... .kkkk...",    # Agility
    4: "y..kook. ..kowook .ykooork ...kork. ..knkk.. .knkk... knk.k... nk..k...",    # Magical Might
    5: "w..kggk. ..kgwggk .wkggggk ...kggk. ..knkk.. .knkk... knk.k... nk..k...",    # Magical Mending
    6: ".kkkkkk. kmmooyyk kmkwwkyk kpwwwwgk kpkwwkgk kbwkk... kbbbk... .kkkk...",    # Spell resistance
    7: ".kwwwk.. kwkkkwk. wkkwwkwk wkwkkkwk wkkwwwk. kwkkk... .kwwk... ..kkk...",    # Breath resistance
    3: ".kk..kk. kmmkkmmk kmwmmmmk kmwmmmpk kmmmmppk .kmmk... ..kmk... ...kk...",    # Charm
    8: ".bbbbb.. bwssssb. bsgwgsb. bsgggsb. bsgggsb. .bsgk... ..bsk... ...bk...",    # Block
    9: "..kkk.y. ..kgkyyy .kkgkky. kggggk.. kkggkgk. .kggk... kgkgk... kgkgk...",    # Evasion
}
TWICE = 7
UP_ARROW, DOWN_ARROW = ("kkxk", "kxxx"), ("kvvv", "kkvk")

EERIE_LIGHT = "..kkkk.. .kbbbbk. kbbbbbbk kbkbbkbk kkkbbkkk kbbkkbbk kbkbbkbk .k.kk.k."
TENSION = ("...kk... ..kmmk.. .kmmmmk. kmmwwmmk kkkmmkkk ..kmmk.. ..kmmk.. ..kkkk..",
           "m..kk..m ..kmmk.. .kmwwmk. kmwwwwmk kkkwwkkk m.kwwk.m mmkmmkmm mm.kk.mm")    # At 100
FOURCES = "rcspy"    # Fire, Frost, Gale, Funereal and Life, by their number in the status
FOURCE = ".kkrrkk. krkrrkrk kkrrrrkk rrrwwrrr rrrwwrrr kkrrrrkk krkrrkrk .kkrrkk."

# Bits in the status, from 32 for the second word
SPECIAL = {
    32 + 11: ".yyyyyy. ywwwwwwy ywccccwy ywcwccwy ywccccwy .ywccwy. ..ywwy.. ...yy...",    # Knight Watch
    32 + 10: "..kkk.y. ..kokyyy .kkokky. kooook.. kkookok. .kook.y. kokokyyy kokok.y.",    # Rough 'n' Tumble
    32 + 9: "........ .kkkkkk. kbbkkbbk bkkbbkkb bkkbbkkb kbbkkbbk .kkkkkk. ........",     # 0 MP
    32 + 8: ".kk...kk kppk.kpp kwpkkkwp .knk..kn .nk..knk nk..knk. k..knk.. ....k...",     # Twocus Pocus
    31: "...kk... ..kggk.. .kggggk. kggkkggk .kkggkk. .kggggk. kggkkggk .kk..kk.",         # HP regeneration
    30: "...kk... ..kbbk.. .kbbbbk. kbbkkbbk .kkbbkk. .kbbbbk. kbbkkbbk .kk..kk.",         # MP regeneration
    9: "..xxxx.. .xkkkkx. xkwwwkkx xkwwkkkx xkwkwkkx xkkkkwkx .xkkkkx. ..xxxx..",          # Bounce
    26: "..ssss.. .skkkks. skbbbkks skbbkkks skbkbkks skkkkbks .skkkks. ..ssss..",         # Reverse Cycle
    27: "..kkkk.. ..kcck.. kkkcckkk kcbccbck kkkbbkkk ..kcck.. .kbkkbk. .kk..kk.",         # Vanish
    28: ".....kkk ....kwwk ...kwwsk kkkwwsk. kyywsk.. .kyykkkk knkykkmk kk.kkmmm",         # Feel the Burn
    22: "......w. ..kkkwww .kccckw. kckkkck. kckkkck. .kccck.. w.kkk... ........",         # Alma Mater
    29: ".bbbbbb. bwwwwwwb bwkwwkwb bwkwwkwb bwwkkwwb .bwwwwb. .bwkwkb. ..bbbb..",         # Rotstopper
    32 + 3: "..kkkk.y .kmmmmk. kmwmmmmk kmmmmmmk kmmmmpmk .kmmppk. y.kkkk.. yy......",     # Holy Impregnable
    32 + 1: "..kk.... .kyrk... kyrrrk.. krrrrkk. krrrok.. .krrkkkk ..kkkkxk ....kxxx",     # Fire Barrier
    32 + 2: "..kk.... .kwck... kwccck.. kcccckk. kcccbk.. .kcckkkk ..kkkkxk ....kxxx",     # Ice Barrier
}

# Build 151: without room for an arrow, for the SELECT page. They go behind the others.
PLAIN_AT = 72
PLAIN = STATS | {
    0: ".....kkk ....kwwk ...kwwsk kkkwwsk. kyywsk.. .kyyk... knkyk... kk.kk...",
    1: ".kkkkk.. kwssssk. ksonnsk. ksonnsk. ksnnnsk. .ksnsk.. ..ksk... ...k....",
    3: ".kk..kk. kmmkkmmk kmwmmmmk kmwmmmpk kmmmmppk .kmmppk. ..kmpk.. ...kk...",
    6: ".kkkkkk. kmmooyyk kmkwwkyk kpwwwwgk kpkwwkgk kbwkkwgk kbbbggkk .kkkkkk.",
    7: ".kwwwwk. kwkkkkwk wkkwwkwk wkwkkwwk wkkwwkwk kwkkkkwk .kwwwwk. ..kkkk..",
    8: ".bbbbbb. bwsssswb bsgwggsb bsggggsb bsggggsb .bsggsb. ..bssb.. ...bb...",
}
# The colours of the page's second palette, see effects146.c. Similar ones share a place there.
ON_PAGE = {".": 0} | dict(w=2, g=3, r=4, y=5, s=7, b=8, x=8, c=9, k=11, o=12, v=12, n=13, p=14, m=15)

MORE = ".kkkkkk. kkkyykkk kkkyykkk kyyyyyyk kkkyykkk kkkyykkk kkkkkkkk .kkkkkk."    # Water's

# The space for pictures has two parts, with the SL badge between them.
FIRST_PART, SECOND_PART = (0, 23), (34, (STATE - TILES) // 32)

# Members: rows of icons on the big card above the SL badge, where that is, a small card's height, and
# where its box starts and how high it is
CARDS = {1: (5, 6, 40, 7, 27), 5: (4, 5, 32, 5, 23), 6: (3, 4, 28, 4, 21)}
CARDS |= {members: CARDS[1] for members in (2, 3, 4)}


def _arrows(rows, arrow, twice):
    rows = rows.split()
    corner = ("kkkk", *arrow)
    if twice:
        corner = (*arrow, *corner)
    return " ".join(rows[:8 - len(corner)] + [row[:4] + end for row, end in zip(rows[8 - len(corner):], corner)])


def _stats(arrow):
    return [_arrows(rows, arrow, twice) for i, rows in enumerate(STATS.values())
            for twice in range(2 if i < TWICE else 1)]


def pictures():
    """The pictures for the first and the second part, in the order of battle_icons149.c."""
    fources = [FOURCE.replace("r", colour) for colour in FOURCES]
    return ([*_stats(UP_ARROW), *TENSION, MORE],
            [*_stats(DOWN_ARROW), EERIE_LIGHT, *SPECIAL.values(), *fources])


def page_header():
    """Where the SELECT page finds its pictures, and what their colours are in its own palette."""
    others = {32 + 4: EERIE_LIGHT} | SPECIAL
    first, second = pictures()
    places = {picture: at + i for (at, _), part in zip((FIRST_PART, SECOND_PART), (first, second))
              for i, picture in enumerate(part)}
    fources = [FOURCE.replace("r", colour) for colour in FOURCES]
    rows = [*TENSION, *fources, *others.values(), *(_arrows(STATS[stat], UP_ARROW, False) for stat in (0, 1, 2, 4, 5))]
    listed = [*range(PLAIN_AT, PLAIN_AT + 10), *(places[picture] for picture in rows)]
    colours = [0] * 16
    for letter, index in INDEX.items():
        colours[index] = ON_PAGE[letter]
    arrows = ("".join(f"{sum(ON_PAGE[letter] << 4 * i for i, letter in enumerate(row)):#x}, "
                      for row in (*arrow, "kkkk", *arrow)) for arrow in (UP_ARROW, DOWN_ARROW))
    return (f"enum {{ PICTURE_TILES = {TILES:#x} }};\n"
            "static const u8 PICTURES[] = { " + ", ".join(map(str, listed)) + " };\n"
            "static const u8 ON_PAGE[16] = { " + ", ".join(map(str, colours)) + " };\n"
            "static const u8 PICTURE_BITS[] = { " + ", ".join(map(str, others)) + " };\n"
            "static const u16 ARROWS[][5] = { " + " ".join(f"{{ {row}}}," for row in arrows) + " };\n")


def _picture(rows):
    pixels = [INDEX[letter] for letter in rows.replace(" ", "")]
    assert len(pixels) == 64
    return bytes(a | b << 4 for a, b in zip(pixels[::2], pixels[1::2]))


def _palette():
    values = [0] * 16
    for letter, (r, g, b) in COLOURS.items():
        values[INDEX[letter]] = r >> 3 | g >> 3 << 5 | b >> 3 << 10
    return struct.pack("<16H", *values)


def _start(syms, asm):
    start = asm(f"adr r1,table; b {syms['draw']}; table:", BASE + DRAW)
    assert len(start) == TABLE - DRAW
    return start


def hook(data, members, code, syms, asm):
    data = bytearray(data)
    list_at, count = struct.unpack_from("<II", data, 40)
    entries = struct.unpack_from(f"<{count}I", data, list_at)
    end = data[list_at + 4 * count:]
    assert data[DRAW:DRAW + 8] == asm("push {r4-r11,lr}; mov r4,r0", BASE + DRAW)
    assert data[DRAW + 0x1C:DRAW + 0x20] == asm(f"cmp r6,#{members}", 0)
    state, order = (struct.unpack_from("<I", data, at)[0] for at in (STATE_AT, ORDER_AT))
    # Nothing else may still use what's replaced.
    first, second = (TILES + 32 * FIRST_PART[0], TILES + 32 * FIRST_PART[1]), (TILES + 32 * SECOND_PART[0], STATE)
    for entry in entries:
        at = entry & 0x3FFFFFFF
        if entry >> 30 == 0 and not DRAW <= at < PALETTES:
            target = struct.unpack_from("<I", data, at)[0] - BASE
            assert not DRAW < target < PALETTES and not first[0] < target < first[1]

    # The code can be anywhere, so the file has nothing left to relocate here.
    table = struct.pack("<3i6B", *(place - BASE - TABLE for place in (state, order, BASE + TILES)), members,
                        *CARDS[members])
    table += bytes(STATS) + bytes(SPECIAL)
    start = _start(syms, asm)
    assert len(table) <= CODE - TABLE
    new = start + table + bytes(CODE - TABLE - len(table)) + code
    assert len(new) <= PALETTES - DRAW
    data[DRAW:PALETTES] = new + bytes(PALETTES - DRAW - len(new))
    data[PALETTES:PALETTES + 32] = _palette()
    for (at, stop), rows in zip((FIRST_PART, SECOND_PART), pictures()):
        assert at + len(rows) <= stop
        tiles = b"".join(map(_picture, rows))
        data[TILES + 32 * at:TILES + 32 * at + len(tiles)] = tiles

    entries = [entry for entry in entries if not DRAW <= entry & 0x3FFFFFFF < PALETTES]
    data[list_at:] = struct.pack(f"<{len(entries)}I", *entries) + end
    struct.pack_into("<II", data, 44, len(entries), len(data))
    return bytes(data)


def replace(data, old, new, asm):
    """Build 150: other code in the same place. old and new are the code and where its functions are."""
    data = bytearray(data)
    (before, was), (after, syms) = old, new
    assert data[DRAW:TABLE] == _start(was, asm)
    assert data[CODE:PALETTES] == before.ljust(PALETTES - CODE, b"\0") and len(after) <= PALETTES - CODE
    data[DRAW:TABLE] = _start(syms, asm)
    data[CODE:PALETTES] = after.ljust(PALETTES - CODE, b"\0")
    return bytes(data)


def add_plain(data):
    """Build 151: the pictures only the SELECT page has, in the free space behind the others."""
    data, tiles = bytearray(data), b"".join(_picture(PLAIN[stat]) for stat in range(len(PLAIN)))
    at = TILES + 32 * PLAIN_AT
    assert SECOND_PART[0] + len(pictures()[1]) <= PLAIN_AT and at + len(tiles) <= STATE
    data[at:at + len(tiles)] = tiles
    return bytes(data)
