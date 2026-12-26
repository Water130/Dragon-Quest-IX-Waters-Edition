"""Build 145: the party's battle cards, drawn like the original game's.

A card is 40 pixels tall in the original, or 72 for the one whose turn it is. Up to four members
get exactly that. Five don't fit, so they get 32 and 63, and six get 28 and 51. The builds before
this one used 28 and 52 for every party and had white lines where the original has the character's
colour.

Each water/btl*.bin holds the cards of one party size as 32x24 tile maps (one per big card, then
one with every card small), run-length rows, a palette and tiles. The cards are drawn as pixels
here and packed the same way. The patch table and the relocation list come after them in the file
and move by the difference in size.
"""
import struct

BASE = 0x023B0000
WIDTH, HEIGHT = 32, 24
DARK, WHITE, BOX, SHADOW = 0x294A, 0x7FFF, 0x18C6, 0x1CE7
PARCHMENT = 0x2638, 0x2639, 0x2659
NOP = 0xE1A00000
# Tiles 0-118 are the original's shared art, 128-137 its level labels. 320 is the first map.
FREE_TILES = [*range(119, 128), *range(138, 320)]
LINE_TILES = 104    # Three tiles, the line between two orders
SIZE_LIMIT = 0xB000    # What the loader allocates and accepts

# Rows of pixels from the top: dark, white, colour, box, colour, white, dark. With five and six,
# cards share the dark line between them. That leaves a row under the MP bar, like the original's.
SMALL_FRAME = ((1, 2, 3, 29, 2, 2, 1), (1, 1, 2, 25, 2, 1, 0), (1, 1, 1, 23, 1, 1, 0))
BIG_FRAME = ((1, 2, 3, 60, 3, 2, 1), (1, 2, 3, 52, 3, 2, 0), (1, 1, 1, 46, 1, 1, 0))
FIRST = 32, 31, 23    # Where the first card starts when it's nobody's turn

# Where the game draws over a card, in rows from its top, for one to four members, five and six.
# The addresses are the instructions (add or sub) or numbers in overlay 0 that hold the row. The
# first column is the original game's.
SMALL_ROWS = {
    "name": ((8, 3, 1), 0x021705FC, 0x02170610),
    "level": ((22, 15, 12), 0x021740B8, 0x021740D0, 0x0217411C),    # And the icon next to it
    "hp": ((1, -2, -3), 0x02173E60),
    "hp bar": ((13, 9, 10), 0x021833DC),
    "mp": ((15, 10, 8), 0x02173E6C),
    "mp bar": ((27, 21, 21), 0x021833E4),
    "only order": ((15, 11, 9), 0x02170678, 0x02170688, 0x021810DC),
    "first order": ((8, 4, 2), 0x02170698, 0x021706A8),
    "second order": ((23, 15, 13), 0x02180F9C),
}
BIG_ROWS = {
    "name": ((11, 5, 1), 0x021705A0, 0x021705B0),
    "level": ((22, 17, 12), 0x02173D9C, 0x02173DB4, 0x02173E00),
    "hp": ((28, 22, 16), 0x02173B78),
    "hp bar": ((40, 34, 28), 0x021833CC),
    "mp": ((44, 37, 29), 0x02173B80),
    "mp bar": ((56, 49, 41), 0x021833D4),
}

LABELS = {
    1: {"HP": ("#..#.###", "#..#.#..#", "####.#..#", "#..#.###", "#..#.#", "#..#.#"),
        "MP": ("#...#.###", "##.##.#..#", "#.#.#.#..#", "#.#.#.###", "#...#.#", "#...#.#"),
        "level": ("....#", "....#", "....#....#.#", "....#....#.#", "....#.....#", ".....###..#")},
    2: {"HP": ("###..#..#", "#..#.#..#", "#..#.#..#", "###...##", "#.....##", "#.....##"),
        "MP": ("###..#...#", "#..#.##.##", "#..#.#.#.#", "###..#.#.#", "#....#...#", "#....#...#"),
        "level": ("#..#.#", "##.#", "##.#.#.#.#", "#.##.#.#.#", "#.##.#..#", "#..#.#..#..#")},
}

