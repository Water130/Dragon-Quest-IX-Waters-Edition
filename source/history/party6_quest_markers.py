# Historical Water’s Edition patch source. See README.md in this directory.
"""v55: 3-State Side-Quest Markers (3D Field Overhead + Top-Screen 2D Minimap).

Displays crisp, color-coded side-quest markers above every active quest-giver NPC
(visible from a distance across the 3D field) AND at their exact position on the
top-screen 2D minimap:
  - Status 1 (Blue   '!'): Side quest available to accept (or repeatable quest ready)
  - Status 2 (Purple '?'): Side quest accepted / in progress
  - Status 3 (Green  '✓'): Side quest ready to turn in (disappears once turned in)

Zero ArenaHi impact & zero overlap with existing mod sections:
  - Standalone 4 KiB payload `water/qmark.bin` loaded on first field load into
    unused 8 MiB RAM `0x02700000..0x02701000` (above the 3 MiB EXP heap
    `0x02401000..0x02700000`, well below DTCM `0x027E0000`).
  - Tiny 8 MiB probe + loader + 5 relays occupy 196 bytes across 3 verified
    unused trailing zero pads in sec[4] (`0x023D5838..0x023D5880`,
    `0x023D59C0..0x023D5A00`, `0x023D5BB8..0x023D5C00`).
  - ArenaHi (`0x023D1000`) and boot heap floor (`0x0012D0F4`) stay 100% untouched.
  - Custom 3-frame 24x24 4bpp sprite `quest_mk.spr` added to `data/bin/icon.nsarc`
    and loaded into unused FieldManager sprite slot 1 (`FieldManager + 0x2C18`).
  - 3 custom 16x16 4bpp minimap tiles uploaded on-demand into verified-free
    Sub OBJ VRAM `0x06603C00` (tiles `0x1E0, 0x1E4, 0x1E8`) using free Sub OBJ
    Palette Bank 13 (`0x050007A0`) and free Sub OAM slots `0x75..0x7C`.
  - Vanilla close-range blue speech bubble is cleanly suppressed whenever a
    quest marker is active on that NPC (keeping A-button talk 100% intact).
"""
import struct
from build_mod import asm

QMARK_BASE = 0x02780000
QMARK_SIZE = 0x4000  # 16 KiB (0x02780000..0x02784000; 100% clear of 0x02701000..0x02705020 palettes & 0x027E0000 DTCM!)
QMARK_GUARD_ADDR = QMARK_BASE + QMARK_SIZE - 4  # 0x02783FFC
QMARK_GUARD_VAL = 0x514D3650  # 'P6MQ'

# Verified unused trailing zero pads in sec[4] (0x023D5000..0x023D6000)
SEC4_GAP_A = 0x023D5838  # 72 B (0x023D5838..0x023D5880, tail of minimap_dots Gap B)
SEC4_GAP_B = 0x023D59C0  # 64 B (0x023D59C0..0x023D5A00, tail of cutscene Gap 4)
SEC4_GAP_C = 0x023D5BB8  # 72 B (0x023D5BB8..0x023D5C00, tail of cutscene Gap 5)
PROBE_8MB_WORD = 0x023DC2FC  # Same unused word used by party6_extended_memory.py

# Hardware / Engine constants (EU YDQP)
QUEST_MGR = 0x02109418
TRIGGER_MGR = 0x02108844
CUR_MAP_ID_ADDR = 0x020FB3F0    # u16 current field map ID (returned by 0x02012FF4)
OV17_TALK_PARAM = 0x021D83A8    # u16 read at ov17:0x021a4d58 for kind=0 ctx+0x14

SUB_OBJ_VRAM_BASE = 0x06603C00  # 100% free (tiles 0x1E0..0x1EB, 384 B)
SUB_OBJ_TILE_BASE = 0x1E0       # 0x3C00 // 32
SUB_OBJ_PAL_BANK = 13
SUB_OBJ_PAL_ADDR = 0x05000600 + SUB_OBJ_PAL_BANK * 0x20  # 0x050007A0
SUB_OAM_SLOT_BASE = 0x75        # 0x75..0x7F (11 free slots) + 0x4A..0x52 (9 free slots) = 20 slots!
SUB_OAM_SLOT_ALT = 0x4A

# Fixed data layout inside water/qmark.bin (0x02700000..0x02704000):
DATA_TILES = QMARK_BASE + 0xC80       # 384 B (3 x 16x16 4bpp tiles)
DATA_PAL = QMARK_BASE + 0xE00         #  32 B (16 x RGB555 colors)
DATA_OAM_CELLS = QMARK_BASE + 0xE20   #  24 B (3 x 8-byte Sub OAM cell defs)
DATA_SPR_PATH = QMARK_BASE + 0xE38    #  24 B ("ARC:quest_mk.spr\0")
RT_DESC = QMARK_BASE + 0xE50          #  40 B (scratch SpriteDesc template)
RT_CACHE = QMARK_BASE + 0xE80         #  64 B:
                                      #   +0x00: cached_map_id (u32, 0xFFFFFFFF = invalid)
                                      #   +0x04: cached_tick (u32)
                                      #   +0x08: npc_count (u32, 0..8)
                                      #   +0x0C: frame_cnt (u32)
                                      #   +0x10: entries[8] of (u16 npc_id, u16 status)
RT_DOOR_CACHE = QMARK_BASE + 0xEC0    # 260 B (0xEC0..0xFC4):
                                      #   +0x00: door_count (u32, 0..16)
                                      #   +0x04: doors[16] of (s32 fx_x, s32 fx_y, s32 fx_z, u32 status)
DATA_INDOOR_DB = QMARK_BASE + 0x1000  # ~11.5 KiB (0x1000..0x3FFC = 12,284 B max)


def rgb555(r, g, b):
    return (r & 31) | ((g & 31) << 5) | ((b & 31) << 10)


PALETTE_16 = [
    0x7C1F,              # 0: transparent key
    rgb555(2, 2, 4),     # 1: crisp dark outline
    rgb555(31, 31, 31),  # 2: pure white specular highlight
    # Blue (!)
    rgb555(2, 9, 25),    # 3: deep blue shadow
    rgb555(4, 18, 31),   # 4: vivid azure blue
    rgb555(11, 26, 31),  # 5: bright cyan-blue
    rgb555(22, 30, 31),  # 6: ice highlight
    # Purple (?)
    rgb555(12, 3, 22),   # 7: deep violet shadow
    rgb555(20, 7, 30),   # 8: rich royal purple
    rgb555(26, 14, 31),  # 9: bright violet-magenta
    rgb555(30, 23, 31),  # 10: pastel lilac highlight
    # Green (OK)
    rgb555(2, 14, 5),    # 11: deep emerald shadow
    rgb555(5, 24, 9),    # 12: vivid emerald green
    rgb555(13, 30, 14),  # 13: bright mint green
    rgb555(24, 31, 24),  # 14: soft mint highlight
    rgb555(6, 6, 10),    # 15: subtle dark accent
]

ART_24_EXCL = [
    "........................",
    "........########........",
    ".......#44433322#.......",
    ".......#4W333221#.......",
    ".......#4W332221#.......",
    ".......#33322211#.......",
    ".......#33222211#.......",
    "........#322211#........",
    "........#322211#........",
    "........#222211#........",
    "........#222111#........",
    ".........#2211#.........",
    ".........#2211#.........",
    ".........#2111#.........",
    ".........#1111#.........",
    "..........####..........",
    "........................",
    ".........######.........",
    "........#4W3221#........",
    "........#332211#........",
    "........#222111#........",
    "........#111111#........",
    ".........######.........",
    "........................",
]

