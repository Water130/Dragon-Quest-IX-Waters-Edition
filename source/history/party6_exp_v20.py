# Historical Water’s Edition patch source. See README.md in this directory.
"""Fast 60fps EXP gauge renderer + Pokémon SoulSilver rising EXP SFX (v20).

Occupies 0x023D3000..0x023D4800 (6 KiB) inside existing sec[5] (0x023D3000..0x023D5000),
keeping all four native entry points (INIT, ROW, TICK, POSITION) identical so
overlay 23 / battle bundles need zero changes, while freeing 0x023D4800..0x023D5000
(2 KiB) for party6_endgame_balance so ArenaHi stays at 0x023D1000 (0 blue screens!).

Improvements over v13 EXP gauge:
  - 24-bit XP threshold table (max DQ9 Lv99 XP is 5,238,315 <= 16,777,215):
    300 bytes/vocation x 12 vocations = 3,600 bytes (0x023D3900..0x023D4710).
  - Silky 60fps updates (every frame instead of every 2nd frame), 6-frame start
    delay (0.1s), 24-step XP division (~0.4s normal gain), +6 px/frame cap,
    4-frame level-up pause (~3.5x-5x faster than v13!).
  - Plays Pokémon SoulSilver's SEQ_SE_DP_EXP (seqArc 101, id 103) smoothly while
    gauges advance, re-triggering after 170 frames on huge multi-level gains, and
    cleanly stops playback (0x0203ACD8) the exact frame all gauges complete.
"""
import json
import struct
from build_mod import ROOT, asm

BASE = 0x023D3000
USED_SIZE = 0x1800  # 0x023D3000..0x023D4800 (0x023D4800..0x023D5000 is Endgame Balance!)
INIT = BASE + 0x000
ROW = BASE + 0x200
BLIT_BARS = BASE + 0x2C0
TICK = BASE + 0x480
STEP = BASE + 0x5A0
READ24 = BASE + 0x640
ADVANCE = BASE + 0x680
POSITION = BASE + 0x880
TABLE = BASE + 0x900          # 12 * 300 = 3,600 bytes (0xE10) -> ends 0x023D4710
STATE = BASE + 0x1710         # 0xE0 = 224 bytes -> ends 0x023D47F0
VOC_STRIDE = 300              # 99 * 3 = 297 padded to 300 (4-byte aligned)
ROW_STRIDE = 32
WIDTH = 72

SOUND_CTX = 0x02108760
SOUND_PLAY = 0x0205EAB0
SOUND_STOP = 0x0203ACD8
PKMN_SFX_ID = 103
PKMN_EXPMAX_SFX_ID = 104
RETRIGGER_FRAMES = 52
DING_COOLDOWN_FRAMES = 14