# The HP and MP digits are sprites with a grey outline. With five and six, the bottom of it is on
# the first row of the bar, which showed wherever the bar was empty. This runs in place of the call
# that draws a number on a small card. It uses copies of the ten digits without that row, 0x180
# tiles further on, where battles leave the sprite memory empty. The big card keeps the originals.
DIGITS_AT, DIGITS_OLD = 0x02173F00, 0xEB003497
DIGITS = """
    adr r12, saved
    stm r12, {r2, lr}
    push {r0-r3}
    mov r0, #0x06600000
    add r0, r0, #0x500    // The original digits, 128 bytes each
    add r1, r0, #0xC000
    ldr r2, [r0, #0x28]
    ldr r3, [r1, #0x28]
    cmp r2, r3
    beq copied
    mov r2, #0x500
copy:
    sub r2, r2, #4
    and r3, r2, #0x7C
    cmp r3, #0x3C    // The last row
    ldrne r3, [r0, r2]
    moveq r3, #0
    str r3, [r1, r2]
    cmp r2, #0
    bne copy
copied:
    ldr r2, [sp, #8]
    mov r12, #0x180
    bl move
    pop {r0-r3}
    ldr r12, draw
    blx r12
    adr r12, saved
    ldm r12, {r2, lr}
    mov r12, #0x180
    rsb r12, r12, #0
move:    // Adds r12 to the tile number of ten digits
    mov r3, #10
next:
    ldr r1, [r2, #4]
    ldrh r0, [r1, #4]
    add r0, r0, r12
    strh r0, [r1, #4]
    add r2, r2, #40
    subs r3, r3, #1
    bne next
    bx lr
draw: .word 0x02181164
saved: .word 0, 0
"""

# With one vocation the level label starts in column 35 and its number in 44, like in the original.
# With two there's a second icon up to column 41, so both move right. In French the dot of "Niv."
# is a pixel closer, to keep the number away from the border. Five and six members always use this.
LEVEL_AT = {1: (40, 47), 2: (43, 48)}
LEVEL_WIDE = {1: LABELS[1]["level"], 2: (*LABELS[2]["level"][:5], "#..#.#..#.#")}
LEVEL_TILES = 318    # Two tiles, columns 40 to 55

# For up to four members it depends on the character, so three places in the file go to this code.
# - ICONS_HOOK, before the two icons are drawn on a card: on the small ones they go up a row, away
#   from the border.
# - MAP_HOOK, the end of the function that unpacks a map (it only runs when the map changes): the
#   label is two tiles, so for two vocations they come out and our own go next to them.
# - LEVEL_HOOK, the instruction that sets the number's column.
LEVEL_HOOK, ICONS_HOOK, MAP_HOOK = (0x314, 0xE3A02031), (0x6E8, 0xEA000000), (0x1FB4, 0xE8BD907E)
LEVEL = """
    b icons
    b labels
    push {{r0, r1, r3, lr}}
    mov r4, r2
    bl member
    movlo r4, #{number}
    mov r2, r4
    pop {{r0, r1, r3, lr}}
    b {level_back}
icons:
    bl two
    bhs drawn
    ldr r2, [r1, #0x14]
    cmp r2, #0x10000    // The big card has them further left
    ldrhs r2, [r1, #0x18]
    subhs r2, r2, #0x1000
    strhs r2, [r1, #0x18]
drawn:
    b {icons_back}
labels:
    push {{r0}}
    sub r4, r1, #0x600    // The map, with the order of the cards right before it
    mov r5, #{last}
card:
    sub r0, r4, #8
    ldrb r0, [r0, r5]
    ldr r6, cards
    add r6, r6, r0, lsl #10
    add r6, r6, r0, lsl #6
    add r6, r6, r0, lsl #3
    ldrb r1, [r6, #0x4C]
    bl member
    bhs next
    ldr r0, [r6, #0x48]
    add r0, r0, #24
    lsr r0, r0, #3
    add r0, r4, r0, lsl #6
    ldrh r1, [r0, #6]    // Nothing but the box
    strh r1, [r0, #8]
    ldr r1, tiles
    strh r1, [r0, #10]
    add r1, r1, #1
    strh r1, [r0, #12]
next:
    subs r5, r5, #1
    bpl card
    pop {{r0}}
    pop {{r1-r6, r12, pc}}
member:    // Does the character with the ID in r1 have two vocations? The carry flag is clear if so
    push {{r1, lr}}
    ldr r12, party
    blx r12
    ldr r1, [sp]
    ldr r12, find
    blx r12
    pop {{r1, lr}}
two:    // The same for the actor in r0
    cmp r0, #0
    ldrne r2, [r0, #0x150]
    cmpne r2, #0
    beq one
    ldr r3, [r2, #0x950]
    ldrb r2, [r2, #0x193]
    sub r3, r3, #1
    sub r2, r2, #0xD1
    cmp r2, r3
    bxeq lr
    cmp r3, #12
    bxhs lr
    cmp r2, #12
    bx lr
one:
    cmp r0, r0
    bx lr
party: .word 0x0200F398
find: .word 0x0200FE00
cards: .word 0x023D7000
tiles: .word {tiles}
"""