ART_24_QUEST = [
    "........................",
    "......############......",
    ".....#444433332222#.....",
    "....#44W33322221111#....",
    "....#4W32#....#3211#....",
    "....#3321#....#3211#....",
    "....#2211#....#3211#....",
    ".....####.....#3211#....",
    ".............#32211#....",
    "...........##32211#.....",
    ".........##432211#......",
    "........#432211##.......",
    "........#32211#.........",
    "........#22111#.........",
    "........#11111#.........",
    ".........#####..........",
    "........................",
    "........######..........",
    ".......#4W3221#.........",
    ".......#332211#.........",
    ".......#222111#.........",
    ".......#111111#.........",
    "........######..........",
    "........................",
]

ART_24_CHECK = [
    "........................",
    "........................",
    "...................###..",
    "..................#443#.",
    ".................#4W321#",
    "................#4W3211#",
    "...............#433211#.",
    "..............#432211#..",
    ".............#432211#...",
    "..###.......#432211#....",
    ".#443#.....#432211#.....",
    "#4W321#...#432211#......",
    "#432211#.#432211#.......",
    ".#322111#322111#........",
    "..#22111221111#.........",
    "...#211111111#..........",
    "....#1111111#...........",
    ".....#11111#............",
    "......#111#.............",
    ".......###..............",
    "........................",
    "........................",
    "........................",
    "........................",
]

ART_16_EXCL = [
    "................",
    ".....######.....",
    "....#4W3221#....",
    "....#432211#....",
    "....#322211#....",
    ".....#3211#.....",
    ".....#2211#.....",
    ".....#2111#.....",
    "......####......",
    "................",
    ".....######.....",
    "....#4W3211#....",
    "....#322111#....",
    "....#111111#....",
    ".....######.....",
    "................",
]

ART_16_QUEST = [
    "....########....",
    "...#4W332211#...",
    "..#432#..#321#..",
    "..#221#..#321#..",
    "...###...#211#..",
    "........#3211#..",
    "......##3211#...",
    ".....#43211#....",
    ".....#2111#.....",
    "......####......",
    "................",
    ".....#####......",
    "....#4W211#.....",
    "....#21111#.....",
    ".....#####......",
    "................",
]

ART_16_CHECK = [
    "................",
    "................",
    "............###.",
    "...........#4W3#",
    "..........#4321#",
    ".........#4321#.",
    "..###...#4321#..",
    ".#4W3#.#4321#...",
    "#43211#3211#....",
    ".#32112211#.....",
    "..#211111#......",
    "...#1111#.......",
    "....#11#........",
    ".....##.........",
    "................",
    "................",
]


def _render_grid(art, base_idx):
    w = len(art[0])
    lut = {".": 0, "#": 1, "W": 2, "1": base_idx, "2": base_idx + 1, "3": base_idx + 2, "4": base_idx + 3}
    out = []
    for row in art:
        assert len(row) == w
        out.append([lut[c] for c in row])
    return out


def build_spr_bytes(fuki_com_q_bytes: bytes, enhanced=False) -> bytes:
    """Build native 24x24 3-frame 4bpp .spr reusing fuki_com_q.spr's exact 150-byte anim footer."""
    footer = fuki_com_q_bytes[-150:]
    assert footer[30:34] == struct.pack("<I", 2), "Unexpected fuki_com_q.spr footer"

    frames = [
        _render_grid(ART_24_EXCL, 3),    # Frame 0: Blue !
        _render_grid(ART_24_QUEST, 7),   # Frame 1: Purple ?
        _render_grid(ART_24_CHECK, 11),  # Frame 2: Green OK
    ]
    subspecs = [
        (0, 0, 1, 1),   # (0,0)  16x16
        (16, 0, 0, 0),  # (16,0)  8x8
        (16, 8, 0, 1),  # (16,8)  8x16
        (0, 16, 1, 0),  # (0,16) 16x8
    ]
    buf = bytearray()
    if enhanced:
        from party6_books import badge, scroll
        frames.extend((badge(frames[0]),scroll()))
    buf += struct.pack("<HH", len(frames), 3)
    for grid in frames:
        buf += struct.pack("<HHI", 24, 24, 4)
        for sx, sy, wl, hl in subspecs:
            bw, bh = 8 << wl, 8 << hl
            buf += struct.pack("<HHHH", sx, sy, wl, hl)
            for y in range(sy, sy + bh):
                for x in range(sx, sx + bw, 2):
                    lo = grid[y][x] & 0xF
                    hi = grid[y][x + 1] & 0xF
                    buf.append(lo | (hi << 4))
    buf += struct.pack("<I", 16)
    buf += struct.pack("<16H", *(PALETTE_16[:15]+[rgb555(31,4,5)] if enhanced else PALETTE_16))
    if enhanced:
        # Track 1 is an array of frame indices, durations and graphic IDs.
        # The old fourth step pointed back at the purple question mark.
        assert struct.unpack_from('<13I',footer,98)==(4,1,2,3,0,30,30,30,30,0,1,2,1)
        footer=footer[:98]+struct.pack('<16I',5,1,2,3,4,0,*([30]*5),0,1,2,3,4)
    buf += footer
    assert len(buf) == len(fuki_com_q_bytes)+(668 if enhanced else 0)
    return bytes(buf)


def build_minimap_tiles(enhanced=False) -> bytes:
    """Build 3 x 16x16 4bpp 1D-mapped NDS OBJ tiles (3 x 128 = 384 B)."""
    grids = [
        _render_grid(ART_16_EXCL, 3),    # Tile 0x1E0: Blue !
        _render_grid(ART_16_QUEST, 7),   # Tile 0x1E4: Purple ?
        _render_grid(ART_16_CHECK, 11),  # Tile 0x1E8: Green OK
    ]
    if enhanced:
        from party6_books import badge
        grids.append(badge(grids[0]))
    out = bytearray()
    for grid in grids:
        for ty in (0, 8):
            for tx in (0, 8):
                for y in range(ty, ty + 8):
                    for x in range(tx, tx + 8, 2):
                        lo = grid[y][x] & 0xF
                        hi = grid[y][x + 1] & 0xF
                        out.append(lo | (hi << 4))
    assert len(out) == len(grids)*128
    return bytes(out)


