# Historical Water’s Edition patch source. See README.md in this directory.
"""v34: Hide & Restore Allies 5 & 6 (233, 234) in ALL Cutscenes, Events, Dialogue, Inn, Alltrades, Warp & Vehicle Scenes.

Pure ARM9 + ov1 + ov3 + ov17 patch (zero ArenaHi impact, zero battle-bundle
rebuild). Uses verified zero-free gaps in sec[4] plus reuses existing helpers
from v31 (STEP_R4=0x023D5360, STEP_R6=0x023D5370, GET_PARTY_LIST=0x023D53E8).

Covers every unpatched 4-ally companion visibility/despawn/alpha/follow-hide
mechanism across the game:
  1. ov1 (Event & Cutscene Script Engine):
     - 0x02154870 / 0x02154BD0 (cutscene start hide [safe 4B sp+0x48 guard] & end unhide)
     - 0x021557E0 (all 4 cutscene-enter loops incl. [+0x18c] |= 2 & alpha/follow reset)
     - 0x02155E2C / 0x021563E8 (cutscene cleanup show & exit flag restore)
  2. ov17 (Field Engine, Event Despawn, Warp Hide, Zoom/Evac, Ladders):
     - 0x0219FF58 (event script despawn/hide followers, bypassing lsl/asr sign-ext)
     - 0x021BB27C / 0x021BBC10 (master cutscene exit/enter restore & setup, 18 callers)
     - 0x021BD4D0 (party-group hide/show, unsigned SIDE loop bypassing 4B 0x020DC558)
     - 0x021C46EC (warp/door hide, safe 24B HIDE_WARP_BUF)
     - 0x021A7074 / 0x021A7200 (Zoom / Evac / Starflight launch hide & show)
     - 0x021BCC70 (special map entry companion teleport & follow-hide)
     - 0x021D4044 / 0x021D4168 (ladder/stairs companion gather & follow-hide)
     - 0x0219E6CC, 0x021BC020, 0x021C3A4C (map transition & scene reset loops)
  3. ov3 (NPC Services — Inn / Patty's / Wardrobe / Alltrades Abbey):
     - 0x021638E4 (scene hide & show with safe 4-entry vec3[4] guard)
     - 0x02165730 (end of ov3 scene show all 6)
     - 0x0216C904 / 0x0216D024 (Alltrades Abbey solo-step-forward hide & show)
  4. arm9 (NPC Dialogue / Shop / Church / Inn Talk & Ship / Starflight Boarding):
     - 0x020E4014..0x020E45F8 (NPC talk: alpha=0, behind-Hero teleport, flag restore)
     - 0x020874CC / 0x020A778C (Ship / Starflight follower alpha & position sync)
"""
from build_mod import asm

SIDE = 0x023DBF00

# Existing helpers already resident in sec[4] from v31 (party6_battle_flee_fix.py):
STEP_R4 = 0x023D5360          # 0..3 -> 233 -> 234 -> 235
STEP_R6 = 0x023D5370          # 0..3 -> 233 -> 234 -> 235
GET_PARTY_LIST = 0x023D53E8   # returns r0=list_ptr, r1=count (preserves r4-r11)

# Verified all-zero free gaps in sec[4]:
#   Gap 1: 0x023D506C..0x023D5100 (148 B)
#   Gap 2: 0x023D510C..0x023D5200 (244 B)
#   Gap 3: 0x023D565C..0x023D5700 (164 B)
#   Gap 4: 0x023D5928..0x023D5A00 (216 B)
#   Gap 5: 0x023D5B14..0x023D5C00 (236 B)

# Gap 1 (0x023D506C..0x023D5100): shared steppers + small guards
STEP_R5 = 0x023D506C                # 16 B
STEP_R7 = 0x023D507C                # 16 B
STEP_R8 = 0x023D508C                # 16 B
STEP_SB = 0x023D509C                # 16 B
SAFE_OV1_CAST_CHK = 0x023D50AC      # 16 B
STUB_OV3_VEC3_GUARD = 0x023D50BC    # 16 B
CMP_R4_PARTY_COUNT = 0x023D50CC     # 24 B
HIDE_WARP_BUF = 0x023D50E4          # 24 B (6 x 4B actor ptrs -> ends 0x023D50FC <= 0x023D5100)

