# Historical Water’s Edition patch source. See README.md in this directory.
"""Patty's paginated release menu and sparse-actor removal, single player.

Four visible rows remain within the native widget and icon buffers. A separate
six-byte list contains the permanent party; native story guests are excluded.
The existing page counter and horizontal navigation are reused in both locales.
"""
import json
from build_mod import ROOT,asm
from party6_order import SIDE

DATA=0x023dbf20  # six IDs, page byte, spare; independent of the save/load order
BASE=0x023da840
ENTRY=dict(build=BASE,pointer=BASE+0x80,count=BASE+0xa0,
           drawing_list=BASE+0xc0,drawing_count=BASE+0xe0,
           selected_index=BASE+0x100,selected_id=BASE+0x130,
           page_input=BASE+0x150,draw=BASE+0x220,
           remove_guard=BASE+0x2a0,remove_aux=BASE+0x2d0,
           remove_cache=BASE+0x2f0,clear_cache=BASE+0x310,
           compact=BASE+0x340,capacity_count=BASE+0x400)
meta=json.loads((ROOT/'analysis/rom_inventory.json').read_text())
raw={f'overlay{i}':((ROOT/f'analysis/overlay_{i:03}.bin').read_bytes(),
     next(o['ramAddress'] for o in meta['overlays'] if o['id']==i)) for i in (3,17)}

def original(module,a,n=4):
    d,b=raw[module];return d[a-b:a-b+n]

