# Historical Water’s Edition patch source. See README.md in this directory.
"""Part A of v28/v29: Compact, vertically centered 8x8 weapon/shield/fisticuffs inline icons (<ICN=%d>).

Placed inside sec[4]'s unused tail 0x023D5D70..0x023D6000 (zero ArenaHi impact).
Hooks the end of ARM9's text tag parser at 0x0204DCE0 (`streq r0, [sp, #0x34]` ->
`beq ICN_HANDLER`) to render crisp 8x8 1bpp icon bitmaps vertically centered on
the battle font line (`py = cursor_y + 2 + dy`, matching the 6px capital band
`cursor_y + 3..8` with exact center `cursor_y + 5.5` and a 4px gap between rows)
directly into any text window's 4bpp 8x8 tile canvas (`[sl + 8]`) using the
current `<PLTT=%d>` colour index (`[sp + 0x40]`, so usable skills are white and
unusable skills are automatically gray!) with ZERO OAM sprites used.

Icon IDs 1..14 match DQ9's exact skilltree IDs:
  1=Sword, 2=Spear, 3=Knife, 4=Wand, 5=Whip, 6=Staff,
  7=Claw, 8=Fan, 9=Axe, 10=Hammer, 11=Boomerang, 12=Bow,
  13=Shield, 14=Fisticuffs.
"""
from build_mod import asm

BASE = 0x023D5D70
LIMIT = 0x023D6000
ICN_HANDLER = BASE
ICN_STR = BASE + 0x128       # "ICN=\0" (padded to 8 bytes -> 0x023D5E98)
ICN_BITMAPS = BASE + 0x130   # 14 x 8 = 112 bytes (0x023D5EA0..0x023D5F10 <= 0x023D6000)

# Crisp 8x8 1bpp icons (bit 0 = leftmost pixel, centered vertically in 0..7)
ICONS_8X8 = [
    # 1: Sword
    [
        "......##",
        ".....###",
        "....###.",
        "...###..",
        ".#.##...",
        "..###...",
        ".#..#...",
        "#.......",
    ],
    # 2: Spear
    [
        "......##",
        ".....###",
        "....####",
        "....##..",
        "...#....",
        "..#.....",
        ".#......",
        "#.......",
    ],
    # 3: Knife
    [
        "........",
        "......#.",
        ".....##.",
        "....###.",
        "..#.###.",
        "...##...",
        "..#..#..",
        ".#......",
    ],
    # 4: Wand
    [
        "....###.",
        "...#####",
        "...#####",
        "....###.",
        "...#....",
        "..#.....",
        ".#......",
        "#.......",
    ],
    # 5: Whip
    [
        "..####..",
        ".#....#.",
        ".#..#..#",
        "..#..#.#",
        ".....#.#",
        "....##..",
        "..##....",
        ".##.....",
    ],
    # 6: Staff
    [
        "......##",
        ".....###",
        "....##..",
        "...##...",
        "..##....",
        ".##.....",
        "###.....",
        "##......",
    ],
    # 7: Claw
    [
        "........",
        "..#.#.#.",
        ".#.#.#.#",
        ".#.#.#.#",
        "..#####.",
        "..#####.",
        "...###..",
        "...###..",
    ],
    # 8: Fan
    [
        "........",
        "..####..",
        ".######.",
        "########",
        "########",
        ".#.##.#.",
        "..####..",
        "...##...",
    ],
    # 9: Axe
    [
        "..#..#..",
        "..#####.",
        "..#####.",
        "..#####.",
        "..#..#..",
        "..#.....",
        "..#.....",
        "..#.....",
    ],
    # 10: Hammer
    [
        ".######.",
        "########",
        "########",
        ".######.",
        "...##...",
        "...##...",
        "...##...",
        "...##...",
    ],
    # 11: Boomerang
    [
        ".#####..",
        "#######.",
        "....###.",
        ".....##.",
        ".....##.",
        "......##",
        "......##",
        ".......#",
    ],
    # 12: Bow
    [
        "........",
        "..##....",
        ".#.#....",
        "#..#..#.",
        "########",
        "#..#..#.",
        ".#.#....",
        "..##....",
    ],
    # 13: Shield
    [
        ".######.",
        "########",
        "##....##",
        "##....##",
        "##....##",
        ".######.",
        "..####..",
        "...##...",
    ],
    # 14: Fisticuffs
    [
        "........",
        "..#.#.#.",
        ".#######",
        "########",
        "##.#####",
        ".#######",
        "..#####.",
        "...###..",
    ],
]


