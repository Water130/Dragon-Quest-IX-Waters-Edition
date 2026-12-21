# Historical Water’s Edition patch source. See README.md in this directory.
"""Seven-slot field-return positions and per-ally action work.

Replace every identified direct access to C+5910 and C+5728. Physical IDs
remain sparse; they must never be multiplied directly into a native array.
This module does not change encounter membership or loop bounds.
"""
from build_mod import asm
from party6_battle_records import BASE,ENTRY as RECORD_ENTRY

POSITIONS=BASE+0xe20
WORK=BASE+0xea0
ENTRY=dict(position=BASE+0x500,work=BASE+0x540,base0=BASE+0x580,
           base1=BASE+0x5a0,reset_work=BASE+0x5c0,guest_work=BASE+0x600,
           lookup=BASE+0x620,work10=BASE+0x640)
WRAPPERS={
    'p5':('r5','r0',False), 'a5':('r5','r0',True),
    'p8_1':('r8','r1',False), 'a8':('r8','r0',True),
    'p7':('r7','r0',False), 'a7':('r7','r0',True),
    'a8_1':('r8','r1',True),
}
ENTRY.update({name:BASE+0x680+i*0x40 for i,name in enumerate(WRAPPERS)})


def compiled():
    out=[]
    def emit(name,source,maximum):
        code=asm(source,ENTRY[name]);assert len(code)<=maximum,(name,len(code))
        out.append((ENTRY[name],code))
    for name,base,stride in [('position',POSITIONS,16),('work',WORK,12)]:
        math='add r0,r1,r0,lsl #4' if stride==16 else 'add r0,r0,r0,lsl #1; add r0,r1,r0,lsl #2'
        emit(name,f'''
            push {{r1,lr}}
            bl {RECORD_ENTRY['slot']}
            cmp r0,#0
            movlt r0,#0
            poplt {{r1,pc}}
            ldr r1,={base}
            {math}
            pop {{r1,pc}}
            .ltorg
        ''',0x40)
    emit('base0',f'ldr r0,={POSITIONS}; bx lr; .ltorg',0x20)
    emit('base1',f'ldr r1,={POSITIONS}; bx lr; .ltorg',0x20)
    emit('reset_work',f'''
        ldr r0,={WORK}
        mov r1,#0
        mov r2,#84
        b 0x021601c0
        .ltorg
    ''',0x40)
    emit('guest_work',f'ldr r1,={WORK+12}; bx lr; .ltorg',0x20)
    emit('lookup',f'mov r0,r1; b {ENTRY["position"]}',0x20)
    emit('work10',f'''
        push {{r0,lr}}
        mov r0,r10
        bl {ENTRY['work']}
        mov r1,r0
        pop {{r0,pc}}
    ''',0x40)
    for name,(src,dst,angle) in WRAPPERS.items():
        preserve='r0' if dst=='r1' else 'r1'
        emit(name,f'''
            push {{{preserve},lr}}
            mov r0,{src}
            bl {ENTRY['position']}
            {'sub r0,r0,#16' if angle else ''}
            {'mov r1,r0' if dst=='r1' else ''}
            pop {{{preserve},pc}}
        ''',0x40)
    out.extend([(POSITIONS,bytes(7*16)),(WORK,bytes(7*12))])
    return out


def patches():
    hooks=[
        (0x021601b0,'reset_work','add r0,r10,#0x328','b'),
        (0x0216448c,'base0','add r0,r4,#0x910','bl'),
        (0x02164508,'p5','add r0,r0,r5,lsl #4','bl'),
        (0x02164514,'a5','add r0,r4,r5,lsl #4','bl'),
        (0x021645ac,'a5','add r0,r4,r5,lsl #4','bl'),
        (0x021647d0,'base1','add r1,r4,#0x910','bl'),
        (0x021647d8,'p8_1','add r1,r1,r8,lsl #4','bl'),
        (0x021647e0,'a8','add r0,r4,r8,lsl #4','bl'),
        (0x02164ae4,'work10','mla r1,r10,r5,r8','bl'),
        (0x02166f40,'guest_work','add r1,r9,#0x334','bl'),
        (0x021677d8,'lookup','cmp r1,#0','b'),
        (0x02168bd8,'base0','add r0,r10,#0x910','bl'),
        (0x02168be4,'p7','add r0,r0,r7,lsl #4','bl'),
        (0x02168bec,'a7','add r0,r10,r7,lsl #4','bl'),
        (0x02168d3c,'p8_1','add r1,r1,r8,lsl #4','bl'),
        (0x02168d44,'a8_1','add r1,r10,r8,lsl #4','bl'),
    ]
    nops=[(0x02164490,'add r0,r0,#0x5000'),
          (0x0216451c,'add r0,r0,#0x5900'),
          (0x021645b4,'add r0,r0,#0x5900'),
          (0x021647d4,'add r1,r1,#0x5000'),
          (0x021647e4,'add r0,r0,#0x5900'),
          (0x02166f48,'add r1,r1,#0x5400'),
          (0x02168bdc,'add r0,r0,#0x5000'),
          (0x02168bf0,'add r0,r0,#0x5900'),
          (0x02168d48,'add r1,r1,#0x5900')]
    specs=[(a,f'{branch} {ENTRY[name]}',old) for a,name,old,branch in hooks]
    specs += [(a,'nop',old) for a,old in nops]
    return [('overlay0',a,asm(new,a),asm(old,a)) for a,new,old in specs]
