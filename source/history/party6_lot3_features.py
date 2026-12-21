# Historical Water’s Edition patch source. See README.md in this directory.
"""Lot 3 gameplay features (placed in spare tail of sec[7]: 0x023D1B20..0x023D1DF0).

Covers:
  1. Fisticuffs (Mains nues, tree 14) battle skills usable even when a weapon is
     equipped: 4-byte patch at ov0 0x0217C494 (movhi r1, #1 -> movhs r1, #1).
  2. Permanent stat seeds across vocation changes (100% retroactive on existing
     saves, zero save format changes):
     - SUM_ALL_SEEDS sums all 13 vocations' 12-byte packed 10-bit seed tables
       (live + 0x850..0x8EB), clamping each of the 9 stats to <= 999.
     - arm9 0x02083F2C (live stat calculation) reads summed seeds.
     - arm9 0x02084A90 (eating a seed) consolidates all 13 vocations into the
       current vocation's slot before capping/adding so 999 cap and 10-bit
       packing never overflow or double-count.
     - ov3 0x02153D80 + 0x02153D90 (Alltrades Abbey vocation preview) reads
       summed seeds.
"""
from build_mod import asm

BASE = 0x023D1B20
LIMIT = 0x023D1E00

SUM_ALL_SEEDS = 0x023D1B20
STAT_CALC_SEEDS = 0x023D1C40
SEED_APPLY_CONSOLIDATE = 0x023D1C80
ALLTRADES_PREVIEW_SEEDS = 0x023D1D20
OV4_PREVIEW_SEEDS = 0x023D1D60

SEED_TMP = 0x023D1E60  # 12 bytes (3 packed 10-bit words) inside sec[7] data area


def compiled():
    out = []

    def emit(at, source, max_len):
        code = asm(source + "; .ltorg", at)
        assert len(code) <= max_len, (hex(at), len(code), max_len)
        assert at + len(code) <= LIMIT, (hex(at), len(code), hex(LIMIT))
        out.append((at, code))

    # r0 = src (live + 0x850, 13 x 12 bytes), r1 = dst (3 words = 12 bytes).
    # For each word lane w in {0, 1, 2}:
    #   Sums field0 (bits 0..9), field1 (bits 10..19), field2 (bits 20..29)
    #   across all 13 vocations, clamps each to <= 999, writes packed word to dst[w].
    emit(
        SUM_ALL_SEEDS,
        """
            push {r0-r10, lr}
            mov r4, r0
            mov r5, r1
            ldr r10, =999
            mov r6, #0
          word_loop:
            mov r7, #0
            mov r8, #0
            mov r9, #0
            mov r2, #0
            add r3, r4, r6, lsl #2
          voc_loop:
            ldr r0, [r3]
            lsl r1, r0, #22
            add r7, r7, r1, lsr #22
            lsl r1, r0, #12
            add r8, r8, r1, lsr #22
            lsl r1, r0, #2
            add r9, r9, r1, lsr #22
            add r3, r3, #12
            add r2, r2, #1
            cmp r2, #13
            blo voc_loop
            cmp r7, r10
            movhi r7, r10
            cmp r8, r10
            movhi r8, r10
            cmp r9, r10
            movhi r9, r10
            orr r0, r7, r8, lsl #10
            orr r0, r0, r9, lsl #20
            str r0, [r5, r6, lsl #2]
            add r6, r6, #1
            cmp r6, #3
            blo word_loop
            pop {r0-r10, pc}
        """,
        0x120,
    )

    # Hook at arm9 0x02083F2C (replaces: add sb, r7, #0x850; add r0, sb, r3; ldr sb, [sb, r3])
    # Live outputs required at 0x02083F38: r0 = ptr to 3 packed words, sb = word 0.
    emit(
        STAT_CALC_SEEDS,
        f"""
            push {{r1, lr}}
            add r0, r7, #0x850
            ldr r1, ={SEED_TMP}
            bl {SUM_ALL_SEEDS}
            mov r0, r1
            ldr r9, [r0]
            pop {{r1, lr}}
            b 0x02083F38
        """,
        0x40,
    )

    # Hook at arm9 0x02084A90 (replaces: mla r4, r5, r3, r4)
    # Consolidates all 13 vocations' seed tables into r4 (current vocation slot)
    # and zeroes all other 12 slots before the native cap & add switch runs.
    emit(
        SEED_APPLY_CONSOLIDATE,
        f"""
            mla r4, r5, r3, r4
            push {{r0-r3, r5, r7, ip, lr}}
            add r0, r6, #0x850
            ldr r1, ={SEED_TMP}
            bl {SUM_ALL_SEEDS}
            mov r2, #0
            mov r3, #0
          zero_seeds:
            str r3, [r0, r2]
            add r2, r2, #4
            cmp r2, #156
            blo zero_seeds
            ldm r1, {{r2, r3, r7}}
            stm r4, {{r2, r3, r7}}
            pop {{r0-r3, r5, r7, ip, lr}}
            b 0x02084A94
        """,
        0xA0,
    )

    # Hook at ov3 0x02153D80 (replaces: add sb, fp, r0)
    # fp = r5 + 0x850. Computes summed seeds into SEED_TMP and sets sb = SEED_TMP.
    emit(
        ALLTRADES_PREVIEW_SEEDS,
        f"""
            push {{r0, r1, lr}}
            mov r0, fp
            ldr r1, ={SEED_TMP}
            bl {SUM_ALL_SEEDS}
            mov r9, r1
            pop {{r0, r1, lr}}
            b 0x02153D84
        """,
        0x40,
    )

    # Hook at ov4 0x02160628 (replaces: add r0, r0, #0x850)
    # Sums all 13 vocations' seed slots into SEED_TMP and returns r0 = SEED_TMP.
    # Paired with ov4 0x02160644: mov r1, #0 so [sp,#0x40] = 0 and sl = SEED_TMP.
    emit(
        OV4_PREVIEW_SEEDS,
        f"""
            push {{r1, lr}}
            add r0, r0, #0x850
            ldr r1, ={SEED_TMP}
            bl {SUM_ALL_SEEDS}
            mov r0, r1
            pop {{r1, lr}}
            b 0x0216062C
        """,
        0x40,
    )

    return out