def _word(data, address):
    return struct.unpack_from("<I", data, address - BASE)[0]


def _art(data):
    """Addresses of the row numbers, rows, palette, tiles and patch table, read from the code
    that loads them."""
    def literal(at):
        return _word(data, at + 8 + (_word(data, at) & 0xFFF))

    init, table, cleanup = _word(data, BASE + 16), _word(data, BASE + 20), _word(data, BASE + 52)
    draw = data.index(bytes.fromhex("7e502de9"), cleanup - BASE) + BASE
    palette = tiles = None
    for at in range(init, cleanup, 4):
        word = _word(data, at)
        if word & 0x0F7F0000 == 0x051F0000 and literal(at) == 0x050004C0:    # BG palette 6
            palette = literal(at - 4)
        if word & 0x0F7FF000 == 0x051F5000 and palette and not tiles and at > init + 0x100:
            tiles = literal(at)
    return literal(draw + 0x18), literal(draw + 0x30), palette, tiles, table


def _box(card, left, right, rows, colour, outline=BOX):
    """A box with rounded corners. right is the last column."""
    for y in rows:
        edge = y in (rows[0], rows[-1])
        card[y][left:right + 1] = [outline] + [outline if edge else BOX] * (right - left - 1) + [outline]
        if edge:
            card[y][left] = card[y][right] = colour


def _write(card, left, top, lines, shadow):
    for y, line in enumerate(lines, top):
        for x, dot in enumerate(line, left):
            if dot == "#":
                card[y][x] = WHITE
                if shadow and line[x - left + 1:x - left + 2] != "#":
                    card[y][x + 1] = SHADOW


def _card(size, big, colour, language):
    """A card as rows of 256 pixels, None where it's transparent."""
    labels = LABELS[language]
    level_at, level = (LEVEL_AT[language][0], LEVEL_WIDE[language]) if size else (35, labels["level"])
    frame = (BIG_FRAME if big else SMALL_FRAME)[size]
    rows = {name: values[size] for name, (values, *_) in (BIG_ROWS if big else SMALL_ROWS).items()}
    left, right = (0, 255) if big else (8, 247)
    height, last = sum(frame), sum(frame[:6]) - 1    # last is the last white row
    ring = range(sum(frame[:2]), sum(frame[:5]))    # Rows with colour
    box = range(sum(frame[:3]), sum(frame[:4]))
    card = []
    for y in range(height):
        line = [None] * 256
        line[left:right + 1] = [DARK] * (right - left + 1)
        if 1 <= y <= last:
            cut = 2 if y in (1, last) else 1    # Rounded corners
            line[left + cut:right + 1 - cut] = [WHITE] * (right + 1 - left - 2 * cut)
        if y in ring:
            cut = 4 if y in (ring[0], ring[-1]) else 3
            line[left + cut:right + 1 - cut] = [colour] * (right + 1 - left - 2 * cut)
        card.append(line)

    # The small cards of five and six are so tight that the label ends a row above the number
    label = 9 if big or size == 0 else 8
    if big:
        _box(card, 6, 68, box, colour)
        bar = ((0x41AD, 0x14A8), (0x2529, 0x14A8), (0x2529, 0x14A8), (SHADOW, SHADOW))
        numbers, bar_left, bar_right, bar_offset = 12, 12, 62, 4
    else:
        _box(card, 14, 65, box, colour)
        _box(card, 69, 116, box, colour)
        _box(card, 120, 239, box, colour, WHITE)
        bar = ((0x41AD, 0x14A8), (0x396B, 0x14A8), (0x314A, 0x314A))[1 if size == 2 else 0:]
        numbers, bar_left, bar_right, bar_offset = 71, 71, 115, 2 if size == 2 else 4
    for name in ("HP", "MP"):
        _write(card, numbers, rows[name.lower()] + label, labels[name], True)
        top = rows[name.lower() + " bar"] + bar_offset
        for y, (end, middle) in enumerate(bar, top):
            card[y][bar_left:bar_right + 1] = [end] + [middle] * (bar_right - bar_left - 1) + [end]
    _write(card, level_at, rows["level"] + 3, level, False)
    return card


