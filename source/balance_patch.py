"""The numbers of the "DQ9 Balance Update Patch" 2.2 by Einlanzer0, read from the patched game and compared with
the original. The patch is made for the North American game, but these tables are the same in the European one.
It only changed the English move table. Here the numbers count for all five languages."""

# Vocations by number: 1 Warrior, 2 Priest, 3 Mage, 4 Martial Artist, 5 Thief, 6 Minstrel, 7 Gladiator, 8 Armamentalist,
# 9 Paladin, 10 Sage, 11 Luminary, 12 Ranger
STATS = "exp strength resilience agility deftness charm might mending hp mp points".split()

# Natural stats: the value at level 1, then how much each level adds, up to 99. 0 to 9, a is 10, b is 11 and so on.
# Two values in the patch are typing mistakes, see LEFT_OUT.
GROWTH = {
    1: {
        "strength": (16, "43434343433434343433434343434334343434334343434334343434343343434343343434343433434343433434343433"),
        "resilience": (14, "33333333333323333333333323333333333323333333333323333333333332333333333332333333333332333333333332"),
        "agility": (4, "11111111111111111111111101111111111111111111111101111111111111111111111110111111111111111111111110"),
        "mp": (4, "11111111111111110111111111111111011111111111111101111111111111111011111111111111101111111111111110"),
    },
    2: {
        "strength": (8, "22222221222222212222221222222212222221222222212222221222222212222221222222212222221222222212222221"),
        "resilience": (8, "22212212212221221221221222122122122122212212212212221221221222122122122122212212212212221221221221"),
        "mending": (23, "45555554555555545555555455555554555555545555555455555545555555455555554555555545555555455555554555"),
        "mp": (15, "44343434434343443434344343434434343443434344343434434343443434344343434434343443434344343434434343"),
    },
    3: {
        "strength": (7, "22121212121212121212121221212121212121212121212121212121221212121212121212212121212121212121212121"),
        "resilience": (7, "21212121212121212121212112121212121212121212121211212121212121212121212121121212121212121212121211"),
        "agility": (17, "44434434443443444344344434434443443444344344434434443443444344344434434443443444344344434434443443"),
        "might": (23, "45555554555555545555555455555554555555545555555455555545555555455555554555555545555555455555554555"),
        "mp": (18, "54544544544544544544544545445445445445445445445445454454454454454454454454544544544544544544544544"),
    },
    4: {
        "strength": (16, "43433434334343343433434334343343433434334343343433434334343343433434334343343433434334343343433433"),
        "resilience": (10, "32222222223222222222232222222222322222222223222222222232222222222322222222223222222222232222222222"),
        "mp": (3, "11011011011011011011011011011011011011011011011011011011011011011011011011011011011011011011011010"),
    },
    5: {
        "strength": (11, "33233233232332332332323323323233233233232332332323323323323233233233232332332323323323323233233232"),
        "resilience": (9, "22222222222222222222222212222222222222222222222212222222222222222222222221222222222222222222222221"),
        "deftness": (20, "54545445454454544545445454544545445454454544545445454544545445454454544545454454544545445454454544"),
        "charm": (8, "22122122121221221221212212212122122122121221221212212212212122122122121221221212212212212122122121"),
        "mending": (0, "00000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000000"),
    },
    6: {
        "strength": (10, "32232232232223223223223222322322322322232232232223223223223222322322322322232232232232223223223222"),
        "resilience": (8, "22222222222221222222222222212222222222222122222222222221222222222222212222222222222122222222222221"),
        "deftness": (12, "43343334334333433433343343334334333433433343343334334333433433343343334334333433433343343334334333"),
        "might": (7, "32222322223222223222232222232222322222322223222223222232222322222322223222223222232222232222322222"),
        "mending": (8, "33232323232323232323232332323232323232323232323233232323232323232323232323323232323232323232323232"),
        "mp": (8, "32222222222222222222222232222222222222222222222223222222222222222222222223222222222222222222232222"),
    },
    7: {
        "strength": (26, "44444344443444443444434444434444344444344443444434444434444344444344443444443444434444434444344443"),
        "resilience": (17, "32323232323232323232323232323232323232323232323232323232323232323232323232323232323232323232323232"),
        "agility": (13, "32222232222223222223222222322222322222232222232222223222223222222322222322222232222232222223222222"),
        "mp": (3, "11101101101110110110110111011011011011101101101101110110110111011011011011101101101101110110110110"),
    },
    8: {
        "strength": (19, "33333333333333333333333333333333333333333333333323333333333333333333333333333333333333333333333332"),
        "resilience": (15, "32222222322222223222222232222222322222223222222223222222232222222322222223222222232222222322222222"),
        "deftness": (10, "22121212121212122121212121212121221212121212121212212121212121212212121212121212122121212121212121"),
        "might": (21, "43343334334333433343343333433433433343343334333433433343334333433433433343333434334333343343334333"),
    },
    9: {
        "strength": (19, "43333333333333333333333333333333333333333333333333333333333333333333333333333333333333333333333333"),
        "resilience": (18, "33323323323323323323323323323323323323323323323323332332332332332332332332332332332332332332332332"),
        "deftness": (4, "111101110111011110111011101110111101110114?1110111101110111011101111011101110111011110111011101110"),
        "mending": (10, "32222322223222223222232222232222322222322223222223222232222322222322223222223222232222232223222222"),
    },
    10: {
        "strength": (11, "22212221222122212221222122212221222122212221222122122212221222122212221222122212221222122212221221"),
        "resilience": (11, "22212221222122212221222122212221222122212221222122122212221222122212221222122212221222122212221221"),
        "might": (22, "443443434434434344344343443443434434434344344343443443434434344344343443443434434434?4?34434344343"),
        "mending": (20, "43433433433433433433433434334334334334334334334334343343343343343334343343433433433433433433433433"),
        "hp": (27, "54445444454444544454444544445444544445444454445444454444544454444544445444544445444454445444454444"),
    },
    11: {
        "strength": (9, "22212221221222122212212221222122122212212221222122122212221221222122122212222121222122212212221221"),
        "might": (19, "44344344344344344344344344344344344344344344344344344344344344344344344344344344344344344344344343"),
        "mending": (5, "21211211211211211211211212112112112112112112112112121121121121121121121121211211211211211211211211"),
    },
    12: {
        "strength": (18, "33323332332333233323323332333233233323323332333233233323332332333233233323332332333233323323332332"),
        "resilience": (15, "22222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222222"),
        "mending": (14, "33232323232323232323232323232323232323232323232323323232323232323232323232323232323232323232323232"),
    },
}
# The steps marked with ? go down or jump: vocation, stat, level, the patch's value
JUMPS = {
    (9, "deftness", 44): 37,
    (10, "might", 86): 74,
    (10, "might", 88): 338,
}

