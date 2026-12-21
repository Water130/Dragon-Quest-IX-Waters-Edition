# Historical Water’s Edition patch source. See README.md in this directory.
"""v31: Full 6-Party Battle Flee ("Fuir" / "Flee") Fix across ov0 & ov26.

Fixes the battle softlock where selecting Flee only marked party members 1..4
as fleeing, leaving allies 5 & 6 (actor IDs 233 & 234) pending and softlocking
the battle menu when Ally 5's turn came up.

Patches:
  1. ov0 (in-place rewrites, zero overlap with water/btl*.bin PATCH_TABLE):
     - 0x02180394 (set_all_party_flee): iterate RECORDS[0..5] (all 6 allies).
     - 0x02180404 (cancel_all_party_flee): iterate RECORDS[0..5] (all 6 allies).
     - 0x0217F910 (count_controllable_allies): iterate RECORDS[0..5].
     - 0x0217F990 (select_first_manual_ally): use SIDE (0x023DBF00) with fallback.
     - 0x0217FA60 (reset_to_top_menu): clear RECORDS[0..6], activate via SIDE,
       reset all 6 records, accept actor IDs 233 & 234 for [ui+0x17c].
  2. ov26 (flee calculation & State 0x0B playback/exit):
     - 0x021DD3DC (compute_flee_result): grow stack frame 0xD8 -> 0x108 for 3x
       6-short buffers ([sp+0xD8], [sp+0xE8], [sp+0xF8]) and step all four 0..3
       loops through 0..3 -> 233 -> 234.
     - 0x021DB090 (State 0x0B flee playback/exit): grow stack frame 0x168 ->
       0x188 for 2x 6-short buffers ([sp+0x168], [sp+0x178]), iterate SIDE for
       flee-success 0x02053ED8(actor, 2), and step flee-failed state 0x66 loop
       through 0..3 -> 233 -> 234.
  3. sec[4] unused gap 0x023D5350..0x023D5480 (~160 bytes, zero ArenaHi impact):
     Tiny shared steppers (STEP_SL, STEP_R4, STEP_R6), SIDE/fallback party-list
     helpers, and LOAD_SP_168 helper.
"""
from build_mod import asm

RECORDS = 0x023D7000
STRIDE = 0x448
SIDE = 0x023DBF00

# Tiny resident helpers in sec[4] verified zero run 0x023D5350..0x023D5600
BASE = 0x023D5350
LIMIT = 0x023D5600

STEP_SL = BASE              # 16 bytes: 0..3 -> 233 -> 234 -> 235
STEP_R4 = BASE + 0x10       # 16 bytes: 0..3 -> 233 -> 234 -> 235
STEP_R6 = BASE + 0x20       # 16 bytes: 0..3 -> 233 -> 234 -> 235
LOAD_SP_168 = BASE + 0x30   # 12 bytes: r1 = *(s16*)(sp + 0x168)
GET_PARTY_COUNT = BASE + 0x40     # 32 bytes: r0=save -> r6 = count (SIDE if valid, else [save+0xf7c])
GET_PARTY_ACTOR_R8 = BASE + 0x60  # 56 bytes: r8=idx -> sb = actor_id (unsigned, SIDE if valid, else [save+0xf78+r8])
GET_PARTY_LIST = BASE + 0x98      # 64 bytes: returns r0=list_ptr, r1=count (SIDE if valid, else save+0xf78 / [save+0xf7c])


