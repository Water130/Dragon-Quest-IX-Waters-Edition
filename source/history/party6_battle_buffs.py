# Historical Water’s Edition patch source. See README.md in this directory.
"""Hybrid DQ11-style Battle Buffs Display on Sub-screen BG3 (0 OAM cost!).

Linked directly into water/btl{1..6}_{fr,en}.bin (battle bundle cap bumped
0x8000 -> 0xA000, zero ArenaHi impact). Uses 100% unused battle hardware:
  - Sub BG3 (BG3CNT_B = 0x170A normal prio 2, 0x1708 popup prio 0)
  - Free Sub BG VRAM tiles 0x0620A000..0x0620B7FF (Char Base 2, tiles 256..447)
  - Free Sub BG Tilemap SBB 23 at 0x0620B800..0x0620BFFF (2 KiB)
  - Free Sub BG Palettes Banks 2..5 at 0x05000440..0x050004BF
  - Unused battle button SELECT (pad bit 0x0004) to toggle full DQ11 breakdown

Features:
  1. Always-on crisp 8x8 colour-coded buff/debuff micro-icons on every party
     card (inactive 28px cards: tx=16,17 + overflow tx=27; active 52px card:
     tx=27..30 + compact SEL hint badge). Automatically occluded by menus
     (BG2 prio 0) and HUD text/digits (OBJ prio 1).
  2. One-button SELECT full bilingual (FR / EN) DQ11 Buff Inspector popup
     showing all 6 allies (Tab 0) and all active enemies (Tab 1, switch via
     LEFT/RIGHT or L/R) with every active stat stage, Fource element, Tension,
     barrier, regen, debuff, and ailment INCLUDING exact remaining turns!
"""
import struct
from build_mod import asm
from party6_battle_ui_storage import RECORDS, STRIDE

# Module-local virtual offsets (linked under base B in party6_battle_bundle.py;
# Linker packs each piece tightly so generous virtual offsets cost 0 ROM bytes!)
INIT = 0x000
CLEANUP = 0x200
UPDATE_HOOK = 0x300
RENDER_HOOK = 0x500
DRAW_ICONS = 0x600
EXTRACT_ICONS = 0x900
DRAW_POPUP = 0xD00
DRAW_ACTOR_EFFECTS = 0x1000
PRINT_STR = 0x1600
PRINT_DQ9_NAME = 0x1700
PRINT_TOKEN = 0x1900

# Data sections
DATA_PALETTES = 0x2000      # 128 bytes (4 x 16 RGB555)
DATA_ICONS = 0x2100         # 34 x 32 = 1088 bytes (25 micro-icons + 9 popup frame tiles)
DATA_FONT_1BPP = 0x2600     # 112 x 8 = 896 bytes (ASCII 0x20..0x7F + 16 French accents)
DATA_STAGE_TBL = 0x2A00     # 10 x 4 = 40 bytes (shift, ctr_off, str_off)
DATA_BIT14_TBL = 0x2B00     # bitmask +0x14 table (terminated by 0)
DATA_BIT18_TBL = 0x2C00     # bitmask +0x18 table (terminated by 0)
DATA_STRINGS = 0x2D00       # Bilingual string pool (FR or EN per bundle)
STATE = 0x3000              # 128 bytes runtime state
END_OFFSET = 0x3100

# Hardware constants (Sub Engine B, verified on live 48 KiB Banks H+I)
DISPCNT_B = 0x04001000
BG3CNT_B = 0x0400100E
BG3HOFS_B = 0x0400101C      # 32-bit write clears both HOFS & VOFS
BG_PAL_BASE = 0x05000440    # Banks 2..5 (128 bytes)
BG3_TILES_DST = 0x0620A000  # Char Base 2 (0x06208000) + tile 256 * 32
BG3_MAP_DST = 0x0620B800    # SBB 23 (2 KiB)
SAVED_DISPCNT_SUB = 0x023D1E50
PAD_OBJ = 0x02114E30        # [0]=held u16, [2]=prev u16

BG3CNT_NORMAL = 0x170A      # SBB 23, CBB 2, prio 2, 4bpp, 32x32
BG3CNT_POPUP = 0x1708       # SBB 23, CBB 2, prio 0, 4bpp, 32x32

TILE_BLANK = 256
TILE_ICONS_BASE = 257       # 257..281 (25 icons)
TILE_FRAME_BASE = 282       # 282..290 (9-slice frame: TL,T,TR,L,MID,R,BL,B,BR)
TILE_FONT_BASE = 291        # 291..402 (112 glyphs: 0..95 ASCII 0x20..0x7F, 96..111 accents)

# Icon indices (offset from TILE_ICONS_BASE; palette bank embedded in tilemap word)
IC_ATK_UP1 = 0
IC_ATK_UP2 = 1
IC_DEF_UP1 = 2
IC_DEF_UP2 = 3
IC_AGI_UP1 = 4
IC_AGI_UP2 = 5
IC_MGT_UP = 6
IC_MND_UP = 7
IC_SPL_UP = 8
IC_BRH_UP = 9
IC_EVA_UP = 10
IC_TEN = 11
IC_TEN_MAX = 12
IC_BOUNCE = 13
IC_FOURCE = 14
IC_REGEN = 15
IC_SPECIAL = 16
IC_ATK_DN = 17
IC_DEF_DN = 18
IC_AGI_DN = 19
IC_MAG_DN = 20
IC_GEN_DN = 21
IC_MORE = 22
IC_SEL_L = 23   # Compact "SL" / "[S]" 2-tile badge on active card
IC_SEL_R = 24


def rgb555(r, g, b):
    return (r & 31) | ((g & 31) << 5) | ((b & 31) << 10)


def build_palettes():
    """4 x 16-color palettes for Sub BG Banks 2..5.
    Shared contract across all 4 banks for font tiles:
      idx 0 = transparent
      idx 1 = popup dark interior bg (RGB 4,5,8)
      idx 2 = bank's text foreground color (2=Green, 3=CoralRed, 4=White, 5=Gold)
      idx 3 = text drop-shadow / icon dark outline (RGB 1,1,2)
    """
    bg = rgb555(4, 5, 8)
    sh = rgb555(1, 1, 2)
    # Bank 2: Buff icons + Green text
    p2 = [
        0, bg, rgb555(10, 30, 12), sh,
        rgb555(31, 31, 31),  # 4: pure white
        rgb555(31, 26, 4),   # 5: vivid gold (+2 / Tension)
        rgb555(8, 26, 31),   # 6: sky cyan (Magic / Bounce / Frost)
        rgb555(31, 15, 4),   # 7: orange (ATK / Fire)
        rgb555(31, 7, 7),    # 8: bright red (Super Tension / Fire)
        rgb555(16, 22, 31),  # 9: ice blue (DEF / Breath)
        rgb555(31, 12, 26),  # 10: magenta (Special / Charm)
        rgb555(5, 16, 8),    # 11: dark emerald fill
        rgb555(18, 13, 2),   # 12: dark gold fill
        rgb555(4, 11, 18),   # 13: dark cyan fill
        rgb555(18, 31, 8),   # 14: lime
        rgb555(20, 20, 22),  # 15: silver
    ]
    # Bank 3: Debuff icons + Coral-Red text
    p3 = [
        0, bg, rgb555(31, 10, 10), sh,
        rgb555(31, 31, 31),  # 4: white
        rgb555(31, 6, 8),    # 5: crimson
        rgb555(22, 3, 5),    # 6: dark crimson
        rgb555(24, 10, 31),  # 7: vivid violet
        rgb555(13, 4, 20),   # 8: dark purple
        rgb555(31, 18, 6),   # 9: amber
        rgb555(16, 28, 8),   # 10: poison green
        rgb555(10, 10, 14),  # 11: slate dark
        rgb555(20, 18, 22),  # 12: gray
        rgb555(28, 22, 8),   # 13: ochre
        rgb555(14, 6, 8),    # 14: maroon
        rgb555(31, 14, 18),  # 15: rose
    ]
    # Bank 4: Popup border + White text
    p4 = [
        0, bg, rgb555(31, 31, 31), sh,
        rgb555(30, 30, 31),  # 4: crisp outer border white
        rgb555(14, 15, 18),  # 5: inner border gray
        rgb555(7, 9, 14),    # 6: subtle header tint
        rgb555(18, 19, 22),  # 7: muted silver
        rgb555(10, 26, 31),  # 8: cyan accent
        rgb555(31, 26, 6),   # 9: gold accent
        0, 0, 0, 0, 0, 0,
    ]
    # Bank 5: Gold text + SEL badge
    p5 = [
        0, bg, rgb555(31, 26, 6), sh,
        rgb555(31, 31, 31),  # 4: white
        rgb555(10, 27, 31),  # 5: cyan
        rgb555(6, 8, 13),    # 6: badge bg
        rgb555(16, 17, 20),  # 7: badge border
        rgb555(31, 18, 4),   # 8: warm gold
        0, 0, 0, 0, 0, 0, 0,
    ]
    return struct.pack("<64H", *(p2 + p3 + p4 + p5))


