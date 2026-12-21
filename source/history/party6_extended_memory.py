# Historical Water’s Edition patch source. See README.md in this directory.
"""Native 3 MiB EXP heap for scene allocations on a detected 8 MiB DS.

No enlarged root heap crossing resident code. Ordinary 4 MiB mode keeps v7.
The probe uses one verified unused resident word and its upper mirror;
both values are restored before any allocator call. All frees through the
native SDK allocator dispatcher retain their original owner unless a root
allocation lies inside this dedicated heap.
"""
from build_mod import asm
ENTRY=0x23dfd00
FREE=0x23dc280
PROBE=0x23dc2fc
NAME=0x23dfe00
ALLOC=0x2400000
HEAP=0x2401000
END=0x2700000
ROOT_ALLOC=0x2114e20

def compiled():
    code=asm(f'''
        push {{r0-r4,lr}}
        ldr r4,={PROBE}
        ldr r1,[r4]
        mvn r1,r1
        add r2,r4,#0x400000
        ldr r3,[r2]
        str r1,[r2]
        ldr r0,[r4]
        str r3,[r2]
        cmp r0,r1
        beq fallback
        ldr r4,={ALLOC}
        ldr r0,[r4,#16]
        cmp r0,#8
        beq ready
        ldr r0,={HEAP}
        ldr r1,={END-HEAP}
        mov r2,#0
        bl 0x020af714
        mov r1,r0
        mov r0,r4
        mov r2,#4
        bl 0x020afea4
        mov r0,#8
        str r0,[r4,#16]
      ready:
        pop {{r0-r4,lr}}
        ldr r0,={ALLOC}
        b 0x02155088
      fallback:
        pop {{r0-r4,lr}}
        ldr r12,=0x40400
        cmp r7,r12
        bne original
        push {{r4,lr}}
        add r0,r10,#0x3e
        ldr r1,={NAME}
        mov r2,#12
        bl 0x02001aec
        cmp r0,#0
        bne restore
        ldr r7,=0x20400
        mov r0,r7
        bl 0x020a0cd4
      restore:
        pop {{r4,lr}}
      original:
        ldr r0,={ROOT_ALLOC}
        b 0x02155088
        .ltorg
    ''',ENTRY)
    assert len(code)<=0x100,len(code)
    free=asm(f'''
        ldr r12,={ROOT_ALLOC}
        cmp r0,r12
        bne original
        ldr r12,={HEAP}
        cmp r1,r12
        blo original
        cmp r1,#{END}
        ldrlo r0,={ALLOC}
      original:
        push {{r3,lr}}
        b 0x020afe94
        .ltorg
    ''',FREE)
    assert len(free)<=PROBE-FREE
    return [(ENTRY,code),(FREE,free)]
