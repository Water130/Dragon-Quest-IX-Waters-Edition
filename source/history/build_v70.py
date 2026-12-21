# Historical Water’s Edition patch source. See README.md in this directory.
"""v70: use battle Charm for Minstrel and Luminary offensive abilities."""
from v57_stage import worker, STAGE, safe_dir, stats
from install_party6 import TARGET, ROOT, sha, read, write
from build_v69 import Reader, fetch, U
from build_v61 import parts, stream
from build_mod import asm
import extract_skill_text as est
import party6_endgame_balance as eb
import struct, os, hashlib

V69='898dce4bed0e4cd6739eff3f69150cd00ea6f1a7492b32d497bc64489072063b'
OUT=safe_dir(STAGE/'v70')
CANDIDATE=OUT/TARGET.name
REPORT=ROOT/'build/party6/v70_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v69.nds'
SRC=TARGET if sha(TARGET)==V69 else PREV
CURVES={167:(50,720,20,250),195:(200,750,210,700),
        477:(0,750,32,530),479:(250,750,550,840)}
AIDS=(*CURVES,804)
HELP='data/prm/actexp.gp2'
NAMES={'fr':('Charme','Charme+PMag','Niv+Charme','Charme+Adr'),
       'en':('Charm','Charm+MMig','Lv+Charm','Charm+Deft')}

def codes():
    # Keep the native physical pipeline for Have a Ball, including target defence.
    yield eb.ARTISTIC,asm("""
        push {r1-r3,r6,r7,ip,lr}; sub sp,sp,#4;
        mrs ip,cpsr; str ip,[sp];
        ldr r1,[r8,#4]; lsl r1,r1,#20; lsr r1,r1,#20;
        cmp r1,#804; bne done;
        ldrh r1,[r4,#4]; cmp r1,#3; bls player;
        cmp r1,#233; cmpne r1,#234; bne done;
      player:
        ldr r1,[r4,#0x138]; ldr r2,[r1,#0x10]; ldr r3,=1023;
        and r0,r2,r3; ldr r1,=999; cmp r0,r1; movhi r0,r1; bl 0x200c6b8;
      done:
        ldr ip,[sp]; msr cpsr_f,ip; add sp,sp,#4;
        pop {r1-r3,r6,r7,ip,lr}; ldr r1,[r5,#0x1c]; bx lr; .ltorg
    """,eb.ARTISTIC)
    # AUTO_ENTRY computes at least 32 for a player. Zero means no player
    # curve is available, so preserve the original engine's value in r5.
    yield eb.AUTO_ADD,asm("""
        push {r0-r3,ip,lr}; ldr r0,[sp,#24];
        cmp r0,#0; beq keep; bl 0x200c6b8; mov r5,r0;
      keep:
        pop {r0-r3,ip,lr}; ldr r0,[r4]; bx lr;
    """,eb.AUTO_ADD)

def label(lang,aid,original):
    charm,mix,level,dex=NAMES[lang]
    old=level if aid==477 else mix if aid in (167,195) else dex
    assert original.count('<PLTT=7>'+old+' ')==1
    return original.replace(old,charm).replace('<x>0.38 ','<x>0.375 ')

def plan(path):
    assert sha(path)==V69
    off,arm,img,_=parts(path)
    sec=next(s for s in img.sections if s.ramAddress<=eb.BASE<s.ramAddress+len(s.data))
    assert arm.count(sec.data)==1
    bias=off+arm.index(sec.data)-sec.ramAddress
    expected=dict(eb.compiled())
    edits=[]
    def change(addr,old,new,name):
        assert len(new)<=len(old)
        pos=addr-sec.ramAddress
        assert sec.data[pos:pos+len(old)]==old,hex(addr)
        edits.append((bias+addr,old,new.ljust(len(old),b'\0'),name))
    for addr,data in codes():
        change(addr,expected[addr],data,'ARM '+hex(addr))
    for aid,curve in CURVES.items():
        i=next(i for i,row in enumerate(eb.ROWS) if row[0]==aid)
        old=expected[eb.TABLE][20*i:20*i+20]
        new=struct.pack('<H6B6H',aid,*eb.SELECTORS['charm'][0],*curve,eb.BY_ID[aid][-1],0)
        change(eb.TABLE+20*i,old,new,'Charm '+str(aid))
    with path.open('rb') as f:
        r=Reader(f)
        gp=r.getFileByName(HELP)
        base=r.spans[r.fs.idOf(HELP)][0]
        members=dict(est.archive(gp)[1])
        for lang in NAMES:
            n=members[f'actexp_{lang}.nat']
            assert gp.count(n)==1
            texts=est.nat(n)
            for aid in AIDS:
                t=texts[str(aid)]
                old=t.encode()+b'\0'
                new=label(lang,aid,t).encode()+b'\0'
                assert n.count(old)==1 and len(new)<=len(old)
                edits.append((base+gp.index(n)+n.index(old),old,new.ljust(len(old),b'\0'),lang+' '+str(aid)))
    assert len(edits)==16
    return sorted(edits)
