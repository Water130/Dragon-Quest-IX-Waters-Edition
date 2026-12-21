# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v76. Thief agility, Ranger strength and a vocation bonus for Half-Inch."""
from build_v72 import (ROOT,TARGET,original,ORIGINAL_SHA,LEVELS,Reader,pack32,stream,
    STAGE,worker,safe_dir,stats,sha,read,write,U)
from pathlib import Path
import os,struct
from build_v73 import levels
from build_v61 import parts,OLD
from build_v69 import fetch
from build_v70 import HELP,est
from build_mod import asm
import party6_endgame_balance as eb
V75='f19f75a35f663ab899e4be286dc83a3778c7a022e4248bcca4653275aa550f26'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v75.nds'
SRC=TARGET if sha(TARGET)==V75 else PREV
OUT=safe_dir(STAGE/'v76')
QA76=safe_dir(STAGE/'qa'/'growth76')
REPORT=ROOT/'build/party6/v76_release'
CANDIDATE=OUT/TARGET.name
# (Native job ID, level table column, prior value at 99, new value at 99).
CURVES=[(5,3,410,470),(12,1,305,340)]
HELP_TEXT={
    'fr':('Permet parfois de voler un objet <`a> la cible.','Tente un vol. Chances <x>1<,>25 en Voleur.'),
    'en':('Sometimes steals an item from the target.','Tries to steal. Chance <x>1.25 as Thief.'),
}
# v61 reduced the lookup to 58 halfwords. Use only its 92 bytes of inert
# padding in the resident battle section. The following dispatcher is live.
SLOT=eb.MP_TABLE+58*2
SITE=0x021DFBCC
def bonus():
    # r9 = final percent after interpolation and accessory, for either roll.
    # This is an interior branch. The caller has already checked actor/live,
    # saved LR, and set sp+0x28 to 100.0. Positive float bits sort as integers.
    # Preserve the original index, draw count, callee-saved registers and SP.
    code=asm(f"""
        ldr r0,[sp,#12]
        cmp r0,#3
        bls player
        cmp r0,#233
        cmpne r0,#234
        bne resume
      player:
        ldr r0,[sp,#0x20]
        ldr r0,[r0,#0x150]
        ldr r0,[r0,#0x950]
        cmp r0,#5
        bne resume
        mov r0,r9
        ldr r1,=0x3fa00000
        bl 0x0200c7d4
        ldr r1,[sp,#0x28]
        cmp r0,r1
        movls r9,r0
        movhi r9,r1
      resume:
        add r0,sp,#0x40
        b {SITE+4}
        .ltorg
    """,SLOT)
    assert SLOT==0x023d4ef4 and SLOT+len(code)<=eb.MP_DISPATCH
    return code

def theft_edits(src):
    off,arm,img,_=parts(src)
    sec=next(s for s in img.sections if s.ramAddress<=SLOT< s.ramAddress+len(s.data))
    assert arm.count(sec.data)==1
    bias=off+arm.index(sec.data)-sec.ramAddress
    def resident(a,n):
        return arm[bias+a-off:bias+a-off+n]
    npc={a:v[0] for a,v in eb.MP_CHANGES.items()}
    for a,c in OLD.items():
        if c:npc.setdefault(a,c)
    table=b''.join(struct.pack('<H',(a<<6)|c) for a,c in sorted(npc.items()))
    assert len(table)==116 and resident(eb.MP_TABLE,116)==table
    assert resident(0x23d4c64,4)==asm('mov r6,#58',0x23d4c64)
    assert resident(SLOT,92)==bytes(92)
    code=bonus()
    result=[(bias+SLOT,len(code),code)]
    with src.open('rb') as f:
        r=Reader(f)
        oid,base,size,_,_,_,fid,flags=struct.unpack('<8I',fetch(f,U(r.head,0x50)+24*32,32))
        x,y=r.spans[fid]
        assert oid==24 and base==0x21d8a40 and flags>>24==0 and size==y-x
        pos=x+SITE-base
        assert fetch(f,pos,16)==asm('add r0,sp,#0x40; ldr r0,[r0,r8,lsl #2]; mov r1,r9; bl 0x0200c088',SITE)
        result.append((pos,4,asm(f'b {SLOT}',SITE)))
        gp=r.getFileByName(HELP)
        start=r.spans[r.fs.idOf(HELP)][0]
        members=dict(est.archive(gp)[1])
        for lang,(before,after) in HELP_TEXT.items():
            raw=members['actexp_'+lang+'.nat']
            assert est.nat(raw)['165']==before and gp.count(raw)==1
            prev=before.encode()+b'\0'
            new=after.encode()+b'\0'
            assert len(new)<=len(prev) and raw.count(prev)==1
            result.append((start+gp.index(raw)+raw.index(prev),len(prev),new.ljust(len(prev),b'\0')))
    return result

def plan(src):
    assert sha(src)==V75
    edits=theft_edits(src)
    with src.open('rb') as f:
        r=Reader(f)
        for id,col,end,target in CURVES:
            start=r.spans[r.fs.idOf(LEVELS[id-1])][0]
            raw,rows=levels(r,id)
            first=rows[0]['values'][col]
            assert rows[-1]['values'][col]==end and first<min(end,target)
            span=end-first
            for row in rows:
                old=row['values'][col]
                pos=((row['offset']+9)&~3)+4*col
                assert U(raw,pos)==old
                value=first+((old-first)*(target-first)+span//2)//span
                if old!=value:edits.append((start+pos,4,pack32(value)))
    return sorted(edits)