# MP, the most damage one hit can do, and who it can be used on (4 for everyone on the same side)
MOVES = {
    11: {"mp": 16},    # Kafrizz
    13: {"mp": 3},    # Zam
    14: {"mp": 8},    # Zammle
    15: {"mp": 18},    # Kazam
    17: {"mp": 18},    # Kacrack
    18: {"mp": 2},    # Woosh
    19: {"mp": 7},    # Swoosh
    20: {"mp": 15},    # Kaswoosh
    23: {"mp": 22},    # Kaboom
    28: {"limit": 9999},    # Magic Burst
    30: {"mp": 3},    # Heal
    31: {"mp": 6},    # Midheal
    32: {"mp": 12},    # Moreheal
    34: {"mp": 18},    # Multiheal
    42: {"mp": 8},    # Kabuff
    43: {"mp": 3},    # Sap
    46: {"mp": 5},    # Acceleratle
    47: {"mp": 2},    # Decelerate
    49: {"mp": 12},    # Oomph
    50: {"mp": 12},    # Blunt
    51: {"mp": 4},    # Fuddle
    55: {"mp": 6},    # Bounce
    57: {"mp": 8},    # Magic Barrier
    60: {"mp": 3},    # Insulate
    63: {"mp": 1, "limit": 1499},    # Dragon Slash
    64: {"mp": 1},    # Metal Slash
    65: {"mp": 3, "limit": 1799},    # Miracle Slash
    66: {"mp": 3, "limit": 999},    # Falcon Slash
    67: {"mp": 14},    # Gigaslash
    68: {"mp": 26},    # Gigagash
    69: {"mp": 1, "limit": 749},    # Mercurial Thrust
    70: {"mp": 1, "limit": 1499},    # Cattle Prod
    71: {"mp": 2, "limit": 499},    # Pressure Pointer
    72: {"mp": 6},    # Thunder Thrust
    73: {"limit": 499},    # Multithrust
    74: {"mp": 24},    # Lightning Storm
    75: {"limit": 999},    # Toxic Dagger
    76: {"mp": 1},    # Fly Swat
    79: {"mp": 3},    # HP Hoover
    80: {"limit": 1499},    # Persecutter
    82: {"mp": 1},    # Beelzefreeze
    83: {"limit": 1999},    # Caduceus
    86: {"mp": 1},    # Lashings of Love
    90: {"mp": 8, "limit": 9691},    # Twin Dragon Lash
    91: {"mp": 14, "limit": 1499},    # Serpent's Bite
    92: {"mp": 1},    # Trip of a Deathtime
    93: {"mp": 1, "limit": 1499},    # Deliverance
    94: {"mp": 3, "limit": 999},    # Party Pooper
    95: {"mp": 4, "limit": 499},    # Crushed Ice
    97: {"limit": 999},    # Propeller Blade
    98: {"mp": 1, "limit": 1499},    # Can Opener
    99: {"mp": 2, "limit": 499},    # Flailing Nails
    100: {"mp": 3, "limit": 749},    # Hardclaw
    101: {"mp": 5, "limit": 999},    # Rake 'n' Break
    102: {"mp": 8, "limit": 2999},    # Hand of God
    105: {"mp": 1, "limit": 1499},    # Water Slaughterer
    107: {"mp": 4, "limit": 499},    # Fan Dango
    108: {"mp": 4},    # Hustle Dance
    109: {"mp": 1, "limit": 999},    # Helm Splitter
    110: {"mp": 1, "limit": 999},    # Poplar Toppler
    111: {"limit": 1349},    # Parallax
    112: {"mp": 6},    # Hatchet Man
    113: {"mp": 3, "limit": 999},    # Axes of Evil
    114: {"mp": 10, "limit": 2999},    # Whopper Chop
    115: {"limit": 999},    # Heart Breaker
    116: {"limit": 999},    # Penny Pincher
    117: {"mp": 2, "limit": 1249},    # Bagsy Last
    118: {"mp": 1, "limit": 1499},    # Monster Masher
    119: {"mp": 13},    # Crackerwhack
    120: {"mp": 19},    # Big Banga
    121: {"limit": 999},    # Crosscutter Throw
    123: {"mp": 1, "limit": 999},    # Ooze Bruiser
    124: {"limit": 999},    # Starburst Throw
    125: {"limit": 299},    # Firebird Throw
    126: {"mp": 2, "limit": 999},    # Metalicker
    127: {"mp": 10, "limit": 2999},    # Gigathrow
    129: {"mp": 1},    # Flutter Disaster
    131: {"limit": 999},    # Rain of Pain
    132: {"mp": 3, "limit": 199},    # Hallowed Arrow
    133: {"mp": 16},    # Shining Shot
    134: {"mp": 3},    # Blockenspiel
    137: {"mp": 6},    # Magic Mirror
    138: {"mp": 10},    # Back Atcha
    140: {"mp": 1, "limit": 1999},    # Stone's Throw
    141: {"mp": 1, "limit": 1999},    # Wind Sickles
    142: {"mp": 3, "limit": 1999},    # Knuckle Sandwich
    143: {"mp": 4},    # Multifists
    144: {"mp": 10, "limit": 1999},    # Boulder Toss
    145: {"mp": 12, "limit": 1999},    # Miracle Moon
    151: {"mp": 4},    # Care Prayer
    155: {"mp": 5},    # Spooky Aura
    156: {"mp": 4},    # Wizard Ward
    157: {"mp": 1},    # Focus Pocus
    187: {"mp": 22},    # Solar Flair
    190: {"mp": 16, "targets": 3},    # Caster Sugar
    200: {"mp": 4},    # Mist Me
    201: {"mp": 12},    # Wolf Whistle
    578: {"mp": 40},    # Kafrizzle
    579: {"mp": 50},    # Kaboomle
    580: {"mp": 48},    # Kacrackle
    581: {"mp": 35},    # Kaswooshle
    582: {"mp": 42},    # Kazammle
    779: {"mp": 30},    # Kafrizzle
    780: {"mp": 35},    # Kacrackle
    781: {"mp": 32},    # Kazammle
    782: {"mp": 32},    # Kaswooshle
    783: {"mp": 40},    # Kaboomle
    784: {"mp": 72},    # Omniheal
}

