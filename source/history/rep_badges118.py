# Historical Water’s Edition patch source. See README.md in this directory.
"""Generate 12 distinct 16x16 4bpp RPG reputation badges (using native Bank 0 DQ9 UI inks)
plus crisp 6px pixel font & preview sheets (both 4x badge sheet + 1x native mockup over misc_prof.png).

Native Bank 0 palette (no palette writes!):
  '.' (0) = transparent (preserve dark window background)
  '1' (1) = #000000 black outline
  '2' (2) = #404040 dark charcoal / deep metallic shade
  '3' (3) = #787878 steel / mid gray
  '5' (5) = #50c018 emerald green
  '6' (6) = #a0a0a0 silver
  '7' (7) = #58c0f8 sapphire / sky blue
  '8' (8) = #d0d0d0 bright platinum / light silver
  '9' (9) = #f80000 ruby crimson
  'B' (B) = #f87030 bronze / warm amber / gold shadow
  'C' (C) = #8808c0 royal amethyst purple
  'D' (D) = #f8c000 bright golden yellow
  'E' (E) = #202020 soft shadow
  'F' (F) = #f8f8f8 pure white specular highlight
"""
from pathlib import Path

BANK0_RGB = {
    0x0: (0x00, 0x00, 0x00),
    0x1: (0x00, 0x00, 0x00),
    0x2: (0x40, 0x40, 0x40),
    0x3: (0x78, 0x78, 0x78),
    0x4: (0x80, 0x80, 0x80),
    0x5: (0x50, 0xC0, 0x18),
    0x6: (0xA0, 0xA0, 0xA0),
    0x7: (0x58, 0xC0, 0xF8),
    0x8: (0xD0, 0xD0, 0xD0),
    0x9: (0xF8, 0x00, 0x00),
    0xA: (0xF8, 0xF8, 0xF8),
    0xB: (0xF8, 0x70, 0x30),
    0xC: (0x88, 0x08, 0xC0),
    0xD: (0xF8, 0xC0, 0x00),
    0xE: (0x20, 0x20, 0x20),
    0xF: (0xF8, 0xF8, 0xF8),
}

CHAR_TO_INK = {
    '.': 0x0, '1': 0x1, '2': 0x2, '3': 0x3, '4': 0x4, '5': 0x5,
    '6': 0x6, '7': 0x7, '8': 0x8, '9': 0x9, 'A': 0xA, 'B': 0xB,
    'C': 0xC, 'D': 0xD, 'E': 0xE, 'F': 0xF,
}

