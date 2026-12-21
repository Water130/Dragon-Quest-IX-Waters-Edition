# Historical Water’s Edition patch source. See README.md in this directory.
"""Bind the native allocation icon to the native window's grayscale bank.

Battle deliberately owns OBJ14/15 until all rewards finish. Overlay13's
allocation header uses original glyph indices, so its inherited OBJ15 is
incompatible with the coloured battle glyphs. Native palette locations differ
between battle and field, and between engines. Resolve an already-loaded bank
by all five opaque glyph colours, rather than guessing a bank or overwriting
shared palettes. If no compatible bank is present, preserve the native choice.
"""
from build_mod import asm
from party6_skill_detail import BASE
ENTRY=BASE+0x5c0
HOOK=0x02186e6c

def patches():
    code=asm('''push {r0,r2-r6,ip,lr}; mrs r6,cpsr;
        ldrb r2,[r0,#0x50]; cmp r2,#1; bhi done;
        ldr r3,=0x05000200; add r3,r3,r2,lsl#10; mov r4,#0;
      bank:
        ldrh r0,[r3,#2]; ldr r5,=0x18c6; cmp r0,r5; bne next;
        ldrh r0,[r3,#18]; ldr r5,=0x6318; cmp r0,r5; bne next;
        ldrh r0,[r3,#22]; cmp r0,#0; bne next;
        ldrh r0,[r3,#24]; ldr r5,=0x4631; cmp r0,r5; bne next;
        ldrh r0,[r3,#28]; ldr r5,=0x739c; cmp r0,r5; bne next;
        strb r4,[r1,#0x25]; b done;
      next:
        add r3,r3,#32; add r4,r4,#1; cmp r4,#16; blo bank;
      done:
        msr cpsr_f,r6; pop {r0,r2-r6,ip,lr}; b 0x0205ac50; .ltorg''',ENTRY)
    assert len(code)<=0x200
    return [(HOOK,asm(f'bl {ENTRY}',HOOK),asm('bl 0x0205ac50',HOOK)),
            (ENTRY,code,bytes(len(code)))]
