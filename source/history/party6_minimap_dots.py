# Historical Water’s Edition patch source. See README.md in this directory.
"""v33: All 6 Party Member Dots ("Pastilles") on Top-Screen Field Minimap.

Pure ARM9 + sec[4] patch (zero overlay changes, zero battle-bundle rebuilds,
zero ArenaHi impact). Extends DQ9's top-screen Sub-engine minimap party dots
from 4 -> 6 allies (0..3, 233, 234):
  1. Uses Sub OAM slots 0x58..0x5D (natively free below 0x60; fallback non-
     follower slots 0x5E/0x5F) and Sub OBJ Palette Banks 11 & 12 (0x05000760
     & 0x05000780, 100% free across vanilla & all Water Mod patches).
  2. Live-syncs each extra ally's exact custom profile color via Lot 2's
     GET_ACTOR_RGB (0x023D1880) with black outline (+4 = 0x0000, +6 = RGB555)
     on every minimap frame AND via 0x020DC7F8(7, -1) (Tactics color change,
     Patty's Inn, map load, battle return).
  3. Uses unused bits 4 & 5 of [minimap + 0xA96] dirty bitmask for actors 233
     & 234 across mark_all_dirty (0x02026B8C), mark_one_dirty (0x02026BD8),
     and minimap visibility/indoor updater (0x02026BEC).
  4. Expands the 4x4 indoor building cluster table (0x020E7100) to a clean 6x6
     table across all 5 minimap modes (modes 0..4), keeping counts 1..4 exact
     vanilla and rendering clean 5-dot / 3x2 6-dot grids indoors (churches,
     inns, houses).
  5. Also supports allies 5 & 6 as World Map leader dot (0x02025F38) if allies
     1..4 are KO'd.
"""
import struct
from build_mod import asm

GET_ACTOR_RGB = 0x023D1880  # Lot 2 resident helper: r0=actor_id -> r0=RGB555 or -1
SUB_PAL_BANK11 = 0x05000760
SUB_PAL_BANK12 = 0x05000780

# Verified zero-free gaps in sec[4]:
#   Gap A: 0x023D5420..0x023D5600 (480 bytes) -> all minimap hook stubs
#   Gap B: 0x023D5770..0x023D5880 (272 bytes) -> CLUSTER_OFFSET + 6x6 table
GAP_A = 0x023D5420
GAP_A_LIMIT = 0x023D5600
GAP_B = 0x023D5770
GAP_B_LIMIT = 0x023D5880

SYNC_EXTRA_DOT_PAL = GAP_A + 0x000       # 40 B (0x000..0x028)
STUB_MARK_ALL_DIRTY = GAP_A + 0x028      # 16 B (0x028..0x038)
STUB_MARK_ONE_DIRTY = GAP_A + 0x038      # 48 B (0x038..0x068)
STUB_UPD_TST_DIRTY = GAP_A + 0x068       # 28 B (0x068..0x084)
STUB_UPD_CLR_DIRTY = GAP_A + 0x084       # 44 B (0x084..0x0B0)
STUB_UPD_STEP_R5 = GAP_A + 0x0B0         # 16 B (0x0B0..0x0C0)
STUB_DOT_PALETTE = GAP_A + 0x0C0         # 96 B (0x0C0..0x120)
STUB_DOT_SLOT_FALLBACK = GAP_A + 0x120   # 28 B (0x120..0x13C)
STUB_COLLECT_STEP_R8 = GAP_A + 0x13C     # 16 B (0x13C..0x14C)
STUB_WORLD_MAP_DOT = GAP_A + 0x14C       # 116 B (0x14C..0x1C0 <= 0x1E0)

CLUSTER_OFFSET = GAP_B + 0x000           # 64 B (0x000..0x040)
CLUSTER_TABLE = GAP_B + 0x040            # 72 B (0x040..0x088)
STUB_UPLOAD_EXTRA_PALS = GAP_B + 0x088   # 136 B (0x088..0x110 <= 0x110)

# 6x6 indoor building cluster offsets (dx, dy in pixels):
#   counts 1..4 = exact vanilla 0x020E7100;
#   count 5 = clean 3-over-2 grid; count 6 = clean 3x2 grid (zero dot overlap!)
CLUSTER_ROWS = [
    [(0, 0), (0, 0), (0, 0), (0, 0), (0, 0), (0, 0)],                          # count=1
    [(-4, 0), (4, 0), (0, 0), (0, 0), (0, 0), (0, 0)],                         # count=2
    [(0, -4), (-4, 4), (4, 4), (0, 0), (0, 0), (0, 0)],                        # count=3
    [(-4, -4), (4, -4), (-4, 4), (4, 4), (0, 0), (0, 0)],                      # count=4
    [(-7, -4), (0, -4), (7, -4), (-4, 4), (4, 4), (0, 0)],                     # count=5
    [(-7, -4), (0, -4), (7, -4), (-7, 4), (0, 4), (7, 4)],                     # count=6
]