def _pictures(party, size, language):
    """One 256x192 picture per layout, the last one with nobody's turn. ("row", n) is the colour
    of the n-th character."""
    for big in range(party + 1):
        picture = [[None] * 256 for _ in range(FIRST[size] if big == party else 0)]
        for row in range(party):
            card = _card(size, row == big, ("row", row), language)
            if size and row == big + 1:    # Under the big card, which is wider
                card[0] = [DARK] * 256
            picture += card
        if size:
            picture.append([DARK] * 256 if big == party - 1 else [None] * 8 + [DARK] * 240 + [None] * 8)
        assert len(picture) <= 192
        yield picture + [[None] * 256 for _ in range(192 - len(picture))]


def _parchment(pac):
    """The original's background: map, tiles and the last bank of its palette."""
    at = pac.index(b"bg_bt.bnsc") + 0x60
    entries = struct.unpack_from(f"<{WIDTH * HEIGHT}H", pac, at)
    tiles = pac[pac.index(b"bg_bt.bncg") + 0x60:]
    colours = struct.unpack_from("<16H", pac, pac.index(b"bg_bt.bncl") + 0x5C + 15 * 32)

    def pixels(entry):
        tile = tiles[(entry & 1023) * 32:]
        flip = (7 if entry & 1024 else 0) + (56 if entry & 2048 else 0)
        return [colours[tile[(i ^ flip) // 2] >> 4 * ((i ^ flip) % 2) & 15] for i in range(64)]

    return entries, pixels


def _encode(pictures, colours, parchment):
    """Palettes 6-11 hold a row's own colour at 9 and the next row's at 14. Parts of 12 and 13 get
    those too, but nothing uses them anymore, so the parchment above the first card goes in 12."""
    slots = (1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13)
    background, pixels_under = parchment

    def flipped(tile, across, down):
        lines = [tile[y:y + 8] for y in range(0, 64, 8)][::-1 if down else 1]
        return tuple(v for line in lines for v in line[::-1 if across else 1])

    seen, tiles, free, result, above = {}, [], iter(FREE_TILES), [], [None]
    for picture in pictures:
        entries = []
        for position in range(WIDTH * HEIGHT):
            left, top = position % WIDTH * 8, position // WIDTH * 8
            pixels = [p for line in picture[top:top + 8] for p in line[left:left + 8]]
            if pixels.count(None) == 64:
                entries.append(background[position])
                continue
            if None in pixels:
                under = pixels_under(background[position])
                pixels = [q if p is None else p for p, q in zip(pixels, under)]
            rows = sorted({p[1] for p in pixels if isinstance(p, tuple)})
            row = rows[0] if rows else 0
            bank = 6 + row
            value = {("row", row): 9, ("row", row + 1): 14}
            value.update((colours[16 * row + i], i) for i in slots)
            if not rows and not value.keys() >= set(pixels):
                bank = 12
                above += sorted(set(pixels) - set(above))
                value = {p: i for i, p in enumerate(above)}
            tile = tuple(value[p] for p in pixels)
            if tile not in seen:
                number = next(free)
                tiles.append((number, tile))
                for across, down in ((0, 0), (1, 0), (0, 1), (1, 1)):
                    seen.setdefault(flipped(tile, across, down), number | across << 10 | down << 11)
            entries.append(bank << 12 | seen[tile])
        result.append(entries)
    assert len(above) <= 10
    colours[16 * 6 + 1:16 * 6 + len(above)] = above[1:]
    return result, tiles


def _line_tiles(colours):
    """The original's line between two orders. Its white is the next row's colour in our palettes."""
    box, white = colours.index(BOX), colours.index(WHITE)
    side = [white] + [box] * 7
    tiles = [side * 4 + [white] * 8 + side * 3,
             [box] * 32 + [white] * 8 + [box] * 24,
             [box] * 32 + [white] * 8 + [box] * 24]
    for x, y in ((2, 5), (3, 5), (4, 5), (5, 5), (3, 6), (4, 6)):    # The arrow under it
        tiles[2][8 * y + x] = white
    return [(LINE_TILES + i, tuple(tile)) for i, tile in enumerate(tiles)]


def _level_tiles(colours, language):
    """The label's place for two vocations. It's on rows 1 to 6 of its tiles."""
    card = [[BOX] * 16 for _ in range(8)]
    _write(card, LEVEL_AT[language][0] - 40, 1, LEVEL_WIDE[language], False)
    return [(LEVEL_TILES + i, tuple(colours.index(p) for line in card for p in line[8 * i:8 * i + 8]))
            for i in range(2)]


def _pack(maps, tiles, colours):
    rows, numbers = [], bytearray()
    for entries in maps:
        for at in range(0, WIDTH * HEIGHT, WIDTH):
            row = entries[at:at + WIDTH]
            if row not in rows:
                rows.append(row)
            numbers.append(rows.index(row))
    offsets, runs = [], b""
    for row in rows:
        offsets.append(2 * len(rows) + len(runs))
        at = 0
        while at < WIDTH:
            count = 1
            while at + count < WIDTH and row[at + count] == row[at]:
                count += 1
            runs += struct.pack("<HH", count, row[at])
            at += count
    packed = struct.pack(f"<{len(rows)}H", *offsets) + runs
    packed += bytes(-len(packed) % 4)
    art = struct.pack("<I", len(tiles))
    for number, tile in tiles:
        art += struct.pack("<I", number) + bytes(a | b << 4 for a, b in zip(tile[::2], tile[1::2]))
    return bytes(numbers), packed, struct.pack("<128H", *colours) + art


def _code(out, size, language):
    """The code in the file that lays the cards out."""
    def change(at, old, new):
        assert _word(out, BASE + at) == old, hex(at)
        struct.pack_into("<I", out, at, new)

    small, big = sum(SMALL_FRAME[size]), sum(BIG_FRAME[size])
    change(0x4CC, 0xE3A08018, 0xE3A08000 | FIRST[size])
    change(0x518, 0x12888034, 0x12888000 | big)
    change(0x51C, 0x0288801C, 0x02888000 | small)
    if size:    # Status icons start at tile row (top + 9) / 8, it was top / 8 + 1
        icons = out.index(struct.pack("<II", 0xE1A091A9, 0xE2899001))
        change(icons, 0xE1A091A9, 0xE2899009)
        change(icons + 4, 0xE2899001, 0xE1A091A9)
    # How tall the bars of small cards are. This used to be 0xAAA, which left out their light row.
    change(0x564, 0xAAA, 0x800 if size == 2 else 0x1000)
    if size:
        change(*LEVEL_HOOK, 0xE3A02000 | LEVEL_AT[language][1])
    if size == 2:
        return
    change(0x5B8, 0x0A000015, 0xEA000015)    # The menu's window starts on a tile, no need to shift it
    badge = out.index(struct.pack("<I", 0xE289C004))    # SL, in the menu's last row
    change(badge, 0xE289C004, 0xE289C000 | (6 if size == 0 else 5))
    if size == 0:    # The menu's own height
        for at, old in ((0x568, 0xE3A00005), (0x56C, 0xE1C40AB2), (0x57C, 0xE3A0000A),
                        (0x580, 0xE1C40ABA), (0x584, 0xE3A00005), (0x588, 0xE1C40AB2)):
            change(at, old, NOP)


def _patches(out, table, size):
    """The file's own patch table: overlay, address, the original's word and the new one."""
    rows = {}
    for values, *addresses in (*SMALL_ROWS.values(), *BIG_ROWS.values()):
        rows.update(dict.fromkeys(addresses, values[size]))
    for i in range(_word(out, table)):
        at = table - BASE + 4 + 16 * i
        overlay, address, old, new = struct.unpack_from("<4I", out, at)
        if overlay == 0 and address in rows:
            row = rows.pop(address)
            if new >> 24 == 0xE2:
                new = new & 0xFF1FF000 | (0x00800000 if row >= 0 else 0x00400000) | abs(row)
            else:
                assert new < 72
                new = row
            assert size or new == old, hex(address)
        elif overlay == 0 and address == 0x021772B8 and size == 0:    # The menu's first line
            new = old
        elif overlay == 0 and address == 0x0218109C and size == 0:
            # This one takes the line between two orders out. It's back, in one of our palettes.
            address, old, new = 0x02181068, 0xE2811002, 0xE3A01006
        struct.pack_into("<4I", out, at, overlay, address, old, new)
    assert not rows


def _add_patch(out, table, address, old, new, branch=True):
    """One more row for overlay 0 in the patch table. If new is a branch into the file, it goes in
    the relocation list too. That list comes right after the table, with a 16-byte end marker."""
    list_at, count, length = struct.unpack_from("<III", out, 40)
    patches, end = _word(out, table), list_at + 4 * count
    assert table - BASE + 4 + 16 * patches == list_at == _word(out, BASE + 8)
    assert out[end:] == b"P6-BUNDLE-END!!\0" and len(out) == length
    out[end:end] = struct.pack("<I", 2 << 30 | list_at + 12) if branch else b""
    out[list_at:list_at] = struct.pack("<3I", 0, address, old) + new
    struct.pack_into("<I", out, table - BASE, patches + 1)
    struct.pack_into("<I", out, 8, list_at + 16)
    struct.pack_into("<III", out, 40, list_at + 16, count + branch, length + 16 + 4 * branch)


def redraw(data, party, pac, asm):
    """data is a water/btl*.bin, pac the original's data/ani/bg_btl3.pac. asm(source, address)
    assembles ARM code."""
    size, language = max(party - 4, 0), _word(data, BASE + 36)
    numbers, rows, palette, tiles, table = _art(data)
    colours = list(struct.unpack_from("<128H", data, palette - BASE))
    for bank in range(6):    # Free until now. Six members have cards that end inside a tile.
        colours[16 * bank + 6:16 * bank + 9] = PARCHMENT
    maps, art = _encode(_pictures(party, size, language), colours, _parchment(pac))
    if size == 0:
        assert max(number for number, _ in art) < LEVEL_TILES
        art += _line_tiles(colours) + _level_tiles(colours, language)
    new_numbers, new_rows, new_art = _pack(maps, art, colours)
    assert len(new_numbers) == rows - numbers
    new_palette = rows + len(new_rows)
    code = new_palette + len(new_art)
    if size:
        new_art += asm(DIGITS, code)
    else:
        new_art += asm(LEVEL.format(
            number=LEVEL_AT[language][1], tiles=6 << 12 | LEVEL_TILES, last=party - 1,
            level_back=BASE + LEVEL_HOOK[0] + 4, icons_back=BASE + ICONS_HOOK[0] + 8), code)
    shift = new_palette + len(new_art) - table
    moved = {palette: new_palette, tiles: new_palette + 256}

    out = bytearray(data)
    list_at, count, length = struct.unpack_from("<III", data, 40)
    for i, entry in enumerate(struct.unpack_from(f"<{count}I", data, list_at)):
        at = entry & 0x3FFFFFFF
        if entry >> 30 == 0:    # Pointer into the file
            word = struct.unpack_from("<I", data, at)[0]
            assert word in moved or not rows < word < table, hex(word)
            struct.pack_into("<I", out, at, moved.get(word, word + shift if word >= table else word))
        if at >= table - BASE:
            struct.pack_into("<I", out, list_at + 4 * i, entry + shift)
    _code(out, size, language)
    if size == 0:
        for i, (at, old) in enumerate((ICONS_HOOK, MAP_HOOK, LEVEL_HOOK)):
            assert _word(out, BASE + at) == old
            out[at:at + 4] = asm(f"b {code + 4 * i}", BASE + at)
    _patches(out, table, size)
    out[numbers - BASE:rows - BASE] = new_numbers
    out[rows - BASE:table - BASE] = new_rows + new_art
    struct.pack_into("<I", out, 8, struct.unpack_from("<I", data, 8)[0] + shift)
    struct.pack_into("<III", out, 40, list_at + shift, count, length + shift)
    assert len(out) == length + shift
    if size:
        _add_patch(out, table + shift, DIGITS_AT, DIGITS_OLD, asm(f"bl {code}", DIGITS_AT))
    assert len(out) <= SIZE_LIMIT
    return bytes(out)


def equipment_list(data, asm):
    """Build 148: the list behind Misc., Equipment with five members. The game makes a window taller
    if its text needs it, and if the text is centred, like in the list behind Tactics, it also
    leaves room for the border. This list isn't centred, and five names just fit in eight rows of
    tiles, so the last one was on the border. Centred, the game gives it nine."""
    out = bytearray(data)
    _add_patch(out, _word(out, BASE + 20), 0x02177CA8, 0xE1A03002, asm("mov r3,#1", 0x02177CA8), False)
    assert len(out) <= SIZE_LIMIT
    return bytes(out)
