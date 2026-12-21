# Historical Water’s Edition patch source. See README.md in this directory.
"""Part B of v28: Battle Skill Weapon Icons + Auto Temporary Weapon Swap.

Linked directly into water/btl{1..6}_{fr,en}.bin under virtual base W=0x28A0000
(battle bundle cap bumped 0xA000 -> 0xB000, zero ArenaHi impact), plus two tiny
20-byte ov25 trampolines inside sec[7] empty tail 0x023D1DB0..0x023D1DF0.

Features:
  1. Widens Battle Skill list window 0x10 (16 -> 18 tiles = 144px, matching the
     native Battle Item list) and prepends `<ICN=%d>` before every weapon,
     shield, and fisticuffs skill (action_id 63..145 -> tree 1..14).
  2. Enables weapon skills (trees 1..12) in Battle Skill selection whenever the
     character doesn't currently hold that weapon type (and isn't cursed) IF a
     legal, non-cursed equippable weapon of that type exists in the Shared
     Equipment Bag (using highest Attack, respecting vocation & Omnivocational
     mastery).
  3. Automatically swaps to that best matching weapon right before ov24 action
     calculation (recalculating live Attack, weapon passives, weapon battle
     traits, and active Oomph/Buff multipliers!), and immediately restores the
     exact original weapon snapshot right after calculation — NEVER modifying
     the Shared Equipment Bag (zero item loss/duplication, zero interference
     with manual Battle Equipment changes).
  4. Mirrors the temporary weapon during ov25 action playback (for Boomerang/
     Bow/Whip projectiles & battle log weapon name) and restores immediately on
     action end + battle exit failsafe.
"""
import re
import struct
from build_mod import asm

# Module-local virtual offsets (linked under W=0x28A0000 in party6_battle_bundle.py)
INIT = 0x000
CLEANUP = 0x080
ACTION_TO_TREE = 0x100
PREP_ICON_STR = 0x180
USABLE_INIT = 0x280
USABLE_HOOK = 0x300
FIND_BEST_BAG_WEAPON = 0x440
SWAP_APPLY = 0x6C0
SWAP_RESTORE = 0x980
CALC_WRAP = 0xAC0
OV25_START = 0xC80
OV25_END = 0xD40
EXIT_FAILSAFE = 0xDA0
RELOAD_WEAP_MODEL = 0xE00

DATA_THRESHOLDS = 0x1040     # 16 bytes: 14 action_id upper thresholds + 2 pad
DATA_STR_BTLPRM = 0x1050     # "data/prm/itembtlprm.nat\0" (24 bytes)
DATA_STR_CHARA_PC = 0x1068   # "data/pack_lv5/chara_pc.gp2\0\0" (28 bytes)
STATE = 0x1088               # Runtime state (640 bytes = 0x280)
# STATE layout:
#   +0x000: best_cache[12] (12 x s16 = 24 bytes; -2=uncomputed, 0=none, >0=item_id)
#   +0x018: log_head (u32), log_tail (u32)
#   +0x020: playback_log[16] (16 x 8 bytes = 128 bytes: u16 actor_id, u16 action_id, s16 best_id, u16 pad)
#   +0x0A0: scratch_str[128] (128 bytes for "<ICN=NN>" + skill name)
#   +0x120: calc_snap (0xA8 = 168 bytes)
#   +0x1C8: play_snap (0xA8 = 168 bytes) -> ends +0x270 (<= 0x280)
STATE_SIZE = 0x280

SNAP_SIZE = 0xA8
CALC_SNAP_OFF = 0x120
PLAY_SNAP_OFF = 0x1C8
SCRATCH_STR_OFF = 0x0A0
PLAY_LOG_OFF = 0x020

# Tiny resident ov25 trampolines + 2-word hook vector in sec[7] spare tail (0x023D1F80..0x023D1FE8)
SEC7_TRAMP_START = 0x023D1F80  # 48 bytes (ends 0x023D1FB0)
SEC7_TRAMP_END = 0x023D1FB0    # 48 bytes (ends 0x023D1FE0)
SEC7_HOOK_VEC = 0x023D1FE0     # [0]=OV25_START ptr, [4]=OV25_END ptr (ends 0x023D1FE8 < 0x023D1FF0 guard)

SCRATCH_BUF_192K = 0x0211E33C
BAG_BASE_ID_TBL = 0x020E8A44
ITEMDT_ARCH_PTR = 0x020F2A34
ITEMDT_NAME_PTR = 0x020F2A2C


def sec7_compiled():
    """Resident trampolines in sec[7] for ov25 playback start/end hooks (64 bytes total)."""
    t_start = asm(
        f"""
        push {{r0-r3, r12, lr}}
        ldr r1, ={SEC7_HOOK_VEC}
        ldr r1, [r1]
        cmp r1, #0
        ldrhne r0, [r6, #0x20]
        blxne r1
        pop {{r0-r3, r12, lr}}
        mov r3, #0
        b 0x021DBE6C
        .ltorg
        """,
        SEC7_TRAMP_START,
    )
    assert len(t_start) <= SEC7_TRAMP_END - SEC7_TRAMP_START, len(t_start)
    t_end = asm(
        f"""
        push {{r0-r3, r12, lr}}
        ldr r1, ={SEC7_HOOK_VEC}
        ldr r1, [r1, #4]
        cmp r1, #0
        blxne r1
        pop {{r0-r3, r12, lr}}
        add r1, r0, #0x7700
        b 0x021DEF34
        .ltorg
        """,
        SEC7_TRAMP_END,
    )
    assert len(t_end) <= SEC7_HOOK_VEC - SEC7_TRAMP_END, len(t_end)
    return [
        (SEC7_TRAMP_START, t_start),
        (SEC7_TRAMP_END, t_end),
        (SEC7_HOOK_VEC, bytes(8)),
    ]


