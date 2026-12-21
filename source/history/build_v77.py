# Historical Water’s Edition patch source. See README.md in this directory.
"""DQIX v77: isolate quest and HUD palettes, preserve native battle ailments."""
from build_v72 import (ROOT,TARGET,original,ORIGINAL_SHA,Reader,pack32,stream,STAGE,
                       worker,safe_dir,stats,sha,read,write,U,MARK,fetch,asm)
from pathlib import Path
import os,struct
V76='4ed2230e89919f6d28ad1db43ddf571ea77520e63139bcc5e4c0955682bbbaa9'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v76.nds'
SRC=TARGET if sha(TARGET)==V76 else PREV
OUT=safe_dir(STAGE/'v77')
QA77=safe_dir(STAGE/'qa'/'hud77')
REPORT=ROOT/'build/party6/v77_release'
CANDIDATE=OUT/TARGET.name
MAP=0x2780000
FIELD=0x216e3c0
RAISED=0x27a9400
SYNC=0x23d18e0
NOTE=0x1d80
def note_code(base):
    # Minstrel uses indices 1,9,10,11 only. The fifth minimap dot occupies
    # indices 2 and 3 of bank 11. Never write those, even transiently.
    # No extra persistent allocation. Tail-call the normal HUD palette sync.
    b=asm(f"""
        push {{r0-r2,lr}}
        ldr r0,={base+0x5a80}
        ldr r1,=0x05000760
        ldrh r2,[r0,#2]
        strh r2,[r1,#2]
        ldrh r2,[r0,#18]
        strh r2,[r1,#18]
        ldr r2,[r0,#20]
        str r2,[r1,#20]
        pop {{r0-r2,lr}}
        b {SYNC}
        .ltorg
    """,base+NOTE)
    assert NOTE+len(b)<0x1fc0
    return b

def spans(r):
    info=struct.unpack('<8I',fetch(r.f,U(r.head,0x50)+64,32))
    lo,hi=r.spans[info[6]]
    assert info[0]==2 and info[1]==0x21536e0 and hi-lo==info[2]==info[7]
    m,end=r.spans[r.fs.idOf(MARK)]
    assert end-m==0x30000 and FIELD+0x6000<=info[1]+hi-lo
    return {MAP:m,FIELD:lo+FIELD-info[1],RAISED:m+RAISED-MAP}

def battle_changes(z):
    # Banks 14/15 must remain native for both kinds of poison. The battle
    # numbers use 0/4/5/6. Move the two job banks and their backup/restore
    # together, preserving the original native status descriptors 21..31.
    assert z[:8]==b'P6BT0001' and len(z)==U(z,48)
    base=U(z,12)
    out=bytearray(z)
    def replace(pos,old,new):
        assert len(new)==len(old) and z[pos:pos+len(old)]==old
        out[pos:pos+len(new)]=new
    assert z.count(pack32(0x50007c0))==3
    for j in range(0,U(z,8),4):
        if U(z,j)==0x50007c0:
            replace(j,pack32(0x50007c0),pack32(0x5000620))
    table=U(z,20)-base
    def locate(site):
        slots=[i for i in range(table+4,table+4+16*U(z,table),16) if U(z,i+4)==site]
        i,=slots
        off=site+8+((U(z,i+12)&0xffffff)<<2)-base
        assert 0x100<=off<U(z,8)
        return off
    job=locate(0x2181358)
    for off,cond,old,new in [(16,'',15,2),(40,'eq',14,1)]:
        at=base+job+off
        replace(job+off,asm(f'mov{cond} r2,#{old}',at),asm(f'mov{cond} r2,#{new}',at))
    # Two adjacent 17-instruction stubs. Preserve both relocation slots.
    # r5 is the native status anchor, 36 selected, 40 inactive. The level
    # label belongs to the static background. Keep its normal number and
    # substitute just the job glyph using the game's own status priority.
    pos=locate(0x2174388)
    assert locate(0x21743cc)==pos+68
    rel=[U(z,j)&0x3fffffff for j in range(U(z,40),U(z,40)+U(z,44)*4,4)]
    assert sorted(j-pos for j in rel if pos<=j<pos+136)==[64,132]
    for i,site in enumerate([0x2174388,0x21743cc]):
        off=pos+i*68+64
        assert z[off:off+4]==asm(f'b {site+4}',base+off)
    code=asm("""
        push {r0-r3,ip,lr}
        bl anchor
        str r1,[sp,#4]
        pop {r0-r3,ip,lr}
        b exit_first
      anchor:
        and r1,r6,#255
        cmp r1,#206
        moveq r1,#6
        cmp r1,#233
        subhs r1,r1,#229
        add r1,r1,#68
        cmp r5,#32
        bxlo lr
        mov r0,r7
        b draw_level
      draw_addr:
        .word 0x021811f4
      exit_first:
        b 0x217438c
        push {r0-r3,ip,lr}
        bl anchor
        str r1,[sp]
        cmp r1,#0
        pop {r0-r3,ip,lr}
        b exit_second
      draw_level:
        push {r1,lr}
        mov r1,r6
        mov r2,#44
        mov r3,r4
        cmp r5,#36
        moveq r5,#18
        movne r5,#26
        ldr ip,draw_addr
        blx ip
        pop {r1,pc}
      exit_second:
        b 0x21743d0
    """,base+pos)
    assert len(code)==136
    for off in (64,132):assert code[off:off+4]==z[pos+off:pos+off+4]
    out[pos:pos+136]=code
    assert out[U(z,40):]==z[U(z,40):] and len(out)==len(z)
    return bytes(out)