# Bonuses in the skill trees: what kind and how much. 2 Attack, 3 critical hits, 6 Strength, 7 Resilience, 10 Charm,
# 11 HP, 12 MP, 13 MP absorbed, 15 Magical Mending, 16 Magical Might, 17 critical spells
SKILLS = {
    3: (3, 4),    # Swords, 22 points
    13: (3, 4),    # Spears, 35 points
    27: (3, 6),    # Knives, 22 points
    57: (13, 3),    # Wands, 13 points
    61: (13, 5),    # Wands, 57 points
    70: (3, 4),    # Staves, 13 points
    93: (2, 40),    # Whips, 58 points
    113: (3, 6),    # Claws, 22 points
    125: (3, 4),    # Fans, 22 points
    181: (3, 6),    # Axes, 22 points
    189: (3, 4),    # Hammers, 22 points
    193: (2, 40),    # Hammers, 76 points
    213: (3, 6),    # Bows, 22 points
    247: (2, 40),    # Boomerangs, 76 points
    132: (2, 20),    # Fisticuffs, 7 points
    134: (3, 4),    # Fisticuffs, 18 points
    138: (2, 40),    # Fisticuffs, 60 points
    141: (2, 80),    # Fisticuffs, 100 points
    51: (7, 30),    # Courage (Warrior), 80 points
    52: (11, 50),    # Courage (Warrior), 90 points
    82: (15, 40),    # Faith (Priest), 56 points
    84: (12, 30),    # Faith (Priest), 80 points
    86: (15, 60),    # Faith (Priest), 100 points
    103: (17, 6),    # Spellcraft (Mage), 54 points
    107: (16, 40),    # Spellcraft (Mage), 78 points
    105: (12, 30),    # Spellcraft (Mage), 88 points
    108: (16, 60),    # Spellcraft (Mage), 100 points
    146: (6, 20),    # Focus (Martial Artist), 22 points
    200: (6, 20),    # Guts (Gladiator), 16 points
    236: (7, 20),    # Virtue (Paladin), 42 points
    238: (7, 30),    # Virtue (Paladin), 68 points
    240: (11, 50),    # Virtue (Paladin), 100 points
    225: (10, 20),    # Fource (Armamentalist), 42 points
    261: (12, 80),    # Enlightenment (Sage), 82 points
    268: (12, 20),    # Je Ne Sais Quoi (Luminary), 32 points
}