def rom_patches():
    """Static ROM patches in overlay25 (trampolines stay no-ops outside battle)."""
    return [
        ("overlay25", 0x021DBE68, asm(f"b 0x{SEC7_TRAMP_START:08X}", 0x021DBE68), asm("mov r3, #0", 0x021DBE68), "ov25 playback swap start"),
        ("overlay25", 0x021DEF30, asm(f"b 0x{SEC7_TRAMP_END:08X}", 0x021DEF30), asm("add r1, r0, #0x7700", 0x021DEF30), "ov25 playback swap end"),
    ]


def compiled(base):
    out = []

    def emit(off, src, limit):
        src = re.sub(r"#'(.)'", lambda m: f"#{ord(m.group(1))}", src)
        code = asm(src + "; .ltorg", base + off)
        assert len(code) <= limit, (hex(off), len(code), limit)
        out.append((base + off, code))

    # 1. INIT: zero STATE and publish OV25_START / OV25_END pointers to sec[7] hook vector
    emit(
        INIT,
        f"""
        push {{r0-r3, lr}}
        ldr r0, ={base + STATE}
        mov r1, #0
        ldr r2, ={STATE_SIZE}
        bl 0x02001AAC
        ldr r0, ={SEC7_HOOK_VEC}
        ldr r1, ={base + OV25_START}
        ldr r2, ={base + OV25_END}
        str r1, [r0]
        str r2, [r0, #4]
        pop {{r0-r3, pc}}
        """,
        CLEANUP - INIT,
    )

    # 2. CLEANUP: restore any lingering swap + 3D weapon model + zero sec[7] hook vector
    emit(
        CLEANUP,
        f"""
        push {{r0-r3, lr}}
        mov r0, #0
        ldr r1, ={base + STATE + PLAY_SNAP_OFF}
        mov r2, #0
        bl {base + SWAP_RESTORE}
        cmp r0, #0
        blge {base + RELOAD_WEAP_MODEL}
        mov r0, #0
        ldr r1, ={base + STATE + CALC_SNAP_OFF}
        mov r2, #0
        bl {base + SWAP_RESTORE}
        ldr r0, ={SEC7_HOOK_VEC}
        mov r1, #0
        str r1, [r0]
        str r1, [r0, #4]
        pop {{r0-r3, pc}}
        """,
        ACTION_TO_TREE - CLEANUP,
    )

    # 3. ACTION_TO_TREE(r0 = action_id) -> returns r0 = tree (1..14) or 0
    #    Contiguous blocks: 63..68=1, 69..74=2, ..., 134..139=13, 140..145=14
    emit(
        ACTION_TO_TREE,
        f"""
        cmp r0, #63
        blo att_zero
        cmp r0, #145
        bhi att_zero
        ldr r1, ={base + DATA_THRESHOLDS}
        mov r2, #0
      att_lp:
        ldrb r3, [r1, r2]
        cmp r0, r3
        bls att_hit
        add r2, r2, #1
        cmp r2, #14
        blo att_lp
      att_zero:
        mov r0, #0
        bx lr
      att_hit:
        add r0, r2, #1
        bx lr
        """,
        PREP_ICON_STR - ACTION_TO_TREE,
    )

    # 4. PREP_ICON_STR: called at ov0 0x02179488 (`bl PREP_ICON_STR`, replacing `add r2, sp, #0x94`).
    #    fp = BattleSkill* ([fp+4] & 0xFFF = action_id).
    #    Must preserve r0, r1, r3-r11 and return r2 = string ptr (prepended with "<ICN=N>" if tree 1..14).
    emit(
        PREP_ICON_STR,
        f"""
        add r2, sp, #0x94
        push {{r0, r1, r3, r4, r5, lr}}
        mov r4, r2
        ldr r0, [fp, #4]
        ldr r1, =0xFFF
        and r0, r0, r1
        bl {base + ACTION_TO_TREE}
        cmp r0, #0
        beq pis_orig
        @ Write "<ICN=" + decimal(r0) + ">" + original string into scratch_str
        ldr r5, ={base + STATE + SCRATCH_STR_OFF}
        mov r2, r5
        mov r1, #'<'; strb r1, [r5], #1
        mov r1, #'I'; strb r1, [r5], #1
        mov r1, #'C'; strb r1, [r5], #1
        mov r1, #'N'; strb r1, [r5], #1
        mov r1, #'='; strb r1, [r5], #1
        cmp r0, #10
        blo pis_d1
        mov r1, #'1'; strb r1, [r5], #1
        sub r0, r0, #10
      pis_d1:
        add r0, r0, #'0'
        strb r0, [r5], #1
        mov r1, #'>'; strb r1, [r5], #1
        mov r3, #112
      pis_cp:
        ldrb r1, [r4], #1
        strb r1, [r5], #1
        cmp r1, #0
        beq pis_done
        subs r3, r3, #1
        bne pis_cp
        mov r1, #0
        strb r1, [r5]
        b pis_done
      pis_orig:
        mov r2, r4
      pis_done:
        pop {{r0, r1, r3, r4, r5, pc}}
        """,
        USABLE_INIT - PREP_ICON_STR,
    )

    # 5. USABLE_INIT: hooks ov0 0x0217C338 (`mov sl, r0` -> `b USABLE_INIT`)
    #    Resets 12-entry best_cache[] to -2 (uncomputed) at the start of 0x0217C32C.
    emit(
        USABLE_INIT,
        f"""
        mov sl, r0
        ldr r1, ={base + STATE}
        mvn r2, #1                  @ -2 = 0xFFFFFFFE (two -2 halfwords in low 16 bits)
        mov r3, #12
      ui_lp:
        strh r2, [r1], #2
        subs r3, r3, #1
        bne ui_lp
        b 0x0217C33C
        """,
        USABLE_HOOK - USABLE_INIT,
    )

    # 6. USABLE_HOOK: hooks ov0 0x0217C4A4 (`cmp r1, #0` -> `b USABLE_HOOK`)
    #    r1 = currently usable (0/1), r2 = req_tree (0..31), r7 = equipped weapon ItemData* (or 0),
    #    sl = battle UI record ([sl+0x4C] = actor_id).
    emit(
        USABLE_HOOK,
        f"""
        cmp r1, #0
        bne uh_ret
        cmp r2, #1
        blo uh_ret
        cmp r2, #12
        bhi uh_ret
        @ Cursed equipped weapon guard (cannot auto-swap off a cursed weapon!)
        cmp r7, #0
        beq uh_chk
        ldr r0, [r7, #8]
        tst r0, #0x40000            @ bit 18 = cursed
        bne uh_ret
      uh_chk:
        push {{r0, r2, r3, r4, r12, lr}}
        sub r4, r2, #1              @ tree_idx = 0..11
        ldr r3, ={base + STATE}
        lsl r0, r4, #1
        ldrsh r0, [r3, r0]          @ cached best_id
        cmn r0, #2
        bne uh_have
        ldr r0, [sl, #0x4C]         @ actor_id
        mov r1, r2                  @ req_tree 1..12
        bl {base + FIND_BEST_BAG_WEAPON}
        ldr r3, ={base + STATE}
        lsl r12, r4, #1
        strh r0, [r3, r12]
      uh_have:
        cmp r0, #0
        movgt r1, #1
        movle r1, #0
        pop {{r0, r2, r3, r4, r12, lr}}
      uh_ret:
        cmp r1, #0
        b 0x0217C4A8
        """,
        FIND_BEST_BAG_WEAPON - USABLE_HOOK,
    )

    # 7. FIND_BEST_BAG_WEAPON(r0 = actor_id, r1 = req_tree 1..12) -> returns r0 = best item_id or 0
    #    Selects highest signed 10-bit Attack non-cursed equippable weapon of req_tree in Shared Bag.
    emit(
        FIND_BEST_BAG_WEAPON,
        f"""
        push {{r4-r11, lr}}
        sub sp, sp, #0x54
        @ Stack: sp+0x00: size_out (u32), sp+0x04: base_id (u32), sp+0x08: cnts_ptr (u32),
        @        sp+0x0C: buf_ptr (u32), sp+0x10: best_id (u32),
        @        sp+0x14..0x33: cand_item (0x20 B), sp+0x34..0x53: cand_param (0x20 B)
        mov r4, r0                  @ r4 = actor_id
        mov r5, r1                  @ r5 = req_tree (1..12)
        cmp r5, #1
        blo fb_zero
        cmp r5, #12
        bhi fb_zero
        @ Fast RAM-only check: 0x020DD3DC(actor_id) bitmask of equippable bag trees
        mov r0, r4
        bl 0x020DD3DC
        sub r1, r5, #1
        mov r2, #1
        tst r0, r2, lsl r1
        beq fb_zero
        @ Load itemdt_w.gp2 / itemdt_w_<LG>.nat into engine scratch buffer
        bl 0x0202F7D8
        ldr r0, ={ITEMDT_ARCH_PTR}
        ldr r0, [r0]
        ldr r1, ={ITEMDT_NAME_PTR}
        ldr r1, [r1]
        add r2, sp, #0
        bl 0x0207569C
        cmp r0, #0
        beq fb_rel_zero
        str r0, [sp, #0x0C]         @ buf_ptr
        @ Fetch Shared Equipment Bag (inv_mgr + 0x1D4, cat 0 = weapons)
        bl 0x0200F398
        bl 0x02010838
        add r6, r0, #0x1D4          @ r6 = bag
        mov r0, r6
        mov r1, #0
        bl 0x0207C608
        mov r7, r0                  @ r7 = s16 ids[]
        mov r0, r6
        mov r1, #0
        bl 0x0207C61C
        str r0, [sp, #0x08]         @ cnts[]
        mov r0, r6
        mov r1, #0
        bl 0x0207C630
        mov r8, r0                  @ r8 = capacity (272)
        @ Read base_id = *(u16*)(BAG_BASE_ID_TBL + (req_tree - 1)*2)
        ldr r0, ={BAG_BASE_ID_TBL}
        sub r1, r5, #1
        lsl r1, r1, #1
        ldrh r0, [r0, r1]
        str r0, [sp, #0x04]         @ base_id
        mov r0, #0
        str r0, [sp, #0x10]         @ best_id = 0
        mvn r10, #0x7F00            @ best_atk = very negative (-32513)
        mov r9, #0                  @ idx = 0..cap-1
      fb_lp:
        cmp r9, r8
        bge fb_done
        lsl r0, r9, #1
        ldrsh r11, [r7, r0]         @ r11 = item_id
        cmp r11, #0
        ble fb_nxt
        ldr r0, [sp, #0x08]
        ldrb r0, [r0, r9]           @ count
        cmp r0, #0
        beq fb_nxt
        @ Range check: base_id <= item_id < base_id + 100
        ldr r0, [sp, #0x04]
        cmp r11, r0
        blt fb_nxt
        add r0, r0, #100
        cmp r11, r0
        bge fb_nxt
        @ Initialize cand_item.param_ptr = &cand_param (sp+0x34), name_ptr = 0
        add r0, sp, #0x34
        str r0, [sp, #0x14]
        mov r0, #0
        str r0, [sp, #0x18]
        @ Parse weapon ItemData into sp+0x14 (copies 0x20 B param into sp+0x34!)
        add r0, sp, #0x14
        ldr r1, [sp, #0x0C]
        ldr r2, [sp, #0x00]
        mov r3, r11
        bl 0x020DEF54
        @ Verify category == req_tree & NOT cursed
        ldr r6, [sp, #0x14]         @ param_ptr (= sp+0x34)
        cmp r6, #0
        beq fb_nxt
        ldr r0, [r6]
        lsr r0, r0, #7
        and r0, r0, #0xF
        cmp r0, r5
        bne fb_nxt
        ldr r0, [sp, #0x1C]         @ cand_item.word8 (flags)
        tst r0, #0x40000            @ bit 18 = cursed
        bne fb_nxt
        @ Verify legal equipability (vocation / Omnivocational / Hero-only / gender)
        mov r0, r4
        add r1, sp, #0x14
        bl 0x020DD4D4
        cmp r0, #0
        bne fb_nxt
        @ Signed 10-bit Attack = ([param+8] << 22) >> 22
        ldr r0, [r6, #8]
        lsl r0, r0, #22
        asr r0, r0, #22
        ldr r1, [sp, #0x10]
        cmp r1, #0
        beq fb_take
        cmp r0, r10
        ble fb_nxt
      fb_take:
        mov r10, r0
        str r11, [sp, #0x10]
      fb_nxt:
        add r9, r9, #1
        b fb_lp
      fb_done:
        bl 0x0202F7F8               @ release scratch buffer
        ldr r0, [sp, #0x10]
        b fb_ret
      fb_rel_zero:
        bl 0x0202F7F8
      fb_zero:
        mov r0, #0
      fb_ret:
        add sp, sp, #0x54
        pop {{r4-r11, pc}}
        """,
        SWAP_APPLY - FIND_BEST_BAG_WEAPON,
    )

    # 8. SWAP_APPLY(r0=battle_mgr, r1=actor_id, r2=new_item_id, r3=snap_ptr, [sp]=recalc_flag)
    #    Saves exact original weapon snapshot into snap_ptr (0xA8 bytes), equips new_item_id
    #    in live character data (without touching Shared Bag), and optionally recalculates stats.
    emit(
        SWAP_APPLY,
        f"""
        ldr r12, [sp]               @ read 5th arg recalc_flag BEFORE push!
        push {{r4-r11, lr}}
        sub sp, sp, #0x90
        @ Stack: sp+0x00: size_out (4B), sp+0x04..0x23: tmp_item (0x20 B),
        @        sp+0x24..0x43: tmp_param (0x20 B), sp+0x44..0x73: tmp_name (0x30 B),
        @        sp+0x74..0x8B: btlprm_tbl (0x18 B)
        mov r4, r0                  @ battle_mgr
        mov r5, r1                  @ actor_id
        mov r6, r2                  @ new_item_id
        mov r7, r3                  @ snap_ptr
        mov r11, r12                @ recalc_flag
        bl 0x0200F398
        mov r1, r5
        bl 0x0200FF2C
        cmp r0, #0
        beq sa_done
        mov r8, r0                  @ r8 = actor
        ldr r9, [r8, #0x150]        @ r9 = live
        cmp r9, #0
        beq sa_done

        @ Save original weapon snapshot into snap_ptr (r7)
        mov r0, #1
        str r0, [r7, #0x00]         @ active = 1
        str r5, [r7, #0x04]         @ actor_id
        add r0, r9, #0x490
        ldrsh r0, [r0, #6]          @ old weapon item_id (-1 if unarmed)
        str r0, [r7, #0x08]
        @ Copy old ItemData [live+0x294] (0x20 B) -> snap+0x0C
        add r0, r7, #0x0C
        add r1, r9, #0x294
        mov r2, #0x20
        bl 0x02001A40
        @ Copy old param [live+0x7F0] (0x20 B) -> snap+0x2C
        add r0, r7, #0x2C
        add r1, r9, #0x7F0
        mov r2, #0x20
        bl 0x02001A40
        @ Copy old name (0x020834AC(live, 8), 0x30 B) -> snap+0x4C
        mov r0, r9
        mov r1, #8
        bl 0x020834AC
        mov r1, r0
        add r0, r7, #0x4C
        mov r2, #0x30
        bl 0x02001A40
        @ Copy old battle traits [live+0x2F4] (0x2C B) -> snap+0x7C
        add r0, r7, #0x7C
        add r1, r9, #0x2F4
        mov r2, #0x2C
        bl 0x02001A40

        @ Load new_item_id from itemdt_w.gp2 & copy into live via 0x0208359C
        bl 0x0202F7D8
        ldr r0, ={ITEMDT_ARCH_PTR}
        ldr r0, [r0]
        ldr r1, ={ITEMDT_NAME_PTR}
        ldr r1, [r1]
        add r2, sp, #0
        bl 0x0207569C
        cmp r0, #0
        beq sa_abort_rel
        mov r1, r0
        @ Initialize tmp_item.param_ptr = sp+0x24, name_ptr = sp+0x44
        add r0, sp, #0x24
        str r0, [sp, #0x04]
        add r0, sp, #0x44
        str r0, [sp, #0x08]
        ldr r2, [sp, #0]
        add r0, sp, #0x04
        mov r3, r6
        bl 0x020DEF54
        mov r0, r9
        add r1, sp, #0x04
        bl 0x0208359C
        bl 0x0202F7F8
        @ Update equipped weapon ID slot 7 ([live + 0x496])
        mov r0, r8
        mov r1, #7
        mov r2, r6
        bl 0x02052D8C

        cmp r11, #0
        beq sa_done
        @ Load new weapon's 44-byte battle traits from data/prm/itembtlprm.nat into [live+0x2F4]
        add r0, r9, #0x2F4
        mov r1, #0
        mov r2, #0x2C
        bl 0x02001AAC
        mvn r0, #0
        add r1, r9, #0x2F4
        strh r0, [r1, #0x28]
        bl 0x0202F7D8
        bl 0x0202F7B8
        ldr r0, ={base + DATA_STR_BTLPRM}
        ldr r1, ={SCRATCH_BUF_192K}
        add r2, sp, #0
        bl 0x020750A8
        cmp r0, #0
        beq sa_tr_rel
        add r0, sp, #0x74
        bl 0x0209A000
        add r0, sp, #0x74
        ldr r1, ={SCRATCH_BUF_192K}
        ldr r2, [sp, #0]
        bl 0x0209A098
        add r0, sp, #0x74
        mov r1, r6
        bl 0x0209A014
        cmp r0, #0
        beq sa_tr_rel
        mov r1, r0
        add r0, r9, #0x2F4
        mov r2, #0x2C
        bl 0x02001A40
      sa_tr_rel:
        bl 0x0202F7F8
        @ Recalculate live stats + BattleStatus (preserves HP/MP/Tension/Oomph/Buffs!)
        mov r0, r9
        mov r1, #0
        bl 0x02083E38
        cmp r4, #0
        beq sa_done
        mov r0, r4
        mov r1, r5
        bl 0x02155E44
        b sa_done
      sa_abort_rel:
        bl 0x0202F7F8
        mov r0, #0
        str r0, [r7, #0x00]
      sa_done:
        add sp, sp, #0x90
        pop {{r4-r11, pc}}
        """,
        SWAP_RESTORE - SWAP_APPLY,
    )

    # 9. SWAP_RESTORE(r0=battle_mgr, r1=snap_ptr, r2=recalc_flag) -> returns r0 = restored actor_id or -1
    #    Zero disk I/O! Restores exact 168-byte original weapon snapshot & recalculates stats.
    emit(
        SWAP_RESTORE,
        f"""
        push {{r4-r9, lr}}
        mov r4, r0                  @ battle_mgr
        mov r5, r1                  @ snap_ptr
        mov r6, r2                  @ recalc_flag
        ldr r0, [r5, #0x00]
        cmp r0, #0
        beq sr_none
        mov r0, #0
        str r0, [r5, #0x00]         @ clear active FIRST (re-entrancy safe)
        ldr r7, [r5, #0x04]         @ actor_id
        bl 0x0200F398
        mov r1, r7
        bl 0x0200FF2C
        cmp r0, #0
        beq sr_none
        mov r8, r0                  @ actor
        ldr r9, [r8, #0x150]        @ live
        cmp r9, #0
        beq sr_none
        @ Restore old weapon ID (slot 7)
        mov r0, r8
        mov r1, #7
        ldrsh r2, [r5, #0x08]
        bl 0x02052D8C
        @ Restore old ItemData [live+0x294] (0x20 B)
        add r0, r9, #0x294
        add r1, r5, #0x0C
        mov r2, #0x20
        bl 0x02001A40
        @ Restore old param [live+0x7F0] (0x20 B)
        add r0, r9, #0x7F0
        add r1, r5, #0x2C
        mov r2, #0x20
        bl 0x02001A40
        @ Restore old name (0x020834AC(live, 8), 0x30 B)
        mov r0, r9
        mov r1, #8
        bl 0x020834AC
        add r1, r5, #0x4C
        mov r2, #0x30
        bl 0x02001A40
        @ Restore old battle traits [live+0x2F4] (0x2C B)
        add r0, r9, #0x2F4
        add r1, r5, #0x7C
        mov r2, #0x2C
        bl 0x02001A40
        cmp r6, #0
        beq sr_ret_id
        mov r0, r9
        mov r1, #0
        bl 0x02083E38
        cmp r4, #0
        beq sr_ret_id
        mov r0, r4
        mov r1, r7
        bl 0x02155E44
      sr_ret_id:
        mov r0, r7
        pop {{r4-r9, pc}}
      sr_none:
        mvn r0, #0
        pop {{r4-r9, pc}}
        """,
        CALC_WRAP - SWAP_RESTORE,
    )

    # 10. CALC_WRAP: replaces `bl 0x021EB5D0` at ov0 0x0215E1CC and 0x0215E578.
    #     Args: r0=ctx, r1=battle_mgr, r2=action_out, r3=action_in, [sp]=extra_flag.
    emit(
        CALC_WRAP,
        f"""
        ldr r12, [sp]               @ save caller's 5th arg [sp] before push
        push {{r0-r3, r4-r10, lr}}
        sub sp, sp, #8
        str r12, [sp]               @ outgoing 5th arg for 0x021EB5D0
        mov r4, r1                  @ r4 = battle_mgr
        mov r5, r2                  @ r5 = action_out
        mov r10, #0                 @ r10 = swapped_flag (0/1)
        cmp r5, #0
        beq cw_call
        ldrsh r6, [r5, #0]          @ r6 = action_id
        mov r0, r6
        bl {base + ACTION_TO_TREE}
        mov r7, r0                  @ r7 = req_tree (1..14 or 0)
        cmp r7, #1
        blo cw_call
        cmp r7, #12
        bhi cw_call
        ldr r0, [r5, #0x10]         @ caster_record
        cmp r0, #0
        beq cw_call
        ldrh r8, [r0, #0x20]        @ r8 = actor_id
        @ Only player allies (0..3, 233, 234)
        cmp r8, #4
        blo cw_ally
        cmp r8, #233
        cmpne r8, #234
        bne cw_call
      cw_ally:
        @ Check if actor already holds matching weapon (or cursed weapon)
        bl 0x0200F398
        mov r1, r8
        bl 0x0200FF2C
        cmp r0, #0
        beq cw_call
        bl 0x02054010
        cmp r0, #0
        beq cw_need
        ldr r1, [r0, #8]
        tst r1, #0x40000            @ cursed weapon -> do NOT swap!
        bne cw_call
        ldr r1, [r0]                @ param_ptr
        cmp r1, #0
        beq cw_need
        ldr r1, [r1]
        lsr r1, r1, #7
        and r1, r1, #0xF
        cmp r1, r7
        beq cw_call                 @ already equipped with matching weapon!
      cw_need:
        mov r0, r8
        mov r1, r7
        bl {base + FIND_BEST_BAG_WEAPON}
        mov r9, r0                  @ r9 = best_id
        cmp r9, #0
        ble cw_call
        @ Apply temporary weapon swap with full stat & trait recalculation!
        mov r0, #1
        str r0, [sp, #4]            @ temp save extra_flag in [sp], push recalc=1!
        sub sp, sp, #4
        str r0, [sp]
        mov r0, r4
        mov r1, r8
        mov r2, r9
        ldr r3, ={base + STATE + CALC_SNAP_OFF}
        bl {base + SWAP_APPLY}
        add sp, sp, #4
        mov r10, #1
        @ Append (actor_id, action_id, best_id) to 16-entry playback_log ring!
        ldr r0, ={base + STATE}
        ldr r1, [r0, #0x18]         @ log_head
        and r2, r1, #15
        add r3, r0, #{PLAY_LOG_OFF}
        add r3, r3, r2, lsl #3
        strh r8, [r3, #0]
        strh r6, [r3, #2]
        strh r9, [r3, #4]
        mov r2, #1
        strh r2, [r3, #6]           @ valid = 1
        add r1, r1, #1
        str r1, [r0, #0x18]
      cw_call:
        @ Restore exact original r0..r3 for 0x021EB5D0 ([sp] already holds extra_flag!)
        ldr r0, [sp, #8]
        ldr r1, [sp, #12]
        ldr r2, [sp, #16]
        ldr r3, [sp, #20]
        bl 0x021EB5D0
        str r0, [sp, #8]            @ preserve return value r0
        cmp r10, #0
        beq cw_ret
        mov r0, r4
        ldr r1, ={base + STATE + CALC_SNAP_OFF}
        mov r2, #1
        bl {base + SWAP_RESTORE}
      cw_ret:
        add sp, sp, #8
        pop {{r0-r3, r4-r10, pc}}
        """,
        OV25_START - CALC_WRAP,
    )

    # 11. OV25_START(r0 = actor_id): called from sec[7] trampoline on ov25 0x021DBE68.
    #     Consumes matching playback_log entry (if any), swaps live weapon data, AND
    #     synchronously reloads the 3D weapon model + texture in the character's hand!
    emit(
        OV25_START,
        f"""
        push {{r4-r7, lr}}
        mov r4, r0                  @ actor_id
        @ Ensure any previous playback swap & 3D weapon model are restored first
        mov r0, #0
        ldr r1, ={base + STATE + PLAY_SNAP_OFF}
        mov r2, #0
        bl {base + SWAP_RESTORE}
        cmp r0, #0
        blge {base + RELOAD_WEAP_MODEL}
        @ Scan playback_log from log_tail .. log_head for matching actor_id
        ldr r5, ={base + STATE}
        ldr r6, [r5, #0x1C]         @ log_tail
        ldr r7, [r5, #0x18]         @ log_head
      os_lp:
        cmp r6, r7
        bhs os_done
        and r0, r6, #15
        add r1, r5, #{PLAY_LOG_OFF}
        add r1, r1, r0, lsl #3
        ldrh r2, [r1, #6]           @ valid
        cmp r2, #0
        beq os_nxt
        ldrh r2, [r1, #0]           @ logged actor_id
        cmp r2, r4
        bne os_nxt
        @ Consume match, apply playback weapon swap (recalc=0), & load 3D weapon model!
        mov r0, #0
        strh r0, [r1, #6]
        ldrsh r2, [r1, #4]          @ best_id
        add r6, r6, #1
        str r6, [r5, #0x1C]
        sub sp, sp, #4
        mov r0, #0
        str r0, [sp]                @ recalc = 0
        mov r0, #0
        mov r1, r4
        ldr r3, ={base + STATE + PLAY_SNAP_OFF}
        bl {base + SWAP_APPLY}
        add sp, sp, #4
        mov r0, r4
        bl {base + RELOAD_WEAP_MODEL}
        b os_done
      os_nxt:
        add r6, r6, #1
        b os_lp
      os_done:
        pop {{r4-r7, pc}}
        """,
        OV25_END - OV25_START,
    )

    # 12. OV25_END: called from sec[7] trampoline on ov25 0x021DEF30.
    #     Restores original weapon data AND original 3D weapon model (if swapped)!
    emit(
        OV25_END,
        f"""
        push {{lr}}
        mov r0, #0
        ldr r1, ={base + STATE + PLAY_SNAP_OFF}
        mov r2, #0
        bl {base + SWAP_RESTORE}
        cmp r0, #0
        blge {base + RELOAD_WEAP_MODEL}
        pop {{pc}}
        """,
        EXIT_FAILSAFE - OV25_END,
    )

    # 13. EXIT_FAILSAFE: hooks ov0 0x021604F0 (`push {r3-r7, lr}` -> `b EXIT_FAILSAFE`)
    emit(
        EXIT_FAILSAFE,
        f"""
        push {{r0-r3, r12, lr}}
        mov r0, #0
        ldr r1, ={base + STATE + PLAY_SNAP_OFF}
        mov r2, #0
        bl {base + SWAP_RESTORE}
        cmp r0, #0
        blge {base + RELOAD_WEAP_MODEL}
        mov r0, #0
        ldr r1, ={base + STATE + CALC_SNAP_OFF}
        mov r2, #0
        bl {base + SWAP_RESTORE}
        pop {{r0-r3, r12, lr}}
        push {{r3-r7, lr}}
        b 0x021604F4
        """,
        RELOAD_WEAP_MODEL - EXIT_FAILSAFE,
    )

    # 14. RELOAD_WEAP_MODEL(r0 = actor_id):
    #     Synchronously reloads slot 8 (weapon 3D .nsbmd + texture/palette + battle
    #     material + inverse scale + hand bone / Claw off-hand attachment) for any
    #     permanent ally (0..3, 233, 234) using their dedicated fixed-size CharaRes
    #     weapon RAM/VRAM arenas (100% leak-free, zero async stall!).
    emit(
        RELOAD_WEAP_MODEL,
        f"""
        push {{r4-r11, lr}}
        sub sp, sp, #0x48
        @ Stack: [sp+0x00]=5th arg (0), [sp+0x04]=fsize, [sp+0x08..0x47]=fn_buf[0x40]
        mov r4, r0                  @ r4 = actor_id
        bl 0x0200F398
        mov r5, r0                  @ r5 = gs
        mov r1, r4
        bl 0x0200FF2C
        cmp r0, #0
        beq rw_ret
        mov r6, r0                  @ r6 = actor
        ldr r7, [r6, #0x154]        @ r7 = chara_res
        cmp r7, #0
        beq rw_ret
        ldr r8, [r6, #0x150]        @ r8 = live
        cmp r8, #0
        beq rw_ret
        @ weap_model = 0x0200FD80(gs, actor_id * 12 + 0x1C)  (mul for 233/234 safety!)
        mov r0, #12
        mul r1, r4, r0
        add r1, r1, #0x1C
        mov r0, r5
        bl 0x0200FD80
        cmp r0, #0
        beq rw_ret
        mov r9, r0                  @ r9 = weap_model
        @ item_id = ldrsh [live + 0x496] (-1 if unarmed)
        add r0, r8, #0x400
        ldrsh r10, [r0, #0x96]      @ r10 = desired item_id
        ldrsh r0, [r9, #2]          @ current loaded model item_id
        cmp r0, r10
        beq rw_attach
        @ Dedicated weapon arenas: ram = chara_res+0xA4, vram = chara_res+0x44C
        add r11, r7, #0xA4          @ r11 = ram_arena
        add r7, r7, #0x400
        add r7, r7, #0x4C           @ r7 = vram_arena
        @ Detach old model & reset dedicated weapon RAM + VRAM arenas (releases palette pool!)
        mov r0, r9
        bl 0x02037340
        mov r0, r11
        bl 0x02032698
        mov r0, r7
        bl 0x0207DF60
        strh r10, [r9, #2]
        cmp r10, #0
        blt rw_attach               @ unarmed (-1) -> stay cleared, 0x021917F0 hides it!
        @ Build weapon .nsbmd filename: 0x02072EA4(fn_buf, actor_id, 8, live+0x294, 0)
        mov r0, #0
        str r0, [sp, #0x00]
        add r0, sp, #0x08
        mov r1, r4
        mov r2, #8
        add r3, r8, #0x294
        bl 0x02072EA4
        cmp r0, #0
        beq rw_fail
        @ Synchronously extract .nsbmd from data/pack_lv5/chara_pc.gp2 into ram_arena
        bl 0x0202F7D8
        ldr r0, ={base + DATA_STR_CHARA_PC}
        add r1, sp, #0x08
        add r2, sp, #0x04
        bl 0x0207569C
        movs r5, r0                 @ r5 = src ptr in scratch
        beq rw_fail_rel
        ldr r1, [sp, #0x04]         @ fsize
        cmp r1, #0
        beq rw_fail_rel
        mov r0, r11
        bl 0x02032554               @ dst = alloc(ram_arena, fsize)
        movs r10, r0                @ r10 = dst in ram_arena
        beq rw_fail_rel
        mov r1, r5
        ldr r2, [sp, #0x04]
        bl 0x02001A40               @ memcpy(dst, src, fsize)
        bl 0x0202F7F8
        @ Upload texture/palette to dedicated weapon VRAM arena & parse NSBMD
        mov r0, r7
        bl 0x0207DFA0
        mov r0, #0
        str r0, [sp, #0x00]
        mov r0, r9
        mov r1, r11
        mov r2, r10
        ldr r3, [sp, #0x04]
        bl 0x020360E4
        mov r5, r0                  @ save parse ok
        mov r0, r7
        bl 0x0207DFBC
        cmp r5, #0
        beq rw_fail
        @ Initialize material buffer & battle lighting flags ([model_res+0xA8] |= 6)
        ldr r5, [r9, #8]
        cmp r5, #0
        beq rw_scale
        mov r0, r5
        mov r1, r11
        mov r2, #5
        bl 0x0207EB08
        mov r0, r5
        bl 0x0207EBAC
        mov r0, r5
        mov r1, #0
        mov r2, #0
        bl 0x0207EB08
      rw_scale:
        @ Apply inverse character height/width scale (handles unarmed -> weapon cleanly!)
        mov r0, r6
        bl 0x02052E3C
        cmp r0, #0
        beq rw_attach
        ldrsh r5, [r0, #0x1A]       @ h
        ldrsh r1, [r0, #0x18]       @ w
        smull r2, r3, r5, r1
        adds r2, r2, #0x800
        adc r3, r3, #0
        lsr r1, r2, #12
        orr r1, r1, r3, lsl #20
        mov r0, #0x1000
        bl 0x020C2C04
        mov r7, r0                  @ inv_xz
        mov r0, #0x1000
        mov r1, r5
        bl 0x020C2C04
        mov r2, r0                  @ inv_y
        mov r0, r9
        mov r1, r7
        mov r3, r7
        bl 0x020374F0
        b rw_attach
      rw_fail_rel:
        bl 0x0202F7F8
      rw_fail:
        mvn r0, #0
        strh r0, [r9, #2]
      rw_attach:
        mov r0, r4
        mov r1, #1
        bl 0x021917F0
      rw_ret:
        add sp, sp, #0x48
        pop {{r4-r11, pc}}
        """,
        DATA_THRESHOLDS - RELOAD_WEAP_MODEL,
    )

    return out