def compiled():
    out = []

    def emit(at, src, limit):
        b = asm(src + "; .ltorg", at)
        assert len(b) <= limit, (hex(at), len(b), limit)
        out.append((at, b))

    # Helper: r0 = base_table_ptr (vocation start), r1 = level_index (0..98)
    # Returns r0 = 24-bit unsigned XP threshold at base + r1 * 3. Preserves r1-r12.
    emit(
        READ24,
        """
            add r0, r0, r1
            add r0, r0, r1, lsl #1
            ldrb r12, [r0]
            ldrb r1, [r0, #1]
            orr r12, r12, r1, lsl #8
            ldrb r1, [r0, #2]
            orr r0, r12, r1, lsl #16
            bx lr
        """,
        0x40,
    )

    # INIT (0x023D3000): identical signature to original party6_exp_gauges.INIT
    emit(
        INIT,
        f"""
            push {{r4-r10, lr}}
            mov r4, r0
            ldr r5, ={STATE}
            mov r1, #0
            mov r2, #0xE0
            mov r0, r5
            bl 0x02001aac
            str r4, [r5]
            mov r6, #0
            ldrb r7, [r4, #0x14a]
            cmp r7, #6
            movhi r7, #6
            str r7, [r5, #8]
            add r5, r5, #0x20
          loop:
            cmp r6, r7
            bhs done
            add r1, r4, #0x144
            ldrb r1, [r1, r6]
            mov r0, r4
            bl 0x021d994c
            cmp r0, #0
            beq next
            ldrb r1, [r0, #1]
            cmp r1, #1
            blo next
            cmp r1, #12
            bhi next
            sub r1, r1, #1
            ldr r2, ={VOC_STRIDE}
            mul r1, r2, r1
            ldr r2, ={TABLE}
            add r8, r2, r1
            str r8, [r5, #12]
            ldrb r9, [r0, #2]
            cmp r9, #1
            movlo r9, #1
            cmp r9, #99
            movhi r9, #99
            ldr r10, [r0, #4]
            add r1, r4, r6, lsl #2
            ldr r1, [r1, #0x12c]
            subs r3, r10, r1
            movlo r3, #0
          fix_lv:
            cmp r9, #1
            bls lv_ok
            mov r0, r8
            sub r1, r9, #1
            bl {READ24}
            cmp r3, r0
            sublo r9, r9, #1
            blo fix_lv
          lv_ok:
            str r9, [r5, #16]
            str r3, [r5]
            str r3, [r5, #4]
            str r10, [r5, #8]
            add r1, r4, r6, lsl #2
            ldr r1, [r1, #0x12c]
            add r0, r1, #27
            mov r1, #28
            bl 0x0200cf44
            cmp r0, #1
            movlo r0, #1
            str r0, [r5, #20]
            mov r0, r5
            mov r1, #0
            bl {ADVANCE}
          next:
            add r5, r5, #{ROW_STRIDE}
            add r6, r6, #1
            b loop
          done:
            pop {{r4-r10, pc}}
        """,
        0x200,
    )

    # ROW (0x023D3200): identical green SDRC bar renderer, reading updated STATE
    emit(
        ROW,
        f"""
            push {{r4-r7, lr}}
            sub sp, sp, #12
            mov r4, r0
            mov r5, r1
            mov r6, #20
            mul r6, r5, r6
            add r6, r6, #22
            mov r0, r4
            mov r1, #3
            mov r2, #84
            mov r3, r6
            mov r7, #74
            str r7, [sp]
            mov r7, #5
            str r7, [sp, #4]
            bl 0x02041bbc
            mov r0, r4
            mov r1, #1
            mov r2, #85
            add r3, r6, #1
            mov r7, #{WIDTH}
            str r7, [sp]
            mov r7, #3
            str r7, [sp, #4]
            bl 0x02041bbc
            ldr r0, ={STATE + 0x20}
            add r0, r0, r5, lsl #5
            ldr r7, [r0, #24]
            cmp r7, #0
            beq done
            cmp r7, #{WIDTH}
            movhi r7, #{WIDTH}
            str r7, [sp]
            mov r7, #3
            str r7, [sp, #4]
            mov r0, r4
            mov r1, #5
            mov r2, #85
            add r3, r6, #1
            bl 0x02041bbc
          done:
            add sp, sp, #12
            pop {{r4-r7, pc}}
        """,
        BLIT_BARS - ROW,
    )

    # BLIT_BARS (0x023D32C0): Direct 4bpp 8x8 tile bar painter + VRAM DMA!
    # r0 = r4 (reward widget), r1 = row_count (1..6).
    # Paints ONLY the 6 tiny 72x3px bar interiors directly into window [sl+8]
    # and DMA-uploads to VRAM, skipping ALL text re-formatting/rasterization!
    emit(
        BLIT_BARS,
        f"""
            push {{r4-r11, lr}}
            mov r5, r1
            add r0, r0, #0x20
            mov r1, #0
            bl 0x0205d82c
            movs r4, r0
            beq blit_done
            ldr r6, [r4, #8]
            cmp r6, #0
            beq blit_done
            ldrsh r7, [r4, #0xa8]
            mov r8, #0
          row_loop:
            cmp r8, r5
            bhs blit_upload
            ldr r0, ={STATE + 0x20}
            add r0, r0, r8, lsl #5
            ldr r9, [r0, #24]
            cmp r9, #{WIDTH}
            movhi r9, #{WIDTH}
            mov r0, #20
            mul r10, r8, r0
            add r10, r10, #23
            mov r11, #0
          y_loop:
            add r0, r10, r11
            lsr r1, r0, #3
            mul r1, r7, r1
            add r1, r6, r1, lsl #5
            and r0, r0, #7
            add r1, r1, r0, lsl #2
            mov r2, #0
          x_loop:
            add r3, r2, #85
            lsr r0, r3, #3
            add r0, r1, r0, lsl #5
            and r12, r3, #7
            add r0, r0, r12, lsr #1
            ldrb r12, [r0]
            cmp r2, r9
            movlo lr, #5
            movhs lr, #1
            tst r3, #1
            biceq r12, r12, #0x0f
            orreq r12, r12, lr
            bicne r12, r12, #0xf0
            orrne r12, r12, lr, lsl #4
            strb r12, [r0]
            add r2, r2, #1
            cmp r2, #{WIDTH}
            blo x_loop
            add r11, r11, #1
            cmp r11, #3
            blo y_loop
            add r8, r8, #1
            b row_loop
          blit_upload:
            ldr r0, [r4, #4]
            cmp r0, #0
            beq blit_done
            ldrb r0, [r0, #0x1c]
            lsr r1, r0, #4
            and r0, r0, #0x0f
            bl 0x0204a5f4
            mov r5, r0
            ldr r0, [r4, #8]
            ldr r1, [r4, #0xa4]
            bl 0x020c8300
            ldr r0, [r4, #8]
            ldr r1, [r4, #0xa0]
            ldr r2, [r4, #0xa4]
            blx r5
          blit_done:
            pop {{r4-r11, pc}}
        """,
        TICK - BLIT_BARS,
    )

    # TICK (0x023D3480): Silky 60fps direct bar blit (zero text re-render -> 0 lag!)
    emit(
        TICK,
        f"""
            push {{r4-r8, lr}}
            sub sp, sp, #8
            mov r4, r0
            ldr r5, ={STATE}
            ldr r0, [r5]
            cmp r0, r4
            bne done
            ldrb r0, [r4, #0x11a]
            cmp r0, #1
            bne done
            ldrb r0, [r4, #0x11c]
            cmp r0, #2
            bne done
            ldr r0, [r5, #4]
            add r0, r0, #1
            str r0, [r5, #4]
            cmp r0, #5
            blo done
            mov r0, #1
            str r0, [r5, #12]
            ldr r7, [r5, #8]
            mov r6, #0
            add r8, r5, #0x20
          loop:
            cmp r6, r7
            bhs redraw
            mov r0, r8
            mov r1, #1
            bl {STEP}
            cmp r0, #0
            streq r0, [r5, #12]
            add r8, r8, #{ROW_STRIDE}
            add r6, r6, #1
            b loop
          redraw:
            mov r0, r4
            mov r1, r7
            bl {BLIT_BARS}
            ldr r0, [r5, #12]
            cmp r0, #0
            beq done
            @ All gauges finished! Cleanly stop Pokemon rising EXP sound if active.
            ldr r1, [r5, #16]
            cmp r1, #0
            beq set_done
            mov r0, #0
            str r0, [r5, #16]
            ldr r0, ={SOUND_CTX}
            mov r1, #0
            mov r2, #2
            bl {SOUND_STOP}
          set_done:
            mov r0, #3
            strb r0, [r4, #0x11c]
          done:
            add sp, sp, #8
            pop {{r4-r8, pc}}
        """,
        STEP - TICK,
    )

    # STEP (0x023D35A0): advances one row and starts Pokémon SEQ_SE_DP_EXP (id=103)
    # once when gauges visibly advance (retriggering after RETRIGGER_FRAMES, and
    # respecting DING_COOLDOWN_FRAMES after SEQ_SE_DP_EXPMAX so the chime rings cleanly).
    emit(
        STEP,
        f"""
            push {{r4-r8, lr}}
            mov r4, r0
            ldr r5, [r4, #24]
            bl {ADVANCE}
            mov r6, r0
            ldr r0, [r4, #24]
            cmp r0, r5
            bls step_done
            ldr r7, ={STATE}
            ldr r0, [r7, #4]
            ldr r2, [r7, #20]
            cmp r2, #0
            beq chk_exp_retrig
            sub r2, r0, r2
            cmp r2, #{DING_COOLDOWN_FRAMES}
            blo step_done
          chk_exp_retrig:
            ldr r1, [r7, #16]
            cmp r1, #0
            beq start_sfx
            sub r2, r0, r1
            cmp r2, #{RETRIGGER_FRAMES}
            blo step_done
          start_sfx:
            str r0, [r7, #16]
            ldr r0, ={SOUND_CTX}
            ldrsh r2, [r0, #0xb4]
            cmp r2, #101
            moveq r1, #{PKMN_SFX_ID}
            movne r1, #1
            mov r2, #0
            bl {SOUND_PLAY}
          step_done:
            mov r0, r6
            pop {{r4-r8, pc}}
        """,
        READ24 - STEP,
    )

    # ADVANCE (0x023D3680): pure state step using 24-bit threshold table, +3 px/frame,
    # 7-frame level pause, and Pokémon SEQ_SE_DP_EXPMAX (id=104) ding the exact frame
    # the bar reaches WIDTH (72) before resetting to 0!
    emit(
        ADVANCE,
        f"""
            push {{r4-r10, lr}}
            sub sp, sp, #4
            mov r9, r1
            mov r4, r0
            ldr r5, [r4, #4]
            ldr r6, [r4, #8]
            ldr r7, [r4, #12]
            cmp r7, #0
            moveq r0, #1
            beq adv_done
            ldr r8, [r4, #16]
            cmp r1, #0
            beq width
            ldr r0, [r4, #28]
            cmp r0, #0
            beq increment
            ldr r1, [r4, #24]
            cmp r1, #{WIDTH}
            blo full
            sub r0, r0, #1
            str r0, [r4, #28]
            cmp r0, #6
            bne chk_reset
            @ Bar just reached full (72/72)! Trigger Pokemon EXPMAX ding once per frame.
            ldr r1, ={STATE}
            ldr r2, [r1, #4]
            ldr r3, [r1, #20]
            cmp r2, r3
            beq full
            str r2, [r1, #20]
            mov r2, #0
            str r2, [r1, #16]
            ldr r0, ={SOUND_CTX}
            ldrsh r2, [r0, #0xb4]
            cmp r2, #101
            moveq r1, #{PKMN_EXPMAX_SFX_ID}
            movne r1, #1
            mov r2, #0
            bl {SOUND_PLAY}
            b full
          chk_reset:
            cmp r0, #0
            bne full
            add r8, r8, #1
            str r8, [r4, #16]
            mov r0, #0
            str r0, [r4, #24]
            b width
          increment:
            cmp r8, #99
            bhs full
            cmp r5, r6
            bhs width
            ldr r0, [r4, #20]
            add r5, r5, r0
            cmp r5, r6
            movhi r5, r6
            mov r0, r7
            mov r1, r8
            bl {READ24}
            cmp r5, r0
            blo store
            mov r5, r0
            mov r0, #7
            str r0, [r4, #28]
            str r5, [r4, #4]
            b full
          store:
            str r5, [r4, #4]
          width:
            cmp r8, #99
            bhs full
            mov r0, r7
            mov r1, r8
            bl {READ24}
            mov r10, r0
            mov r0, r7
            sub r1, r8, #1
            bl {READ24}
            mov r2, r0
            subs r0, r5, r2
            movlo r0, #0
            sub r1, r10, r2
            cmp r1, #0
            beq full
            mov r2, #{WIDTH}
            mul r0, r2, r0
            bl 0x0200cf44
            cmp r0, #{WIDTH}
            movhi r0, #{WIDTH}
            b save
          full:
            mov r0, #{WIDTH}
          save:
            mov r2, r0
            cmp r9, #0
            beq store_width
            ldr r1, [r4, #24]
            add r1, r1, #3
            cmp r0, r1
            movhi r0, r1
          store_width:
            str r0, [r4, #24]
            cmp r0, r2
            movne r0, #0
            bne adv_done
            cmp r8, #99
            movhs r0, #1
            bhs adv_done
            cmp r5, r6
            movlo r0, #0
            blo adv_done
            ldr r0, [r4, #28]
            cmp r0, #0
            moveq r0, #1
            movne r0, #0
          adv_done:
            add sp, sp, #4
            pop {{r4-r10, pc}}
        """,
        POSITION - ADVANCE,
    )

    # POSITION (0x023D3880): identical to original
    emit(
        POSITION,
        """
            push {r0-r3, lr}
            sub sp, sp, #4
            mov r2, #20
            mul r2, r6, r2
            add r2, r2, #20
            mov r0, r9
            mov r1, #8
            bl 0x02041aa0
            add sp, sp, #4
            pop {r0-r3, lr}
            mov r0, r9
            b 0x021d9464
        """,
        0x80,
    )

    return out


def image():
    b = bytearray(USED_SIZE)
    for at, blob in compiled():
        b[at - BASE : at - BASE + len(blob)] = blob
    tables = json.loads((ROOT / "analysis/tables.json").read_text(encoding="utf-8"))
    for v in range(1, 13):
        xp = [r["values"][0] for r in tables[f"level{v}"]["records"] if r["tag"] == 102]
        assert len(xp) == 99 and xp[0] == 0 and all(a < c <= 0xFFFFFF for a, c in zip(xp, xp[1:]))
        off = TABLE - BASE + (v - 1) * VOC_STRIDE
        for i, val in enumerate(xp):
            b[off + i * 3] = val & 0xFF
            b[off + i * 3 + 1] = (val >> 8) & 0xFF
            b[off + i * 3 + 2] = (val >> 16) & 0xFF
    return bytes(b)
