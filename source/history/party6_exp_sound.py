# Historical Water’s Edition patch source. See README.md in this directory.
"""Optional native UI beeps only while an EXP gauge visibly advances.

No additional allocation, audio bank, palette or persistent state. Fits in
the existing EXP renderer's unused code space; old builds stay reproducible.
"""
from build_mod import asm
import party6_exp_gauges as bars

STEP = bars.TICK + 0x100
CONTEXT = 0x02108760
PLAY = 0x0205EAB0
EFFECT = 1  # SE_SY001_pi, present in both native UI banks (100 and 101).
INTERVAL = 8
LAST_TICK = bars.STATE + 16


def image():
    original = bars.image()
    result = bytearray(original)
    tick = next(code for at, code in bars.compiled() if at == bars.TICK)
    assert len(tick) <= STEP - bars.TICK
    matches = [bars.TICK+i for i in range(0, len(tick), 4)
               if tick[i:i+4] == asm(f'bl {bars.ADVANCE}', bars.TICK+i)]
    assert len(matches) == 1
    at = matches[0]
    result[at-bars.BASE:at-bars.BASE+4] = asm(f'bl {STEP}', at)
    code = asm(f'''
        push {{r4-r8,lr}};
        mov r4,r0; ldr r5,[r4,#24];
        bl {bars.ADVANCE}; mov r6,r0;
        ldr r0,[r4,#24]; cmp r0,r5; bls done;
        ldr r7,={bars.STATE}; ldr r0,[r7,#4]; ldr r1,[r7,#16];
        sub r1,r0,r1; cmp r1,#{INTERVAL}; blo done;
        str r0,[r7,#16];
        ldr r0,={CONTEXT}; mov r1,#{EFFECT}; mov r2,#0; bl {PLAY};
      done:
        mov r0,r6; pop {{r4-r8,pc}}; .ltorg
    ''', STEP)
    assert len(code) <= bars.ADVANCE - STEP
    off = STEP-bars.BASE
    assert not any(result[off:off+len(code)])
    result[off:off+len(code)] = code
    # Native level thresholds and row advancement are strictly unchanged.
    assert result[bars.ADVANCE-bars.BASE:bars.ADVANCE-bars.BASE+0x200] == original[bars.ADVANCE-bars.BASE:bars.ADVANCE-bars.BASE+0x200]
    assert result[bars.TABLE-bars.BASE:] == original[bars.TABLE-bars.BASE:]
    return bytes(result)