# Gap 2 (0x023D510C..0x023D5200): shared SIDE index/count helpers + warp buf loaders
GET_PARTY_COUNT_R0 = 0x023D510C     # 32 B (preserves r1-r11!)
GET_PARTY_ID_AT_R0 = 0x023D512C     # 36 B (r0=idx -> r1=actor_id, preserves r2-r11!)
GET_PARTY_ID_R0_AT_R0 = 0x023D5150  # 36 B (r0=idx -> r0=actor_id, preserves r1-r11!)
WARP_STORE_0 = 0x023D5174           # 16 B (`str r0, [HIDE_WARP_BUF]`)
WARP_LOAD_R0 = 0x023D5184           # 12 B (`ldr r0, =HIDE_WARP_BUF`)
WARP_LOAD_R5 = 0x023D5190           # 12 B (`ldr r5, =HIDE_WARP_BUF`)
STUB_GROUP_HIDE_SHOW = 0x023D519C   # 96 B (ov17 0x021BD56C -> ends <= 0x023D51FC)

# Gap 4 (0x023D5928..0x023D5A00, 216 B): ladder/stairs stub 1
STUB_LADDER_1 = 0x023D5928          # 216 B
# Gap 5 (0x023D5B14..0x023D5C00, 236 B): ladder/stairs stub 2
STUB_LADDER_2 = 0x023D5B14          # 236 B