def compiled():
    out=[]
    def emit(name,code,limit):
        b=asm(code,ENTRY[name]);assert len(b)<=limit,(name,len(b),limit)
        out.append((ENTRY[name],b))
    emit('build',f'''
        push {{r4-r6,lr}}
        ldr r4,={DATA}
        mov r2,#0
        strb r2,[r4,#6]
        ldr r5,={SIDE}
        ldrb r2,[r5,#7]
        cmp r2,#1
        bne legacy
        ldrb r0,[r5,#6]
        mov r2,#0
      copy:
        cmp r2,r0
        bhs done
        ldrb r3,[r5,r2]
        strb r3,[r4,r2]
        add r2,r2,#1
        b copy
      legacy:
        mov r1,r4
        bl 0x020114a4
      done:
        pop {{r4-r6,pc}}
        .ltorg
    ''',0x80)
    emit('pointer',f'ldr r1,={DATA-0x400}; b 0x02162230; .ltorg',0x20)
    emit('count',f'''
        ldr r12,={SIDE}
        ldrb r2,[r12,#7]
        cmp r2,#1
        ldrbeq r0,[r12,#6]
        ldrbne r0,[r0,#0xf7c]
        bx lr
        .ltorg
    ''',0x20)
    emit('drawing_list',f'''
        ldr r2,={DATA}
        ldrb r1,[r2,#6]
        add r2,r2,r1,lsl #2
        b 0x021658b4
        .ltorg
    ''',0x20)
    emit('drawing_count',f'''
        ldrb r2,[r10,#0x4ad]
        sub r2,r2,r1,lsl #2
        b 0x021658c0
    ''',0x20)
    emit('selected_index',f'''
        sub r0,r2,r0
        ldr r12,={DATA}
        ldrb r12,[r12,#6]
        add r0,r0,r12,lsl #2
        b 0x02162d00
        .ltorg
    ''',0x30)
    emit('selected_id',f'''
        ldr r12,={DATA}
        ldrb r12,[r12,r0,asr #16]
        b 0x02162d14
        .ltorg
    ''',0x20)
    emit('page_input',f'''
        push {{r4-r6,lr}}
        mov r4,r0
        bl 0x02160794
        ldrb r0,[r4,#0x4ad]
        cmp r0,#4
        bls done
        ldr r1,[r4,#0x464]
        orr r1,r1,#1
        str r1,[r4,#0x464]
        ldr r0,[r4,#0x45c]
        tst r0,#0x30
        beq done
        ldr r5,={DATA}
        ldrb r0,[r5,#6]
        eor r0,r0,#1
        strb r0,[r5,#6]
        orr r1,r1,#0x1000000
        str r1,[r4,#0x464]
        mov r0,#0x55
        add r1,r4,#0x400
        strh r0,[r1,#0x8e]
        strh r0,[r1,#0x74]
        ldr r1,[r4,#0x324]
        strh r0,[r1,#0x36]
      done:
        pop {{r4-r6,pc}}
        .ltorg
    ''',0xd0)
    emit('draw',f'''
        push {{r4-r6,lr}}
        mov r4,r0
        bl 0x02165888
        ldrb r2,[r4,#0x4ad]
        cmp r2,#4
        bls done
        ldr r1,[r4,#0x464]
        orr r1,r1,#1
        str r1,[r4,#0x464]
        ldr r1,={DATA}
        ldrb r1,[r1,#6]
        ldr r0,[r4,#0x324]
        bl 0x0215f5e8
      done:
        pop {{r4-r6,pc}}
        .ltorg
    ''',0x80)
    emit('remove_guard','''
        cmp r5,#233
        cmpne r5,#234
        moveq r0,#1
        beq 0x02190288
        cmp r5,#3
        b 0x0219027c
    ''',0x30)
    emit('remove_aux','''
        cmp r5,#233
        cmpne r5,#234
        beq 0x02190338
        mov r0,r6
        b 0x02190308
    ''',0x20)
    emit('remove_cache','''
        cmp r5,#233
        cmpne r5,#234
        beq 0x021903b0
        add r0,r6,#0x35c
        b 0x0219039c
    ''',0x20)
    emit('clear_cache','''
        cmp r5,#233
        cmpne r5,#234
        beq 0x021b6e30
        mov r1,#0x30
        b 0x021b6e1c
    ''',0x30)
    # Compact in the previous full formation order. Never index a four-word
    # stack array by an actor's ordinal (which can now be four or five).
    emit('compact',f'''
        ldr r0,={SIDE}
        ldrb r1,[r0,#7]
        cmp r1,#1
        bne legacy
        push {{r4-r10,lr}}
        mov r4,r0
        ldrb r5,[r4,#6]
        mov r6,#0
        mov r7,#1
        bl 0x0200f398
        mov r8,r0
      loop:
        cmp r6,r5
        bhs done
        ldrb r1,[r4,r6]
        add r6,r6,#1
        cmp r1,#0
        beq loop
        mov r0,r8
        bl 0x0200ff68
        cmp r0,#0
        strbne r7,[r0,#0x2d2]
        addne r7,r7,#1
        b loop
      done:
        pop {{r4-r10,lr}}
        b 0x02190504
      legacy:
        bl 0x0200f398
        b 0x02190494
        .ltorg
    ''',0xc0)
    emit('capacity_count',f'''
        push {{r0,r2,r3,lr}}
        bl {ENTRY['count']}
        mov r1,r0
        pop {{r0,r2,r3,pc}}
    ''',0x20)
    out.append((DATA,b'\0'*8))
    return out

def patches():
    out=[]
    def put(module,a,s):out.append((module,a,asm(s,a),original(module,a)))
    for a,name,branch in (
        (0x02162228,'build','bl'),(0x0216222c,'pointer','b'),
        (0x02162298,'count','bl'),(0x021658ac,'drawing_list','b'),
        (0x021658bc,'drawing_count','b'),(0x02162cfc,'selected_index','b'),
        (0x02162d10,'selected_id','b'),(0x02162c8c,'page_input','bl'),
        (0x02162c4c,'draw','bl'),(0x02162ccc,'draw','bl'),
        (0x02165bf8,'count','bl'),(0x021660a4,'capacity_count','bl')):
        put('overlay3',a,f'{branch} {ENTRY[name]}')
    put('overlay3',0x02162d0c,'mov r0,r0')
    put('overlay3',0x0216595c,'ldrb r0,[r0,r9]')
    for a,name in ((0x02190278,'remove_guard'),(0x02190304,'remove_aux'),
                   (0x02190398,'remove_cache'),(0x02190490,'compact'),
                   (0x021b6e18,'clear_cache')):
        put('overlay17',a,f'b {ENTRY[name]}')
    return out