def sec4_compiled():
    out = []

    def emit(addr, src, limit):
        blob = asm(src, addr)
        assert len(blob) <= limit, (hex(addr), len(blob), limit)
        out.append((addr, blob))

    emit(
        STEP_SL,
        """
        add sl, sl, #1
        cmp sl, #4
        moveq sl, #233
        bx lr
        """,
        STEP_R4 - STEP_SL,
    )
    emit(
        STEP_R4,
        """
        add r4, r4, #1
        cmp r4, #4
        moveq r4, #233
        bx lr
        """,
        STEP_R6 - STEP_R4,
    )
    emit(
        STEP_R6,
        """
        add r6, r6, #1
        cmp r6, #4
        moveq r6, #233
        bx lr
        """,
        LOAD_SP_168 - STEP_R6,
    )
    emit(
        LOAD_SP_168,
        """
        add r1, sp, #0x168
        ldrsh r1, [r1]
        bx lr
        """,
        GET_PARTY_COUNT - LOAD_SP_168,
    )
    # Called from ov0 0x0217F9AC (r0 = save_ptr from 0x02010838)
    emit(
        GET_PARTY_COUNT,
        f"""
        ldr r1, ={SIDE}
        ldrb r2, [r1, #7]
        cmp r2, #1
        ldrbeq r6, [r1, #6]
        ldrbne r6, [r0, #0xf7c]
        bx lr
        .ltorg
        """,
        GET_PARTY_ACTOR_R8 - GET_PARTY_COUNT,
    )
    # Called from ov0 0x0217F9B4 (r5 = gs, r8 = idx, sets sb = unsigned actor_id)
    emit(
        GET_PARTY_ACTOR_R8,
        f"""
        push {{r0-r2, lr}}
        ldr r1, ={SIDE}
        ldrb r2, [r1, #7]
        cmp r2, #1
        ldrbeq sb, [r1, r8]
        beq gpar_done
        mov r0, r5
        bl 0x02010838
        add r0, r0, r8
        ldrb sb, [r0, #0xf78]
      gpar_done:
        pop {{r0-r2, pc}}
        .ltorg
        """,
        GET_PARTY_LIST - GET_PARTY_ACTOR_R8,
    )
    # General helper: returns r0 = ptr to actor_id bytes, r1 = count (preserves r4-r11)
    emit(
        GET_PARTY_LIST,
        f"""
        push {{r2, r3, lr}}
        ldr r0, ={SIDE}
        ldrb r2, [r0, #7]
        cmp r2, #1
        ldrbeq r1, [r0, #6]
        beq gpl_done
        bl 0x0200f398
        bl 0x02010838
        ldrb r1, [r0, #0xf7c]
        add r0, r0, #0xf00
        add r0, r0, #0x78
      gpl_done:
        pop {{r2, r3, pc}}
        .ltorg
        """,
        LIMIT - GET_PARTY_LIST,
    )
    return out