# 12 distinct handcrafted 16x16 RPG badges, one per Reputation Level (Lv.1 .. Lv.12 MAX)
BADGE_ART = [
    # Lv.1 (0..104): Iron Buckler — humble adventurer's steel shield with rivets
    ("Lv.1 Fer / Iron", [
        "................",
        "....11111111....",
        "...1888666331...",
        "..18F633332231..",
        "..186336863221..",
        "..16336FF83321..",
        "..163386633221..",
        "..163333332221..",
        "..133322222221..",
        "...1332222221...",
        "...1322222221...",
        "....13222221....",
        ".....132221.....",
        "......1321......",
        ".......11.......",
        "................",
    ]),
    # Lv.2 (105..194): Bronze Medal — warm ribbon + bronze medallion with golden star
    ("Lv.2 Bronze", [
        "....11111111....",
        "...199B99B991...",
        "....199BB991....",
        ".....11DD11.....",
        "...11BBBBBB11...",
        "..1BDDDDDDDDB1..",
        "..1BDDBFFBDDB1..",
        ".1BDDDFFFFDDDB1.",
        ".1BDDDDFFDDDDB1.",
        ".1BDDDFFFFDDDB1.",
        "..1BDDDBBDDDB1..",
        "..1BBDDDDDDBB1..",
        "...11BBBBBB11...",
        ".....111111.....",
        "................",
        "................",
    ]),
    # Lv.3 (195..284): Silver Crest — polished heraldic silver shield with sapphire cross
    ("Lv.3 Argent / Silver", [
        "................",
        "..111111111111..",
        ".1FFFF888866331.",
        ".1F888677663321.",
        ".18866677633221.",
        ".18677777777221.",
        ".18677FFFF77221.",
        ".16666677633221.",
        "..166667763221..",
        "..163367763221..",
        "...1336773221...",
        "....13377221....",
        ".....132221.....",
        "......1321......",
        ".......11.......",
        "................",
    ]),
    # Lv.4 (285..374): Emerald Signet — faceted emerald diamond set in gold
    ("Lv.4 Emeraude / Emerald", [
        ".......11.......",
        "......1DD1......",
        ".....1D55D1.....",
        "....1D5FF5D1....",
        "...1D5F5555D1...",
        "..1D5F555555D1..",
        ".1D5F55FF5555D1.",
        ".1D5555FF5555B1.",
        ".1B5555555555B1.",
        "..1B55555555B1..",
        "...1B555555B1...",
        "....1B5555B1....",
        ".....1B55B1.....",
        "......1BB1......",
        ".......11.......",
        "................",
    ]),
    # Lv.5 (375..449): Sapphire Star — radiant 8-point silver-trimmed sapphire star
    ("Lv.5 Saphir / Sapphire", [
        ".......11.......",
        "......1881......",
        "......1771......",
        "..11..1771..11..",
        "..18117FF71181..",
        "...1777FF7771...",
        ".11177FFFF77111.",
        "1877FFFFFFFF7781",
        "1877FFFFFFFF7781",
        ".11177FFFF77111.",
        "...1777777771...",
        "..181177771181..",
        "..11..1771..11..",
        "......1771......",
        "......1661......",
        ".......11.......",
    ]),
    # Lv.6 (450..499): Golden Innkeeper Shield — royal solid gold kite shield + sapphire gem
    ("Lv.6 Or / Gold Shield", [
        "..111111111111..",
        ".1DDDDFFFFDDDD1.",
        ".1DFFDDDDDDDBB1.",
        ".1DFDD1111DDBB1.",
        ".1DDDD1771DDBB1.",
        ".1DDD17FF71DBB1.",
        ".1DDD177771DBB1.",
        ".1DDDD1771DDBB1.",
        "..1DDD1111DBB1..",
        "..1DDDDDDDDBB1..",
        "...1DDDDDDBB1...",
        "....1DDDDBB1....",
        ".....1DDBB1.....",
        "......1BB1......",
        ".......11.......",
        "................",
    ]),
    # Lv.7 (500..749): Amethyst Crest — imperial royal purple shield with golden wings & white star
    ("Lv.7 Amethyste / Amethyst", [
        "......1111......",
        ".....1DDDD1.....",
        "..111DCCCCD111..",
        ".1DD1CCCCCC1DD1.",
        ".1DF1CCFFCC1FD1.",
        ".1DB1CFFFFC1BD1.",
        "..111CCFFCC111..",
        "...1DCCCCCCB1...",
        "...1DCCCCCCB1...",
        "....1DCCCCB1....",
        "....1BCCCCB1....",
        ".....1BCCB1.....",
        "......1BB1......",
        ".......11.......",
        "................",
        "................",
    ]),
    # Lv.8 (750..999): Ruby Flame Crest — fiery crimson shield framed in gold
    ("Lv.8 Rubis / Ruby", [
        ".......11.......",
        "......1DD1......",
        "..11.1D99D1.11..",
        ".1DD1D9999D1DD1.",
        ".1DFD99FF99DFD1.",
        ".1DD99FFFF99DB1.",
        ".1DD99F99F99DB1.",
        ".1DB99999999BB1.",
        "..1B99999999B1..",
        "..1BB999999BB1..",
        "...1BB9999BB1...",
        "....1BB99BB1....",
        ".....1BBBB1.....",
        "......1BB1......",
        ".......11.......",
        "................",
    ]),
    # Lv.9 (1000..1499): Platinum Diadem — radiant platinum circlet with 3 jewels (sapphire, ruby, emerald)
    ("Lv.9 Platine / Platinum", [
        ".......11.......",
        "......1FF1......",
        ".11...1881...11.",
        "1FF1..1881..1FF1",
        "1881.18FF81.1881",
        "1881188998811881",
        ".188889FF988881.",
        ".18778899885581.",
        ".16776888865561.",
        ".16666666666661.",
        "..188888888881..",
        "..1DDDDDDDDDD1..",
        "..1BBBBBBBBBB1..",
        "...1111111111...",
        "................",
        "................",
    ]),
    # Lv.10 (1500..1999): Royal Gold Crown — 3-peak king's gold crown with ruby & sapphire jewels
    ("Lv.10 Couronne / Gold Crown", [
        ".......11.......",
        "......1FF1......",
        ".11...1DD1...11.",
        "1DD1..1DD1..1DD1",
        "1FD1.1DFFD1.1DF1",
        "1DD11DD99DD11DD1",
        ".1DDDD9FF9DDDD1.",
        ".1D77DD99DD77D1.",
        ".1D77DDDDDD77B1.",
        ".1BDDDDDDDDDDB1.",
        ".1BBBBBBBBBBBB1.",
        "..199999999991..",
        "..1DDDDDDDDDD1..",
        "..111111111111..",
        "................",
        "................",
    ]),
    # Lv.11 (2000..2999): Celestrian Wings — angelic white-and-sapphire wings around golden sun
    ("Lv.11 Ailes / Celestrian", [
        ".....111111.....",
        "....1FFFFFF1....",
        ".11..111111..11.",
        "1FF1........1FF1",
        "1F7F1.1111.1F7F1",
        "1F77F1DDDD1F77F1",
        ".1F771DFFD177F1.",
        ".18771DFFD17781.",
        "..1871DBBD1781..",
        "..18811BB11881..",
        "...1871DD1781...",
        "....111DD111....",
        "......1BB1......",
        ".......11.......",
        "................",
        "................",
    ]),
    # Lv.12 (3000+ MAX): Supreme Halo Crown — winged royal gold crown under a radiant Celestrian halo!
    ("Lv.12 MAX Supreme", [
        "....11111111....",
        "...1FFFFFFFF1...",
        "....11111111....",
        "11....1FF1....11",
        "1F1..1DDDD1..1F1",
        "1F711DD99DD117F1",
        "1F71DD9FF9DD17F1",
        ".171D7D99D7D171.",
        ".181D7DDDD7D181.",
        "..11DDDDDDDD11..",
        "..1D99999999D1..",
        "..1DDDDDDDDDD1..",
        "..1BBBBBBBBBB1..",
        "...1111111111...",
        "................",
        "................",
    ]),
]

