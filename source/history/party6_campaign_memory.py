# Historical Water’s Edition patch source. See README.md in this directory.
"""Share the detected extended native heap with the two extra model arenas.

Both model-allocation call sites are private mod code. Native actor heaps,
scene sizes and root-heap bounds remain unchanged. The v8 free dispatcher
already returns these high pointers to their actual owner.
"""
from build_mod import asm
from party6_extended_memory import ENTRY,FREE,PROBE,NAME,ALLOC,HEAP,END,ROOT_ALLOC
GET=ENTRY+0x7c
MODEL_ALLOC=FREE+0x40
MODEL_CALLS=(0x23dc0e0,0x23dc0f8)

def compiled():
    entry=asm(f'''
        push {{r1,lr}}
        bl {GET}
        ldr r1,={ROOT_ALLOC}
        cmp r0,r1
        pop {{r1,lr}}
        bne 0x02155088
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
    get=asm(f'''
        push {{r1-r4,r12,lr}}
        ldr r4,={PROBE}
        ldr r1,[r4]
        mvn r1,r1
        add r2,r4,#0x400000
        ldr r3,[r2]
        str r1,[r2]
        ldr r0,[r4]
        str r3,[r2]
        cmp r0,r1
        ldreq r0,={ROOT_ALLOC}
        popeq {{r1-r4,r12,pc}}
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
        mov r0,r4
        pop {{r1-r4,r12,pc}}
        .ltorg
    ''',GET)
    model=asm(f'''
        push {{r1,lr}}
        bl {GET}
        pop {{r1,lr}}
        b 0x02012d98
    ''',MODEL_ALLOC)
    assert len(entry)<=GET-ENTRY,(len(entry),GET-ENTRY)
    assert len(get)<=NAME-GET,(len(get),NAME-GET)
    assert MODEL_ALLOC+len(model)<=PROBE
    return [(ENTRY,entry+bytes(GET-ENTRY-len(entry))+get),
            (MODEL_ALLOC,model),*[(at,asm(f'bl {MODEL_ALLOC}',at)) for at in MODEL_CALLS]]