def sec4_compiled():
    out = []

    def emit(addr, src, limit):
        blob = asm(src, addr)
        assert len(blob) <= limit, (hex(addr), len(blob), limit)
        out.append((addr, blob))

    # Shared helper: SYNC_EXTRA_DOT_PAL(r0=actor_id, r1=pal_addr)
    emit(
        SYNC_EXTRA_DOT_PAL,
        f"""
        push {{r4, lr}}
        mov r4, r1
        bl 0x{GET_ACTOR_RGB:08X}
        cmn r0, #1
        beq sedp_done
        mov r1, #0
        strh r1, [r4, #4]
        strh r0, [r4, #6]
      sedp_done:
        pop {{r4, pc}}
        """,
        STUB_MARK_ALL_DIRTY - SYNC_EXTRA_DOT_PAL,
    )

    # 1. Hooked at 0x02026BD4 (`pop {r3-r7, pc}` in mark_all_dirty; r4 = minimap + 0x96!)
    emit(
        STUB_MARK_ALL_DIRTY,
        """
        ldrb r0, [r4, #0xa00]
        orr r0, r0, #0x30
        strb r0, [r4, #0xa00]
        pop {r3-r7, pc}
        """,
        STUB_MARK_ONE_DIRTY - STUB_MARK_ALL_DIRTY,
    )

    # 2. Hooked at 0x02026BD8 (`ldrb r3, [r0, #0xa96]` in mark_one_dirty(r0=minimap, r1=actor_id))
    emit(
        STUB_MARK_ONE_DIRTY,
        """
        cmp r1, #233
        moveq r1, #4
        cmp r1, #234
        moveq r1, #5
        cmp r1, #6
        bxhs lr
        ldrb r3, [r0, #0xa96]
        mov r2, #1
        orr r1, r3, r2, lsl r1
        strb r1, [r0, #0xa96]
        bx lr
        """,
        STUB_UPD_TST_DIRTY - STUB_MARK_ONE_DIRTY,
    )

    # 3. Hooked at 0x02026C24 (`tst r0, r7, lsl r5` in 0x02026BEC; r1 is dead)
    emit(
        STUB_UPD_TST_DIRTY,
        """
        mov r1, r5
        cmp r1, #233
        moveq r1, #4
        cmp r1, #234
        moveq r1, #5
        tst r0, r7, lsl r1
        b 0x02026c28
        """,
        STUB_UPD_CLR_DIRTY - STUB_UPD_TST_DIRTY,
    )

    # 4. Hooked at 0x02026C98 (`bne STUB_UPD_CLR_DIRTY` replacing `ldrbne r1, [r4, #0xa96]`)
    emit(
        STUB_UPD_CLR_DIRTY,
        """
        mov r0, r5
        cmp r0, #233
        moveq r0, #4
        cmp r0, #234
        moveq r0, #5
        ldrb r1, [r4, #0xa96]
        mvn r0, r7, lsl r0
        and r0, r1, r0
        strb r0, [r4, #0xa96]
        b 0x02026ca8
        """,
        STUB_UPD_STEP_R5 - STUB_UPD_CLR_DIRTY,
    )

    # 5. Hooked at 0x02026EB0 (`add r5, r5, #1` in 0x02026BEC)
    emit(
        STUB_UPD_STEP_R5,
        """
        add r5, r5, #1
        cmp r5, #4
        moveq r5, #233
        b 0x02026eb4
        """,
        STUB_DOT_PALETTE - STUB_UPD_STEP_R5,
    )

    # 6. Hooked at 0x020238E8 (`add r2, r2, #4` in 0x020236EC; r0 & r1 are LIVE!)
    emit(
        STUB_DOT_PALETTE,
        f"""
        cmp r2, #233
        beq sdp_233
        cmp r2, #234
        beq sdp_234
        add r2, r2, #4
        b 0x020238ec
      sdp_233:
        push {{r0, r1, r3, r12, lr}}
        mov r0, #233
        ldr r1, ={SUB_PAL_BANK11}
        bl 0x{SYNC_EXTRA_DOT_PAL:08X}
        pop {{r0, r1, r3, r12, lr}}
        mov r2, #11
        b 0x020238ec
      sdp_234:
        push {{r0, r1, r3, r12, lr}}
        mov r0, #234
        ldr r1, ={SUB_PAL_BANK12}
        bl 0x{SYNC_EXTRA_DOT_PAL:08X}
        pop {{r0, r1, r3, r12, lr}}
        mov r2, #12
        b 0x020238ec
        .ltorg
        """,
        STUB_DOT_SLOT_FALLBACK - STUB_DOT_PALETTE,
    )

    # 7. Hooked at 0x02023938 (`add r0, r0, #0x5b` fallback non-follower OAM slot)
    emit(
        STUB_DOT_SLOT_FALLBACK,
        """
        cmp r0, #233
        moveq r0, #0x5e
        beq 0x0202393c
        cmp r0, #234
        moveq r0, #0x5f
        addne r0, r0, #0x5b
        b 0x0202393c
        """,
        STUB_COLLECT_STEP_R8 - STUB_DOT_SLOT_FALLBACK,
    )

    # 8. Hooked at 0x0202396C (`add r8, r8, #1` in 0x020236EC)
    emit(
        STUB_COLLECT_STEP_R8,
        """
        add r8, r8, #1
        cmp r8, #4
        moveq r8, #233
        b 0x02023970
        """,
        STUB_WORLD_MAP_DOT - STUB_COLLECT_STEP_R8,
    )

    # 9. Hooked at 0x020262CC (`add r0, r4, #4` in World Map 0x02025F38; r1=0xff, r2=0, r3=oam_slot)
    emit(
        STUB_WORLD_MAP_DOT,
        f"""
        cmp r4, #233
        beq swm_233
        cmp r4, #234
        beq swm_234
        add r0, r4, #4
        b 0x020262d0
      swm_233:
        push {{r1, r2, r3, r12, lr}}
        mov r0, #233
        ldr r1, ={SUB_PAL_BANK11}
        bl 0x{SYNC_EXTRA_DOT_PAL:08X}
        pop {{r1, r2, r3, r12, lr}}
        mov r3, #0x48
        mov r0, #11
        b 0x020262d0
      swm_234:
        push {{r1, r2, r3, r12, lr}}
        mov r0, #234
        ldr r1, ={SUB_PAL_BANK12}
        bl 0x{SYNC_EXTRA_DOT_PAL:08X}
        pop {{r1, r2, r3, r12, lr}}
        mov r3, #0x49
        mov r0, #12
        b 0x020262d0
        .ltorg
        """,
        GAP_A_LIMIT - STUB_WORLD_MAP_DOT,
    )

    # 10. Hooked at 0x020DC90C (`b 0x020DC928` in 0x020DC7F8; mode 7 == r4==1 && r6==1 && r8==3)
    emit(
        STUB_UPLOAD_EXTRA_PALS,
        f"""
        cmp r4, #1
        cmpeq r6, #1
        cmpeq r8, #3
        bne 0x020dc928
        push {{r0-r3, r12, lr}}
        mov r0, #233
        ldr r1, ={SUB_PAL_BANK11}
        bl 0x{SYNC_EXTRA_DOT_PAL:08X}
        mov r0, #234
        ldr r1, ={SUB_PAL_BANK12}
        bl 0x{SYNC_EXTRA_DOT_PAL:08X}
        pop {{r0-r3, r12, lr}}
        b 0x020dc928
        .ltorg
        """,
        GAP_B_LIMIT - STUB_UPLOAD_EXTRA_PALS,
    )

    # 11. Shared CLUSTER_OFFSET(r0=count 1..6, r1=idx 0..5) -> returns (r0=dx, r1=dy), preserves r4-r11
    emit(
        CLUSTER_OFFSET,
        f"""
        sub r0, r0, #1
        cmp r0, #5
        movhi r0, #5
        cmp r1, #5
        movhi r1, #5
        add r2, r0, r0, lsl #1     @ r2 = row * 3
        lsl r2, r2, #2             @ r2 = row * 12 (6 entries x 2 bytes)
        add r2, r2, r1, lsl #1     @ + idx * 2
        ldr r3, ={CLUSTER_TABLE}
        add r3, r3, r2
        ldrsb r0, [r3, #0]
        ldrsb r1, [r3, #1]
        bx lr
        .ltorg
        """,
        CLUSTER_TABLE - CLUSTER_OFFSET,
    )

    tbl = bytearray()
    for row in CLUSTER_ROWS:
        assert len(row) == 6
        for dx, dy in row:
            tbl.extend(struct.pack("<2b", dx, dy))
    assert len(tbl) == 72 and CLUSTER_TABLE + len(tbl) <= GAP_B_LIMIT
    out.append((CLUSTER_TABLE, bytes(tbl)))

    return out


