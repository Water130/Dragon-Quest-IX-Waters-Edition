# Historical Water’s Edition patch source. See README.md in this directory.
"""Sparse physical IDs in the encounter's seven-bit participation mask.

No hook adds participants. The old unbounded four-short writer stays intact:
expanded callers must explicitly opt into the new bounded collector.
"""
from build_mod import asm
from party6_battle_records import BASE,ENTRY as RECORD_ENTRY,PHYSICAL

ENTRY=dict(has=BASE+0x200,add=BASE+0x280,remove=BASE+0x300,
           count=BASE+0x380,collect=BASE+0x400)
IDS=BASE+0x4c0


def compiled():
    out=[]
    def emit(name,source,maximum):
        code=asm(source,ENTRY[name]);assert len(code)<=maximum,(name,len(code))
        out.append((ENTRY[name],code))
    emit('has',f'''
        push {{r1,r3,r4,lr}}
        mov r4,r0
        mov r0,r1
        bl {RECORD_ENTRY['slot']}
        cmp r0,#0
        movlt r0,#0
        poplt {{r1,r3,r4,pc}}
        ldrb r2,[r4,#0x34]
        mov r3,#1
        and r0,r2,r3,lsl r0
        pop {{r1,r3,r4,pc}}
    ''',0x80)
    for name,op in [('add','orr'),('remove','bic')]:
        emit(name,f'''
            push {{r0,r1,r4,lr}}
            mov r4,r0
            mov r0,r1
            bl {RECORD_ENTRY['slot']}
            cmp r0,#0
            poplt {{r0,r1,r4,pc}}
            ldrb r2,[r4,#0x34]
            mov r3,#1
            {op} r2,r2,r3,lsl r0
            strb r2,[r4,#0x34]
            pop {{r0,r1,r4,pc}}
        ''',0x80)
    emit('count','''
        ldrb r1,[r0,#0x34]
        and r1,r1,#0x7f
        mov r0,#0
      loop:
        cmp r1,#0
        bxeq lr
        sub r2,r1,#1
        and r1,r1,r2
        add r0,r0,#1
        b loop
    ''',0x80)
    emit('collect',f'''
        push {{r4-r8,lr}}
        mov r4,r1
        mov r5,r2
        ldrb r6,[r0,#0x34]
        ldr r7,={IDS}
        mov r8,#0
        mov r0,#0
      loop:
        cmp r0,r5
        bhs done
        cmp r8,#7
        bhs done
        mov r3,#1
        tst r6,r3,lsl r8
        ldrbne r1,[r7,r8]
        movne r2,r0,lsl #1
        strhne r1,[r4,r2]
        addne r0,r0,#1
        add r8,r8,#1
        b loop
      done:
        pop {{r4-r8,pc}}
        .ltorg
    ''',0xc0)
    out.append((IDS,bytes(PHYSICAL)))
    return out


def patches():
    specs=[(0x020a35f0,'has','cmp r1,#4'),
           (0x020a35dc,'add','ldrb r3,[r0,#0x34]'),
           (0x020a368c,'remove','mov r2,#1'),
           (0x020a3608,'count','push {r4,r5,r6,lr}')]
    return [('arm9',a,asm(f'b {ENTRY[name]}',a),asm(old,a)) for a,name,old in specs]
