# Historical Water’s Edition patch source. See README.md in this directory.
"""Respect native cloned descriptors' palette cursor boundaries.

207DFD8 clones a parent's CURRENT cursors (+60/+64) into the child's
INITIAL cursors (+58/+5C), but copies the whole reservation (+68/+6C).
Resetting a child must not free palettes above its initial upper cursor:
those belong to the parent (e.g. villagers while Martial joins).
"""
from build_mod import asm
from party6_palette_pool import RELEASE,MODE,FREE_RANGE

def compiled():
    code=asm(f'''
        push {{r0-r4,lr}}
        mov r4,r0
        bl {MODE}
        cmp r0,#8
        bne done
        ldr r0,[r4,#0x68]
        mov r0,r0,lsl #16
        mov r0,r0,lsr #13
        ldr r1,[r4,#0x6c]
        add r1,r0,r1
        ldr r2,[r4,#0x58]
        cmp r0,r2
        movlo r0,r2
        ldr r2,[r4,#0x5c]
        cmp r1,r2
        movhi r1,r2
        cmp r1,r0
        bls done
        sub r1,r1,r0
        bl {FREE_RANGE}
      done:
        pop {{r0-r4,lr}}
        push {{r3-r5,lr}}
        b 0x0207df64
        .ltorg
    ''',RELEASE)
    assert len(code)<=0x100
    return RELEASE,code