def edits(src):
    assert sha(src)==V76
    rows=[]
    with src.open('rb') as f:
        r=Reader(f)
        addr=spans(r)
        for n in range(1,7):
            for lang in ('fr','en'):
                key=f'water/btl{n}_{lang}.bin'
                old=r.getFileByName(key)
                rows.append((r.spans[r.fs.idOf(key)][0],old,battle_changes(old),key))
        def put(base,offset,old,new,desc):
            pos=addr[base]+offset
            assert len(old)==len(new) and old!=new
            assert fetch(f,pos,len(old))==old,(hex(base+offset),desc)
            rows.append((pos,old,new,desc))
        def ins(base,offset,old,new,desc):
            put(base,offset,asm(old,base+offset),asm(new,base+offset),desc)
        # 0x3700..0x3d7f holds 13 vocation icons, including Ranger, Sage
        # and Luminary in the last three blocks. 4 marker tilesets fit
        # exactly inside the remaining aligned 0x3e00..0x3fff window.
        put(MAP,0xcb0,pack32(0x6603c00),pack32(0x6603e00),'quest OBJ tiles')
        put(MAP,0xcb8,pack32(0x50007a0),pack32(0x50007c0),'quest palette')
        ins(MAP,0xa98,'mov r0,#13','mov r0,#14','quest descriptors')
        for i in range(4):
            put(MAP,0x4204+8*i,pack32(0x8080d1e0+4*i),
                pack32(0x8080e1f0+4*i),'quest OAM '+str(i))
        for base in (FIELD,RAISED):
            note=fetch(f,addr[base]+0x5400+128*6,128)
            assert set(x for v in note for x in (v>>4,v&15))=={0,1,9,10,11}
            # Guard and upload only bank 15. Bank 14 is owned by quest markers.
            for off in (0x1d4c,0x1d64):
                put(base,off,pack32(0x50007c0),pack32(0x50007e0),'icon destination')
            for off in (0x1d50,0x1d60):
                put(base,off,pack32(base+0x5a80),pack32(base+0x5aa0),'icon source')
            ins(base,0x1cf0,'mov r2,#32','mov r2,#16','one icon palette')
            ins(base,0x138,'orreq r3,r3,#0xe000','orreq r3,r3,#0xb000','Minstrel OAM')
            ins(base,0x144,'moveq r3,#14','moveq r3,#11','Minstrel descriptor')
            code=note_code(base)
            put(base,NOTE,bytes(len(code)),code,'private note colors')
            ins(base,0x1d2c,f'bl {SYNC}',f'bl {base+NOTE}','sync note and cards')
    return sorted(rows)
def plan(src):
    return [(pos,len(old),new) for pos,old,new,_ in edits(src)]