# Who learns which spell at which level: (level, spell number)
SPELLS = {
    2: [
        (1, 26), (3, 32), (6, 50), (8, 38), (9, 34), (10, 57), (14, 27), (16, 35), (18, 20),
        (22, 33), (27, 28), (33, 21), (36, 30), (41, 58), (45, 29), (48, 36), (53, 22), (65, 31),
    ],
    3: [
        (1, 0), (3, 45), (5, 4), (6, 40), (8, 63), (9, 16), (13, 5), (16, 48), (20, 52),
        (22, 1), (24, 41), (26, 17), (32, 46), (37, 6), (40, 2), (42, 47), (47, 18), (60, 3),
        (62, 7), (70, 24),
    ],
    6: [
        (3, 26), (5, 12), (7, 4), (10, 63), (12, 43), (14, 13), (19, 5), (21, 27), (24, 35),
        (34, 14), (40, 30), (45, 6),
    ],
    8: [
        (12, 40), (5, 50), (13, 16), (15, 55), (28, 51), (29, 17), (39, 41), (50, 46), (50, 18),
    ],
    9: [
        (50, 38), (2, 26), (7, 53), (10, 27), (20, 39), (26, 54), (28, 23), (33, 37),
    ],
    10: [
        (1, 26), (2, 8), (3, 32), (4, 64), (6, 63), (8, 16), (8, 9), (13, 59), (16, 27),
        (20, 35), (24, 30), (27, 17), (30, 39), (33, 28), (38, 54), (42, 10), (45, 36), (48, 18),
        (60, 11), (64, 19),
    ],
    11: [
        (1, 56), (2, 12), (3, 48), (7, 13), (11, 52), (22, 30), (34, 14), (38, 49), (55, 15),
        (68, 31),
    ],
    12: [
        (2, 64), (3, 32), (4, 63), (7, 26), (10, 57), (12, 33), (18, 34), (22, 27), (24, 35),
        (26, 58), (34, 28),
    ],
}