def build_qmark_bin(indoor_db_bytes=b"", shelves=None, solo=None):
    """Assemble standalone 16 KiB `water/qmark.bin` linked at 0x02700000."""
    enhanced=shelves is not None
    size=0x8000 if enhanced else QMARK_SIZE
    buf = bytearray(size)
    assets=QMARK_BASE+0x4000
    tiles_at=assets if enhanced else DATA_TILES
    cells_at=assets+0x200 if enhanced else DATA_OAM_CELLS
    shelf_db=assets+0x240
    if enhanced:
        assert len(shelves)<=0x500
        buf[0x4240:0x4240+len(shelves)]=shelves
    if solo:
        assert enhanced and len(solo)<=0x37fc
        buf[0x4800:0x4800+len(solo)]=solo

    # Static assets
    tiles = build_minimap_tiles(enhanced)
    buf[tiles_at-QMARK_BASE:tiles_at-QMARK_BASE+len(tiles)] = tiles
    pal_bytes = struct.pack("<16H", *(PALETTE_16[:15]+[rgb555(31,4,5)] if enhanced else PALETTE_16))
    buf[DATA_PAL - QMARK_BASE : DATA_PAL - QMARK_BASE + len(pal_bytes)] = pal_bytes
    oam_cells = bytearray()
    for idx in range(4 if enhanced else 3):
        tile = SUB_OBJ_TILE_BASE + idx * 4
        oam_cells += struct.pack("<4H", 0x0000, 0x4000, tile | (SUB_OBJ_PAL_BANK << 12), 0x8080)
    buf[cells_at-QMARK_BASE:cells_at-QMARK_BASE+len(oam_cells)] = oam_cells
    spr_path = b"ARC:quest_mk.spr\x00"
    buf[DATA_SPR_PATH - QMARK_BASE : DATA_SPR_PATH - QMARK_BASE + len(spr_path)] = spr_path
    # Initialize RT_CACHE.cached_map_id = 0xFFFFFFFF so frame 1 always refreshes
    struct.pack_into("<I", buf, RT_CACHE - QMARK_BASE, 0xFFFFFFFF)
    if indoor_db_bytes:
        db_off = DATA_INDOOR_DB - QMARK_BASE
        assert DATA_INDOOR_DB + len(indoor_db_bytes) <= QMARK_GUARD_ADDR, (
            f"indoor DB overflow: {DATA_INDOOR_DB + len(indoor_db_bytes):#x} > {QMARK_GUARD_ADDR:#x}"
        )
        buf[db_off : db_off + len(indoor_db_bytes)] = indoor_db_bytes
    struct.pack_into("<I", buf, size-4, QMARK_GUARD_VAL)

    entries = {}
    cur = QMARK_BASE

    def emit(name, src):
        nonlocal cur
        blob = asm(src + "\n.ltorg\n", cur)
        assert cur + len(blob) <= (DATA_PAL if enhanced else DATA_TILES), (name,hex(cur+len(blob)))
        buf[cur - QMARK_BASE : cur - QMARK_BASE + len(blob)] = blob
        entries[name] = cur
        cur += len(blob)
        return entries[name]

    ZERO_CTX = emit("ZERO_CTX", """
        mov r1, #0
        mov r2, #13
      zc_lp:
        str r1, [r0], #4
        subs r2, r2, #1
        bne zc_lp
        bx lr
    """)

    HAS_CLEAR_OP = emit("HAS_CLEAR_OP", """
        cmp r0, #0
        bxeq lr
      hco_lp:
        ldrh r2, [r0]
        cmp r2, #127
        cmpne r2, #156
        beq hco_chk
        cmp r2, #157
        bne hco_nxt
        ldrh r3, [r0, #4]
        cmp r3, #2
        bne hco_nxt
      hco_chk:
        ldrh r3, [r0, #2]
        cmp r3, r1
        moveq r0, #1
        bxeq lr
      hco_nxt:
        ldr r0, [r0, #0x14]
        cmp r0, #0
        bne hco_lp
        mov r0, #0
        bx lr
    """)

    CHECK_EVENT_CLEAR = emit("CHECK_EVENT_CLEAR", f"""
        push {{r4-r7, lr}}
        mov r4, r0
        mov r5, r1
        mov r6, r2
        mov r7, r3
        mov r0, r7
        bl 0x{ZERO_CTX:08X}
        str r5, [r7, #8]
        mov r0, r4
        mov r1, #11
        mov r2, r7
        bl 0x020644a0
        cmp r0, #0
        popeq {{r4-r7, pc}}
        ldr r0, [r0, #0xc]
        mov r1, r6
        bl 0x{HAS_CLEAR_OP:08X}
        pop {{r4-r7, pc}}
    """)

    IS_READY_TURN_IN = emit("IS_READY_TURN_IN", f"""
        push {{r4-r10, lr}}
        sub sp, sp, #0x38
        mov r4, r0
        mov r5, r1
        mov r6, r2

        mov r0, sp
        bl 0x{ZERO_CTX:08X}
        str r5, [sp, #0]
        ldr r0, ={OV17_TALK_PARAM}
        ldrh r0, [r0]
        str r0, [sp, #0x14]

        mov r0, r4
        mov r1, #0
        mov r2, sp
        bl 0x020644a0
        cmp r0, #0
        beq irti_no

        ldr r7, [r0, #0xc]
        mov r0, r7
        mov r1, r6
        bl 0x{HAS_CLEAR_OP:08X}
        cmp r0, #0
        bne irti_yes

      irti_walk:
        cmp r7, #0
        beq irti_no
        ldrh r0, [r7]
        cmp r0, #118
        beq irti_op118
        cmp r0, #119
        beq irti_op119
      irti_next:
        ldr r7, [r7, #0x14]
        b irti_walk

      irti_op118:
        ldrh r8, [r7, #4]
        mov r0, sp
        bl 0x{ZERO_CTX:08X}
        str r5, [sp, #0]
        str r8, [sp, #0x14]
        bl 0x020421b0
        mov r9, r0
        ldr r10, [r9, #0x954]
        mov r0, #0
        str r0, [r9, #0x954]
        mov r0, r4
        mov r1, #1
        mov r2, sp
        bl 0x020644a0
        str r10, [r9, #0x954]
        cmp r0, #0
        beq irti_next
        ldr r8, [r0, #0xc]
        mov r0, r8
        mov r1, r6
        bl 0x{HAS_CLEAR_OP:08X}
        cmp r0, #0
        bne irti_yes
      irti_w1:
        cmp r8, #0
        beq irti_next
        ldrh r0, [r8]
        cmp r0, #119
        bne irti_w1_n
        mov r0, r4
        ldrh r1, [r8, #2]
        mov r2, r6
        mov r3, sp
        bl 0x{CHECK_EVENT_CLEAR:08X}
        cmp r0, #0
        bne irti_yes
      irti_w1_n:
        ldr r8, [r8, #0x14]
        b irti_w1

      irti_op119:
        mov r0, r4
        ldrh r1, [r7, #2]
        mov r2, r6
        mov r3, sp
        bl 0x{CHECK_EVENT_CLEAR:08X}
        cmp r0, #0
        bne irti_yes
        b irti_next

      irti_yes:
        mov r0, #1
        add sp, sp, #0x38
        pop {{r4-r10, pc}}
      irti_no:
        mov r0, #0
        add sp, sp, #0x38
        pop {{r4-r10, pc}}
    """)

    # Evaluate best status across all indoor quests behind a single building door:
    #   r0 = TRIGGER_MGR, r1 = quests_ptr (QuestRef[16B]), r2 = quest_count, r3 = cur_prog
    # Returns r0 = best status with priority: 3 (Green OK) > 1 (Blue !) > 2 (Purple ?) > 0
    repeat_door = """
        cmp r9, #3
        bge ed_next
        mov r0, r4
        mov r1, r10
        bl 0x0206e270
        cmp r0, #0
        movne r8, #4
        moveq r8, #1
        movne r9, #2
        moveq r9, #3
        b ed_next
    """ if enhanced else ""
    # A new quest takes precedence over a re-offer. A green check remains first.
    EVAL_DOOR = emit("EVAL_DOOR", f"""
        push {{r4-r11, lr}}
        sub sp, sp, #0x38
        mov r4, r0
        mov r5, r1
        mov r6, r2
        mov r7, r3
        mov r8, #0
        mov r9, #0

      ed_loop:
        cmp r6, #0
        beq ed_done
        ldrh r10, [r5, #0]
        mov r0, r4
        mov r1, r10
        bl 0x0206e130
        cmp r0, #1
        beq ed_st1
        cmp r0, #0
        beq ed_chk0
        cmp r0, #2
        beq ed_chk2
        b ed_next

      ed_chk0:
        ldrh r1, [r5, #2]
        cmp r7, r1
        blt ed_next
        ldrh r1, [r5, #4]
        ldr r2, =0xffff
        cmp r1, r2
        beq ed_chk0_dlc
        mov r0, r4
        bl 0x0206e130
        cmp r0, #3
        bne ed_next
      ed_chk0_dlc:
        ldrb r1, [r5, #6]
        tst r1, #1
        beq ed_chk0_cond
        mov r0, r4
        mov r1, r10
        bl 0x0206e2ec
        cmp r0, #0
        beq ed_next
      ed_chk0_cond:
        ldr r11, [r5, #8]
        cmp r11, #0
        beq ed_st1
        mov r0, sp
        bl 0x{ZERO_CTX:08X}
        mov r0, #0
        strb r0, [r4, #0x492]
        mov r0, r4
        mov r1, r11
        mov r2, sp
        bl 0x02064714
        cmp r0, #0
        beq ed_next
      ed_st1:
        {repeat_door}
        cmp r9, #2
        movlt r9, #2
        movlt r8, #1
        b ed_next

      ed_chk2:
        ldrb r11, [r5, #7]
        cmp r11, #0
        beq ed_st2
        ldr r10, [r5, #0xc]
        cmp r10, #0
        beq ed_st2
      ed_ti_lp:
        ldr r1, [r10], #4
        cmp r1, #1
        beq ed_st3
        cmp r1, #0
        beq ed_ti_next
        mov r0, sp
        bl 0x{ZERO_CTX:08X}
        mov r0, #0
        strb r0, [r4, #0x492]
        mov r0, r4
        ldr r1, [r10, #-4]
        mov r2, sp
        bl 0x02064714
        cmp r0, #0
        bne ed_st3
      ed_ti_next:
        subs r11, r11, #1
        bne ed_ti_lp
      ed_st2:
        cmp r9, #1
        movlt r9, #1
        movlt r8, #2
        b ed_next

      ed_st3:
        mov r8, #3
        b ed_done

      ed_next:
        add r5, r5, #16
        subs r6, r6, #1
        b ed_loop

      ed_done:
        mov r0, r8
        add sp, sp, #0x38
        pop {{r4-r11, pc}}
    """)

    repeat_npc = """
        mov r0, r6
        mov r1, r7
        bl 0x0206e270
        cmp r0, #0
        movne r10, #4
    """ if enhanced else ""
    priority = """
        mov r0, #0
        ldr r3, =0x02040103
        sub r2, r2, #1
        mov r2, r2, lsl #3
        mov r2, r3, lsr r2
        and r2, r2, #255
        sub r0, r10, #1
        mov r0, r0, lsl #3
        mov r0, r3, lsr r0
        and r0, r0, #255
        cmp r0, r2
        strhhi r10, [r1, #2]
        b rc_next
    """ if enhanced else ""
    REFRESH_CACHE = emit("REFRESH_CACHE", f"""
        push {{r4-r11, lr}}
        sub sp, sp, #0x38
        ldr r11, ={RT_CACHE}
        ldr r0, ={CUR_MAP_ID_ADDR}
        ldrh r10, [r0]
        ldr r1, [r11, #0xc]
        lsr r1, r1, #3

        ldr r2, [r11, #0]
        ldr r3, [r11, #4]
        cmp r2, r10
        cmpeq r3, r1
        beq rc_done

        str r10, [r11, #0]
        str r1, [r11, #4]
        mov r0, #0
        str r0, [r11, #8]
        ldr r2, ={RT_DOOR_CACHE}
        str r0, [r2, #0]

        bl 0x0202ae28
        bl 0x0202c518
        cmp r0, #0
        beq rc_done

        {"bl 0x02784800" if solo else ""}

        ldr r4, ={QUEST_MGR}
        ldr r5, [r4, #0xa0]
        ldr r6, ={TRIGGER_MGR}

      rc_node:
        cmp r5, #0
        beq rc_doors
        ldrh r9, [r5, #2]
        ldr r1, [r5, #4]
        lsl r7, r9, #23
        lsr r7, r7, #23
        and r8, r1, #0xff

        mov r0, r6
        mov r1, r7
        bl 0x0206e130
        cmp r0, #1
        beq rc_cand_1
        cmp r0, #0
        beq rc_chk_0
        cmp r0, #2
        beq rc_chk_2
        b rc_next

      rc_chk_0:
        tst r9, #0x400
        beq rc_chk_0_c
        mov r0, r6
        mov r1, r7
        bl 0x0206e2ec
        cmp r0, #0
        beq rc_next
      rc_chk_0_c:
        ldr r10, [r5, #8]
        cmp r10, #0
        beq rc_cand_1
        mov r0, sp
        bl 0x{ZERO_CTX:08X}
        str r8, [sp, #0]
        mov r0, #0
        strb r0, [r6, #0x492]
        mov r0, r6
        mov r1, r10
        mov r2, sp
        bl 0x02064714
        cmp r0, #0
        beq rc_next
      rc_cand_1:
        mov r10, #1
        {repeat_npc}
        b rc_merge

      rc_chk_2:
        mov r0, r6
        mov r1, r8
        mov r2, r7
        bl 0x{IS_READY_TURN_IN:08X}
        cmp r0, #0
        movne r10, #3
        moveq r10, #2

      rc_merge:
        ldr r2, [r11, #8]
        add r3, r11, #0x10
        mov r0, #0
      rc_find:
        cmp r0, r2
        bhs rc_append
        add r1, r3, r0, lsl #2
        ldrh r1, [r1]
        cmp r1, r8
        bne rc_find_n
        add r1, r3, r0, lsl #2
        ldrh r2, [r1, #2]
        {priority}
        @ Compare priority: 3 > 1 > 2 > 0 (flag-safe swap of 1 and 2 into r0/r3)
        mov r0, r10
        cmp r10, #1
        moveq r0, #2
        cmp r10, #2
        moveq r0, #1
        mov r3, r2
        cmp r2, #1
        moveq r3, #2
        cmp r2, #2
        moveq r3, #1
        cmp r0, r3
        strhhi r10, [r1, #2]
        b rc_next
      rc_find_n:
        add r0, r0, #1
        b rc_find
      rc_append:
        cmp r2, #8
        bhs rc_next
        add r1, r3, r2, lsl #2
        strh r8, [r1, #0]
        strh r10, [r1, #2]
        add r2, r2, #1
        str r2, [r11, #8]

      rc_next:
        ldr r5, [r5, #0xc]
        b rc_node

      @ --- Part B: Indoor Building Entrance Markers for current map ---
      rc_doors:
        ldr r0, ={CUR_MAP_ID_ADDR}
        ldrh r7, [r0]
        ldr r4, ={DATA_INDOOR_DB}
        ldrh r5, [r4, #0]
        cmp r5, #0
        beq rc_done
        add r4, r4, #4
      rc_map_lp:
        ldrh r0, [r4, #0]
        cmp r0, r7
        beq rc_map_hit
        add r4, r4, #8
        subs r5, r5, #1
        bne rc_map_lp
        b rc_done

      rc_map_hit:
        ldrh r5, [r4, #2]
        ldr r4, [r4, #4]
        cmp r5, #0
        beq rc_done

        @ Compute cur_prog = cur_major * 100 + cur_minor into r9
        bl 0x0200f398
        mov r8, r0
        bl 0x020107ac
        mov r9, r0
        mov r0, r8
        bl 0x020107e0
        mov r1, #100
        mla r9, r9, r1, r0

        ldr r8, ={RT_DOOR_CACHE}
        mov r10, #0

      rc_door_lp:
        cmp r5, #0
        beq rc_doors_end
        mov r0, r6
        ldr r1, [r4, #16]
        ldrh r2, [r4, #12]
        mov r3, r9
        bl 0x{EVAL_DOOR:08X}
        cmp r0, #0
        beq rc_door_next
        cmp r10, #16
        bhs rc_door_next
        add r1, r8, #4
        add r1, r1, r10, lsl #4
        ldr r2, [r4, #0]
        ldr r3, [r4, #4]
        str r2, [r1, #0]
        str r3, [r1, #4]
        ldr r2, [r4, #8]
        str r2, [r1, #8]
        str r0, [r1, #12]
        add r10, r10, #1

      rc_door_next:
        add r4, r4, #20
        subs r5, r5, #1
        b rc_door_lp

      rc_doors_end:
        str r10, [r8, #0]

      rc_done:
        add sp, sp, #0x38
        pop {{r4-r11, pc}}
    """)

    emit("HOOK_LOAD_SPRITE", f"""
        push {{r0-r4, lr}}
        add r4, r5, #0x88
        mov r0, r4
        bl 0x020471ac
        ldr r0, ={DATA_SPR_PATH}
        bl 0x020afd1c
        cmp r0, #0
        beq hls_done
        mov r1, r0
        mov r0, r4
        mov r2, r7
        bl 0x02047b50
        ldrb r0, [r4, #0x84]
        orr r0, r0, #2
        strb r0, [r4, #0x84]
        ldrsh r0, [r4, #0x82]
        cmp r0, #0
        movle r0, #0x1f
        strhle r0, [r4, #0x82]
      hls_done:
        pop {{r0-r4, lr}}
        ldr r1, =0x021d751f
        bx lr
    """)

    emit("HOOK_UNLOAD_SPRITE", f"""
        push {{r1-r3, lr}}
        add r0, r5, #0x2000
        add r0, r0, #0xc00
        add r0, r0, #0x18
        bl 0x020471ac
        ldr r1, ={RT_CACHE}
        mvn r0, #0
        str r0, [r1, #0]
        mov r0, #0
        str r0, [r1, #8]
        ldr r1, ={RT_DOOR_CACHE}
        str r0, [r1, #0]
        pop {{r1-r3, lr}}
        add r0, r5, #0x520
        bx lr
    """)

    emit("HOOK_SUPPRESS_VANILLA_BUBBLE", f"""
        cmp r4, #0
        bxeq lr
        add r0, sl, #0x3000
        ldrb r0, [r0, #0x6b4]
        cmp r0, #0
        bne hsb_ret
        push {{r0-r3, r12, lr}}
        bl 0x{REFRESH_CACHE:08X}
        ldr r3, ={RT_CACHE}
        ldr r2, [r3, #8]
        cmp r2, #0
        beq hsb_pop
        bl 0x0203cf5c
        add r1, sl, #0x3600
        ldrh r1, [r1, #0xb6]
        bl 0x0203dcf4
        cmp r0, #0
        beq hsb_pop
        ldr r0, [r0, #8]
        cmp r0, #0
        beq hsb_pop
        ldrh r0, [r0]
        ldr r3, ={RT_CACHE}
        ldr r2, [r3, #8]
        add r3, r3, #0x10
      hsb_lp:
        ldrh r1, [r3], #4
        cmp r1, r0
        moveq r4, #0
        beq hsb_pop
        subs r2, r2, #1
        bne hsb_lp
      hsb_pop:
        pop {{r0-r3, r12, lr}}
      hsb_ret:
        cmp r4, #0
        bx lr
    """)

    shelf_start = f"""
        ldr r10, ={shelf_db}
        ldr r1, ={CUR_MAP_ID_ADDR}
        ldrh r4, [r1]
      d3d_books:
        ldrh r0, [r10]
        cmp r0, #0
        beq d3d_done
        cmp r0, r4
        addne r10, r10, #16
        bne d3d_books
        ldr r0, [r10,#4]
        ldr r1, [r10,#8]
        ldr r2, [r10,#12]
        add r10, r10, #16
        str r0, [sp,#8]
        str r1, [sp,#12]
        str r2, [sp,#16]
        mov r5, #5
        b d3d_project
    """ if enhanced else ""
    emit("HOOK_DRAW_3D_MARKERS", f"""
        push {{r0-r11, lr}}
        sub sp, sp, #0x20

        ldr r11, ={RT_CACHE}
        ldr r0, [r11, #0xc]
        add r0, r0, #1
        str r0, [r11, #0xc]

        mov r0, r5
        bl 0x020535d8
        cmp r0, #0
        bne d3d_done
        add r0, sl, #0x3000
        ldr r0, [r0, #0x6fc]
        bl 0x02046b18
        cmp r0, #0
        beq d3d_done
        add r0, sl, #0x4000
        ldr r0, [r0, #0x80]
        cmp r0, #0
        bne d3d_done

        add r8, sl, #0x2000
        add r8, r8, #0xc00
        add r8, r8, #0x18
        ldrb r0, [r8, #0x84]
        tst r0, #1
        beq d3d_done
        mov r0, #3
        strb r0, [r8, #0x84]

        bl 0x{REFRESH_CACHE:08X}
        ldr r4, [r11, #8]
        {"" if enhanced else "cmp r4,#0; beq d3d_done"}

        bl 0x0200f398
        bl 0x020100cc
        mov r6, r0
        bl 0x0203cf5c
        mov r7, r0

        ldr r0, [r11, #0xc]
        lsr r0, r0, #4
        and r0, r0, #3
        cmp r0, #3
        moveq r0, #1
        rsb r9, r0, #0

        add r10, r11, #0x10
        {"cmp r4,#0; beq d3d_book_start" if enhanced else ""}
      d3d_loop:
        ldrh r1, [r10, #0]
        ldrh r5, [r10, #2]
        add r10, r10, #4
        cmp r5, #1
        blt d3d_next
        cmp r5, #{4 if enhanced else 3}
        bgt d3d_next

        mov r0, r7
        bl 0x0203df88
        cmp r0, #0
        beq d3d_next
        mov r11, r0

        ldr r1, [r11, #0x14]
        ldr r2, [r11, #0x18]
        orrs r1, r1, r2
        beq d3d_next

        add r0, sp, #8
        mov r1, r11
        bl 0x02040708
        ldr r1, [sp, #0xc]
        add r1, r1, #0x1800
        str r1, [sp, #0xc]
        mov r0, r11
        bl 0x02040548
        cmp r0, #0
        ldrne r1, [sp, #0xc]
        ldrne r0, [r0, #0x60]
        addne r1, r1, r0
        strne r1, [sp, #0xc]

      d3d_project:
        mov r0, r6
        add r1, sp, #8
        add r2, sp, #0
        add r3, sp, #4
        bl 0x0202ec94
        cmp r0, #0
        bne d3d_next

        ldr r1, [sp, #0]
        ldr r2, [sp, #4]
        sub r1, r1, #12
        {"cmp r5,#5; subeq r2,r2,#23; subne r2,r2,#26" if enhanced else "sub r2,r2,#26"}
        add r2, r2, r9

        mov r0, #1
        str r0, [r8, #0x74]
        sub r0, r5, #1
        str r0, [r8, #0x70]

        mov r0, r8
        lsl r1, r1, #12
        lsl r2, r2, #12
        mov r3, #0
        bl 0x0203a47c

        ldr r1, =0x04000444
        mov r2, #0
        str r2, [r1]
        mov r0, r8
        mov r1, #1
        bl 0x020473d8
        ldr r1, =0x04000448
        mov r2, #1
        str r2, [r1]

      d3d_next:
        {"cmp r5,#5; beq d3d_books" if enhanced else ""}
        subs r4, r4, #1
        bne d3d_loop
      d3d_book_start:
        {shelf_start}

      d3d_done:
        add sp, sp, #0x20
        pop {{r0-r11, lr}}
        b 0x0202ae28
    """)

    emit("HOOK_DRAW_MINIMAP_MARKERS", f"""
        bl 0x0202ae28
        bl 0x0202c550
        cmp r0, #0
        bne dmm_exit

        bl 0x{REFRESH_CACHE:08X}
        ldr r4, ={RT_CACHE}
        ldr r5, [r4, #8]
        ldr r0, ={RT_DOOR_CACHE}
        ldr r0, [r0, #0]
        adds r0, r0, r5
        beq dmm_exit

        ldr r0, ={tiles_at}
        ldr r1, ={SUB_OBJ_VRAM_BASE}
        ldr r2, [r0, #0x14]
        ldr r3, [r1, #0x14]
        cmp r2, r3
        beq dmm_pal
        mov r2, #{128 if enhanced else 96}
      dmm_vram_lp:
        ldr r3, [r0], #4
        str r3, [r1], #4
        subs r2, r2, #1
        bne dmm_vram_lp
      dmm_pal:
        ldr r0, ={DATA_PAL}
        ldr r1, ={SUB_OBJ_PAL_ADDR}
        mov r2, #8
      dmm_pal_lp:
        ldr r3, [r0], #4
        str r3, [r1], #4
        subs r2, r2, #1
        bne dmm_pal_lp

        add r0, sl, #0x110
        ldr r1, ={RT_DESC}
        mov r2, #10
      dmm_desc_lp:
        ldr r3, [r0], #4
        str r3, [r1], #4
        subs r2, r2, #1
        bne dmm_desc_lp
        ldr r1, ={RT_DESC}
        mov r0, #0x1000
        str r0, [r1, #0xc]
        str r0, [r1, #0x10]
        mov r0, #0
        strh r0, [r1, #0x1e]
        strb r0, [r1, #0x26]
        mov r0, #0xff
        strh r0, [r1, #0x20]
        mov r0, #{SUB_OBJ_PAL_BANK}
        strb r0, [r1, #0x25]

        @ Stack frame (+0x14 = 20 B):
        @   [sp,#0..#8] = (fx_x, fx_y, fx_z)
        @   [sp,#0xc]   = projected screen X
        @   [sp,#0x10]  = phase (0 = NPCs in RT_CACHE, 1 = building doors in RT_DOOR_CACHE)
        @ Note: caller's stack vars remain at [sp,#0x2c], [sp,#0x30], [sp,#0x7c], [sp,#0x80]!
        sub sp, sp, #0x14
        bl 0x0203cf5c
        mov r6, r0
        mov r7, #0
        str r7, [sp, #0x10]
        ldr r4, ={RT_CACHE}
        ldr r5, [r4, #8]
        add r8, r4, #0x10

      dmm_loop:
        cmp r5, #0
        beq dmm_switch_phase
        cmp r7, #20
        bhs dmm_loop_end
        ldr r0, [sp, #0x10]
        cmp r0, #0
        bne dmm_load_door

      @ Phase 0: Direct NPC marker
        ldrh r1, [r8, #0]
        ldrh fp, [r8, #2]
        add r8, r8, #4
        sub r5, r5, #1
        cmp fp, #1
        blt dmm_loop
        cmp fp, #{4 if enhanced else 3}
        bgt dmm_loop

        mov r0, r6
        bl 0x0203df88
        cmp r0, #0
        beq dmm_loop
        ldr r1, [r0, #0x14]
        ldr r2, [r0, #0x18]
        orrs r1, r1, r2
        beq dmm_loop

        mov r1, r0
        mov r0, sp
        bl 0x02040708
        b dmm_project

      @ Phase 1: Building Entrance marker (already in fx32!)
      dmm_load_door:
        ldr r0, [r8, #0]
        ldr r1, [r8, #4]
        ldr r2, [r8, #8]
        ldr fp, [r8, #12]
        add r8, r8, #16
        sub r5, r5, #1
        cmp fp, #1
        blt dmm_loop
        cmp fp, #{4 if enhanced else 3}
        bgt dmm_loop
        str r0, [sp, #0]
        str r1, [sp, #4]
        str r2, [sp, #8]

      dmm_project:
        ldr r4, [sl, #0x38]
        ldr r1, [sp, #0]
        smull r3, r2, r1, r4
        mov r0, #0x800
        adds r3, r3, r0
        mov r0, #0
        adc r1, r2, r0
        lsr r0, r3, #0xc
        orr r0, r0, r1, lsl #20
        bl 0x0200c670
        ldr r1, =0x45800000
        bl 0x0200c1c0
        bl 0x0200c5fc
        ldr r1, [sp, #0x2c]
        sub r0, r0, r1
        ldr r1, [sp, #0x30]
        add r0, r0, r1
        str r0, [sp, #0xc]

        ldrb r2, [sp, #0x80]
        cmp r2, #0
        ldreq r1, [sp, #8]
        ldrne r1, [sp, #4]
        smull r3, r2, r1, r4
        mov r0, #0x800
        adds r3, r3, r0
        mov r0, #0
        adc r1, r2, r0
        lsr r0, r3, #0xc
        orr r0, r0, r1, lsl #20
        bl 0x0200c670
        ldr r1, =0x45800000
        bl 0x0200c1c0
        bl 0x0200c5fc
        sub r0, r0, sb
        ldrb r2, [sp, #0x80]
        cmp r2, #0
        rsbne r0, r0, #0
        ldr r1, [sp, #0x7c]
        add r2, r0, r1

        ldr r1, [sp, #0xc]
        cmp r1, #4
        blt dmm_loop
        cmp r1, #252
        bgt dmm_loop
        cmp r2, #4
        blt dmm_loop
        cmp r2, #160
        bgt dmm_loop

        ldr r3, ={RT_DESC}
        ldr r0, ={cells_at}
        sub fp, fp, #1
        add r0, r0, fp, lsl #3
        str r0, [r3, #4]
        str r0, [r3, #8]
        sub r1, r1, #8
        sub r2, r2, #8
        lsl r1, r1, #12
        lsl r2, r2, #12
        str r1, [r3, #0x14]
        str r2, [r3, #0x18]
        cmp r7, #11
        addlt r0, r7, #{SUB_OAM_SLOT_BASE}
        addge r0, r7, #{SUB_OAM_SLOT_ALT - 11}
        strb r0, [r3, #0x22]
        add r0, sl, #0x94
        mov r1, r3
        bl 0x0205ac50
        add r7, r7, #1
        b dmm_loop

      dmm_switch_phase:
        ldr r0, [sp, #0x10]
        cmp r0, #0
        bne dmm_loop_end
        mov r0, #1
        str r0, [sp, #0x10]
        ldr r4, ={RT_DOOR_CACHE}
        ldr r5, [r4, #0]
        add r8, r4, #4
        b dmm_loop

      dmm_loop_end:
        add sp, sp, #0x14
      dmm_exit:
        add sp, sp, #0x40
        pop {{r3, r4, r5, r6, r7, r8, sb, sl, fp, pc}}
    """)

    entries["_code_end"] = cur
    if enhanced:entries["_size"]=size
    entries["_code_bytes"] = cur - QMARK_BASE
    return bytes(buf), entries


