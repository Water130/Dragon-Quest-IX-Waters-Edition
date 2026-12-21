# Historical Water’s Edition patch source. See README.md in this directory.
"""Extend Patty's native join transaction, without replacing character creation.

Single-player candidate only. Party menus, release and persistence still need
their own expansion. Explicit module tags avoid overlapping overlay addresses.
"""
import json,struct
from build_mod import ROOT,asm
from party6_order import SIDE

BASE=0x023dfb00
ENTRY=dict(next_free=BASE,position=BASE+0x40,next_follower=BASE+0x80,
           capacity=BASE+0xa0,known_equipment=BASE+0x100)
CAPS=(0x021621a4,0x021628a4,0x0216322c,0x021632f0)
meta=json.loads((ROOT/'analysis/rom_inventory.json').read_text())
OVBASE=next(o['ramAddress'] for o in meta['overlays'] if o['id']==3)
raw=(ROOT/'analysis/overlay_003.bin').read_bytes()
arm=(ROOT/'analysis/arm9.bin').read_bytes()

def original(module,a,n=4):
    data,base=(raw,OVBASE) if module=='overlay3' else (arm,0x02000000)
    return data[a-base:a-base+n]

def compiled():
    result=[]
    def emit(name,code,limit):
        data=asm(code,ENTRY[name]);assert len(data)<=limit,(name,len(data))
        result.append((ENTRY[name],data))
    # Native free slots are considered first (3,2,1,0), then the two extras.
    emit('next_free','''
        cmp r9,#0
        moveq r9,#233
        beq done
        cmp r9,#233
        moveq r9,#234
        beq done
        cmp r9,#234
        mvneq r9,#0
        subne r9,r9,#1
      done:
        b 0x02166b18
    ''',0x40)
    # Extra physical IDs are never used as subscripts into the three-entry
    # native arrival table. The two rear positions extend the same room row.
    emit('position',f'''
        cmp r1,#233
        ldreq r1,={BASE+0x140}
        beq done
        cmp r1,#234
        ldreq r1,={BASE+0x14c}
        subne r2,r1,#1
        mlane r1,r2,r0,r3
      done:
        b 0x02166c28
        .ltorg
    ''',0x40)
    emit('next_follower','''
        cmp r9,#3
        moveq r9,#233
        addne r9,r9,#1
        b 0x02166cbc
    ''',0x20)
    # r0 already contains native count plus any pending guest. Replace only
    # the count component, retaining pending-member semantics and flags ABI.
    emit('capacity',f'''
        ldr r12,={SIDE}
        ldrb r2,[r12,#7]
        cmp r2,#1
        bne compare
        ldrb r2,[r12,#6]
        cmp r2,#4
        subhi r0,r0,#4
        addhi r0,r0,r2
      compare:
        cmp r0,#6
        bx lr
        .ltorg
    ''',0x60)
    # Native equipment discovery has no per-slot array after its range guard.
    # Accept only the two new IDs, leaving every other invalid ID rejected.
    emit('known_equipment','''
        cmp r4,#233
        cmpne r4,#234
        moveq r0,#1
        beq accepted
        cmp r4,#3
        b 0x0206e44c
      accepted:
        b 0x0206e458
    ''',0x40)
    result.append((BASE+0x140,struct.pack('<6i',-10895,409,-6500,-4505,409,-6500)))
    return result

def patches():
    result=[]
    def put(module,a,new):result.append((module,a,asm(new,a),original(module,a)))
    for a,name in ((0x02166b14,'next_free'),(0x02166c20,'position'),
                   (0x02166cb8,'next_follower')):
        put('overlay3',a,f'b {ENTRY[name]}')
    put('overlay3',0x02166cbc,'cmp r9,#235')
    # Only loads belonging to this selected-member join transaction are
    # unsigned. The sentinel -1 semantics elsewhere in Patty remain intact.
    for a,reg,base,condition in (
        (0x02166b80,'r1','r0',''),(0x02166ba4,'r2','r0',''),
        (0x02166bd0,'r1','r1',''),(0x02166be8,'r1','r1',''),
        (0x02166c14,'r1','r0',''),(0x02166c40,'r1','r1',''),
        (0x02166c9c,'r1','r1','ne'),(0x02166e5c,'r1','r1',''),
        (0x02166e68,'r1','r0','')):
        assert original('overlay3',a)==asm(f'ldrsb{condition} {reg},[{base},#0xa2]',a)
        put('overlay3',a,f'ldrb{condition} {reg},[{base},#0xa2]')
    for a in CAPS:
        assert original('overlay3',a)==asm('cmp r0,#4',a)
        put('overlay3',a,f'bl {ENTRY["capacity"]}')
    # The first two branches tested equality; a full or overfull party must
    # both refuse another join. The other two already use >= comparisons.
    put('overlay3',0x021621a8,'blt 0x021621c4')
    put('overlay3',0x021628a8,'blt 0x021628e8')
    put('arm9',0x0206e448,f'b {ENTRY["known_equipment"]}')
    return result
