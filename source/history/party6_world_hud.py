# Historical Water’s Edition patch source. See README.md in this directory.
"""Owned exploration bar while overlay 0 occupies the field partition.

Reuses the approved native-font six-name renderer in a relocatable ROM file.
Release occurs on partition changes and before battle teardown. The existing
overlay-3 renderer remains in its own overlay. No native overlay is overwritten.
"""
import struct
from build_mod import asm
import party6_walk_hud as walk
import party6_field_hud_rom as hud
from party6_arm_linker import Linker,relocations,relocate

STATE=0x23dbfa0
PATH=STATE+32
LOAD=0x23daf08
DISPATCH=0x23dff08
FREE=0x23d6988
OVERLAY=0x23da530
PRE_BATTLE=OVERLAY+0x40
PRE_ALLOC=OVERLAY+0x80
RELOCATE=0x23dad90 # Shared checked resident relocator, installed by --battle.
ALLOCATION=0x2a00
HEADER=0x100
NOMINAL=0x23b0000
SLOTS={LOAD:248,DISPATCH:232,FREE:120,OVERLAY:64,PRE_BATTLE:64,PRE_ALLOC:80}

def compiled():
    out=[]
    def emit(at,source):
        code=asm(source+'; .ltorg',at);assert len(code)<=SLOTS[at],(hex(at),len(code))
        out.append((at,code))
    emit(FREE,f'''
      push {{r0-r4,lr}}; ldr r4,={STATE}; ldr r1,[r4]; cmp r1,#0; beq reset;
      ldr r0,=0x2114e20; bl 0x02012db4; mov r0,#0; str r0,[r4];
      ldr r0,[r4,#12]; add r0,r0,#1; str r0,[r4,#12];
      reset: mov r0,#0; str r0,[r4,#4]; pop {{r0-r4,pc}}
    ''')
    emit(OVERLAY,f'''
      push {{r2-r4,ip,lr}}; mrs r4,cpsr; push {{r4}};
      ldr r0,[r5]; cmp r0,#6; bhi done; bl {FREE};
      ldr r1,={hud.ACTIVE}; str r0,[r1];
      done: pop {{r4}}; msr cpsr_f,r4; pop {{r2-r4,ip,lr}};
      ldmib r5,{{r0,r1}}; b 0x020cd460
    ''')
    # Release before the native battle controller reserves its large block.
    # Releasing only at actor capture is too late: the bar splits that block.
    emit(PRE_BATTLE,f'''
      push {{r0-r4,ip,lr}}; mrs r4,cpsr; push {{r4}}; bl {FREE};
      ldr r0,={STATE}; mov r1,#1; str r1,[r0,#20];
      pop {{r4}}; msr cpsr_f,r4; pop {{r0-r4,ip,lr}};
      push {{r3-r5,lr}}; b 0x21b71dc
    ''')
    # Native overlay-17 jobs trim the sound cache before reserving their arena.
    # Release the optional bar first, so that trimming sees the actual space.
    # This includes the field menu, church, inn, shop and area changes.
    emit(PRE_ALLOC,f'''
      push {{r0-r4,ip,lr}}; mrs r4,cpsr; push {{r4}}; bl {FREE};
      pop {{r4}}; msr cpsr_f,r4; pop {{r0-r4,ip,lr}}; b 0x20a0cd4
    ''')
    emit(LOAD,f'''
      push {{r4-r8,lr}}; ldr r4,={STATE}; ldr r0,[r4]; cmp r0,#0; bne done;
      ldr r0,[r4,#4]; cmp r0,#0; movne r0,#0; bne done;
      mov r0,#1; str r0,[r4,#4];
      ldr r0,=0x2114e20; ldr r0,[r0,#4]; mov r1,#{ALLOCATION}; mvn r2,#3; bl 0x020af758;
      movs r5,r0; beq failed; str r5,[r4];
      ldr r0,={PATH}; mov r1,r5; add r2,r4,#24; bl 0x020750a8;
      cmp r0,r5; bne release; ldr r1,[r4,#24]; cmp r1,#{ALLOCATION}; bhi release;
      mov r0,r5; bl {RELOCATE}; cmp r0,#1; bne release;
      mov r0,r5; ldr r1,[r4,#24]; bl 0x020c8300;
      mov r0,#2; str r0,[r4,#4]; ldr r0,[r4,#8]; add r0,r0,#1; str r0,[r4,#8];
      mov r0,r5; b done;
      release: ldr r0,=0x2114e20; mov r1,r5; bl 0x02012db4;
      mov r0,#0; str r0,[r4];
      failed: ldr r0,[r4,#16]; add r0,r0,#1; str r0,[r4,#16]; mov r0,#0;
      done: pop {{r4-r8,pc}}
    ''')
    emit(DISPATCH,f'''
      push {{lr}}; bl {hud.EXTRAS_PRESENT}; pop {{lr}}; bne original;
      ldr r0,={STATE}; ldr r1,[r0,#20]; cmp r1,#0; bne skip;
      ldr r2,[r0]; ldr r1,=0x2027018; cmp lr,r1; beq dirty;
      cmp r2,#0; bne draw;
      push {{r3,r4,ip,lr}}; bl {LOAD}; mov r2,r0; pop {{r3,r4,ip,lr}};
      cmp r2,#0; beq original;
      draw: ldr r2,[r2,#16]; bx r2;
      dirty: cmp r2,#0; beq skip;
      add r2,r2,#{HEADER}; add r2,r2,#{walk.INIT-walk.BASE}; mov r0,#0; str r0,[r2];
      skip: msr cpsr_f,ip; pop {{r0-r2,ip}}; bx lr;
      original: ldr r2,=0x2027018; cmp lr,r2; beq upload;
      msr cpsr_f,ip; pop {{r0-r2,ip}}; push {{r3-r11,lr}}; b 0x2027114;
      upload: msr cpsr_f,ip; pop {{r0-r2,ip}}; b 0x20200d0
    ''')
    out.extend(((STATE,bytes(32)),(PATH,b'water/walk6.bin\0\0')))
    return out