def build_sec4_relays(qmark_entries):
    """Build tiny 8 MiB loader + 5 relays inside 3 verified free trailing zero pads of sec[4]."""
    # Gap B (0x023D59C0..0x023D5A00, 64 B):
    #   +0x00 (16 B): RELAY_UNLOAD
    #   +0x10 (16 B): RELAY_3D
    #   +0x20 (16 B): RELAY_MINIMAP
    #   +0x30 (16 B): "water/qmark.bin\0"
    PATH_ADDR = SEC4_GAP_B + 0x30
    # Gap C (0x023D5BB8..0x023D5C00, 72 B):
    #   +0x00 (4 B):  LOADED_FLAG (0=unloaded/4MiB, 1=ready)
    #   +0x04 (4 B):  TMP_SZ
    #   +0x08 (24 B): RELAY_SUPPRESS
    #   +0x20 (40 B): PROBE_8MB (r0 -> 1 if 8 MiB else 0, preserves r4-r11)
    LOADED_FLAG = SEC4_GAP_C + 0x00
    TMP_SZ = SEC4_GAP_C + 0x04
    RELAY_SUPPRESS_ADDR = SEC4_GAP_C + 0x08
    PROBE_8MB_ADDR = SEC4_GAP_C + 0x20

    # Gap A (0x023D5838..0x023D5880, 72 B):
    #   +0x00 (<=72 B): RELAY_LOAD (probes 8 MiB, loads water/qmark.bin -> 0x02700000 once, branches to HOOK_LOAD_SPRITE)
    RELAY_LOAD_ADDR = SEC4_GAP_A

    # Note: we can use pc-relative LDR for LOADED_FLAG in Gap B/C! Wait: Gap B -> Gap C is +0x1F8 (within +-4095!)
    # Even simpler: `ldr r0, [pc, #...]` or `ldr r12, =LOADED_FLAG`! Let's check exact byte lengths carefully!
    pieces = []
    relays = {}

    # 1. PROBE_8MB at SEC4_GAP_C + 0x20 (<= 40 B)
    probe_code = asm(f"""
        ldr r2, ={PROBE_8MB_WORD}
        ldr r1, [r2]
        mvn r1, r1
        add r3, r2, #0x400000
        ldr r0, [r3]
        str r1, [r3]
        ldr r12, [r2]
        str r0, [r3]
        cmp r12, r1
        moveq r0, #0
        movne r0, #1
        bx lr
        .ltorg
    """, PROBE_8MB_ADDR)
    # 12 instrs (48 B) + 4 B literal = 52 B! Wait: put PROBE_8MB inline in RELAY_LOAD? Or shrink!
    # Look: let's check sizes! Gap A = 72 B, Gap B = 64 B, Gap C = 72 B -> 208 B total!
    # Even cleaner: `add r3, r2, #0x400000` is 10 instructions (40 B) + 4 B literal = 44 B!
    # Let's check exact layout across Gap A (72 B), Gap B (64 B), Gap C (72 B):
    # We ALSO have 0x023D58B8..0x023D5900 (72 B) — wait: let's stick strictly to Gap A, Gap B, Gap C (208 B)!
    # Shrink relays by using PC-relative `ldr ip, LOADED_FLAG` (0 extra literal pool words for all 4 relays in Gap B/C!!):
    #   Gap C (0x023D5BB8..0x023D5C00, 72 B):
    #     0x023D5BB8 (4 B):  LOADED_FLAG
    #     0x023D5BBC (4 B):  TMP_SZ
    #     0x023D5BC0 (16 B): RELAY_UNLOAD:   ldr ip, [pc, #-16]; cmp ip, #0; bne HOOK_UNLOAD_SPRITE; add r0, r5, #0x520; bx lr  (20 B)
    #     0x023D5BD4 (20 B): RELAY_SUPPRESS: ldr ip, [pc, #-36]; cmp ip, #0; bne HOOK_SUPPRESS; cmp r4, #0; bx lr (20 B)
    #     0x023D5BE8 (12 B): RELAY_3D:       ldr ip, [pc, #-56]; cmp ip, #0; bne HOOK_DRAW_3D; b 0x0202ae28 (16 B) -> ends 0x023D5BF8!
    #   Gap B (0x023D59C0..0x023D5A00, 64 B):
    #     0x023D59C0 (20 B): RELAY_MINIMAP:  ldr ip, [pc, #0x1f0]; cmp ip, #0; bne HOOK_DRAW_MINIMAP; add sp, sp, #0x40; pop {r3-fp, pc} (20 B)
    #     0x023D59D4 (28 B): tiny helper or PROBE_8MB!
    #     0x023D59F0 (16 B): "water/qmark.bin\0"
    #   Gap A (0x023D5838..0x023D5880, 72 B):
    #     RELAY_LOAD (<= 72 B!)
    # Let's check exact byte counts with Python asserts!

    # Put LOADED_FLAG & TMP_SZ at start of Gap C
    pieces.append((LOADED_FLAG, bytes(8)))

    # Gap C relays (each uses PC-relative load of LOADED_FLAG, ZERO literal pools!)
    c_cur = SEC4_GAP_C + 8
    def emit_c(name, src):
        nonlocal c_cur
        off = LOADED_FLAG - (c_cur + 8)
        b = asm(src.replace("LD_FLAG", f"ldr r12, [pc, #{off}]"), c_cur)
        assert c_cur + len(b) <= SEC4_GAP_C + 72, (name, hex(c_cur), len(b))
        pieces.append((c_cur, b))
        relays[name] = c_cur
        c_cur += len(b)

    emit_c("RELAY_UNLOAD", f"""
        LD_FLAG
        cmp r12, #0
        bne 0x{qmark_entries['HOOK_UNLOAD_SPRITE']:08X}
        add r0, r5, #0x520
        bx lr
    """)
    emit_c("RELAY_SUPPRESS", f"""
        LD_FLAG
        cmp r12, #0
        bne 0x{qmark_entries['HOOK_SUPPRESS_VANILLA_BUBBLE']:08X}
        cmp r4, #0
        bx lr
    """)
    emit_c("RELAY_3D", f"""
        LD_FLAG
        cmp r12, #0
        bne 0x{qmark_entries['HOOK_DRAW_3D_MARKERS']:08X}
        b 0x0202ae28
    """)
    # Notice Gap C used: 8 + 20 + 20 + 16 = 64 B out of 72 B (8 B spare)!

    # Gap B: RELAY_MINIMAP (20 B) + PROBE_AND_LOAD helper (28 B) + "water/qmark.bin\0" (16 B) = 64 B!
    b_cur = SEC4_GAP_B
    off_mm = LOADED_FLAG - (b_cur + 8)
    mm_blob = asm(f"""
        ldr r12, [pc, #{off_mm}]
        cmp r12, #0
        bne 0x{qmark_entries['HOOK_DRAW_MINIMAP_MARKERS']:08X}
        add sp, sp, #0x40
        pop {{r3, r4, r5, r6, r7, r8, sb, sl, fp, pc}}
    """, b_cur)
    assert len(mm_blob) == 20, len(mm_blob)
    pieces.append((b_cur, mm_blob))
    relays["RELAY_MINIMAP"] = b_cur

    # Put "water/qmark.bin\0" at SEC4_GAP_B + 0x30 (16 B)
    path_b = b"water/qmark.bin\x00"
    assert len(path_b) == 16
    pieces.append((PATH_ADDR, path_b))

    # Put 8 MiB probe helper at SEC4_GAP_B + 20 (28 B? Wait: probe is 40 B! Put probe in Gap A + load in Gap B!)
    # Check:
    #   Gap A (72 B, 0x023D5838..0x023D5880): RELAY_LOAD:
    #     1. Check LOADED_FLAG -> if != 0, branch straight to HOOK_LOAD_SPRITE!
    #     2. Inline 8 MiB probe (8 instrs) -> if 4 MiB, fallback `ldr r1, =0x021d751f; bx lr`
    #     3. Branch to LOAD_FILE_HELPER in Gap B+20 (28 B: calls 0x020750a8 + 0x020c8300 + sets LOADED_FLAG!)
    # Let's check LOAD_FILE_HELPER size in Gap B+20 (28 B available: 0x023D59D4..0x023D59F0 = 28 B!):
    # Actually 28 B is 7 instructions! Better: put LOAD_FILE_HELPER in Gap A (72 B) and 8 MiB probe?
    # Let's count exact instructions of RELAY_LOAD + LOAD_FILE combined:
    #   1. ldr r12, [pc, #off_flag]       (4)
    #   2. cmp r12, #0                    (4)
    #   3. bne HOOK_LOAD_SPRITE           (4)
    #   4. push {r0-r4, lr}               (4)
    #   5. ldr r2, =PROBE_8MB_WORD        (4)
    #   6. ldr r1, [r2]                   (4)
    #   7. mvn r1, r1                     (4)
    #   8. add r3, r2, #0x400000          (4)
    #   9. ldr r0, [r3]                   (4)
    #  10. str r1, [r3]                   (4)
    #  11. ldr r4, [r2]                   (4)
    #  12. str r0, [r3]                   (4)
    #  13. cmp r4, r1                     (4)
    #  14. beq fail                       (4)  -> 14 instrs = 56 B!
    #  15. adr r0, PATH_ADDR              (4)  (in Gap B!)
    #  16. mov r1, #0x02700000            (4)  (VALID ARM immediate: 0x27 << 20!)
    #  17. adr r2, TMP_SZ                 (4)
    #  18. bl 0x020750a8                  (4)  (load water/qmark.bin -> 0x02700000!)
    #  19. mov r0, #0x02700000            (4)
    #  20. mov r1, #0x1000                (4)
    #  21. bl 0x020c8300                  (4)  (DC_FlushRange)
    #  22. mov r0, #1                     (4)
    #  23. str r0, [LOADED_FLAG]          (4)
    #  24. pop {r0-r4, lr}                (4)
    #  25. b HOOK_LOAD_SPRITE             (4)
    #  26. fail: pop {r0-r4, lr}; ldr r1, =0x021d751f; bx lr (12 B)
    # Total = 112 B across Gap A (72 B) + Gap B free (28 B) -> 100 B!
    # Wait: we ALSO have verified-zero 0x023D6358..0x023D6400 (168 B) in sec[3] OR Gap A (72 B) + Gap B+20 (28 B) + 0x023D58B8 (72 B)!
    # Let's check 0x023D58B8..0x023D5900 (72 B in sec[4]!) — zero references in our audit above!
    SEC4_GAP_D = 0x023D58B8  # 72 B (0x023D58B8..0x023D5900, 100% zero & unreferenced!)

    # Part 1 in Gap A (0x023D5838, <= 72 B): check LOADED_FLAG, probe 8 MiB, fall into Part 2 (or fail in Gap B+20)
    load_part2_addr = SEC4_GAP_D
    fail_addr = SEC4_GAP_B + 20  # 12 B in Gap B (0x023D59D4..0x023D59E0), well before PATH_ADDR (0x023D59F0)!
    fail_blob = asm("""
        pop {r0-r4, lr}
        ldr r1, =0x021d751f
        bx lr
        .ltorg
    """, fail_addr)
    assert len(fail_blob) <= 28, len(fail_blob)
    pieces.append((fail_addr, fail_blob))

    off_flag_a = LOADED_FLAG - (RELAY_LOAD_ADDR + 8)
    load_part1 = asm(f"""
        ldr r12, [pc, #{off_flag_a}]
        cmp r12, #0
        bne 0x{qmark_entries['HOOK_LOAD_SPRITE']:08X}
        push {{r0-r4, lr}}
        ldr r2, ={PROBE_8MB_WORD}
        ldr r1, [r2]
        mvn r1, r1
        add r3, r2, #0x400000
        ldr r0, [r3]
        str r1, [r3]
        ldr r4, [r2]
        str r0, [r3]
        cmp r4, r1
        beq 0x{fail_addr:08X}
        b 0x{load_part2_addr:08X}
        .ltorg
    """, RELAY_LOAD_ADDR)
    assert len(load_part1) <= 72, f"load_part1 too big: {len(load_part1)}"
    pieces.append((RELAY_LOAD_ADDR, load_part1))
    relays["RELAY_LOAD"] = RELAY_LOAD_ADDR

    # Part 2 in Gap D (0x023D58B8, <= 72 B): load water/qmark.bin -> 0x02780000, flush dcache, check guard, set LOADED_FLAG!
    load_part2 = asm(f"""
        add r0, pc, #{PATH_ADDR - (load_part2_addr + 8)}
        mov r1, #0x{QMARK_BASE:08X}
        add r2, pc, #{TMP_SZ - (load_part2_addr + 16)}
        bl 0x020750a8
        mov r0, #0x{QMARK_BASE:08X}
        mov r1, #0x{qmark_entries.get('_size',QMARK_SIZE):x}
        bl 0x020c8300
        ldr r0, ={QMARK_BASE+qmark_entries.get('_size',QMARK_SIZE)-4}
        ldr r0, [r0]
        ldr r1, ={QMARK_GUARD_VAL}
        cmp r0, r1
        bne 0x{fail_addr:08X}
        mov r0, #1
        str r0, [pc, #{LOADED_FLAG - (load_part2_addr + 52 + 8)}]
        pop {{r0-r4, lr}}
        b 0x{qmark_entries['HOOK_LOAD_SPRITE']:08X}
        .ltorg
    """, load_part2_addr)
    assert len(load_part2) <= 72, f"load_part2 too big: {len(load_part2)}"
    pieces.append((load_part2_addr, load_part2))

    return pieces, relays


