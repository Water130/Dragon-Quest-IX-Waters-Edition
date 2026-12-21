# Historical Water’s Edition patch source. See README.md in this directory.
"""Dynamic non-boss enemy density scaling for 5-6 member parties (v20).

Hooks arm9 0x0209B2A0 inside the wild/dungeon/grotto encounter generator
(0x0209AFE4, which uses encbtl.bin / encfld.bin and is NEVER called for bosses).

Behavior:
  - Party size 1..4: 100% vanilla enemy counts and zone caps.
  - Special solo monsters (0x26..0x28): kept untouched.
  - Party size 5: zone max cap +1 (clamped <= 6), active group counts boosted
    by +1 (capped before native trimmer trims cleanly to the new zone cap).
  - Party size 6: zone max cap +2 (clamped <= 7, safely below DQ9's 8-enemy
    slot limit 192..199), each active group count scaled by x1.5 rounded up
    (1->2, 2->3, 3->5, 4->6), then trimmed cleanly by DQ9's native trimmer.

Resides inside existing sec[7] spare tail at 0x023D1E80..0x023D1FE0 (zero
extra ArenaHi reservation).
"""
from build_mod import asm

BASE = 0x023D1E80
LIMIT = 0x023D1FE0
HOOK_ADDR = 0x0209B2A0
SIDE_COUNT = 0x023DBF06  # live party size (1..6) maintained by party6


def compiled():
    # At 0x0209B2A0:
    #   r4 = output struct ([r4+0..4]=mon IDs, [r4+6..10]=counts)
    #   r1 = count0, r0 = count1, r2 = count2, r3 = zone_cap (2..5)
    # Displaced instruction: add r0, r1, r0 -> return to 0x0209B2A4.
    code = asm(
        f"""
            push {{r5, r6, lr}}
            ldr r5, ={SIDE_COUNT}
            ldrb r5, [r5]
            cmp r5, #5
            blo done
            ldrsh r6, [r4]
            sub r6, r6, #0x26
            cmp r6, #2
            bls done
            cmp r5, #6
            bhs party6
          party5:
            @ 5 allies: cap = min(cap + 1, 6); boost count0 (+1) and count1 if active (+1)
            add r3, r3, #1
            cmp r3, #6
            movhi r3, #6
            cmp r1, #0
            addgt r1, r1, #1
            cmp r0, #0
            addgt r0, r0, #1
            b store
          party6:
            @ 6 allies: cap = min(cap + 2, 7); scale each active group by (c*3+1)>>1
            add r3, r3, #2
            cmp r3, #7
            movhi r3, #7
            cmp r1, #0
            addgt r1, r1, r1, lsl #1
            addgt r1, r1, #1
            asrgt r1, r1, #1
            cmp r0, #0
            addgt r0, r0, r0, lsl #1
            addgt r0, r0, #1
            asrgt r0, r0, #1
            cmp r2, #0
            addgt r2, r2, r2, lsl #1
            addgt r2, r2, #1
            asrgt r2, r2, #1
          store:
            strh r1, [r4, #6]
            strh r0, [r4, #8]
            strh r2, [r4, #10]
          done:
            pop {{r5, r6, lr}}
            add r0, r1, r0
            b {HOOK_ADDR + 4}
            .ltorg
        """,
        BASE,
    )
    assert len(code) <= LIMIT - BASE, (len(code), LIMIT - BASE)
    return [(BASE, code)]


def patches():
    return [
        (
            "arm9",
            HOOK_ADDR,
            asm(f"b {BASE}", HOOK_ADDR),
            asm("add r0, r1, r0", HOOK_ADDR),
            "arm9 scale non-boss wild/dungeon enemy density for 5-6 member parties",
        ),
    ]