def patches():
    from build_mod import ROOT
    import json
    at=0x21b71d8
    out=[('overlay17',at,asm(f'b {PRE_BATTLE}',at),asm('push {r3-r5,lr}',at))]
    meta=json.loads((ROOT/'analysis/rom_inventory.json').read_text())
    base=next(x['ramAddress'] for x in meta['overlays'] if x['id']==17)
    raw=(ROOT/'analysis/overlay_017.bin').read_bytes()
    for off in range(0,len(raw)-3,4):
        at=base+off;word=struct.unpack_from('<I',raw,off)[0]
        if word>>24!=0xeb:continue
        delta=word&0xffffff
        if delta&0x800000:delta-=0x1000000
        if at+8+4*delta==0x20a0cd4:
            old=raw[off:off+4];out.append(('overlay17',at,asm(f'bl {PRE_ALLOC}',at),old))
    assert any(at==0x21a56ac for _,at,_,_ in out)
    assert any(at==0x21b2d54 for _,at,_,_ in out)
    return out

def package(rom,arm):
    raw=walk.payload(rom,arm)
    pieces=sorted(walk.compiled(arm))
    def build(base):
        link=Linker(base);link.add(0x2900000,bytes(HEADER),offset=0,name='header')
        cursor=walk.BASE
        for at,blob in pieces:
            if cursor<at:
                link.add(cursor,raw[cursor-walk.BASE:at-walk.BASE],offset=HEADER+cursor-walk.BASE,name='data')
            link.add(at,blob,code=True,offset=HEADER+at-walk.BASE,name='walk code')
            cursor=at+len(blob)
        link.add(cursor,raw[cursor-walk.BASE:],offset=HEADER+cursor-walk.BASE,name='tail data')
        result=bytearray(link.link())
        result[:8]=b'P6BT0001'
        struct.pack_into('<3I',result,8,len(result),base,link.address(walk.DISPATCH))
        return bytes(result)
    first=build(NOMINAL);second=build(NOMINAL+0x1000)
    entries=relocations(first,second,0x1000)
    for delta in (-0x1200,0x10000):assert relocate(first,entries,delta)==build(NOMINAL+delta)
    result=bytearray(first)
    struct.pack_into('<3I',result,40,len(first),len(entries),len(first)+4*len(entries))
    result.extend(b''.join(struct.pack('<I',off|(kind<<30)) for off,kind in entries))
    assert len(result)<=ALLOCATION
    return bytes(result),dict(bytes=len(result),allocation=ALLOCATION,relocations=len(entries))