def get_patches(relays):
    """Return (arm9_patches, ov17_patches) with ZERO ArenaHi modification."""
    arm9_patches = [
        # DrawMinimapChests epilogue -> relay to 2D minimap quest markers across all 5 modes
        (0x02023D84, asm("add sp, sp, #0x40", 0x02023D84), asm(f"b 0x{relays['RELAY_MINIMAP']:08X}", 0x02023D84)),
    ]
    ov17_patches = [
        # LoadFieldSprites -> load water/qmark.bin (once in 8 MiB) + load quest_mk.spr into Slot 1
        (0x0219B738, bytes.fromhex("dc119fe5"), asm(f"bl 0x{relays['RELAY_LOAD']:08X}", 0x0219B738)),
        # UnloadFieldSprites -> unload Slot 1 & clear cache
        (0x0219B9C8, asm("add r0, r5, #0x520", 0x0219B9C8), asm(f"bl 0x{relays['RELAY_UNLOAD']:08X}", 0x0219B9C8)),
        # DrawOverheadSprites -> suppress vanilla close-range blue bubble when quest marker active
        (0x0219B060, asm("cmp r4, #0", 0x0219B060), asm(f"bl 0x{relays['RELAY_SUPPRESS']:08X}", 0x0219B060)),
        # DrawOverheadSprites -> project & draw all 3D distant overhead quest markers
        (0x0219B0A4, asm("bl 0x0202ae28", 0x0219B0A4), asm(f"bl 0x{relays['RELAY_3D']:08X}", 0x0219B0A4)),
    ]
    return arm9_patches, ov17_patches