def patches():
    return [
        # 1. Fisticuffs (Mains nues, tree 14) usable even with weapon equipped
        ("overlay0", 0x0217C494, asm("movhs r1, #1", 0x0217C494), asm("movhi r1, #1", 0x0217C494),
         "ov0 allow Fisticuffs (tree 14) skills with weapon equipped"),
        # 2. Permanent stat seeds across vocation changes
        ("arm9", 0x02083F2C, asm(f"b {STAT_CALC_SEEDS}", 0x02083F2C), asm("add r9, r7, #0x850", 0x02083F2C),
         "arm9 stat calc read summed seeds across all 13 vocations"),
        ("arm9", 0x02084A90, asm(f"b {SEED_APPLY_CONSOLIDATE}", 0x02084A90), asm("mla r4, r5, r3, r4", 0x02084A90),
         "arm9 seed apply consolidate all 13 vocations into current slot"),
        ("overlay3", 0x02153D80, asm(f"b {ALLTRADES_PREVIEW_SEEDS}", 0x02153D80), asm("add r9, fp, r0", 0x02153D80),
         "ov3 Alltrades preview compute summed seeds across all 13 vocations"),
        ("overlay3", 0x02153D90, asm("ldr r2, [r9]", 0x02153D90), asm("ldr r2, [fp, r1]", 0x02153D90),
         "ov3 Alltrades preview first stat read summed sb"),
        ("overlay4", 0x02160628, asm(f"b {OV4_PREVIEW_SEEDS}", 0x02160628), asm("add r0, r0, #0x850", 0x02160628),
         "ov4 vocation stat comparison compute summed seeds across all 13 vocations"),
        ("overlay4", 0x02160644, asm("mov r1, #0", 0x02160644), asm("smulbb r1, r2, r1", 0x02160644),
         "ov4 vocation stat comparison index SEED_TMP at offset 0"),
    ]
