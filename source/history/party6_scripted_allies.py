# Historical Water’s Edition patch source. See README.md in this directory.
"""Keep temporary native allies in scripted reduced-party encounters.

Patty's permanent order is not the encounter's complete identity list: the
opening creates Aquila as actor 1. Add missing native IDs to the candidates;
the unchanged native request mask, existence and status filters still decide
who participates. The union is exactly the seven supported physical IDs.
"""
from build_mod import asm
from party6_battle_list import ENTRY
from party6_order import SIDE
def compiled():
    at=ENTRY['order']
    code=asm(f'''
        push {{r2-r5,lr}}
        ldr r4,={SIDE}
        ldrh r2,[r4,#6]
        sub r2,r2,#0x100
        cmp r2,#6
        bhi native
        mov r0,#0
        mov r5,#0
        mov r12,#1
      permanent:
        cmp r0,r2
        bhs missing
        ldrb r3,[r4,r0]
        strb r3,[r1,r0]
        cmp r3,#4
        orrlo r5,r5,r12,lsl r3
        add r0,r0,#1
        b permanent
      missing:
        mov r2,#0
      loop:
        tst r5,r12,lsl r2
        strbeq r2,[r1,r0]
        addeq r0,r0,#1
        add r2,r2,#1
        cmp r2,#4
        blo loop
        mov r3,#206
        strb r3,[r1,r0]
        add r0,r0,#1
        pop {{r2-r5,pc}}
      native:
        pop {{r2-r5,lr}}
        b 0x020114fc
        .ltorg
    ''',at)
    assert len(code)<=0x80,len(code)
    return [(at,code)]
