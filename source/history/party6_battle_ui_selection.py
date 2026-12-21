# Historical Water’s Edition patch source. See README.md in this directory.
"""Independent seven-record scan order for next/previous command selection.

Experimental and NOT part of the ROM builder. The diagnostic installs an
explicit full record permutation. This does not publish six controlled IDs,
change visible pages, or enable battle execution.
"""
from build_mod import asm
from party6_battle_ui_storage import RECORDS, STRIDE

BASE=0x023d6b00
SIZE=0x200
ORDER_OFFSET=0x180

def compiled(base=BASE):
    out=[]
    # Native next/previous scans use compact record indices. Actor access must
    # subsequently use each record's physical identity, never that index.
    for i,(at,register) in enumerate(((0x0217f6d0,'r5'),(0x0217f7f0,'r5'))):
        code=asm(f'ldr {register},={base+ORDER_OFFSET}; b {at+4}; .ltorg',base+i*0x20)
        out.append((base+i*0x20,code))
    out.append((base+0x40,asm('''
        cmp r1,#4
        movlo r0,#1
        blo done
        cmp r1,#233
        cmpne r1,#234
        moveq r0,#1
        movne r0,#0
      done:
        b 0x0217f650
    ''',base+0x40)))
    # Active selection lookup must work even when its card is on another page.
    out.append((base+0x80,asm('''
        push {r1,lr}
        ldr r1,[r0,#0x17c]
        bl 0x02161318
        pop {r1,pc}
    ''',base+0x80)))
    # Six-row renderer owns geometry; active state must cover all seven stable
    # records, independently of the legacy four-entry display projection.
    out.append((base+0xa0,asm(f'''
        push {{r4,r5,lr}}
        ldr r3,={RECORDS}
        ldr r2,={STRIDE}
        ldr r5,[r0,#0x17c]
        mov r4,#7
      row:
        ldr r1,[r3,#0x4c]
        cmp r1,#0
        ldrb r0,[r3,#0x24]
        bic r0,r0,#4
        blt inactive
        cmp r1,r5
        bne inactive
        ldrb r1,[r3,#0x18]
        cmp r1,#8
        bhs inactive
        add r1,r3,r1
        ldrsb r1,[r1,#0x10]
        cmp r1,#100
        orrlt r0,r0,#4
      inactive:
        strb r0,[r3,#0x24]
        add r3,r3,r2
        subs r4,r4,#1
        bne row
        pop {{r4,r5,pc}}
        .ltorg
    ''',base+0xa0)))
    assert base+0xa0+len(out[-1][1])<=base+0x140
    for off,at,dst,index in ((0x140,0x021809bc,'r1','lr'),(0x160,0x02180a88,'r0','r8')):
        out.append((base+off,asm(f'''
            ldr {dst},={base+ORDER_OFFSET-0x6c}
            add {dst},{dst},{index}
            b {at+4}
            .ltorg
        ''',base+off)))
    out.append((base+ORDER_OFFSET,bytes([0,3,2,1,4,5,6])))
    return out

def patches(base=BASE):
    specs=[
        (0x0217f6d0,f'b {base}','add r5,r4,#0x6c'),
        (0x0217f7f0,f'b {base+0x20}','add r5,r10,#0x6c'),
        (0x0217f778,'cmp r8,#7','cmp r8,#4'),
        (0x0217f8ac,'cmp r9,#7','cmp r9,#4'),
        (0x0217f740,'ldr r1,[r7,#0x4c]','ldrsb r1,[r5,r8]'),
        (0x0217f868,'ldr r1,[r8,#0x4c]','ldrsb r1,[r5,r9]'),
        (0x0217f640,f'b {base+0x40}','cmp r1,#3'),
        (0x0217f8c0,f'b {base+0x80}','push {r4,lr}'),
        (0x02175258,f'b {base+0xa0}','push {r3-r7,lr}'),
        (0x021809bc,f'b {base+0x140}','add r1,r5,lr'),
        (0x02180a54,'cmp lr,#7','cmp lr,#4'),
        (0x02180a88,f'b {base+0x160}','add r0,r9,r8'),
        (0x02180ad8,'cmp r8,#7','cmp r8,#4'),
    ]
    return [('overlay0',a,asm(new,a),asm(old,a)) for a,new,old in specs]