def pack_14_icons_8x8():
    """Pack all 14 crisp 8x8 1bpp bitmaps (14 x 8 = 112 bytes)."""
    assert len(ICONS_8X8) == 14
    blob = bytearray()
    for rows in ICONS_8X8:
        assert len(rows) == 8
        for r in rows:
            assert len(r) == 8
            mask = 0
            for x, ch in enumerate(r):
                if ch == "#":
                    mask |= 1 << x
            blob.append(mask)
    assert len(blob) == 14 * 8 == 112
    return bytes(blob)


def compiled(rom=None):
    bitmaps = pack_14_icons_8x8()
    # Hooked at arm9 0x0204DCE0 (`streq r0, [sp, #0x34]` -> `beq ICN_HANDLER`).
    # Context in 0x0204D090:
    #   sl = window object ([sl+8]=4bpp tile buf, [sl+0xa8]=w_tiles, [sl+0xaa]=h_tiles)
    #   r5 = cursor X (px), r6 = cursor Y (px)
    #   [sp+0x34] = matched flag (currently 1), [sp+0x40] = <PLTT=N> color
    #   [sp+0xdc] = tag cursor ptr, [sp+0xe0] = parsed integer output
    #   [sp+0x00] = already reserved 5th arg slot for 0x0204FC50!
    handler = asm(
        f"""
        mov r0, #1
        str r0, [sp]
        ldr r2, ={ICN_STR}
        mov r0, sl
        add r1, sp, #0xdc
        add r3, sp, #0xe0
        bl 0x0204FC50
        cmp r0, #0
        streq r0, [sp, #0x34]
        beq 0x0204DCE4
        ldrsh r0, [sp, #0xe0]
        sub r0, r0, #1
        cmp r0, #14
        bhs icn_ret
        ldr r1, [sl, #8]
        cmp r1, #0
        beq icn_adv
        ldr r2, [sp, #0x40]
        and r2, r2, #15
        push {{r4-r11, lr}}
        ldr r4, ={ICN_BITMAPS}
        add r4, r4, r0, lsl #3  @ bitmap ptr = ICN_BITMAPS + idx * 8
        mov r7, r1              @ tile_buf
        ldrsh r8, [sl, #0xa8]   @ w_tiles
        lsl r9, r8, #3          @ w_px
        ldrsh r11, [sl, #0xaa]
        lsl r11, r11, #3        @ h_px
        mov lr, #0              @ dy = 0..7
      y_lp:
        ldrb r12, [r4], #1      @ 8-bit row mask
        add r3, r6, lr
        add r3, r3, #2          @ py = cursor_y + 2 + dy (centered with 6px text line!)
        cmp r3, r11
        bhs y_nxt
        @ row_tile_base = tile_buf + (py>>3)*w_tiles*32 + (py&7)*4
        lsr r0, r3, #3
        mul r0, r8, r0
        add r0, r7, r0, lsl #5
        and r1, r3, #7
        add r1, r0, r1, lsl #2  @ r1 = row base ptr
        mov r3, #0              @ dx = 0..7
      x_lp:
        mov r0, #1
        tst r12, r0, lsl r3
        beq x_nxt
        add r0, r5, r3          @ px = cursor_x + dx
        cmp r0, r9
        bhs x_nxt
        @ dst_byte = r1 + (px>>3)*32 + ((px&7)>>1)
        lsr r10, r0, #3
        add r10, r1, r10, lsl #5
        and r0, r0, #7
        add r10, r10, r0, lsr #1
        add r0, r5, r3          @ check parity of px
        tst r0, #1
        ldrb r0, [r10]
        biceq r0, r0, #0x0f
        orreq r0, r0, r2
        bicne r0, r0, #0xf0
        orrne r0, r0, r2, lsl #4
        strb r0, [r10]
      x_nxt:
        add r3, r3, #1
        cmp r3, #8
        blo x_lp
      y_nxt:
        add lr, lr, #1
        cmp lr, #8
        blo y_lp
        pop {{r4-r11, lr}}
      icn_adv:
        add r5, r5, #10
      icn_ret:
        b 0x0204DCE4
        .ltorg
        """,
        ICN_HANDLER,
    )
    assert len(handler) <= ICN_STR - ICN_HANDLER, (len(handler), ICN_STR - ICN_HANDLER)
    assert ICN_BITMAPS + len(bitmaps) <= LIMIT
    return [
        (ICN_HANDLER, handler),
        (ICN_STR, b"ICN=\0\0\0\0"),
        (ICN_BITMAPS, bitmaps),
    ]


def patches():
    return [
        ("arm9", 0x0204DCE0, asm(f"beq 0x{ICN_HANDLER:08X}", 0x0204DCE0), asm("streq r0, [sp, #0x34]", 0x0204DCE0), "arm9 <ICN=%d> tag hook"),
    ]