def ov0_patches(orig_ov0: bytes, ov0_base: int):
    """Build exact-size in-place ov0 patches (verified against current ov0 bytes)."""
    patches = []

    def replace_block(at: int, max_len: int, src: str, label: str):
        code = asm(src, at)
        assert len(code) <= max_len, (label, hex(at), len(code), max_len)
        padded = code + b"\x00\x00\xa0\xe1" * ((max_len - len(code)) // 4)
        off = at - ov0_base
        old = bytes(orig_ov0[off : off + len(padded)])
        patches.append((at, padded, old, label))

    # 1. set_all_party_flee (0x02180394..0x02180404 = 112 bytes)
    replace_block(
        0x02180394,
        0x70,
        f"""
        push {{r3-r8, sb, lr}}
        mov r7, r0
        ldr r5, ={RECORDS}
        ldr r8, ={STRIDE}
        mov r6, #0
      sf_lp:
        mla r0, r6, r8, r5
        ldr r1, [r0, #0x4c]
        cmp r1, #0
        blt sf_nxt
        cmp r1, #3
        ble sf_chk
        cmp r1, #233
        cmpne r1, #234
        bne sf_nxt
      sf_chk:
        ldrb r1, [r0, #0x87]
        cmp r1, #0
        blne 0x0217f480
      sf_nxt:
        add r6, r6, #1
        cmp r6, #6
        blt sf_lp
        pop {{r3-r8, sb, pc}}
        .ltorg
        """,
        "ov0 set_all_party_flee (6-party)",
    )

    # 2. cancel_all_party_flee (0x02180404..0x0218048C = 136 bytes)
    replace_block(
        0x02180404,
        0x88,
        f"""
        push {{r3-r8, sb, lr}}
        mov r7, r0
        ldr r5, ={RECORDS}
        ldr r8, ={STRIDE}
        mov r6, #0
      cf_lp:
        mla r0, r6, r8, r5
        ldr r1, [r0, #0x4c]
        cmp r1, #0
        blt cf_nxt
        cmp r1, #3
        ble cf_chk
        cmp r1, #233
        cmpne r1, #234
        bne cf_nxt
      cf_chk:
        ldrb r1, [r0, #0x87]
        cmp r1, #0
        blne 0x0217f518
      cf_nxt:
        add r6, r6, #1
        cmp r6, #6
        blt cf_lp
        mov r0, r7
        bl 0x0217f8c0
        cmp r0, #0
        ldrbne r1, [r0, #0x24]
        orrne r1, r1, #4
        strbne r1, [r0, #0x24]
        pop {{r3-r8, sb, pc}}
        .ltorg
        """,
        "ov0 cancel_all_party_flee (6-party)",
    )

    # 3. count_controllable_allies (0x0217F910..0x0217F990 = 128 bytes)
    replace_block(
        0x0217F910,
        0x80,
        f"""
        push {{r3-r7, lr}}
        ldr r5, ={RECORDS}
        ldr r3, ={STRIDE}
        mov r1, #0
        mov r2, #0
      cc_lp:
        mla r6, r2, r3, r5
        ldr ip, [r6, #0x4c]
        cmp ip, #0
        blt cc_nxt
        cmp ip, #3
        ble cc_chk
        cmp ip, #233
        cmpne ip, #234
        bne cc_nxt
      cc_chk:
        ldrb ip, [r6, #0x87]
        cmp ip, #0
        ldrshne ip, [r6, #0xc]
        cmpne ip, #0
        ldrbne ip, [r6, #0x445]
        cmpne ip, #0
        addne r1, r1, #1
      cc_nxt:
        add r2, r2, #1
        cmp r2, #6
        blt cc_lp
        mov r0, r1
        pop {{r3-r7, pc}}
        .ltorg
        """,
        "ov0 count_controllable_allies (6-party)",
    )

    # 4. select_first_manual_ally (0x0217F9AC, 0x0217F9B4..0x0217F9BC)
    patches.append(
        (0x0217F9AC, asm(f"bl 0x{GET_PARTY_COUNT:08X}", 0x0217F9AC), asm("ldrb r6, [r0, #0xf7c]", 0x0217F9AC), "ov0 select_first count via SIDE")
    )
    patches.append(
        (
            0x0217F9B4,
            asm(f"bl 0x{GET_PARTY_ACTOR_R8:08X}; nop", 0x0217F9B4),
            asm("add r0, sl, r8; ldrsb sb, [r0, #0x70]", 0x0217F9B4),
            "ov0 select_first actor via SIDE",
        )
    )

    # 5. reset_to_top_menu (0x0217FA60..0x0217FB98 = 312 bytes)
    replace_block(
        0x0217FA60,
        0x138,
        f"""
        push {{r4-r8, sb, sl, lr}}
        mov sb, r0
        bl 0x02175754
        @ Loop 1: clear [rec+0x87]=0 for RECORDS[0..6]
        ldr r4, ={RECORDS}
        ldr sl, ={STRIDE}
        mov r5, #0
        mov r2, #0
      rt_clr:
        mla r1, r5, sl, r4
        strb r2, [r1, #0x87]
        add r5, r5, #1
        cmp r5, #7
        blt rt_clr
        @ Loop 2: set [rec+0x87]=1 for active party via SIDE/fallback
        bl 0x{GET_PARTY_LIST:08X}
        mov r4, r0                 @ party_list ptr
        mov r5, r1                 @ party_count
        mov r6, #0
      rt_act:
        cmp r6, r5
        bhs rt_rst_init
        ldrb r1, [r4, r6]
        mov r0, sb
        bl 0x02161318
        cmp r0, #0
        movne r2, #1
        strbne r2, [r0, #0x87]
        add r6, r6, #1
        b rt_act
        @ Loop 3: reset pending records & pick first active permanent actor into [sb+0x17c]
      rt_rst_init:
        mvn r7, #0
        mov r8, #0
      rt_rst:
        cmp r8, r5
        bhs rt_fin
        ldrb r1, [r4, r8]
        mov r0, sb
        bl 0x02161318
        movs r6, r0
        beq rt_nxt
        ldr r0, [r6, #0x4c]
        cmp r0, #0
        blt rt_nxt
        ldrb r0, [r6, #0x87]
        cmp r0, #0
        beq rt_nxt
        mov r0, r6
        bl 0x021719f8
        cmp r0, #0
        bne rt_nxt
        ldrb r0, [r6, #0x445]
        cmp r0, #0
        beq rt_nxt
        mov r0, r6
        mov r1, #0
        bl 0x02170fd0
        ldrb r0, [r6, #0x24]
        cmp r7, #0
        bic r0, r0, #4
        strb r0, [r6, #0x24]
        ldrlt r7, [r6, #0x4c]
      rt_nxt:
        add r8, r8, #1
        b rt_rst
      rt_fin:
        cmp r7, #0
        blt rt_done
        cmp r7, #3
        ble rt_store
        cmp r7, #233
        cmpne r7, #234
        bne rt_done
      rt_store:
        str r7, [sb, #0x17c]
      rt_done:
        pop {{r4-r8, sb, sl, pc}}
        .ltorg
        """,
        "ov0 reset_to_top_menu (6-party)",
    )

    return patches


def ov26_patches(orig_ov26: bytes, ov26_base: int):
    """Patch ov26 flee calculation (0x021DD3DC) and State 0x0B playback/exit (0x021DB090)."""
    patches = []

    def exact(at: int, new_src: str, old_src: str, label: str):
        nb = asm(new_src, at)
        ob = asm(old_src, at)
        assert len(nb) == len(ob), (label, len(nb), len(ob))
        patches.append((at, nb, ob, label))

    def replace_block(at: int, max_len: int, src: str, label: str):
        code = asm(src, at)
        assert len(code) <= max_len, (label, hex(at), len(code), max_len)
        padded = code + b"\x00\x00\xa0\xe1" * ((max_len - len(code)) // 4)
        off = at - ov26_base
        old = bytes(orig_ov26[off : off + len(padded)])
        patches.append((at, padded, old, label))

    # --- Part 1: ov26 0x021DD3DC (compute_flee_result) ---
    exact(0x021DD3E0, "sub sp, sp, #0x108", "sub sp, sp, #0xd8", "ov26 compute_flee grow stack 0xD8->0x108")
    exact(0x021DD894, "add sp, sp, #0x108", "add sp, sp, #0xd8", "ov26 compute_flee shrink stack 0x108")

    # Step all four 0..3 loops through 0..3 -> 233 -> 234 (< 235)
    exact(0x021DD49C, f"bl 0x{STEP_SL:08X}; cmp sl, #235", "add sl, sl, #1; cmp sl, #4", "ov26 flee loop1 sl 6-party")
    exact(0x021DD514, f"bl 0x{STEP_SL:08X}; cmp sl, #235", "add sl, sl, #1; cmp sl, #4", "ov26 flee loop2 sl 6-party")
    exact(0x021DD6A4, f"bl 0x{STEP_R4:08X}; cmp r4, #235", "add r4, r4, #1; cmp r4, #4", "ov26 flee loop3 r4 6-party")
    exact(0x021DD704, f"bl 0x{STEP_R4:08X}; cmp r4, #235", "add r4, r4, #1; cmp r4, #4", "ov26 flee loop4 r4 6-party")

    # Relocate [sp+0x10] -> [sp+0xF8] (6 shorts, initialized to -1)
    replace_block(
        0x021DD648,
        0x1C,
        """
        mvn r0, #0
        add r2, sp, #0xf8
        mov r1, #6
      f1_lp:
        strh r0, [r2], #2
        subs r1, r1, #1
        bne f1_lp
        nop
        """,
        "ov26 flee init [sp+0xF8] 6x -1",
    )
    exact(0x021DD66C, "add sl, sp, #0xf8", "add sl, sp, #0x10", "ov26 flee loop3 buf -> sp+0xF8")
    exact(0x021DD6B4, "add sl, sp, #0xf8", "add sl, sp, #0x10", "ov26 flee loop4 buf -> sp+0xF8")
    exact(0x021DD734, "add fp, sp, #0xf8", "add fp, sp, #0x10", "ov26 flee loop5 src -> sp+0xF8")

    # Relocate [sp+0x08] -> [sp+0xE8] (6 shorts, initialized to -1)
    replace_block(
        0x021DD710,
        0x1C,
        """
        mvn r0, #0
        add r2, sp, #0xe8
        mov r1, #6
      f2_lp:
        strh r0, [r2], #2
        subs r1, r1, #1
        bne f2_lp
        nop
        """,
        "ov26 flee init [sp+0xE8] 6x -1",
    )
    exact(0x021DD794, "addeq r0, sp, #0xe8", "addeq r0, sp, #8", "ov26 flee loop5 dst -> sp+0xE8")
    exact(0x021DD7AC, "add r1, sp, #0xe8", "add r1, sp, #8", "ov26 flee prob arg -> sp+0xE8")

    # Relocate [sp+0x00] -> [sp+0xD8] (6 shorts, post-success record check)
    exact(0x021DD80C, "add r1, sp, #0xd8", "add r1, sp, #0", "ov26 flee record dst -> sp+0xD8")
    exact(0x021DD814, "mov r2, #6", "mov r2, #4", "ov26 flee record max 6")
    exact(0x021DD82C, "add sl, sp, #0xd8", "add sl, sp, #0", "ov26 flee record read -> sp+0xD8")

    # --- Part 2: ov26 0x021DB090 (State 0x0B Flee playback & exit) ---
    exact(0x021DB094, "sub sp, sp, #0x188", "sub sp, sp, #0x168", "ov26 state 0x0B grow stack 0x168->0x188")
    exact(0x021DB3C0, "add sp, sp, #0x188", "add sp, sp, #0x168", "ov26 state 0x0B shrink stack 0x188")

    # Relocate [sp+0x08] -> [sp+0x178] and [sp+0x00] -> [sp+0x168] (6 shorts each)
    exact(0x021DB0D4, "add r1, sp, #0x178", "add r1, sp, #8", "ov26 state 0x0B actors buf -> sp+0x178")
    exact(0x021DB0D8, "mov r2, #6", "mov r2, #4", "ov26 state 0x0B actors max 6")
    replace_block(
        0x021DB0E4,
        0x20,
        """
        mov r7, r0
        mvn r0, #0
        add r2, sp, #0x168
        mov r1, #6
      f3_lp:
        strh r0, [r2], #2
        subs r1, r1, #1
        bne f3_lp
        nop
        """,
        "ov26 state 0x0B init [sp+0x168] 6x -1",
    )
    exact(0x021DB10C, "add r4, sp, #0x178", "add r4, sp, #8", "ov26 state 0x0B loop src -> sp+0x178")
    exact(0x021DB178, "add r0, sp, #0x168", "add r0, sp, #0", "ov26 state 0x0B loop dst -> sp+0x168")
    exact(0x021DB190, f"bl 0x{LOAD_SP_168:08X}", "ldrsh r1, [sp]", "ov26 state 0x0B load leader [sp+0x168]")

    # Flee success: mark all active allies (via SIDE/fallback) with 0x02053ED8(actor, 2)
    # Replaces 0x021DB1E8..0x021DB234 (76 bytes)
    replace_block(
        0x021DB1E8,
        0x4C,
        f"""
        bl 0x0200f398
        mov r7, r0
        bl 0x{GET_PARTY_LIST:08X}
        mov r5, r0
        mov r8, r1
        mov r4, #0
      fs_lp:
        cmp r4, r8
        bhs fs_done
        ldrb r1, [r5, r4]
        mov r0, r7
        bl 0x0200ff2c
        cmp r0, #0
        movne r1, #2
        blne 0x02053ed8
        add r4, r4, #1
        b fs_lp
      fs_done:
        """,
        "ov26 state 0x0B flee success 0x02053ED8 (6-party)",
    )

    # Flee failed: step state 0x66 loop through 0..3 -> 233 -> 234 (< 235)
    exact(0x021DB3AC, f"bl 0x{STEP_R6:08X}; cmp r6, #235", "add r6, r6, #1; cmp r6, #4", "ov26 state 0x0B flee failed r6 6-party")

    return patches