def sec4_compiled():
    out = []

    def emit(addr, src, limit):
        blob = asm(src, addr)
        assert len(blob) <= limit, (hex(addr), len(blob), limit)
        out.append((addr, blob))

    # --- Gap 1: steppers & guards ---
    for addr, reg, nxt in (
        (STEP_R5, "r5", STEP_R7),
        (STEP_R7, "r7", STEP_R8),
        (STEP_R8, "r8", STEP_SB),
        (STEP_SB, "sb", SAFE_OV1_CAST_CHK),
    ):
        emit(
            addr,
            f"""
            add {reg}, {reg}, #1
            cmp {reg}, #4
            moveq {reg}, #233
            bx lr
            """,
            nxt - addr,
        )

    # ov1 0x021548D8: guard 4-byte [sp+0x48] cast table (for 233/234 return 0 -> hide!)
    emit(
        SAFE_OV1_CAST_CHK,
        """
        cmp r6, #4
        movhs r0, #0
        ldrblo r0, [r5, r6]
        bx lr
        """,
        STUB_OV3_VEC3_GUARD - SAFE_OV1_CAST_CHK,
    )

    # ov3 0x02163AD4: guard 4-entry vec3[4] copy at [sp+0xc] (for r4 >= 4 jump to show_actor!)
    emit(
        STUB_OV3_VEC3_GUARD,
        """
        cmp r4, #4
        bhs 0x02163ae0
        mla r0, r4, r7, sb
        b 0x02163ad8
        """,
        CMP_R4_PARTY_COUNT - STUB_OV3_VEC3_GUARD,
    )

    # ov3 0x02163AEC: compare r4 against party count (preserving flags for blt!)
    emit(
        CMP_R4_PARTY_COUNT,
        f"""
        push {{r0, lr}}
        bl 0x{GET_PARTY_COUNT_R0:08X}
        cmp r4, r0
        pop {{r0, pc}}
        """,
        HIDE_WARP_BUF - CMP_R4_PARTY_COUNT,
    )

    out.append((HIDE_WARP_BUF, bytes(24)))

    # --- Gap 2: SIDE helpers, warp buf helpers, and group hide/show ---
    emit(
        GET_PARTY_COUNT_R0,
        f"""
        push {{r1, r2, r3, lr}}
        bl 0x{GET_PARTY_LIST:08X}
        mov r0, r1
        pop {{r1, r2, r3, pc}}
        """,
        GET_PARTY_ID_AT_R0 - GET_PARTY_COUNT_R0,
    )

    # r0 = idx -> returns r1 = unsigned actor_id (preserves r2-r11)
    emit(
        GET_PARTY_ID_AT_R0,
        f"""
        push {{r0, r2, r3, lr}}
        mov r3, r0
        bl 0x{GET_PARTY_LIST:08X}
        ldrb r1, [r0, r3]
        pop {{r0, r2, r3, pc}}
        """,
        GET_PARTY_ID_R0_AT_R0 - GET_PARTY_ID_AT_R0,
    )

    # r0 = idx -> returns r0 = unsigned actor_id (preserves r1-r11)
    emit(
        GET_PARTY_ID_R0_AT_R0,
        f"""
        push {{r1, r2, r3, lr}}
        mov r3, r0
        bl 0x{GET_PARTY_LIST:08X}
        ldrb r0, [r0, r3]
        pop {{r1, r2, r3, pc}}
        """,
        WARP_STORE_0 - GET_PARTY_ID_R0_AT_R0,
    )

    emit(
        WARP_STORE_0,
        f"""
        ldr r1, ={HIDE_WARP_BUF}
        str r0, [r1]
        bx lr
        .ltorg
        """,
        WARP_LOAD_R0 - WARP_STORE_0,
    )
    emit(
        WARP_LOAD_R0,
        f"""
        ldr r0, ={HIDE_WARP_BUF}
        bx lr
        .ltorg
        """,
        WARP_LOAD_R5 - WARP_LOAD_R0,
    )
    emit(
        WARP_LOAD_R5,
        f"""
        ldr r5, ={HIDE_WARP_BUF}
        bx lr
        .ltorg
        """,
        STUB_GROUP_HIDE_SHOW - WARP_LOAD_R5,
    )

    # ov17 0x021BD56C: party-group hide/show (r4=gs, r8=show_flag, sb=group_leader)
    emit(
        STUB_GROUP_HIDE_SHOW,
        f"""
        cmp sb, #0
        bne ghs_van
        ldr r5, ={SIDE}
        ldrb r0, [r5, #7]
        cmp r0, #1
        bne ghs_van
        mov r6, #0
      ghs_lp:
        ldrb r0, [r5, #6]
        cmp r6, r0
        bge 0x021bd5c4
        ldrb r1, [r5, r6]
        mov r0, r4
        bl 0x0200fe00
        cmp r0, #0
        beq ghs_nxt
        cmp r8, #0
        blne 0x02037408
        bleq 0x02037418
      ghs_nxt:
        add r6, r6, #1
        b ghs_lp
      ghs_van:
        lsl r0, sb, #0x18
        b 0x021bd570
        .ltorg
        """,
        0x023D5200 - STUB_GROUP_HIDE_SHOW,
    )

    # --- Gap 4: ladder/stairs companion gather & follow-hide stubs ---
    # ov17 0x021D4044: sl=ctx ([sl,#7]=leader), r4=leader_actor, [sp,#4]=gs; exit=0x021D40CC
    emit(
        STUB_LADDER_1,
        f"""
        ldrb r0, [sl, #7]
        cmp r0, #0
        bne l1_van
        ldr r1, ={SIDE}
        ldrb r0, [r1, #7]
        cmp r0, #1
        bne l1_van
        mov r8, #0
      l1_lp:
        ldr r0, ={SIDE}
        ldrb r1, [r0, #6]
        cmp r8, r1
        bge 0x021d40cc
        ldrb r1, [r0, r8]
        cmp r1, #0
        beq l1_nxt
        ldr r0, [sp, #4]
        bl 0x0200fe00
        movs sb, r0
        beq l1_nxt
        ldrb r0, [sb, #0xc1]
        tst r0, #2
        bne l1_rst
        add r0, sb, #0x44
        add r1, r4, #0x44
        bl 0x02013b64
        mov r0, sb
        mov r1, #0x1f
        bl 0x02037428
        mov r0, sb
        bl 0x02039d58
      l1_rst:
        mov r0, sb
        bl 0x02039d34
      l1_nxt:
        add r8, r8, #1
        b l1_lp
      l1_van:
        ldrsb r0, [sl, #7]
        b 0x021d4048
        .ltorg
        """,
        0x023D5A00 - STUB_LADDER_1,
    )

    # ov17 0x021D4168: sl=ctx ([sl,#7]=leader), r4=leader_actor, [sp,#4]=gs; exit=0x021D4204
    emit(
        STUB_LADDER_2,
        f"""
        ldrb r0, [sl, #7]
        cmp r0, #0
        bne l2_van
        ldr r7, ={SIDE}
        ldrb r0, [r7, #7]
        cmp r0, #1
        bne l2_van
        mov r8, #0
        mov r6, #0x1f
        mov r5, #0
      l2_lp:
        ldrb r0, [r7, #6]
        cmp r8, r0
        bge 0x021d4204
        ldrb r1, [r7, r8]
        cmp r1, #0
        beq l2_nxt
        ldr r0, [sp, #4]
        bl 0x0200fe00
        movs sb, r0
        beq l2_nxt
        ldrb r0, [sb, #0xc1]
        tst r0, #2
        bne l2_rst
        add r0, sb, #0x44
        add r1, r4, #0x44
        bl 0x02013b64
        mov r0, sb
        mov r1, r6
        bl 0x02037428
        mov r0, sb
        mov r1, r5
        bl 0x02033b78
        mov r0, sb
        bl 0x02039d58
      l2_rst:
        mov r0, sb
        bl 0x02039d34
      l2_nxt:
        add r8, r8, #1
        b l2_lp
      l2_van:
        ldrsb r0, [sl, #7]
        b 0x021d416c
        .ltorg
        """,
        0x023D5C00 - STUB_LADDER_2,
    )

    return out


