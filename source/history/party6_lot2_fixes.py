# Historical Water’s Edition patch source. See README.md in this directory.
"""Lot 2 gameplay & visual fixes (placed in spare tail of 0x023D1000..0x023D2000).

Zero additional ArenaHi decrease: occupies 0x023D1880..0x023D1C00 inside the
existing 4 KiB Lot 1 resident page (code ended at 0x023D1874, data starts at
0x023D1E00).

Covers:
  1. Dynamic custom menu colours for all 1..6 characters in battle
     (SYNC_BATTLE_PALETTES called by rebuilt water/btl{1..6}_{fr,en}.bin).
  2. Live custom menu colours for all 6 characters (including allies 5 & 6) in
     both the field menu 6-card HUD (overlay2) and exploration 6-name bar
     (overlay3 + water/walk6.bin), removing hardcoded orange/green palettes.
  3. 5-member party Tactics colour button support (party6_field_tactics.py
     cmp ip, #4; bls native instead of cmp ip, #6; bne native).
  4. Elimination of momentary top/bottom screen corruption at battle start:
     - party6_world_hud.py DISPATCH skips draw/upload instead of falling back
       to the vanilla 4-card renderer when PRE_BATTLE frees walk6.bin.
     - ov0 0x0217356C defers REG_DISPCNT_SUB enable until battle_loader LOAD
       finishes uploading the 6-card BG tiles and dynamic palettes.
"""
from build_mod import asm

BASE = 0x023D1880
LIMIT = 0x023D1E00

GET_ACTOR_RGB = 0x023D1880
SYNC_FIELD_HUD_PALETTES = 0x023D18E0
SYNC_BATTLE_PALETTES = 0x023D19C0
DEFER_DISPCNT_SUB = 0x023D1AC0
FLUSH_DISPCNT_SUB = 0x023D1AE0

SAVED_DISPCNT_SUB = 0x023D1E50
SIDE = 0x023DBF00


def compiled():
    out = []

    def emit(at, source, max_len):
        code = asm(source + "; .ltorg", at)
        assert len(code) <= max_len, (hex(at), len(code), max_len)
        assert at + len(code) <= LIMIT, (hex(at), len(code), hex(LIMIT))
        out.append((at, code))

    # r0 = physical actor ID -> returns r0 = RGB555 border colour, or -1 if absent.
    emit(
        GET_ACTOR_RGB,
        """
            push {r4, lr}
            mov r4, r0
            bl 0x0200F398
            mov r1, r4
            bl 0x0200FE00
            cmp r0, #0
            mvneq r0, #0
            popeq {r4, pc}
            bl 0x02053C7C
            cmp r0, #0
            mvneq r0, #0
            popeq {r4, pc}
            ldrb r4, [r0, #0x56A]
            and r4, r4, #15
            bl 0x020A6094
            add r0, r0, r4, lsl #5
            ldrh r0, [r0, #0x1E]
            pop {r4, pc}
        """,
        0x60,
    )

    # Sync Sub OBJ palettes (0, 3, 2, 1, 9, 10) entry 2 (+4) from SIDE[0..5].
    # Also keeps OBJ palettes 9 and 10's base entries (outline/shadow/fill) in
    # sync with OBJ palette 0. Preserves r0-r12 (called right before HUD draw).
    emit(
        SYNC_FIELD_HUD_PALETTES,
        f"""
            push {{r0-r8, lr}}
            ldr r0, =0x05000600
            ldr r1, =0x05000720
            mov r2, #16
          copy_base:
            ldrh r3, [r0], #2
            strh r3, [r1]
            strh r3, [r1, #32]
            add r1, r1, #2
            subs r2, r2, #1
            bne copy_base
            ldr r4, ={SIDE}
            ldrb r5, [r4, #6]
            cmp r5, #6
            movhi r5, #6
            mov r6, #0
            adr r7, pal_slots
            ldr r8, =0x05000604
          row_loop:
            cmp r6, r5
            bhs done
            ldrb r0, [r4, r6]
            bl {GET_ACTOR_RGB}
            cmn r0, #1
            beq next_row
            ldrb r1, [r7, r6]
            add r1, r8, r1, lsl #5
            strh r0, [r1]
          next_row:
            add r6, r6, #1
            b row_loop
          done:
            pop {{r0-r8, pc}}
          pal_slots:
            .byte 0, 3, 2, 1, 9, 10, 0, 0
        """,
        0xE0,
    )

    # r0 = actors_ptr (physical IDs in display order 0..party_count-1),
    # r1 = party_count (1..6).
    # Updates Sub BG palettes 6..11 (entry 9 = row r, entry 14 = row r+1),
    # bank 12 (entries 10..15 = rows 0..5), and bank 13 (entry 15 = last row).
    emit(
        SYNC_BATTLE_PALETTES,
        f"""
            push {{r0-r8, lr}}
            mov r4, r0
            mov r5, r1
            cmp r5, #6
            movhi r5, #6
            mov r6, #0
            ldr r7, =0x050004C0
            ldr r8, =0x05000580
          btl_loop:
            cmp r6, r5
            bhs btl_done
            ldrb r0, [r4, r6]
            bl {GET_ACTOR_RGB}
            cmn r0, #1
            beq btl_next
            @ Bank 6+r, entry 9 (+18)
            add r1, r7, r6, lsl #5
            strh r0, [r1, #18]
            @ If r > 0: bank 6+(r-1), entry 14 (+28)
            cmp r6, #0
            subhi r2, r1, #32
            strhhi r0, [r2, #28]
            @ Bank 12, entry 10+r (+20 + r*2)
            add r2, r8, r6, lsl #1
            strh r0, [r2, #20]
            @ If r == party_count - 1: bank 13, entry 15 (0x050005BE = r8 + 0x3E)
            add r2, r6, #1
            cmp r2, r5
            strheq r0, [r8, #0x3E]
          btl_next:
            add r6, r6, #1
            b btl_loop
          btl_done:
            pop {{r0-r8, pc}}
        """,
        0xE0,
    )

    # Defer REG_DISPCNT_SUB write at ov0 0x0217356C until battle_loader finishes.
    emit(
        DEFER_DISPCNT_SUB,
        f"""
            push {{ip}}
            ldr ip, ={SAVED_DISPCNT_SUB}
            str r2, [ip]
            pop {{ip}}
            b 0x02173570
        """,
        0x20,
    )

    # Flush deferred REG_DISPCNT_SUB at battle_loader epilogue (0x023D5AFC).
    emit(
        FLUSH_DISPCNT_SUB,
        f"""
            push {{r1, r2}}
            ldr r1, ={SAVED_DISPCNT_SUB}
            ldr r2, [r1]
            cmp r2, #0
            beq no_flush
            mov r0, #0
            str r0, [r1]
            ldr r1, =0x04001000
            str r2, [r1]
          no_flush:
            mov r0, #1
            pop {{r1, r2}}
            b 0x02173584
        """,
        0x60,
    )

    return out


def patches():
    return [
        ("overlay0", 0x0217356C, asm(f"b {DEFER_DISPCNT_SUB}", 0x0217356C), asm("str r2, [r3]", 0x0217356C),
         "ov0 defer REG_DISPCNT_SUB enable until 6-card battle bundle finishes uploading"),
        ("sec4", 0x023D5AFC, asm(f"b {FLUSH_DISPCNT_SUB}", 0x023D5AFC), asm("b 0x02173584", 0x023D5AFC),
         "battle_loader flush deferred REG_DISPCNT_SUB after init_code finishes"),
    ]