def data(base):
    thresholds = bytes([68, 74, 80, 84, 91, 96, 102, 108, 114, 120, 127, 133, 139, 145, 0, 0])
    str_btlprm = b"data/prm/itembtlprm.nat\0"
    str_chara_pc = b"data/pack_lv5/chara_pc.gp2\0\0"
    assert len(str_btlprm) == 24
    assert len(str_chara_pc) == 28
    return [
        (base + DATA_THRESHOLDS, thresholds),
        (base + DATA_STR_BTLPRM, str_btlprm),
        (base + DATA_STR_CHARA_PC, str_chara_pc),
        (base + STATE, bytes(STATE_SIZE)),
    ]


def patches(base):
    """ov0 patches applied/restored cleanly by battle bundle PATCH_TABLE."""
    return [
        # Part A: Keep skill window 0x10 exact vanilla width/pos (zero desc overlap), tighten right pad & prepend <ICN=%d>
        (0x02179084, asm("mov r0, #4", 0x02179084), asm("mov r0, #0xa", 0x02179084)),
        (0x02179488, asm(f"bl {base + PREP_ICON_STR}", 0x02179488), asm("add r2, sp, #0x94", 0x02179488)),
        # Part B: Skill eligibility (bag weapon + cursed guard)
        (0x0217C338, asm(f"b {base + USABLE_INIT}", 0x0217C338), asm("mov sl, r0", 0x0217C338)),
        (0x0217C4A4, asm(f"b {base + USABLE_HOOK}", 0x0217C4A4), asm("cmp r1, #0", 0x0217C4A4)),
        # Part B: ov24 calculation swap/restore wrappers
        (0x0215E1CC, asm(f"bl {base + CALC_WRAP}", 0x0215E1CC), asm("bl 0x021EB5D0", 0x0215E1CC)),
        (0x0215E578, asm(f"bl {base + CALC_WRAP}", 0x0215E578), asm("bl 0x021EB5D0", 0x0215E578)),
        # Part B: battle exit failsafe
        (0x021604F0, asm(f"b {base + EXIT_FAILSAFE}", 0x021604F0), asm("push {r3-r7, lr}", 0x021604F0)),
    ]