def _exact(patches, at, new_src, old_src, label):
    nb = asm(new_src, at)
    ob = asm(old_src, at)
    assert len(nb) == len(ob), (label, hex(at), len(nb), len(ob))
    patches.append((at, nb, ob, label))


def _step_pair(patches, at, reg, step_fn, label):
    _exact(patches, at, f"bl 0x{step_fn:08X}; cmp {reg}, #235", f"add {reg}, {reg}, #1; cmp {reg}, #4", label)


def _side_loop(patches, read_at, base_reg, idx_reg, dst_reg, cnt_at, label):
    helper = GET_PARTY_ID_AT_R0 if dst_reg == "r1" else GET_PARTY_ID_R0_AT_R0
    _exact(
        patches,
        read_at,
        f"mov r0, {idx_reg}; bl 0x{helper:08X}",
        f"add r0, {base_reg}, {idx_reg}; ldrb {dst_reg}, [r0, #0xf78]",
        label + " (id)",
    )
    _exact(
        patches,
        cnt_at,
        f"bl 0x{GET_PARTY_COUNT_R0:08X}",
        f"ldrb r0, [{base_reg}, #0xf7c]",
        label + " (count)",
    )


def _replace_block(patches, orig_buf, base_addr, at, max_len, src, label):
    code = asm(src, at)
    assert len(code) <= max_len, (label, hex(at), len(code), max_len)
    padded = code + b"\x00\x00\xa0\xe1" * ((max_len - len(code)) // 4)
    off = at - base_addr
    old = bytes(orig_buf[off : off + len(padded)])
    patches.append((at, padded, old, label))


def arm9_patches():
    p = []
    # NPC Dialogue / Shop / Church / Inn conversation (0x020E4014..0x020E45F8)
    _step_pair(p, 0x020E408C, "r8", STEP_R8, "arm9 npc talk enter flags (6-party)")
    _step_pair(p, 0x020E40E0, "r4", STEP_R4, "arm9 npc talk anim stop (6-party)")
    _side_loop(p, 0x020E4178, "sb", "r4", "r1", 0x020E41DC, "arm9 npc talk alpha=0 & teleport (6-party)")
    _step_pair(p, 0x020E45F0, "r7", STEP_R7, "arm9 npc talk exit flag restore (6-party)")
    # Ship / Starflight Express boarding follower alpha & vehicle pos sync
    _side_loop(p, 0x020874E8, "r7", "r5", "r1", 0x02087510, "arm9 ship/vehicle follower alpha (6-party)")
    _side_loop(p, 0x020A77A0, "r6", "r7", "r1", 0x020A77D0, "arm9 ship/vehicle pos sync (6-party)")
    return p


def ov1_patches(orig_ov1: bytes, ov1_base: int):
    p = []
    # 1. Cutscene Start hide non-cast party members (safe 4B [sp+0x48] guard!)
    _exact(p, 0x021548D8, f"bl 0x{SAFE_OV1_CAST_CHK:08X}", "ldrb r0, [r5, r6]", "ov1 cutscene hide cast guard")
    _step_pair(p, 0x02154900, "r6", STEP_R6, "ov1 cutscene start hide loop (6-party)")
    # 2. Cutscene End unhide party members
    _step_pair(p, 0x02154C0C, "r6", STEP_R6, "ov1 cutscene end unhide loop (6-party)")
    # 3. Cutscene Enter master setup (4 loops!)
    _step_pair(p, 0x021558F4, "r8", STEP_R8, "ov1 cutscene enter loop 3a (6-party)")
    _replace_block(
        p,
        orig_ov1,
        ov1_base,
        0x02155900,
        0x60,
        f"""
        bl 0x{GET_PARTY_LIST:08X}
        mov r8, r0
        str r1, [sp]
        mov sb, #0
        mov fp, #0x1f
      o1_3b_lp:
        ldr r0, [sp]
        cmp sb, r0
        bge o1_3b_done
        ldrb r1, [r8, sb]
        mov r0, r6
        bl 0x0200fe00
        movs r7, r0
        beq o1_3b_nxt
        mov r1, fp
        bl 0x02037428
        mov r0, r7
        bl 0x02039d68
      o1_3b_nxt:
        add sb, sb, #1
        b o1_3b_lp
      o1_3b_done:
        """,
        "ov1 cutscene enter loop 3b alpha=31 & un-follow-hide (6-party)",
    )
    _step_pair(p, 0x021559CC, "sb", STEP_SB, "ov1 cutscene enter loop 3c (6-party)")
    _step_pair(p, 0x02155AB4, "sb", STEP_SB, "ov1 cutscene enter loop 3d [+0x18c]|=2 hide (6-party)")
    # 4. Cutscene cleanup / map reload show
    _step_pair(p, 0x02155E78, "r5", STEP_R5, "ov1 cutscene cleanup show (6-party)")
    # 5. Cutscene exit flag restore (clears [+0x18c] &= ~2)
    _step_pair(p, 0x0215641C, "sb", STEP_SB, "ov1 cutscene exit restore (6-party)")
    return p


def ov3_patches():
    p = []
    # 1. Inn / Wardrobe / Patty's scene hide & show (safe vec3[4] guard!)
    _side_loop(p, 0x02163998, "r6", "r4", "r1", 0x021639B8, "ov3 scene hide all (6-party)")
    _exact(
        p,
        0x02163ABC,
        f"mov r0, r4; bl 0x{GET_PARTY_ID_AT_R0:08X}",
        "add r0, r6, r4; ldrb r1, [r0, #0xf78]",
        "ov3 scene show id via SIDE",
    )
    _exact(p, 0x02163AD4, f"b 0x{STUB_OV3_VEC3_GUARD:08X}", "mla r0, r4, r7, sb", "ov3 scene show vec3[4] guard")
    _exact(p, 0x02163AEC, f"bl 0x{CMP_R4_PARTY_COUNT:08X}", "cmp r4, #4", "ov3 scene show count via SIDE")
    _step_pair(p, 0x02163BA4, "r7", STEP_R7, "ov3 scene show+tp loop (6-party)")
    # 2. End of ov3 scene show all
    _side_loop(p, 0x021657A4, "r7", "r8", "r1", 0x021657C4, "ov3 scene end show all (6-party)")
    # 3. Alltrades Abbey / Vocation solo-step-forward hide & show
    _step_pair(p, 0x0216C978, "sb", STEP_SB, "ov3 Alltrades solo hide companions (6-party)")
    _step_pair(p, 0x0216D098, "sb", STEP_SB, "ov3 Alltrades solo show companions (6-party)")
    return p


def ov17_patches(orig_ov17: bytes, ov17_base: int):
    p = []
    # 1. Event script despawn / hide followers (0x0219FF58) — bypass lsl/asr sign-ext!
    _exact(
        p,
        0x021A00C4,
        f"bl 0x{STEP_R6:08X}; nop; nop; cmp r6, #235",
        "add r0, r6, #1; lsl r0, r0, #0x18; asr r6, r0, #0x18; cmp r6, #4",
        "ov17 despawn/hide followers (6-party, unsigned)",
    )
    # 2. Zoom / Evac / Starflight launch hide & show (in-place via GET_PARTY_LIST)
    _replace_block(
        p,
        orig_ov17,
        ov17_base,
        0x021A7074,
        0x48,
        f"""
        bl 0x{GET_PARTY_LIST:08X}
        mov r4, r0
        str r1, [sp, #0xc]
        mov r5, #0
      z_hd_lp:
        ldr r0, [sp, #0xc]
        cmp r5, r0
        bge z_hd_done
        ldrb r1, [r4, r5]
        mov r0, r7
        bl 0x0200fd80
        cmp r0, #0
        blne 0x02037418
        add r5, r5, #1
        b z_hd_lp
      z_hd_done:
        """,
        "ov17 Zoom/Evac/Starflight hide all (6-party)",
    )
    _replace_block(
        p,
        orig_ov17,
        ov17_base,
        0x021A7200,
        0x48,
        f"""
        bl 0x{GET_PARTY_LIST:08X}
        mov r4, r0
        str r1, [sp, #8]
        mov r5, #0
      z_sh_lp:
        ldr r0, [sp, #8]
        cmp r5, r0
        bge z_sh_done
        ldrb r1, [r4, r5]
        mov r0, r7
        bl 0x0200fd80
        cmp r0, #0
        blne 0x02037408
        add r5, r5, #1
        b z_sh_lp
      z_sh_done:
        """,
        "ov17 Zoom/Evac/Starflight show all (6-party)",
    )
    # 3. Cutscene/Event Exit master restore (0x021BB27C, 3 loops!)
    _step_pair(p, 0x021BB3DC, "sb", STEP_SB, "ov17 cutscene exit loop 7a (6-party)")
    _side_loop(p, 0x021BB40C, "sb", "sl", "r1", 0x021BB43C, "ov17 cutscene exit loop 7b (6-party)")
    _step_pair(p, 0x021BB4C8, "sb", STEP_SB, "ov17 cutscene exit loop 7c clear [+0x18c]&~2 (6-party)")
    # 4. Cutscene/Event Start in ov17 (0x021BBC10, 2 loops!)
    _side_loop(p, 0x021BBD78, "r7", "r8", "r1", 0x021BBDA4, "ov17 cutscene start loop 8a (6-party)")
    # Keep 0x021BBDD0 (`ldr fp, [pc, #0x1c8]`) untouched at its exact address!
    _replace_block(
        p,
        orig_ov17,
        ov17_base,
        0x021BBDB0,
        0x20,
        f"""
        bl 0x{GET_PARTY_LIST:08X}
        mov r4, r0
        str r1, [sp]
        mov r7, #0
        """,
        "ov17 cutscene start loop 8b init via GET_PARTY_LIST",
    )
    _exact(p, 0x021BBDD4, "nop", "add r4, sp, #4", "ov17 cutscene start loop 8b preserve r4=list")
    _exact(p, 0x021BBDDC, "ldrb r1, [r4, r7]", "ldr r1, [r4, r7, lsl #2]", "ov17 cutscene start loop 8b read byte id")
    # 5. Party-group hide/show (0x021BD4D0 -> unsigned SIDE loop)
    _exact(p, 0x021BD56C, f"b 0x{STUB_GROUP_HIDE_SHOW:08X}", "lsl r0, sb, #0x18", "ov17 group hide/show (6-party)")
    # 6. Warp / Door / Map-Transition hide (0x021C46EC -> safe 24B HIDE_WARP_BUF)
    _exact(p, 0x021C4764, f"bl 0x{WARP_STORE_0:08X}", "str r0, [sp, #4]", "ov17 warp hide store [0] -> HIDE_WARP_BUF")
    _exact(p, 0x021C4794, f"bleq 0x{WARP_LOAD_R0:08X}", "addeq r0, sp, #4", "ov17 warp hide store [i] -> HIDE_WARP_BUF")
    _step_pair(p, 0x021C47A0, "r6", STEP_R6, "ov17 warp hide collect loop (6-party)")
    _exact(p, 0x021C47D8, f"bl 0x{WARP_LOAD_R5:08X}", "add r5, sp, #4", "ov17 warp hide iterate HIDE_WARP_BUF")
    # 7. Special map entry companion teleport & follow-hide
    _step_pair(p, 0x021BCCE8, "sb", STEP_SB, "ov17 special map entry follow-hide (6-party)")
    # 8. Ladder / stairs companion gather & follow-hide (2 loops)
    _exact(p, 0x021D4044, f"b 0x{STUB_LADDER_1:08X}", "ldrsb r0, [sl, #7]", "ov17 ladder gather 1 (6-party)")
    _exact(p, 0x021D4168, f"b 0x{STUB_LADDER_2:08X}", "ldrsb r0, [sl, #7]", "ov17 ladder gather 2 (6-party)")
    # 9. Map transition bit 3 clear, cutscene loader, and post-scene follow reset
    _side_loop(p, 0x0219E6CC, "r6", "sl", "r0", 0x0219E6E0, "ov17 map transition clear [+0x18c] bit 3 (6-party)")
    _step_pair(p, 0x021BC040, "r8", STEP_R8, "ov17 cutscene loader loop 1 (6-party)")
    _step_pair(p, 0x021BC0BC, "r8", STEP_R8, "ov17 cutscene loader loop 2 (6-party)")
    _step_pair(p, 0x021C3A98, "r8", STEP_R8, "ov17 post-scene follow reset (6-party)")
    return p