# Enemies by their row in the table: stats, and how much of an element they take or how open they are to an ailment, in percent
MONSTERS = {
    0: {"fire": 150},
    1: {"hp": 531, "attack": 279, "defence": 274, "agility": 281, "fire": 150, "ice": 150, "wind": 150, "blast": 150, "earth": 150, "dark": 150, "light": 150, "weapon": 150, "dazzle": 150, "sleep": 150, "death": 150, "mp_drain": 150, "confusion": 150, "fizzle": 150, "stun": 150, "poison": 150, "paralysis": 150, "blunt": 150, "sap": 150, "decelerate": 150, "magic": 150, "charm": 150},
    2: {"hp": 3, "death": 100, "confusion": 50, "fizzle": 50, "stun": 50, "charm": 15},
    3: {"hp": 54, "mp": 54, "attack": 54, "fire": 255},
    8: {"hp": 255, "mp": 255, "attack": 255, "fire": 255},
    26: {"hp": 5},
    65: {"hp": 1, "charm": 15},
    66: {"death": 100, "confusion": 50, "fizzle": 50, "stun": 50, "charm": 15},
    97: {"defence": 250},
    133: {"attack": 250, "defence": 250},
    167: {"hp": 6, "death": 100, "confusion": 50, "fizzle": 50, "stun": 50, "charm": 15},
    199: {"attack": 1},
    217: {"poison": 15},
    277: {"hp": 5},
    278: {"hp": 6},
    280: {"hp": 3, "death": 100, "confusion": 50, "fizzle": 50, "stun": 50},
    283: {"attack": 63, "defence": 60, "sleep": 25, "charm": 10},
    284: {"attack": 66, "defence": 68, "agility": 60, "ice": 75, "dark": 50, "stun": 0, "charm": 15},
    285: {"attack": 78, "defence": 78, "poison": 15},
    286: {"charm": 10},
    287: {"poison": 15},
    288: {"attack": 130, "defence": 135, "sleep": 25, "charm": 10},
    289: {"attack": 110, "charm": 10},
    290: {"attack": 240, "defence": 198, "sleep": 25},
    291: {"poison": 15, "charm": 10},
    292: {"confusion": 15, "charm": 10},
    293: {"sleep": 25, "charm": 15},
    294: {"charm": 10},
    295: {"poison": 15, "charm": 15},
    296: {"confusion": 15, "charm": 10},
    297: {"sleep": 15, "charm": 10},
    298: {"charm": 10},
    299: {"charm": 10},
    300: {"poison": 15, "charm": 10},
    301: {"charm": 5},
    302: {"charm": 5},
    304: {"poison": 15, "blunt": 15, "charm": 10},
    308: {"poison": 15, "blunt": 15, "charm": 10},
    317: {"charm": 10},
    318: {"poison": 15, "charm": 10},
    319: {"sleep": 25, "charm": 10},
    320: {"confusion": 15, "charm": 10},
    321: {"poison": 15, "charm": 10},
    322: {"sleep": 25, "charm": 15},
    324: {"charm": 10},
    326: {"poison": 15, "charm": 15},
    327: {"confusion": 15, "charm": 10},
    328: {"sleep": 25, "charm": 5},
    329: {"blunt": 50, "charm": 10},
    330: {"attack": 530, "wind": 125, "blunt": 15, "charm": 10},
    331: {"attack": 530, "blast": 123, "confusion": 15, "blunt": 10, "charm": 10},
    332: {"dark": 255, "poison": 15, "blunt": 10, "charm": 10},
    333: {"attack": 580, "fire": 123, "blunt": 10, "charm": 10},
    334: {"attack": 540, "sleep": 25, "blunt": 10, "charm": 10},
    335: {"attack": 610, "earth": 123, "dazzle": 25, "blunt": 15, "charm": 10},
    336: {"blast": 123, "poison": 15, "blunt": 10, "magic": 75},
    337: {"attack": 420, "paralysis": 15, "blunt": 10, "charm": 15},
    338: {"attack": 540, "earth": 123, "poison": 15, "blunt": 10, "charm": 10},
    341: {"attack": 560, "weapon": 123, "blunt": 10, "charm": 15},
    342: {"attack": 440, "dark": 125, "poison": 15, "blunt": 10, "charm": 15},
    343: {"attack": 570, "fire": 123, "mp_drain": 200, "stun": 25, "blunt": 10, "charm": 10},
    344: {"attack": 600, "fire": 123, "poison": 15, "blunt": 15, "magic": 75, "charm": 10},
    345: {"attack": 530, "wind": 125, "blunt": 15, "charm": 10},
    346: {"attack": 530, "wind": 125, "blunt": 15, "charm": 10},
    347: {"attack": 530, "blast": 123, "confusion": 15, "blunt": 10, "charm": 10},
    348: {"attack": 530, "blast": 123, "confusion": 15, "blunt": 10, "charm": 10},
    349: {"attack": 530, "blast": 123, "confusion": 15, "blunt": 10, "charm": 10},
    350: {"attack": 530, "blast": 123, "confusion": 15, "blunt": 10, "charm": 10},
    351: {"dark": 255, "paralysis": 15, "blunt": 10, "charm": 10},
    352: {"dark": 255, "paralysis": 15, "blunt": 10},
    353: {"dark": 255, "stun": 25, "paralysis": 15, "blunt": 10},
    354: {"dark": 255, "stun": 25, "paralysis": 15, "blunt": 10, "charm": 10},
    355: {"attack": 580, "fire": 123, "blunt": 10, "charm": 10},
    356: {"attack": 580, "fire": 123, "blunt": 10, "charm": 10},
    357: {"attack": 580, "fire": 123, "sleep": 25, "blunt": 10, "charm": 10},
    358: {"attack": 580, "fire": 123, "sleep": 25, "blunt": 10, "charm": 10},
    359: {"attack": 540, "sleep": 25, "blunt": 10, "charm": 10},
    360: {"attack": 540, "sleep": 25, "blunt": 10, "charm": 10},
    361: {"attack": 540, "sleep": 25, "blunt": 10, "charm": 10},
    362: {"attack": 540, "sleep": 25, "blunt": 10, "charm": 10},
    363: {"attack": 540, "sleep": 25, "blunt": 10, "charm": 10},
    364: {"attack": 540, "sleep": 25, "blunt": 10, "charm": 10},
    365: {"attack": 540, "sleep": 25, "blunt": 10, "charm": 10},
    366: {"attack": 610, "earth": 123, "dazzle": 25, "blunt": 15, "charm": 10},
    367: {"attack": 610, "earth": 123, "dazzle": 25, "blunt": 15, "charm": 10},
    368: {"attack": 610, "earth": 123, "dazzle": 25, "blunt": 15, "charm": 10},
    369: {"attack": 610, "earth": 123, "dazzle": 25, "blunt": 15, "charm": 10},
    370: {"attack": 610, "earth": 123, "dazzle": 25, "blunt": 15, "charm": 10},
    371: {"attack": 610, "earth": 123, "dazzle": 25, "blunt": 15, "charm": 10},
    372: {"blast": 123, "poison": 15, "blunt": 10, "magic": 75},
    373: {"blast": 123, "poison": 15, "blunt": 10, "magic": 75},
    374: {"blast": 123, "poison": 15, "blunt": 10, "magic": 75},
    375: {"blast": 123, "poison": 15, "blunt": 10, "magic": 75},
    376: {"blast": 123, "poison": 15, "blunt": 10, "magic": 75},
    377: {"attack": 420, "paralysis": 15, "blunt": 10, "charm": 15},
    378: {"attack": 420, "paralysis": 15, "blunt": 10, "charm": 15},
    379: {"attack": 420, "paralysis": 15, "blunt": 10, "charm": 15},
    380: {"attack": 420, "stun": 25, "paralysis": 15, "blunt": 10, "charm": 15},
    381: {"attack": 420, "stun": 25, "paralysis": 15, "blunt": 10, "charm": 15},
    382: {"attack": 420, "stun": 25, "paralysis": 15, "blunt": 10, "charm": 15},
    384: {"attack": 540, "earth": 123, "poison": 15, "blunt": 10, "charm": 10},
    385: {"attack": 540, "earth": 123, "poison": 15, "blunt": 10, "charm": 10},
    386: {"attack": 540, "earth": 123, "poison": 15, "blunt": 10, "charm": 10},
    387: {"attack": 540, "earth": 123, "poison": 15, "blunt": 10, "charm": 10},
    388: {"attack": 540, "earth": 123, "poison": 15, "blunt": 10, "charm": 10},
    389: {"attack": 560, "weapon": 123, "blunt": 10, "charm": 15},
    390: {"attack": 560, "weapon": 123, "blunt": 10, "charm": 15},
    391: {"attack": 560, "weapon": 123, "blunt": 10, "charm": 15},
    392: {"attack": 560, "weapon": 123, "dazzle": 25, "blunt": 10, "charm": 15},
    393: {"attack": 560, "weapon": 123, "dazzle": 25, "blunt": 10, "charm": 15},
    394: {"attack": 440, "dark": 125, "poison": 15, "blunt": 10, "charm": 15},
    395: {"attack": 440, "dark": 125, "poison": 15, "blunt": 10, "charm": 15},
    396: {"attack": 440, "dark": 125, "poison": 15, "blunt": 10, "charm": 15},
    397: {"attack": 440, "dark": 125, "poison": 15, "blunt": 10, "charm": 15},
    398: {"attack": 440, "dark": 125, "poison": 15, "blunt": 10, "charm": 15},
    399: {"attack": 570, "fire": 123, "mp_drain": 200, "stun": 25, "blunt": 10, "charm": 10},
    400: {"attack": 570, "fire": 123, "mp_drain": 200, "stun": 25, "blunt": 10, "charm": 10},
    401: {"attack": 570, "fire": 123, "mp_drain": 200, "stun": 25, "blunt": 10, "charm": 10},
    402: {"attack": 570, "fire": 123, "mp_drain": 200, "stun": 25, "blunt": 10, "charm": 10},
    403: {"attack": 570, "fire": 123, "mp_drain": 200, "stun": 25, "blunt": 10, "charm": 10},
    404: {"attack": 570, "fire": 123, "mp_drain": 200, "stun": 25, "blunt": 10, "charm": 10},
    405: {"attack": 570, "fire": 123, "mp_drain": 200, "stun": 25, "blunt": 10, "charm": 10},
    407: {"charm": 10},
    408: {"charm": 10},
    409: {"poison": 15, "charm": 10},
    411: {"charm": 5},
    412: {"charm": 5},
    413: {"charm": 5},
    414: {"charm": 5},
    417: {"confusion": 15},
    418: {"confusion": 15},
    421: {"poison": 15, "charm": 10},
    422: {"poison": 15, "charm": 10},
    423: {"sleep": 25, "charm": 10},
    424: {"attack": 600, "fire": 123, "poison": 15, "blunt": 15, "magic": 75, "charm": 10},
    425: {"attack": 600, "fire": 123, "poison": 15, "blunt": 15, "magic": 75, "charm": 10},
    426: {"attack": 600, "fire": 123, "poison": 15, "blunt": 15, "magic": 75, "charm": 10},
    427: {"attack": 600, "fire": 123, "poison": 15, "blunt": 15, "magic": 75, "charm": 10},
    428: {"attack": 600, "fire": 123, "poison": 15, "blunt": 15, "magic": 75, "charm": 10},
    429: {"attack": 600, "fire": 123, "poison": 15, "blunt": 15, "magic": 75, "charm": 10},
    430: {"attack": 600, "fire": 123, "poison": 15, "blunt": 15, "magic": 75, "charm": 10},
}

# The second table, for the ones that walk around on a map: row and HP
ON_THE_MAP = {2: 3, 26: 5, 65: 4, 166: 6, 277: 5, 280: 3}