assert len(BADGE_ART) == 12
for name, rows in BADGE_ART:
    assert len(rows) == 16 and all(len(r) == 16 for r in rows), name


def pack_badge_bytes(rows):
    """Pack 16x16 badge into 128 bytes (4bpp row-major, 8 bytes/row, low nibble = even x)."""
    out = bytearray(128)
    for y, row in enumerate(rows):
        for x in range(0, 16, 2):
            lo = CHAR_TO_INK[row[x]]
            hi = CHAR_TO_INK[row[x + 1]]
            out[y * 8 + (x >> 1)] = lo | (hi << 4)
    return bytes(out)


def write_header(dst_path):
    lines = [
        '/* Auto-generated by rep_badges118.py - 12 distinct 16x16 4bpp Reputation Badges (Bank 0 inks). */',
        'static const unsigned char rep_badges_118[12][128] = {',
    ]
    for idx, (name, rows) in enumerate(BADGE_ART):
        b = pack_badge_bytes(rows)
        hexes = ','.join(f'0x{v:02x}' for v in b)
        lines.append(f'  /* Lv.{idx+1:2d}: {name} */')
        lines.append(f'  {{{hexes}}},')
    lines.append('};')
    Path(dst_path).write_text('\n'.join(lines) + '\n', encoding='ascii')