def arm9_patches(orig_arm9: bytes):
    patches = []

    def exact(at: int, new_src: str, old_src: str, label: str):
        nb = asm(new_src, at)
        ob = asm(old_src, at)
        assert len(nb) == len(ob), (label, len(nb), len(ob))
        patches.append((at, nb, ob, label))

    def replace_block(at: int, max_len: int, new_src: str, label: str):
        code = asm(new_src, at)
        assert len(code) <= max_len, (label, hex(at), len(code), max_len)
        padded = code + b"\x00\x00\xa0\xe1" * ((max_len - len(code)) // 4)
        off = at - 0x02000000
        old = bytes(orig_arm9[off : off + len(padded)])
        patches.append((at, padded, old, label))

    # Core 12 minimap hooks
    exact(0x02026BD4, f"b 0x{STUB_MARK_ALL_DIRTY:08X}", "pop {r3-r7, pc}", "minimap mark_all_dirty bits 4&5")
    exact(0x02026BD8, f"b 0x{STUB_MARK_ONE_DIRTY:08X}", "ldrb r3, [r0, #0xa96]", "minimap mark_one_dirty 233/234")
    exact(0x02026C24, f"b 0x{STUB_UPD_TST_DIRTY:08X}", "tst r0, r7, lsl r5", "minimap upd test dirty bit 4/5")
    exact(0x02026C98, f"bne 0x{STUB_UPD_CLR_DIRTY:08X}", "ldrbne r1, [r4, #0xa96]", "minimap upd clear dirty bit 4/5")
    exact(0x02026EB0, f"b 0x{STUB_UPD_STEP_R5:08X}", "add r5, r5, #1", "minimap upd step r5 6-party")
    exact(0x02026EB4, "cmp r5, #235", "cmp r5, #4", "minimap upd bound 235")
    exact(0x020238E8, f"b 0x{STUB_DOT_PALETTE:08X}", "add r2, r2, #4", "minimap dot palette bank 11/12 + live sync")
    exact(0x02023938, f"b 0x{STUB_DOT_SLOT_FALLBACK:08X}", "add r0, r0, #0x5b", "minimap dot fallback OAM slot 0x5e/0x5f")
    exact(0x0202396C, f"b 0x{STUB_COLLECT_STEP_R8:08X}", "add r8, r8, #1", "minimap collect step r8 6-party")
    exact(0x02023970, "cmp r8, #235", "cmp r8, #4", "minimap collect bound 235")
    exact(0x020262CC, f"b 0x{STUB_WORLD_MAP_DOT:08X}", "add r0, r4, #4", "world map leader dot 233/234")
    exact(0x020DC90C, f"b 0x{STUB_UPLOAD_EXTRA_PALS:08X}", "b 0x020dc928", "profile color mode 7 sync banks 11&12")

    # 5 indoor building cluster lookup rewrites (modes 0..4 -> shared 6x6 CLUSTER_OFFSET)
    replace_block(
        0x02024C1C,
        0x28,
        f"""
        ldrb r0, [sb, #0x10]
        ldrb r0, [r5, r0]
        bl 0x{CLUSTER_OFFSET:08X}
        add sl, sl, r0
        add r6, r6, r1
        """,
        "minimap mode 0 indoor 6-dot cluster",
    )
    replace_block(
        0x020250A0,
        0x2C,
        f"""
        ldrb r0, [sb, #0x10]
        ldrb r0, [fp, r0]
        mov r1, r2
        bl 0x{CLUSTER_OFFSET:08X}
        add sl, sl, r0
        add r5, r5, r1
        """,
        "minimap mode 1 indoor 6-dot cluster",
    )
    replace_block(
        0x02025444,
        0x2C,
        f"""
        ldrb r0, [sb, #0x10]
        ldrb r0, [fp, r0]
        mov r1, r2
        bl 0x{CLUSTER_OFFSET:08X}
        add sl, sl, r0
        add r5, r5, r1
        """,
        "minimap mode 2 indoor 6-dot cluster",
    )
    replace_block(
        0x02025958,
        0x30,
        f"""
        ldrb r2, [r8, #0x10]
        add r0, sp, #0x1c
        ldrb r0, [r0, r2]
        bl 0x{CLUSTER_OFFSET:08X}
        add sb, sb, r0
        add sl, sl, r1
        """,
        "minimap mode 3 indoor 6-dot cluster",
    )
    replace_block(
        0x02025E14,
        0x2C,
        f"""
        ldrb r0, [sb, #0x10]
        ldrb r0, [fp, r0]
        mov r1, r2
        bl 0x{CLUSTER_OFFSET:08X}
        add sl, sl, r0
        sub r5, r5, r1
        """,
        "minimap mode 4 indoor 6-dot cluster",
    )

    return patches