def encode_4bpp_tile(rows, cmap):
    assert len(rows) == 8
    out = bytearray(32)
    for y, row in enumerate(rows):
        assert len(row) == 8, row
        for x in range(0, 8, 2):
            lo = cmap[row[x]]
            hi = cmap[row[x + 1]]
            out[y * 4 + x // 2] = (lo & 15) | ((hi & 15) << 4)
    return bytes(out)


def build_icons_and_frame():
    """25 crisp 8x8 4bpp icons + 9 popup frame tiles = 34 tiles (1088 bytes)."""
    # Bank 2 / 3 shared char map:
    # '.'=0(trans), 'k'=3(outline), 'w'=4(white), 'g'=2(green in p2 / red in p3),
    # 'y'=5(gold in p2 / crimson in p3), 'c'=6(cyan in p2 / dkred in p3),
    # 'o'=7(orange in p2 / violet in p3), 'r'=8(red in p2 / dkpurp in p3),
    # 'b'=9(iceblue/amber), 'm'=10(magenta/poison), 'd'=11(dkgreen/slate),
    # 'a'=12(dkgold/gray), 't'=13(dkcyan/ochre), 'l'=14(lime/maroon), 's'=15(silver/rose)
    cm = {
        ".": 0, "k": 3, "w": 4, "g": 2, "y": 5, "c": 6, "o": 7, "r": 8,
        "b": 9, "m": 10, "d": 11, "a": 12, "t": 13, "l": 14, "s": 15,
        "B": 1,  # popup bg
    }
    icons = [
        # 0: ATK+1 (orange sword + green up-arrow)
        [
            ".kkkkkk.",
            "kddggdok",
            "kdggggok",
            "kddggok.",
            "kddoook.",
            "kdoowdk.",
            "koooddk.",
            ".kkkkkk.",
        ],
        # 1: ATK+2 (vivid gold sword + bright gold double arrow)
        [
            ".kkkkkk.",
            "kaayyaok",
            "kayyywok",
            "kaayyok.",
            "kayyyok.",
            "kaooowk.",
            "kooraak.",
            ".kkkkkk.",
        ],
        # 2: DEF+1 (blue shield + green tint)
        [
            ".kkkkkk.",
            "kdbggbdk",
            "kbggggbk",
            "kbbggbbk",
            "kbbggbbk",
            ".kbbbbk.",
            "..kbbk..",
            "...kk...",
        ],
        # 3: DEF+2 (gold-rimmed shield)
        [
            ".kkkkkk.",
            "kyyyyyyk",
            "kybwwbyk",
            "kybbbbbk",
            "kybyybyk",
            ".kyyyyk.",
            "..kyyk..",
            "...kk...",
        ],
        # 4: AGI+1 (emerald wing/bolt)
        [
            ".kkkkkk.",
            "kddgggdk",
            "kdggwwdk",
            "kgggdddk",
            "kdggggdk",
            "kddggddk",
            "kdgddddk",
            ".kkkkkk.",
        ],
        # 5: AGI+2 (gold wing/bolt)
        [
            ".kkkkkk.",
            "kaayyyak",
            "kayywwak",
            "kyyyaaak",
            "kayyyyak",
            "kaayyaak",
            "kayaaaak",
            ".kkkkkk.",
        ],
        # 6: MGT+ (cyan magic star)
        [
            ".kkkkkk.",
            "kttccttk",
            "ktcwwctk",
            "kcwwwwck",
            "ktcwwctk",
            "kttccttk",
            "ktctcttk",
            ".kkkkkk.",
        ],
        # 7: MND+ (green/white healing cross)
        [
            ".kkkkkk.",
            "kddggddk",
            "kddwwddk",
            "kdgwwgdk",
            "kdwwwwdk",
            "kddwwddk",
            "kddggddk",
            ".kkkkkk.",
        ],
        # 8: SPL+ (cyan magic dome)
        [
            "..kkkk..",
            ".kcccck.",
            "kcwwwwck",
            "kcwttwck",
            "kcwttwck",
            "kcttttck",
            "kcccccck",
            ".kkkkkk.",
        ],
        # 9: BRH+ (ice/fire breath shield)
        [
            "..kkkk..",
            ".kbbbbk.",
            "kboooobk",
            "kbccccbk",
            "kbwwwwbk",
            "kbbbbbbk",
            ".kbbbbk.",
            "..kkkk..",
        ],
        # 10: EVA/BLK/CHM+ (lime swirl/sparkle)
        [
            ".kkkkkk.",
            "kddllddk",
            "kdlwwldk",
            "kllggllk",
            "kdlwwldk",
            "kddllddk",
            "kdddddk.",
            ".kkkkkk.",
        ],
        # 11: TENSION (golden rising aura flame)
        [
            "...kk...",
            "..kyyk..",
            ".kywwyk.",
            "kyywwyyk",
            "koywwyok",
            "koyyyyok",
            ".koooook",
            "..kkkk..",
        ],
        # 12: SUPER HIGH TENSION 100 (blazing red/gold flame)
        [
            "...kk...",
            "..krrk..",
            ".krwwrk.",
            "krywwyrk",
            "krywwyrk",
            "krryyrrk",
            ".krrrrk.",
            "..kkkk..",
        ],
        # 13: BOUNCE / REFLECT (cyan mirror diamond)
        [
            "...kk...",
            "..kcck..",
            ".kcwwck.",
            "kcwccwck",
            "kcwccwck",
            ".kcwwck.",
            "..kcck..",
            "...kk...",
        ],
        # 14: FOURCE (elemental orb)
        [
            "..kkkk..",
            ".koooook",
            "koywwyck",
            "kowwwwck",
            "kgywwyck",
            "kggbbcck",
            ".kggggk.",
            "..kkkk..",
        ],
        # 15: REGEN PV/PM (bright emerald heart/drop)
        [
            ".kkkkkk.",
            "kdgddgdk",
            "kgglgggk",
            "kggwwggk",
            "kggggggk",
            ".kggggk.",
            "..kggk..",
            "...kk...",
        ],
        # 16: SPECIAL BUFF (magenta/gold crown)
        [
            ".kkkkkk.",
            "kmymymmk",
            "kmywwymk",
            "kmmyymmk",
            "kmmmmmmk",
            "kyyyyyyk",
            "kmmmmmmk",
            ".kkkkkk.",
        ],
        # --- Bank 3 Debuffs (g=coral, y=crimson, c=dkred, o=violet, r=dkpurp, w=white) ---
        # 17: ATK- (crimson down-arrow sword)
        [
            ".kkkkkk.",
            "kccyycck",
            "kccyycck",
            "kcyyyyck",
            "kccggcck",
            "kccggcck",
            "kcccwcck",
            ".kkkkkk.",
        ],
        # 18: DEF- (cracked red shield)
        [
            ".kkkkkk.",
            "kcywyyck",
            "kyykyyyk",
            "kyykyyyk",
            "kyykggyk",
            ".kykggk.",
            "..kyyk..",
            "...kk...",
        ],
        # 19: AGI- (purple down-arrow)
        [
            ".kkkkkk.",
            "krroorrk",
            "krroorrk",
            "krrwwrrk",
            "koorrook",
            "krorrork",
            "krroorrk",
            ".kkkkkk.",
        ],
        # 20: MAG- / Eerie Light (purple/red broken star)
        [
            ".kkkkkk.",
            "kryooyrk",
            "krowwork",
            "kyowwoyk",
            "krggoor.",
            "krygoyrk",
            "krryyrrk",
            ".kkkkkk.",
        ],
        # 21: GEN- (generic crimson down arrow)
        [
            ".kkkkkk.",
            "kccggcck",
            "kccggcck",
            "kcggggck",
            "kccggcck",
            "kccwwcck",
            "kcccccck",
            ".kkkkkk.",
        ],
        # 22: MORE '+' overflow badge (Bank 5 gold)
        [
            ".kkkkkk.",
            "kBBggBBk",
            "kBBggBBk",
            "kggggggk",
            "kBBggBBk",
            "kBBggBBk",
            "kBBBBBBk",
            ".kkkkkk.",
        ],
        # 23: Compact "SL" left half ("S" in dark pill, Bank 5)
        [
            ".kkkkkkk",
            "kBBBBBBB",
            "kBgggggB",
            "kBgBBBBB",
            "kBgggggB",
            "kBBBBBgB",
            "kBgggggB",
            ".kkkkkkk",
        ],
        # 24: Compact "SL" right half ("L" in dark pill, Bank 5)
        [
            "kkkkkkk.",
            "BBBBBBBk",
            "BgBBBBBk",
            "BgBBBBBk",
            "BgBBBBBk",
            "BgBBBBBk",
            "BgggggBk",
            "kkkkkkk.",
        ],
    ]
    # 9-slice popup frame tiles (Bank 4: 0=trans, 1=bg, 3=shadow, 4=white border, 5=gray inner)
    fcm = {".": 0, "B": 1, "k": 3, "w": 4, "s": 5}
    frame = [
        # TL (282)
        [
            "..kkkkkk",
            ".kwwwwww",
            "kwssssss",
            "kwsBBBBB",
            "kwsBBBBB",
            "kwsBBBBB",
            "kwsBBBBB",
            "kwsBBBBB",
        ],
        # T (283)
        [
            "kkkkkkkk",
            "wwwwwwww",
            "ssssssss",
            "BBBBBBBB",
            "BBBBBBBB",
            "BBBBBBBB",
            "BBBBBBBB",
            "BBBBBBBB",
        ],
        # TR (284)
        [
            "kkkkkk..",
            "wwwwwwk.",
            "sssssswk",
            "BBBBBswk",
            "BBBBBswk",
            "BBBBBswk",
            "BBBBBswk",
            "BBBBBswk",
        ],
        # L (285)
        [
            "kwsBBBBB",
            "kwsBBBBB",
            "kwsBBBBB",
            "kwsBBBBB",
            "kwsBBBBB",
            "kwsBBBBB",
            "kwsBBBBB",
            "kwsBBBBB",
        ],
        # MID (286)
        ["BBBBBBBB"] * 8,
        # R (287)
        [
            "BBBBBswk",
            "BBBBBswk",
            "BBBBBswk",
            "BBBBBswk",
            "BBBBBswk",
            "BBBBBswk",
            "BBBBBswk",
            "BBBBBswk",
        ],
        # BL (288)
        [
            "kwsBBBBB",
            "kwsBBBBB",
            "kwsBBBBB",
            "kwsBBBBB",
            "kwsBBBBB",
            "kwssssss",
            ".kwwwwww",
            "..kkkkkk",
        ],
        # B (289)
        [
            "BBBBBBBB",
            "BBBBBBBB",
            "BBBBBBBB",
            "BBBBBBBB",
            "BBBBBBBB",
            "ssssssss",
            "wwwwwwww",
            "kkkkkkkk",
        ],
        # BR (290)
        [
            "BBBBBswk",
            "BBBBBswk",
            "BBBBBswk",
            "BBBBBswk",
            "BBBBBswk",
            "sssssswk",
            "wwwwwwk.",
            "kkkkkk..",
        ],
    ]
    out = bytearray()
    for t in icons:
        out.extend(encode_4bpp_tile(t, cm))
    for t in frame:
        out.extend(encode_4bpp_tile(t, fcm))
    assert len(out) == (len(icons) + len(frame)) * 32 == 1088
    return bytes(out)


def build_font_1bpp():
    """Crisp 8x8 1bpp bitmap font: 96 ASCII (0x20..0x7F) + 16 French accents (96..111).
    MSB (bit 7) = leftmost pixel x=0 (kept within bits 7..2 so 1px right/down drop-shadow fits!).
    """
    glyphs = {
        " ": [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
        "!": [0x18, 0x18, 0x18, 0x18, 0x00, 0x18, 0x00, 0x00],
        '"': [0x36, 0x36, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
        "#": [0x24, 0x7E, 0x24, 0x24, 0x7E, 0x24, 0x00, 0x00],
        "$": [0x18, 0x3E, 0x60, 0x3C, 0x06, 0x7C, 0x18, 0x00],
        "%": [0x62, 0x64, 0x08, 0x10, 0x26, 0x46, 0x00, 0x00],
        "&": [0x30, 0x48, 0x30, 0x4A, 0x44, 0x3A, 0x00, 0x00],
        "'": [0x18, 0x18, 0x30, 0x00, 0x00, 0x00, 0x00, 0x00],
        "(": [0x0C, 0x18, 0x30, 0x30, 0x18, 0x0C, 0x00, 0x00],
        ")": [0x30, 0x18, 0x0C, 0x0C, 0x18, 0x30, 0x00, 0x00],
        "*": [0x00, 0x24, 0x18, 0x7E, 0x18, 0x24, 0x00, 0x00],
        "+": [0x00, 0x18, 0x18, 0x7E, 0x18, 0x18, 0x00, 0x00],
        ",": [0x00, 0x00, 0x00, 0x00, 0x18, 0x18, 0x30, 0x00],
        "-": [0x00, 0x00, 0x00, 0x7C, 0x00, 0x00, 0x00, 0x00],
        ".": [0x00, 0x00, 0x00, 0x00, 0x00, 0x18, 0x00, 0x00],
        "/": [0x04, 0x08, 0x10, 0x20, 0x40, 0x00, 0x00, 0x00],
        "0": [0x3C, 0x66, 0x6E, 0x76, 0x66, 0x3C, 0x00, 0x00],
        "1": [0x18, 0x38, 0x18, 0x18, 0x18, 0x7E, 0x00, 0x00],
        "2": [0x3C, 0x66, 0x0C, 0x18, 0x30, 0x7E, 0x00, 0x00],
        "3": [0x3C, 0x66, 0x1C, 0x06, 0x66, 0x3C, 0x00, 0x00],
        "4": [0x0C, 0x1C, 0x3C, 0x6C, 0x7E, 0x0C, 0x00, 0x00],
        "5": [0x7E, 0x60, 0x7C, 0x06, 0x66, 0x3C, 0x00, 0x00],
        "6": [0x3C, 0x60, 0x7C, 0x66, 0x66, 0x3C, 0x00, 0x00],
        "7": [0x7E, 0x06, 0x0C, 0x18, 0x18, 0x18, 0x00, 0x00],
        "8": [0x3C, 0x66, 0x3C, 0x66, 0x66, 0x3C, 0x00, 0x00],
        "9": [0x3C, 0x66, 0x66, 0x3E, 0x06, 0x3C, 0x00, 0x00],
        ":": [0x00, 0x18, 0x00, 0x00, 0x18, 0x00, 0x00, 0x00],
        ";": [0x00, 0x18, 0x00, 0x00, 0x18, 0x18, 0x30, 0x00],
        "<": [0x0C, 0x18, 0x30, 0x18, 0x0C, 0x00, 0x00, 0x00],
        "=": [0x00, 0x00, 0x7E, 0x00, 0x7E, 0x00, 0x00, 0x00],
        ">": [0x30, 0x18, 0x0C, 0x18, 0x30, 0x00, 0x00, 0x00],
        "?": [0x3C, 0x66, 0x0C, 0x18, 0x00, 0x18, 0x00, 0x00],
        "@": [0x3C, 0x66, 0x6E, 0x6E, 0x60, 0x3E, 0x00, 0x00],
        "A": [0x3C, 0x66, 0x66, 0x7E, 0x66, 0x66, 0x00, 0x00],
        "B": [0x7C, 0x66, 0x7C, 0x66, 0x66, 0x7C, 0x00, 0x00],
        "C": [0x3C, 0x66, 0x60, 0x60, 0x66, 0x3C, 0x00, 0x00],
        "D": [0x78, 0x6C, 0x66, 0x66, 0x6C, 0x78, 0x00, 0x00],
        "E": [0x7E, 0x60, 0x7C, 0x60, 0x60, 0x7E, 0x00, 0x00],
        "F": [0x7E, 0x60, 0x7C, 0x60, 0x60, 0x60, 0x00, 0x00],
        "G": [0x3C, 0x66, 0x60, 0x6E, 0x66, 0x3E, 0x00, 0x00],
        "H": [0x66, 0x66, 0x7E, 0x66, 0x66, 0x66, 0x00, 0x00],
        "I": [0x3C, 0x18, 0x18, 0x18, 0x18, 0x3C, 0x00, 0x00],
        "J": [0x1E, 0x0C, 0x0C, 0x6C, 0x6C, 0x38, 0x00, 0x00],
        "K": [0x66, 0x6C, 0x78, 0x6C, 0x66, 0x66, 0x00, 0x00],
        "L": [0x60, 0x60, 0x60, 0x60, 0x60, 0x7E, 0x00, 0x00],
        "M": [0x63, 0x77, 0x7F, 0x6B, 0x63, 0x63, 0x00, 0x00],
        "N": [0x66, 0x76, 0x7E, 0x6E, 0x66, 0x66, 0x00, 0x00],
        "O": [0x3C, 0x66, 0x66, 0x66, 0x66, 0x3C, 0x00, 0x00],
        "P": [0x7C, 0x66, 0x66, 0x7C, 0x60, 0x60, 0x00, 0x00],
        "Q": [0x3C, 0x66, 0x66, 0x6A, 0x64, 0x3A, 0x00, 0x00],
        "R": [0x7C, 0x66, 0x66, 0x7C, 0x6C, 0x66, 0x00, 0x00],
        "S": [0x3C, 0x60, 0x3C, 0x06, 0x66, 0x3C, 0x00, 0x00],
        "T": [0x7E, 0x18, 0x18, 0x18, 0x18, 0x18, 0x00, 0x00],
        "U": [0x66, 0x66, 0x66, 0x66, 0x66, 0x3C, 0x00, 0x00],
        "V": [0x66, 0x66, 0x66, 0x66, 0x3C, 0x18, 0x00, 0x00],
        "W": [0x63, 0x63, 0x6B, 0x7F, 0x77, 0x63, 0x00, 0x00],
        "X": [0x66, 0x3C, 0x18, 0x3C, 0x66, 0x66, 0x00, 0x00],
        "Y": [0x66, 0x66, 0x3C, 0x18, 0x18, 0x18, 0x00, 0x00],
        "Z": [0x7E, 0x0C, 0x18, 0x30, 0x60, 0x7E, 0x00, 0x00],
        "[": [0x3C, 0x30, 0x30, 0x30, 0x30, 0x3C, 0x00, 0x00],
        "\\": [0x40, 0x20, 0x10, 0x08, 0x04, 0x00, 0x00, 0x00],
        "]": [0x3C, 0x0C, 0x0C, 0x0C, 0x0C, 0x3C, 0x00, 0x00],
        "^": [0x18, 0x3C, 0x66, 0x00, 0x00, 0x00, 0x00, 0x00],
        "_": [0x00, 0x00, 0x00, 0x00, 0x00, 0x7E, 0x00, 0x00],
        "`": [0x30, 0x18, 0x0C, 0x00, 0x00, 0x00, 0x00, 0x00],
        "a": [0x00, 0x3C, 0x06, 0x3E, 0x66, 0x3E, 0x00, 0x00],
        "b": [0x60, 0x7C, 0x66, 0x66, 0x66, 0x7C, 0x00, 0x00],
        "c": [0x00, 0x3C, 0x60, 0x60, 0x66, 0x3C, 0x00, 0x00],
        "d": [0x06, 0x3E, 0x66, 0x66, 0x66, 0x3E, 0x00, 0x00],
        "e": [0x00, 0x3C, 0x66, 0x7E, 0x60, 0x3C, 0x00, 0x00],
        "f": [0x1C, 0x30, 0x7C, 0x30, 0x30, 0x30, 0x00, 0x00],
        "g": [0x00, 0x3E, 0x66, 0x66, 0x3E, 0x06, 0x3C, 0x00],
        "h": [0x60, 0x7C, 0x66, 0x66, 0x66, 0x66, 0x00, 0x00],
        "i": [0x18, 0x00, 0x38, 0x18, 0x18, 0x3C, 0x00, 0x00],
        "j": [0x0C, 0x00, 0x1C, 0x0C, 0x0C, 0x6C, 0x38, 0x00],
        "k": [0x60, 0x66, 0x6C, 0x78, 0x6C, 0x66, 0x00, 0x00],
        "l": [0x38, 0x18, 0x18, 0x18, 0x18, 0x3C, 0x00, 0x00],
        "m": [0x00, 0x66, 0x7F, 0x6B, 0x63, 0x63, 0x00, 0x00],
        "n": [0x00, 0x7C, 0x66, 0x66, 0x66, 0x66, 0x00, 0x00],
        "o": [0x00, 0x3C, 0x66, 0x66, 0x66, 0x3C, 0x00, 0x00],
        "p": [0x00, 0x7C, 0x66, 0x66, 0x7C, 0x60, 0x60, 0x00],
        "q": [0x00, 0x3E, 0x66, 0x66, 0x3E, 0x06, 0x06, 0x00],
        "r": [0x00, 0x5C, 0x66, 0x60, 0x60, 0x60, 0x00, 0x00],
        "s": [0x00, 0x3E, 0x60, 0x3C, 0x06, 0x7C, 0x00, 0x00],
        "t": [0x30, 0x7C, 0x30, 0x30, 0x34, 0x18, 0x00, 0x00],
        "u": [0x00, 0x66, 0x66, 0x66, 0x66, 0x3E, 0x00, 0x00],
        "v": [0x00, 0x66, 0x66, 0x66, 0x3C, 0x18, 0x00, 0x00],
        "w": [0x00, 0x63, 0x63, 0x6B, 0x7F, 0x36, 0x00, 0x00],
        "x": [0x00, 0x66, 0x3C, 0x18, 0x3C, 0x66, 0x00, 0x00],
        "y": [0x00, 0x66, 0x66, 0x66, 0x3E, 0x06, 0x3C, 0x00],
        "z": [0x00, 0x7E, 0x0C, 0x18, 0x30, 0x7E, 0x00, 0x00],
        "{": [0x0C, 0x18, 0x70, 0x18, 0x0C, 0x00, 0x00, 0x00],
        "|": [0x18, 0x18, 0x18, 0x18, 0x18, 0x18, 0x00, 0x00],
        "}": [0x30, 0x18, 0x0E, 0x18, 0x30, 0x00, 0x00, 0x00],
        "~": [0x00, 0x32, 0x4C, 0x00, 0x00, 0x00, 0x00, 0x00],
    }
    # 16 extra French accented glyphs at custom char codes 0x80..0x8F (indices 96..111)
    accents = [
        [0x0C, 0x18, 0x3C, 0x66, 0x7E, 0x60, 0x3C, 0x00],  # 0x80 é
        [0x30, 0x18, 0x3C, 0x66, 0x7E, 0x60, 0x3C, 0x00],  # 0x81 è
        [0x18, 0x24, 0x3C, 0x66, 0x7E, 0x60, 0x3C, 0x00],  # 0x82 ê
        [0x24, 0x00, 0x3C, 0x66, 0x7E, 0x60, 0x3C, 0x00],  # 0x83 ë
        [0x30, 0x18, 0x3C, 0x06, 0x3E, 0x66, 0x3E, 0x00],  # 0x84 à
        [0x18, 0x24, 0x3C, 0x06, 0x3E, 0x66, 0x3E, 0x00],  # 0x85 â
        [0x00, 0x3C, 0x60, 0x60, 0x3C, 0x18, 0x30, 0x00],  # 0x86 ç
        [0x18, 0x24, 0x38, 0x18, 0x18, 0x3C, 0x00, 0x00],  # 0x87 î
        [0x24, 0x00, 0x38, 0x18, 0x18, 0x3C, 0x00, 0x00],  # 0x88 ï
        [0x18, 0x24, 0x3C, 0x66, 0x66, 0x3C, 0x00, 0x00],  # 0x89 ô
        [0x30, 0x18, 0x66, 0x66, 0x66, 0x3E, 0x00, 0x00],  # 0x8A ù
        [0x18, 0x24, 0x66, 0x66, 0x66, 0x3E, 0x00, 0x00],  # 0x8B û
        [0x0C, 0x18, 0x00, 0x7E, 0x60, 0x7C, 0x60, 0x7E],  # 0x8C É
        [0x30, 0x18, 0x3C, 0x66, 0x7E, 0x66, 0x66, 0x00],  # 0x8D À
        [0x3C, 0x60, 0x60, 0x3C, 0x18, 0x30, 0x00, 0x00],  # 0x8E Ç
        [0x00, 0x3E, 0x55, 0x5F, 0x54, 0x3E, 0x00, 0x00],  # 0x8F œ
    ]
    out = bytearray()
    for code in range(0x20, 0x80):
        out.extend(glyphs.get(chr(code), [0] * 8))
    for g in accents:
        out.extend(g)
    assert len(out) == 112 * 8 == 896
    return bytes(out)


ACCENT_ENCODE = {
    "é": 0x80, "è": 0x81, "ê": 0x82, "ë": 0x83,
    "à": 0x84, "â": 0x85, "ç": 0x86, "î": 0x87,
    "ï": 0x88, "ô": 0x89, "ù": 0x8A, "û": 0x8B,
    "É": 0x8C, "À": 0x8D, "Ç": 0x8E, "œ": 0x8F,
}


def enc(s):
    out = bytearray()
    for ch in s:
        if ch in ACCENT_ENCODE:
            out.append(ACCENT_ENCODE[ch])
        else:
            b = ord(ch)
            assert 0x20 <= b <= 0x7E, repr(ch)
            out.append(b)
    out.append(0)
    return bytes(out)


def build_tables_and_strings(language):
    """Build bilingual string pool + stat stage / bitmask descriptor tables."""
    fr = (language == 2)
    pool = bytearray()
    offs = {}

    def intern(key, text):
        offs[key] = len(pool)
        pool.extend(enc(text))

    intern("hdr_party", "EFFETS - ÉQUIPE       [</>]  " if fr else "EFFECTS - PARTY       [</>]  ")
    intern("hdr_foes", "EFFETS - ENNEMIS      [</>]  " if fr else "EFFECTS - FOES        [</>]  ")
    intern("footer", "</>:Équipe/Enn.  SEL/B:Fermer" if fr else "</>:Party/Foes   SEL/B:Close ")
    intern("none", "---")
    intern("no_foes", "Aucun ennemi actif." if fr else "No active enemies.")
    intern("ten", "Ten:" if fr else "Ten:")
    intern("turn_suf", "t)" if fr else "t)")

    # 10 stat stages: (bit_shift, counter_offset, label)
    stage_specs = [
        (0, 0x6E, "Atq" if fr else "Atk"),
        (3, 0x6F, "Déf" if fr else "Def"),
        (6, 0x70, "Agi"),
        (9, 0x71, "Chm"),
        (12, 0x72, "PMag" if fr else "Mgt"),
        (15, 0x73, "Soin" if fr else "Mnd"),
        (18, 0x74, "Sort" if fr else "Spl"),
        (21, 0x75, "Souf" if fr else "Brh"),
        (24, 0x76, "Bouc" if fr else "Blk"),
        (27, 0x77, "Esq" if fr else "Eva"),
    ]
    stage_tbl = bytearray()
    for shift, ctr, lbl in stage_specs:
        k = f"st_{shift}"
        intern(k, lbl)
        stage_tbl.extend(struct.pack("<BBH", shift, ctr, offs[k]))

    # Fource element names (1..5 -> indices 0..4)
    fource_names = (
        ["F.Feu", "F.Gla", "F.Ven", "F.Tén", "F.Lum"]
        if fr
        else ["FireF", "FrstF", "GaleF", "DarkF", "LifeF"]
    )
    for i, fn in enumerate(fource_names):
        intern(f"frc_{i}", fn)

    # Bitmask +0x14 entries: (bit_num, ctr_off (0 if untimed), pal_bank (2=buff,3=debuff,5=gold), label)
    bit14_specs = [
        (9, 0x61, 2, "Rebond" if fr else "Bounce"),
        (26, 0x66, 2, "Renv." if fr else "RevCyc"),
        (31, 0x69, 2, "RégPV" if fr else "HPReg"),
        (30, 0x68, 2, "RégPM" if fr else "MPReg"),
        (22, 0x67, 2, "Réani" if fr else "AlmaM"),
        (27, 0x62, 2, "Furtif" if fr else "Vanish"),
        (28, 0x63, 2, "Fureur" if fr else "FeelBn"),
        (29, 0x64, 2, "AntAlt" if fr else "RotStp"),
        (20, 0x00, 2, "Prot." if fr else "Forb."),
        (21, 0x00, 2, "Boucl." if fr else "WhipBy"),
        (0, 0x00, 3, "KO"),
        (1, 0x00, 3, "Poison"),
        (2, 0x00, 3, "Maud." if fr else "Curse"),
        (3, 0x5C, 3, "Para."),
        (4, 0x5D, 3, "Dort" if fr else "Sleep"),
        (5, 0x5E, 3, "Conf."),
        (6, 0x5F, 3, "Ébl." if fr else "Dazz"),
        (8, 0x60, 3, "Silen" if fr else "Fizz"),
        (19, 0x00, 3, "Étou." if fr else "Stun"),
    ]
    bit14_tbl = bytearray()
    for bit, ctr, pal, lbl in bit14_specs:
        k = f"b14_{bit}"
        intern(k, lbl)
        bit14_tbl.extend(struct.pack("<IBBH", 1 << bit, ctr, pal, offs[k]))
    bit14_tbl.extend(struct.pack("<IBBH", 0, 0, 0, 0))

    # Bitmask +0x18 entries
    bit18_specs = [
        (8, 0x7D, 2, "2xSort" if fr else "Twocus"),
        (9, 0x78, 5, "0PM" if fr else "0MP"),
        (11, 0x7C, 2, "Invinc" if fr else "Knight"),
        (3, 0x6B, 2, "Immun" if fr else "HolyIm"),
        (10, 0x79, 2, "Contre" if fr else "RoughT"),
        (1, 0x6C, 2, "AntFeu" if fr else "FireB"),
        (2, 0x6D, 2, "AntGla" if fr else "IceB"),
        (4, 0x7B, 3, "L.Étr" if fr else "Eerie"),
        (12, 0x7E, 3, "Rage"),
    ]
    bit18_tbl = bytearray()
    for bit, ctr, pal, lbl in bit18_specs:
        k = f"b18_{bit}"
        intern(k, lbl)
        bit18_tbl.extend(struct.pack("<IBBH", 1 << bit, ctr, pal, offs[k]))
    bit18_tbl.extend(struct.pack("<IBBH", 0, 0, 0, 0))

    assert len(stage_tbl) <= DATA_BIT14_TBL - DATA_STAGE_TBL
    assert len(bit14_tbl) <= DATA_BIT18_TBL - DATA_BIT14_TBL
    assert len(bit18_tbl) <= DATA_STRINGS - DATA_BIT18_TBL
    assert len(pool) <= STATE - DATA_STRINGS, len(pool)
    return bytes(stage_tbl), bytes(bit14_tbl), bytes(bit18_tbl), bytes(pool), offs


def compiled(base, party_count, language, actor_list_addr, compact_list_addr):
    stage_tbl, bit14_tbl, bit18_tbl, pool, offs = build_tables_and_strings(language)
    out = []

    import re

    def emit(off, src, limit):
        src = re.sub(r"#'(.)'", lambda m: f"#{ord(m.group(1))}", src)
        code = asm(src + "; .ltorg", base + off)
        assert len(code) <= limit, (hex(off), len(code), limit)
        out.append((base + off, code))

    # STATE layout (base + STATE):
    #   +0x00: popup_open (u32: 0=normal, 1=popup)
    #   +0x04: popup_tab (u32: 0=party, 1=foes)
    #   +0x08: saved_dispcnt (u32)
    #   +0x0C: last_hash (u32)
    #   +0x10: ctrl_ptr (u32)
    #   +0x14: fource_str_offs[5] (5 x u16 padded)
    #   +0x20: scratch icon buffer (16 x u16 = 32 bytes)
    #   +0x40: scratch token buffer (32 bytes)

    # 1. INIT (called from battle bundle init_code; r0=ctrl_ptr)
    emit(
        INIT,
        f"""
        push {{r4-r9, lr}}
        mov r9, r0
        @ Clear STATE (128 bytes)
        ldr r4, ={base + STATE}
        mov r1, #0
        mov r2, #128
      z_st:
        str r1, [r4], #4
        subs r2, r2, #4
        bne z_st
        ldr r4, ={base + STATE}
        str r9, [r4, #0x10]
        mvn r0, #0
        str r0, [r4, #0x0C]
        @ Upload 4 palettes (128 bytes) to Banks 2..5 (0x05000440)
        ldr r0, ={base + DATA_PALETTES}
        ldr r1, ={BG_PAL_BASE}
        mov r2, #64
      cp_pal:
        ldrh r3, [r0], #2
        strh r3, [r1], #2
        subs r2, r2, #1
        bne cp_pal
        @ Zero tile 256 (blank transparent, 32 bytes) at 0x0620A000
        ldr r1, ={BG3_TILES_DST}
        mov r0, #0
        mov r2, #8
      z_t0:
        str r0, [r1], #4
        subs r2, r2, #1
        bne z_t0
        @ Copy 34 4bpp tiles (25 icons + 9 frame = 1088 bytes) to tile 257..290
        ldr r0, ={base + DATA_ICONS}
        mov r2, #272
      cp_ic:
        ldr r3, [r0], #4
        str r3, [r1], #4
        subs r2, r2, #1
        bne cp_ic
        @ Expand 112 1bpp font glyphs -> 4bpp (bg=1, fg=2, 1px drop-shadow=3)
        @ r1 already points to tile 291 (0x0620A460)!
        ldr r4, ={base + DATA_FONT_1BPP}
        mov r5, #112
      g_lp:
        mov r6, #0          @ prev_row for vertical shadow
        mov r7, #0          @ y = 0..7
      y_lp:
        ldrb r8, [r4], #1   @ cur_row (bit 7 = x=0)
        @ shadow_mask = ((cur_row >> 1) | (prev_row >> 1) | prev_row) & ~cur_row
        lsr r0, r8, #1
        orr r0, r0, r6
        orr r0, r0, r6, lsr #1
        bic r9, r0, r8      @ r9 = shadow bitmask
        mov r0, #0          @ packed 32-bit row (8 x 4bpp pixels)
        mov r2, #0          @ x = 0..7
      x_lp:
        rsb r3, r2, #7
        mov r12, #1
        lsl r3, r12, r3     @ bit = 1 << (7 - x)
        tst r8, r3
        movne r12, #2       @ fg = 2
        bne px_ok
        tst r9, r3
        movne r12, #3       @ shadow = 3
        moveq r12, #1       @ bg = 1
      px_ok:
        lsl r3, r2, #2      @ x * 4
        orr r0, r0, r12, lsl r3
        add r2, r2, #1
        cmp r2, #8
        blo x_lp
        str r0, [r1], #4
        mov r6, r8
        add r7, r7, #1
        cmp r7, #8
        blo y_lp
        subs r5, r5, #1
        bne g_lp
        @ Clear SBB 23 (2 KiB tilemap) to TILE_BLANK (256)
        ldr r1, ={BG3_MAP_DST}
        ldr r0, ={(TILE_BLANK << 16) | TILE_BLANK}
        mov r2, #512
      z_map:
        str r0, [r1], #4
        subs r2, r2, #1
        bne z_map
        @ Configure BG3_B (normal prio 2, 0 scroll) & enable BG3 bit 0x0800
        ldr r1, ={BG3HOFS_B}
        mov r0, #0
        str r0, [r1]
        ldr r1, ={BG3CNT_B}
        ldr r0, ={BG3CNT_NORMAL}
        strh r0, [r1]
        ldr r1, ={SAVED_DISPCNT_SUB}
        ldr r0, [r1]
        cmp r0, #0
        orrne r0, r0, #0x800
        strne r0, [r1]
        ldr r1, ={DISPCNT_B}
        ldr r0, [r1]
        orr r0, r0, #0x800
        str r0, [r1]
        pop {{r4-r9, pc}}
        """,
        CLEANUP - INIT,
    )

    # 2. CLEANUP (called from battle bundle cleanup_code)
    emit(
        CLEANUP,
        f"""
        push {{r0-r3, lr}}
        ldr r1, ={DISPCNT_B}
        ldr r0, [r1]
        bic r0, r0, #0x800
        str r0, [r1]
        ldr r1, ={BG3CNT_B}
        mov r0, #3
        strh r0, [r1]
        ldr r1, ={BG3_MAP_DST}
        mov r0, #0
        mov r2, #512
      cl_map:
        str r0, [r1], #4
        subs r2, r2, #1
        bne cl_map
        ldr r1, ={base + STATE}
        str r0, [r1]
        pop {{r0-r3, pc}}
        """,
        UPDATE_HOOK - CLEANUP,
    )

    # 3. UPDATE_HOOK (replaces ov0 0x021735D0 `push {r3-r11, lr}`):
    #    Handles SELECT toggle, tab switching, dismiss, and input pause while open.
    emit(
        UPDATE_HOOK,
        f"""
        push {{r4-r7, lr}}
        mov r4, r0
        mov r5, r1
        ldr r6, ={base + STATE}
        str r4, [r6, #0x10]
        @ Check UI hidden/rewards flags ([ctrl + 0x1d72] & 0x680)
        add r0, r4, #0x1d00
        ldrh r0, [r0, #0x72]
        tst r0, #0x680
        bne force_close
        @ Read pad edge trigger (curr & ~prev) from 0x02114E30
        ldr r1, ={PAD_OBJ}
        ldrh r2, [r1]
        ldrh r3, [r1, #2]
        bic r7, r2, r3
        ldr r0, [r6]
        cmp r0, #0
        bne is_open
        @ Popup closed: check SELECT (0x0004)
        tst r7, #0x0004
        beq run_native
        @ Open popup!
        mov r0, #1
        str r0, [r6]
        mov r0, #0
        str r0, [r6, #4]
        ldr r1, ={DISPCNT_B}
        ldr r0, [r1]
        str r0, [r6, #8]
        bic r0, r0, #0x1600       @ hide BG1 (cards) + BG2 (menus) + OBJ (sprites)
        orr r0, r0, #0x0800       @ ensure BG3 ON
        str r0, [r1]
        ldr r1, ={BG3CNT_B}
        ldr r0, ={BG3CNT_POPUP}   @ prio 0 (on top)
        strh r0, [r1]
        mov r0, r4
        bl {base + DRAW_POPUP}
        pop {{r4-r7, pc}}
      is_open:
        @ Check dismiss: SELECT (0x0004) | B (0x0002) | A (0x0001)
        tst r7, #0x0007
        bne close_absorb
        @ Check tab switch: LEFT(0x20) | RIGHT(0x10) | R(0x100) | L(0x200)
        tst r7, #0x0330
        beq open_done
        ldr r0, [r6, #4]
        eor r0, r0, #1
        str r0, [r6, #4]
        mov r0, r4
        bl {base + DRAW_POPUP}
      open_done:
        pop {{r4-r7, pc}}
      close_absorb:
        mov r0, #0
        str r0, [r6]
        ldr r0, [r6, #8]
        orr r0, r0, #0x1E00       @ restore BG1 + BG2 + OBJ + BG3
        ldr r1, ={DISPCNT_B}
        str r0, [r1]
        ldr r1, ={BG3CNT_B}
        ldr r0, ={BG3CNT_NORMAL}  @ back to prio 2
        strh r0, [r1]
        mvn r0, #0
        str r0, [r6, #0x0C]       @ force immediate micro-icon redraw
        mov r0, r4
        bl {base + DRAW_ICONS}
        pop {{r4-r7, pc}}
      force_close:
        ldr r0, [r6]
        cmp r0, #0
        beq run_native
        mov r0, #0
        str r0, [r6]
        ldr r0, [r6, #8]
        bic r0, r0, #0x0800
        orr r0, r0, #0x1600
        ldr r1, ={DISPCNT_B}
        str r0, [r1]
        ldr r1, ={BG3CNT_B}
        ldr r0, ={BG3CNT_NORMAL}
        strh r0, [r1]
      run_native:
        mov r0, r4
        mov r1, r5
        pop {{r4-r7, lr}}
        push {{r3-r11, lr}}
        b 0x021735D4
        """,
        RENDER_HOOK - UPDATE_HOOK,
    )

    # 4. RENDER_HOOK (replaces ov0 0x021741B0 `add sp, sp, #0xbc`; sl = ctrl):
    emit(
        RENDER_HOOK,
        f"""
        push {{r0-r4, lr}}
        ldr r4, ={base + STATE}
        add r0, sl, #0x1d00
        ldrh r0, [r0, #0x72]
        tst r0, #0x680
        beq visible_ui
        @ Battle UI hidden/rewards -> turn off BG3_B cleanly
        ldr r1, ={DISPCNT_B}
        ldr r0, [r1]
        bic r0, r0, #0x800
        str r0, [r1]
        mvn r0, #0
        str r0, [r4, #0x0C]
        b rend_done
      visible_ui:
        ldr r0, [r4]
        cmp r0, #0
        bne rend_done
        ldr r1, ={DISPCNT_B}
        ldr r0, [r1]
        orr r0, r0, #0x800
        str r0, [r1]
        ldr r1, ={BG3CNT_B}
        ldr r0, ={BG3CNT_NORMAL}
        strh r0, [r1]
        mov r0, sl
        bl {base + DRAW_ICONS}
      rend_done:
        pop {{r0-r4, lr}}
        add sp, sp, #0xbc
        b 0x021741B4
        """,
        DRAW_ICONS - RENDER_HOOK,
    )

    # 5. DRAW_ICONS(r0=ctrl): Dirty-checked always-on micro-icon drawer onto SBB 23.
    emit(
        DRAW_ICONS,
        f"""
        push {{r4-r11, lr}}
        mov r4, r0
        @ Compute quick hash over all party_count rows' (row_top, flags, +0x14, +0x18, +0x24, +0x58)
        bl 0x0200F398
        mov r10, r0                @ r10 = game_data
        mov r5, #0x81              @ rolling hash
        mov r6, #0                 @ slot = 0..party_count-1
        ldr r7, ={RECORDS}
      h_lp:
        cmp r6, #{party_count}
        bhs h_done
        ldr r0, ={compact_list_addr}
        ldrb r0, [r0, r6]
        ldr r1, ={STRIDE}
        mla r8, r1, r0, r7         @ r8 = ui_rec for display row r6
        ldr r1, [r8, #0x4C]        @ pid
        ldr r2, [r8, #0x48]        @ row_top
        ldr r3, [r8, #0x24]        @ active flags
        eor r5, r5, r2, ror #3
        eor r5, r5, r3, ror #7
        add r5, r5, r1
        mov r0, r10
        bl 0x0200FF2C
        cmp r0, #0
        beq h_nxt
        ldr r9, [r0, #0x138]
        cmp r9, #0
        beq h_nxt
        ldr r0, [r9, #0x14]
        eor r5, r5, r0
        ldr r0, [r9, #0x18]
        eor r5, r5, r0, ror #5
        ldr r0, [r9, #0x58]
        eor r5, r5, r0, ror #11
        ldrb r0, [r9, #0x24]
        eor r5, r5, r0, lsl #17
        add r5, r5, #0x35
      h_nxt:
        add r6, r6, #1
        b h_lp
      h_done:
        ldr r0, ={base + STATE}
        ldr r1, [r0, #0x0C]
        cmp r1, r5
        beq di_ret                 @ unchanged -> 0 VRAM writes!
        str r5, [r0, #0x0C]
        @ Clear SBB 23 visible 32x24 rows (768 halfwords = 384 words) to TILE_BLANK
        ldr r1, ={BG3_MAP_DST}
        ldr r0, ={(TILE_BLANK << 16) | TILE_BLANK}
        mov r2, #384
      di_clr:
        str r0, [r1], #4
        subs r2, r2, #1
        bne di_clr
        @ Draw each row's icons
        mov r6, #0
      row_lp:
        cmp r6, #{party_count}
        bhs di_ret
        ldr r0, ={compact_list_addr}
        ldrb r0, [r0, r6]
        ldr r1, ={STRIDE}
        mla r8, r1, r0, r7
        ldr r1, [r8, #0x4C]        @ pid
        ldr r9, [r8, #0x48]        @ row_top (pixels)
        cmp r9, #192
        bhs row_nxt
        ldr r11, [r8, #0x24]       @ bit 2 = is_active
        mov r0, r10
        bl 0x0200FF2C
        cmp r0, #0
        beq row_nxt
        ldr r0, [r0, #0x138]
        cmp r0, #0
        beq row_nxt
        ldr r1, ={base + STATE + 0x20}
        bl {base + EXTRACT_ICONS}
        mov r5, r0                 @ r5 = icon count
        lsr r9, r9, #3             @ row_top // 8
        add r9, r9, #1             @ ty0 = (row_top // 8) + 1
        ldr r3, ={BG3_MAP_DST}
        ldr r2, ={base + STATE + 0x20}
        tst r11, #4
        bne active_card
        @ Inactive 28px card: up to 6 icons at (16,ty0),(17,ty0),(16,ty0+1),(17,ty0+1),(27,ty0),(27,ty0+1)
        cmp r5, #0
        beq row_nxt
        mov r4, #0
      in_lp:
        cmp r4, r5
        bhs row_nxt
        cmp r4, #6
        bhs row_nxt
        lsl r0, r4, #1
        ldrh r0, [r2, r0]
        cmp r4, #5
        cmpeq r5, #6
        ldrhi r0, ={(5 << 12) | (TILE_ICONS_BASE + IC_MORE)}
        @ Pick (tx, ty) from slot r4 (zero addeq r*,r9,#* to avoid 0x0289xxxx linker alias!)
        mov r12, #0
        cmp r4, #0; moveq r1, #16
        cmp r4, #1; moveq r1, #17
        cmp r4, #2; moveq r1, #16; moveq r12, #1
        cmp r4, #3; moveq r1, #17; moveq r12, #1
        cmp r4, #4; moveq r1, #27
        cmp r4, #5; moveq r1, #27; moveq r12, #1
        add r12, r9, r12
        cmp r12, #24
        bhs in_nxt
        add r1, r1, r12, lsl #5
        lsl r1, r1, #1
        strh r0, [r3, r1]
      in_nxt:
        add r4, r4, #1
        b in_lp
      active_card:
        @ Active 52px card: compact "SL" badge at (29, ty0+4), (30, ty0+4)
        add r12, r9, #4
        cmp r12, #24
        bhs act_ic
        add r1, r12, #0
        lsl r1, r1, #5
        add r1, r1, #29
        lsl r1, r1, #1
        ldr r0, ={(5 << 12) | (TILE_ICONS_BASE + IC_SEL_L)}
        strh r0, [r3, r1]
        add r1, r1, #2
        ldr r0, ={(5 << 12) | (TILE_ICONS_BASE + IC_SEL_R)}
        strh r0, [r3, r1]
      act_ic:
        @ Up to 12 icons in 4x3 grid: tx=27..30, ty=ty0..ty0+2
        mov r4, #0
      ac_lp:
        cmp r4, r5
        bhs row_nxt
        cmp r4, #12
        bhs row_nxt
        lsl r0, r4, #1
        ldrh r0, [r2, r0]
        cmp r4, #11
        cmpeq r5, #12
        ldrhi r0, ={(5 << 12) | (TILE_ICONS_BASE + IC_MORE)}
        and r1, r4, #3
        add r1, r1, #27
        add r12, r9, r4, lsr #2
        cmp r12, #24
        bhs ac_nxt
        add r1, r1, r12, lsl #5
        lsl r1, r1, #1
        strh r0, [r3, r1]
      ac_nxt:
        add r4, r4, #1
        b ac_lp
      row_nxt:
        add r6, r6, #1
        b row_lp
      di_ret:
        pop {{r4-r11, pc}}
        """,
        EXTRACT_ICONS - DRAW_ICONS,
    )

    # 6. EXTRACT_ICONS(r0=status_ptr, r1=out_u16_buf) -> returns count in r0 (max 15)
    emit(
        EXTRACT_ICONS,
        f"""
        push {{r4-r9, lr}}
        mov r4, r0          @ status
        mov r5, r1          @ out_buf
        mov r6, #0          @ count
        ldr r7, [r4, #0x58] @ 10 packed signed 3-bit stages
        ldr r8, [r4, #0x14] @ flags1
        ldr r9, [r4, #0x18] @ flags2

        @ Macro helper pattern: push tile entry (r0) if r6 < 15
        @ 1. Tension (+0x24: 1..3 -> TEN, 4 -> TEN_MAX)
        ldrb r0, [r4, #0x24]
        cmp r0, #0
        beq chk_atk
        cmp r0, #4
        ldrhs r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_TEN_MAX)}
        ldrlo r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_TEN)}
        strh r0, [r5], #2
        add r6, r6, #1

      chk_atk:
        @ Stage 0: ATK (bits 0..2)
        lsl r0, r7, #29
        asr r0, r0, #29
        cmp r0, #0
        ble chk_def
        cmp r0, #2
        ldrge r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_ATK_UP2)}
        ldrlt r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_ATK_UP1)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_def:
        @ Stage 1: DEF (bits 3..5)
        lsl r0, r7, #26
        asr r0, r0, #29
        cmp r0, #0
        ble chk_agi
        cmp r0, #2
        ldrge r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_DEF_UP2)}
        ldrlt r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_DEF_UP1)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_agi:
        @ Stage 2: AGI (bits 6..8)
        lsl r0, r7, #23
        asr r0, r0, #29
        cmp r0, #0
        ble chk_mgt
        cmp r0, #2
        ldrge r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_AGI_UP2)}
        ldrlt r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_AGI_UP1)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_mgt:
        @ Stage 4: MGT (bits 12..14)
        lsl r0, r7, #17
        asr r0, r0, #29
        cmp r0, #0
        ble chk_mnd
        ldr r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_MGT_UP)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_mnd:
        @ Stage 5: MND (bits 15..17)
        lsl r0, r7, #14
        asr r0, r0, #29
        cmp r0, #0
        ble chk_spl
        ldr r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_MND_UP)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_spl:
        @ Stage 6: SPL (bits 18..20)
        lsl r0, r7, #11
        asr r0, r0, #29
        cmp r0, #0
        ble chk_brh
        ldr r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_SPL_UP)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_brh:
        @ Stage 7: BRH (bits 21..23)
        lsl r0, r7, #8
        asr r0, r0, #29
        cmp r0, #0
        ble chk_eva
        ldr r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_BRH_UP)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_eva:
        @ Stages 3 (CHM), 8 (BLK), 9 (EVA) positive -> IC_EVA_UP
        lsl r0, r7, #20; asr r0, r0, #29; cmp r0, #0; bgt add_eva
        lsl r0, r7, #5;  asr r0, r0, #29; cmp r0, #0; bgt add_eva
        lsl r0, r7, #2;  asr r0, r0, #29; cmp r0, #0; ble chk_frc
      add_eva:
        ldr r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_EVA_UP)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_frc:
        @ Active Fource (+0x18 bit 7)
        tst r9, #0x80
        beq chk_bnc
        ldr r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_FOURCE)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_bnc:
        @ Bounce (+0x14 b9) or Reverse Cycle (+0x14 b26)
        ldr r0, =0x04000200
        tst r8, r0
        beq chk_reg
        ldr r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_BOUNCE)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_reg:
        @ HP Regen (+0x14 b31) or MP Regen (+0x14 b30)
        tst r8, #0xC0000000
        beq chk_spb
        ldr r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_REGEN)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_spb:
        @ Special buffs: +0x14(AlmaM/Vanish/FeelBn/RotStp = 0x38400000) or +0x18(FireB/IceB/HolyIm/Twocus/0MP/RoughT/Knight = 0x0F0E)
        ldr r0, =0x38400000
        tst r8, r0
        bne add_spb
        ldr r0, =0x00000F0E
        tst r9, r0
        beq chk_atk_dn
      add_spb:
        cmp r6, #15
        bhs ex_done
        ldr r0, ={(2 << 12) | (TILE_ICONS_BASE + IC_SPECIAL)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_atk_dn:
        cmp r6, #15; bhs ex_done
        lsl r0, r7, #29; asr r0, r0, #29; cmp r0, #0; bge chk_def_dn
        ldr r0, ={(3 << 12) | (TILE_ICONS_BASE + IC_ATK_DN)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_def_dn:
        cmp r6, #15; bhs ex_done
        lsl r0, r7, #26; asr r0, r0, #29; cmp r0, #0; bge chk_agi_dn
        ldr r0, ={(3 << 12) | (TILE_ICONS_BASE + IC_DEF_DN)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_agi_dn:
        cmp r6, #15; bhs ex_done
        lsl r0, r7, #23; asr r0, r0, #29; cmp r0, #0; bge chk_mag_dn
        ldr r0, ={(3 << 12) | (TILE_ICONS_BASE + IC_AGI_DN)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_mag_dn:
        cmp r6, #15; bhs ex_done
        tst r9, #0x10; bne add_mag_dn   @ Eerie Light
        lsl r0, r7, #17; asr r0, r0, #29; cmp r0, #0; blt add_mag_dn
        lsl r0, r7, #14; asr r0, r0, #29; cmp r0, #0; blt add_mag_dn
        lsl r0, r7, #11; asr r0, r0, #29; cmp r0, #0; blt add_mag_dn
        lsl r0, r7, #8;  asr r0, r0, #29; cmp r0, #0; bge chk_gen_dn
      add_mag_dn:
        ldr r0, ={(3 << 12) | (TILE_ICONS_BASE + IC_MAG_DN)}
        strh r0, [r5], #2; add r6, r6, #1

      chk_gen_dn:
        cmp r6, #15; bhs ex_done
        lsl r0, r7, #20; asr r0, r0, #29; cmp r0, #0; blt add_gen_dn
        lsl r0, r7, #5;  asr r0, r0, #29; cmp r0, #0; blt add_gen_dn
        lsl r0, r7, #2;  asr r0, r0, #29; cmp r0, #0; bge ex_done
      add_gen_dn:
        ldr r0, ={(3 << 12) | (TILE_ICONS_BASE + IC_GEN_DN)}
        strh r0, [r5], #2; add r6, r6, #1

      ex_done:
        mov r0, r6
        pop {{r4-r9, pc}}
        """,
        DRAW_POPUP - EXTRACT_ICONS,
    )

    # 7. DRAW_POPUP(r0=ctrl): Renders full bilingual DQ11 Buff Inspector onto SBB 23!
    emit(
        DRAW_POPUP,
        f"""
        push {{r4-r11, lr}}
        mov r4, r0
        @ Clear SBB 23 visible 32x24 to TILE_BLANK
        ldr r5, ={BG3_MAP_DST}
        ldr r0, ={(TILE_BLANK << 16) | TILE_BLANK}
        mov r1, #384
      p_clr:
        str r0, [r5], #4
        subs r1, r1, #1
        bne p_clr
        @ Draw 32x24 9-slice window frame at tx=0..31, ty=0..23 (Bank 4)
        ldr r5, ={BG3_MAP_DST}
        mov r6, #0          @ ty = 0..23
      f_y:
        mov r7, #0          @ tx = 0..31
      f_x:
        mov r0, #3
        cmp r6, #0; moveq r0, #0
        cmp r6, #23; moveq r0, #6
        mov r2, #1
        cmp r7, #0; moveq r2, #0
        cmp r7, #31; moveq r2, #2
        add r0, r0, r2
        ldr r1, ={(4 << 12) | TILE_FRAME_BASE}
        add r0, r0, r1
        add r1, r7, r6, lsl #5
        lsl r1, r1, #1
        strh r0, [r5, r1]
        add r7, r7, #1
        cmp r7, #32
        blo f_x
        add r6, r6, #1
        cmp r6, #24
        blo f_y

        @ Draw header (ty=1, tx=1, Gold Bank 5) & footer (ty=22, tx=1, White Bank 4)
        ldr r6, ={base + STATE}
        ldr r7, [r6, #4]            @ tab (0=party, 1=foes)
        cmp r7, #0
        ldreq r0, ={base + DATA_STRINGS + offs['hdr_party']}
        ldrne r0, ={base + DATA_STRINGS + offs['hdr_foes']}
        mov r1, #1
        mov r2, #1
        mov r3, #5
        bl {base + PRINT_STR}

        ldr r0, ={base + DATA_STRINGS + offs['footer']}
        mov r1, #1
        mov r2, #22
        mov r3, #4
        bl {base + PRINT_STR}

        bl 0x0200F398
        mov r8, r0                  @ r8 = game_data
        cmp r7, #0
        bne tab_foes

        @ --- TAB 0: ALL 1..6 PARTY MEMBERS (3 rows each at ty = 3 + i*3) ---
        mov r6, #0
        ldr r9, ={actor_list_addr}
      pt_lp:
        cmp r6, #{party_count}
        bhs pop_done
        ldrb r1, [r9, r6]           @ pid in exact display order
        mov r0, r8
        bl 0x0200FF2C
        cmp r0, #0
        beq pt_nxt
        mov r10, r0                 @ r10 = actor
        add r11, r6, r6, lsl #1     @ i * 3
        add r11, r11, #3            @ ty = 3 + i*3
        @ Print ally name at (tx=1, ty=r11, White Bank 4, max 18 chars)
        ldr r0, [r10, #0x134]
        mov r1, #1
        mov r2, r11
        mov r3, #4
        bl {base + PRINT_DQ9_NAME}
        @ Print Tension + all effects
        ldr r0, [r10, #0x138]
        cmp r0, #0
        beq pt_nxt
        mov r1, r11
        add r1, r1, #1              @ start_ty = ty + 1
        mov r2, #2                  @ max_lines = 2
        bl {base + DRAW_ACTOR_EFFECTS}
      pt_nxt:
        add r6, r6, #1
        b pt_lp

      tab_foes:
        @ --- TAB 1: ACTIVE ENEMIES (0xC0..0xC7 via 0x0200FE00, 2 rows each, max 9 -> ty = 3..20) ---
        mov r6, #0xC0               @ enemy physical ID
        mov r9, #0                  @ visible enemy row count
      fo_lp:
        cmp r6, #0xC8
        bhs fo_end
        cmp r9, #9
        bhs fo_end
        add r0, r8, #8
        ldr r0, [r0, r6, lsl #2]
        cmp r0, #0
        beq fo_nxt
        mov r10, r0
        ldr r1, [r10, #0x138]
        cmp r1, #0
        beq fo_nxt
        ldrh r0, [r1, #0]           @ current HP > 0 (alive enemy)
        cmp r0, #0
        beq fo_nxt
        lsl r11, r9, #1
        add r11, r11, #3            @ ty = 3 + row*2
        ldr r0, [r10, #0x134]
        mov r1, #1
        mov r2, r11
        mov r3, #4
        bl {base + PRINT_DQ9_NAME}
        ldr r0, [r10, #0x138]
        add r1, r11, #1             @ start_ty = ty + 1
        mov r2, #1                  @ max_lines = 1
        bl {base + DRAW_ACTOR_EFFECTS}
        add r9, r9, #1
      fo_nxt:
        add r6, r6, #1
        b fo_lp
      fo_end:
        cmp r9, #0
        bne pop_done
        ldr r0, ={base + DATA_STRINGS + offs['no_foes']}
        mov r1, #1
        mov r2, #4
        mov r3, #4
        bl {base + PRINT_STR}
      pop_done:
        pop {{r4-r11, pc}}
        """,
        DRAW_ACTOR_EFFECTS - DRAW_POPUP,
    )

    # 8. DRAW_ACTOR_EFFECTS(r0=status, r1=start_ty, r2=max_lines):
    #    Prints Tension on header line (start_ty-1, tx=21) + all active stat stages,
    #    Fource, +0x14 & +0x18 buffs/debuffs/ailments with remaining turns!
    emit(
        DRAW_ACTOR_EFFECTS,
        f"""
        push {{r4-r11, lr}}
        sub sp, sp, #16
        @ sp+0: cur_tx, sp+4: cur_ty, sp+8: end_ty, sp+12: any_printed
        mov r4, r0                  @ r4 = status
        mov r0, #1
        str r0, [sp, #0]
        str r1, [sp, #4]
        add r2, r1, r2
        str r2, [sp, #8]
        mov r0, #0
        str r0, [sp, #12]

        @ 0. Tension badge on header row (start_ty - 1, tx=21, Gold Bank 5)
        ldrb r5, [r4, #0x24]
        cmp r5, #0
        beq ae_stages
        ldr r0, ={base + DATA_STRINGS + offs['ten']}
        mov r1, #21
        ldr r2, [sp, #4]
        sub r2, r2, #1
        mov r3, #5
        bl {base + PRINT_STR}
        @ Format 5 / 20 / 50 / 100 into scratch buf
        ldr r6, ={base + STATE + 0x40}
        cmp r5, #1; moveq r0, #'5'; strbeq r0, [r6]; moveq r0, #0; strbeq r0, [r6, #1]
        cmp r5, #2; moveq r0, #'2'; strbeq r0, [r6]; moveq r0, #'0'; strbeq r0, [r6, #1]; moveq r0, #0; strbeq r0, [r6, #2]
        cmp r5, #3; moveq r0, #'5'; strbeq r0, [r6]; moveq r0, #'0'; strbeq r0, [r6, #1]; moveq r0, #0; strbeq r0, [r6, #2]
        cmp r5, #4; moveq r0, #'1'; strbeq r0, [r6]; moveq r0, #'0'; strbeq r0, [r6, #1]; moveq r0, #'0'; strbeq r0, [r6, #2]; moveq r0, #0; strbeq r0, [r6, #3]
        mov r0, r6
        mov r1, #25
        ldr r2, [sp, #4]
        sub r2, r2, #1
        mov r3, #5
        bl {base + PRINT_STR}

      ae_stages:
        @ 1. Loop 10 stat stages from DATA_STAGE_TBL (shift, ctr_off, str_off)
        ldr r5, ={base + DATA_STAGE_TBL}
        mov r6, #0
        ldr r7, [r4, #0x58]
      st_lp:
        cmp r6, #10
        bhs ae_fource
        ldrb r0, [r5, #0]           @ shift
        rsb r1, r0, #29
        lsl r0, r7, r1
        asr r8, r0, #29             @ r8 = signed stage (-2..+2)
        cmp r8, #0
        beq st_nxt
        @ Format "<lbl>+2(4t)" into scratch buffer (base+STATE+0x40)
        ldrh r0, [r5, #2]
        ldr r1, ={base + DATA_STRINGS}
        add r0, r1, r0
        ldr r9, ={base + STATE + 0x40}
      cp_st:
        ldrb r1, [r0], #1
        cmp r1, #0
        strbne r1, [r9], #1
        bne cp_st
        cmp r8, #0
        movgt r1, #'+'
        movlt r1, #'-'
        rsblt r8, r8, #0
        strb r1, [r9], #1
        add r1, r8, #'0'
        strb r1, [r9], #1
        @ Append "(Nt)" if counter > 0
        ldrb r0, [r5, #1]
        ldrb r1, [r4, r0]
        cmp r1, #0
        beq st_term
        cmp r1, #9
        movhi r1, #9
        mov r0, #'('
        strb r0, [r9], #1
        add r1, r1, #'0'
        strb r1, [r9], #1
        mov r0, #'t'
        strb r0, [r9], #1
        mov r0, #')'
        strb r0, [r9], #1
      st_term:
        mov r0, #0
        strb r0, [r9]
        @ Palette: 2=Green if stage > 0 else 3=Red
        ldrb r0, [r5, #0]
        rsb r1, r0, #29
        lsl r0, r7, r1
        asr r0, r0, #29
        cmp r0, #0
        movgt r2, #2
        movlt r2, #3
        ldr r0, ={base + STATE + 0x40}
        mov r1, sp
        bl {base + PRINT_TOKEN}
      st_nxt:
        add r5, r5, #4
        add r6, r6, #1
        b st_lp

      ae_fource:
        @ 2. Active Fource (+0x18 bit 7, type in +0x22 bits 9..11 = 1..5, ctr +0x6A)
        ldr r0, [r4, #0x18]
        tst r0, #0x80
        beq ae_b14
        ldrh r0, [r4, #0x22]
        lsr r0, r0, #9
        and r0, r0, #7
        cmp r0, #1
        blo ae_b14
        cmp r0, #5
        bhi ae_b14
        sub r0, r0, #1
        adr r1, frc_tbl
        lsl r0, r0, #1
        ldrh r0, [r1, r0]
        ldr r1, ={base + DATA_STRINGS}
        add r0, r1, r0
        ldr r9, ={base + STATE + 0x40}
      cp_fr:
        ldrb r1, [r0], #1
        cmp r1, #0
        strbne r1, [r9], #1
        bne cp_fr
        ldrb r1, [r4, #0x6A]
        cmp r1, #0
        beq fr_term
        cmp r1, #9
        movhi r1, #9
        mov r0, #'('
        strb r0, [r9], #1
        add r1, r1, #'0'
        strb r1, [r9], #1
        mov r0, #'t'
        strb r0, [r9], #1
        mov r0, #')'
        strb r0, [r9], #1
      fr_term:
        mov r0, #0
        strb r0, [r9]
        ldr r0, ={base + STATE + 0x40}
        mov r1, sp
        mov r2, #5                  @ Gold Bank 5
        bl {base + PRINT_TOKEN}
        b ae_b14
      frc_tbl:
        .hword {offs['frc_0']}, {offs['frc_1']}, {offs['frc_2']}, {offs['frc_3']}, {offs['frc_4']}, 0

      ae_b14:
        @ 3. Bitmask +0x14 table (buffs + ailments)
        ldr r5, ={base + DATA_BIT14_TBL}
        ldr r7, [r4, #0x14]
      b14_lp:
        ldr r0, [r5, #0]
        cmp r0, #0
        beq ae_b18
        tst r7, r0
        beq b14_nxt
        ldrh r0, [r5, #6]
        ldr r1, ={base + DATA_STRINGS}
        add r0, r1, r0
        ldr r9, ={base + STATE + 0x40}
      cp_14:
        ldrb r1, [r0], #1
        cmp r1, #0
        strbne r1, [r9], #1
        bne cp_14
        ldrb r0, [r5, #4]           @ ctr_off
        cmp r0, #0
        beq t14_end
        ldrb r1, [r4, r0]
        cmp r1, #0
        beq t14_end
        cmp r1, #9
        movhi r1, #9
        mov r0, #'('
        strb r0, [r9], #1
        add r1, r1, #'0'
        strb r1, [r9], #1
        mov r0, #'t'
        strb r0, [r9], #1
        mov r0, #')'
        strb r0, [r9], #1
      t14_end:
        mov r0, #0
        strb r0, [r9]
        ldr r0, ={base + STATE + 0x40}
        mov r1, sp
        ldrb r2, [r5, #5]           @ pal_bank
        bl {base + PRINT_TOKEN}
      b14_nxt:
        add r5, r5, #8
        b b14_lp

      ae_b18:
        @ 4. Bitmask +0x18 table (special buffs + Eerie Light + Rage)
        ldr r5, ={base + DATA_BIT18_TBL}
        ldr r7, [r4, #0x18]
      b18_lp:
        ldr r0, [r5, #0]
        cmp r0, #0
        beq ae_check_none
        tst r7, r0
        beq b18_nxt
        ldrh r0, [r5, #6]
        ldr r1, ={base + DATA_STRINGS}
        add r0, r1, r0
        ldr r9, ={base + STATE + 0x40}
      cp_18:
        ldrb r1, [r0], #1
        cmp r1, #0
        strbne r1, [r9], #1
        bne cp_18
        ldrb r0, [r5, #4]
        cmp r0, #0
        beq t18_end
        ldrb r1, [r4, r0]
        cmp r1, #0
        beq t18_end
        cmp r1, #9
        movhi r1, #9
        mov r0, #'('
        strb r0, [r9], #1
        add r1, r1, #'0'
        strb r1, [r9], #1
        mov r0, #'t'
        strb r0, [r9], #1
        mov r0, #')'
        strb r0, [r9], #1
      t18_end:
        mov r0, #0
        strb r0, [r9]
        ldr r0, ={base + STATE + 0x40}
        mov r1, sp
        ldrb r2, [r5, #5]
        bl {base + PRINT_TOKEN}
      b18_nxt:
        add r5, r5, #8
        b b18_lp

      ae_check_none:
        ldr r0, [sp, #12]
        cmp r0, #0
        bne ae_done
        ldr r0, ={base + DATA_STRINGS + offs['none']}
        mov r1, #1
        ldr r2, [sp, #4]
        mov r3, #4
        bl {base + PRINT_STR}
      ae_done:
        add sp, sp, #16
        pop {{r4-r11, pc}}
        """,
        PRINT_STR - DRAW_ACTOR_EFFECTS,
    )

    # 9. PRINT_STR(r0=str_ptr, r1=tx, r2=ty, r3=pal_bank): prints custom-encoded string onto SBB 23
    emit(
        PRINT_STR,
        f"""
        push {{r4-r6, lr}}
        ldr r4, ={BG3_MAP_DST}
        lsl r3, r3, #12
      ps_lp:
        ldrb r5, [r0], #1
        cmp r5, #0
        beq ps_done
        cmp r1, #31
        bhs ps_done
        cmp r5, #0x20
        movlo r5, #0x20
        cmp r5, #0x8F
        movhi r5, #'?'
        sub r5, r5, #0x20
        ldr r6, ={TILE_FONT_BASE}
        add r5, r5, r6
        orr r5, r5, r3
        add r6, r1, r2, lsl #5
        lsl r6, r6, #1
        strh r5, [r4, r6]
        add r1, r1, #1
        b ps_lp
      ps_done:
        pop {{r4-r6, pc}}
        """,
        PRINT_DQ9_NAME - PRINT_STR,
    )

    # 10. PRINT_DQ9_NAME(r0=dq9_name_ptr, r1=tx, r2=ty, r3=pal_bank):
    #     Decodes DQ9 inline accent tags like <'e> -> 0x80 (é), <`e> -> è, <^e> -> ê, etc.
    emit(
        PRINT_DQ9_NAME,
        f"""
        push {{r4-r8, lr}}
        cmp r0, #0
        beq pn_done
        ldr r4, ={BG3_MAP_DST}
        lsl r3, r3, #12
        mov r8, #18                 @ max 18 chars so it never collides with Ten:XX at tx=21
      pn_lp:
        cmp r8, #0
        beq pn_done
        ldrb r5, [r0], #1
        cmp r5, #0
        beq pn_done
        cmp r5, #'<'
        bne pn_emit
        @ Peek tag: <accent char> (e.g. <'e>, <`a>, <^o>, <"i>, <,c>)
        ldrb r6, [r0]
        ldrb r7, [r0, #1]
        ldrb r12, [r0, #2]
        cmp r12, #'>'
        bne pn_skip_tag
        add r0, r0, #3
        mov r5, r7
        cmp r6, #0x27               @ acute '
        bne pn_gr
        cmp r7, #'e'; moveq r5, #0x80
        cmp r7, #'E'; moveq r5, #0x8C
        b pn_emit
      pn_gr:
        cmp r6, #0x60               @ grave `
        bne pn_cf
        cmp r7, #'e'; moveq r5, #0x81
        cmp r7, #'a'; moveq r5, #0x84
        cmp r7, #'u'; moveq r5, #0x8A
        cmp r7, #'A'; moveq r5, #0x8D
        b pn_emit
      pn_cf:
        cmp r6, #'^'
        bne pn_tr
        cmp r7, #'e'; moveq r5, #0x82
        cmp r7, #'a'; moveq r5, #0x85
        cmp r7, #'i'; moveq r5, #0x87
        cmp r7, #'o'; moveq r5, #0x89
        cmp r7, #'u'; moveq r5, #0x8B
        b pn_emit
      pn_tr:
        cmp r6, #0x22               @ diaeresis "
        bne pn_cd
        cmp r7, #'e'; moveq r5, #0x83
        cmp r7, #'i'; moveq r5, #0x88
        b pn_emit
      pn_cd:
        cmp r6, #','
        bne pn_emit
        cmp r7, #'c'; moveq r5, #0x86
        cmp r7, #'C'; moveq r5, #0x8E
        b pn_emit
      pn_skip_tag:
        ldrb r5, [r0], #1
        cmp r5, #0
        beq pn_done
        cmp r5, #'>'
        bne pn_skip_tag
        b pn_lp
      pn_emit:
        cmp r5, #0x20
        movlo r5, #0x20
        cmp r5, #0x8F
        movhi r5, #'?'
        sub r5, r5, #0x20
        ldr r6, ={TILE_FONT_BASE}
        add r5, r5, r6
        orr r5, r5, r3
        add r6, r1, r2, lsl #5
        lsl r6, r6, #1
        strh r5, [r4, r6]
        add r1, r1, #1
        sub r8, r8, #1
        b pn_lp
      pn_done:
        pop {{r4-r8, pc}}
        """,
        PRINT_TOKEN - PRINT_DQ9_NAME,
    )

    # 11. PRINT_TOKEN(r0=token_str, r1=cursor_ptr [tx, ty, end_ty, any], r2=pal_bank):
    #     Word-wraps token onto current line (tx=2..29) or advances to next line (< end_ty).
    emit(
        PRINT_TOKEN,
        f"""
        push {{r4-r8, lr}}
        mov r4, r0
        mov r5, r1
        mov r6, r2
        @ Compute token length
        mov r7, #0
      ptk_len:
        ldrb r0, [r4, r7]
        cmp r0, #0
        addne r7, r7, #1
        bne ptk_len
        ldr r1, [r5, #0]            @ cur_tx
        ldr r2, [r5, #4]            @ cur_ty
        ldr r8, [r5, #8]            @ end_ty
        add r0, r1, r7
        cmp r0, #31
        bls ptk_fit
        @ Wrap to next line
        mov r1, #1
        add r2, r2, #1
      ptk_fit:
        cmp r2, r8
        bhs ptk_done                @ out of lines for this actor
        str r2, [r5, #4]
        add r0, r1, r7
        add r0, r0, #1              @ trailing space separator
        str r0, [r5, #0]
        mov r0, #1
        str r0, [r5, #12]           @ any_printed = 1
        mov r0, r4
        mov r3, r6
        bl {base + PRINT_STR}
      ptk_done:
        pop {{r4-r8, pc}}
        """,
        DATA_PALETTES - PRINT_TOKEN,
    )

    return out


def data(base, language):
    stage_tbl, bit14_tbl, bit18_tbl, pool, _ = build_tables_and_strings(language)

    def pad4(b):
        return b + bytes((-len(b)) % 4)

    return [
        (base + DATA_PALETTES, pad4(build_palettes())),
        (base + DATA_ICONS, pad4(build_icons_and_frame())),
        (base + DATA_FONT_1BPP, pad4(build_font_1bpp())),
        (base + DATA_STAGE_TBL, pad4(stage_tbl)),
        (base + DATA_BIT14_TBL, pad4(bit14_tbl)),
        (base + DATA_BIT18_TBL, pad4(bit18_tbl)),
        (base + DATA_STRINGS, pad4(pool)),
        (base + STATE, bytes(128)),
    ]


def patches(base):
    return [
        (0x021735D0, asm(f"b {base + UPDATE_HOOK}", 0x021735D0), asm("push {r3-r11, lr}", 0x021735D0)),
        (0x021741B0, asm(f"b {base + RENDER_HOOK}", 0x021741B0), asm("add sp, sp, #0xbc", 0x021741B0)),
    ]
