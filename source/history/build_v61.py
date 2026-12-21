# Historical Water’s Edition patch source. See README.md in this directory.
"""v61. Apply a bounded, same-layout delta to the verified v60 installation."""
from v57_stage import STAGE,worker,stats
import struct,hashlib
from build_loot_rates import ROOT,SOURCE
from install_party6 import sha,read,write
from build_mod import asm
import ndspy.fnt,ndspy.code
import extract_skill_text as est
import party6_endgame_balance as eb

V60='32f51299ddf313984904e62dd1680ba1e9f4ed0ec56bad304b4692c722c1c8b0'
out=STAGE/'v61'
CANDIDATE=out/'Dragon Quest IX - Water Mod v61.nds'
LANGS=('fr','en','de','it','es')
# Indexed by skill tree, not vocation ID. Each tuple is (panel, threshold, action, previous MP).
SIG={15:(44,8,146,4),16:(77,8,208,0),17:(102,8,156,5),18:(143,4,160,6),
     19:(155,10,165,3),20:(165,4,167,2),21:(199,10,172,1),22:(220,4,177,4),
     23:(231,4,476,6),24:(254,10,215,3),25:(265,10,477,0),26:(277,4,198,2)}
OLD={a:c for p,t,a,c in SIG.values()}
def parts(path):
    with path.open('rb') as f:
        f.seek(32)
        off,_,ram,size=struct.unpack('<4I',f.read(16))
        f.seek(off)
        arm=f.read(size)
        f.seek(0x40)
        s,l,t,n=struct.unpack('<4I',f.read(16))
        f.seek(s)
        files=ndspy.fnt.load(f.read(l))
        entries={}
        for name in ('skilltable.bin','actdt_a.gp2','actdt_b.gp2'):
            i=files.idOf('data/prm/'+name)
            assert i is not None and 8*i<n
            f.seek(t+8*i)
            start,stop=struct.unpack('<II',f.read(8))
            f.seek(start)
            entries[name]=(start,f.read(stop-start))
    return off,arm,ndspy.code.MainCodeFile(arm,ram),entries

def rows(entries):
    for half in 'ab':
        start,buf=entries['actdt_'+half+'.gp2']
        files=dict(est.archive(buf)[1])
        for lang in LANGS:
            raw=files[f'actdt_{half}_{lang}.nat']
            p=buf.find(raw)
            assert p>=0 and buf.count(raw)==1
            for i in range(struct.unpack_from('<I',raw)[0]&4095):
                pos=4+60*i
                record=raw[pos:pos+60]
                aid=struct.unpack_from('<I',record,4)[0]&4095
                yield lang,aid,start+p+pos,record

def skillmap(entries):
    assert (ROOT/'analysis/skilltable.bin').read_bytes()==entries['skilltable.bin'][1]
    records=[r['values'] for r in read(ROOT/'analysis/tables.json')['skilltable']['records'] if r['tag']==102]
    for k,(panel,points,aid,_) in SIG.items():
        first=min((r[2],r[0],r[3]) for r in records if r[1]==k and r[4]==1 and r[2]>0)
        assert first==(points,panel,aid),(k,first)
    assert len(OLD)==12 and len(SIG)==12

def plan(path):
    off,arm,img,entries=parts(path)
    skillmap(entries)
    patches=[]
    for lang,aid,start,rec in rows(entries):
        if aid in OLD:
            assert rec[8]==OLD[aid]
            if rec[8]: patches.append((start+8,rec[8:9],b'\0',f'{lang} action {aid}'))
    assert len(patches)==50
    def patch(a,before,after,why):
        section=next(s for s in img.sections if s.ramAddress<=a and a+len(after)<=s.ramAddress+len(s.data))
        p=a-section.ramAddress
        pos=arm.find(section.data)
        assert pos>=0 and arm.count(section.data)==1
        assert bytes(section.data[p:p+len(before)])==before and len(before)==len(after)
        patches.append((off+pos+p,before,after,why))
    # The v1 hook at 0209ac90 occupies the unreachable tail reserved through 0209aceb.
    # Check physical character ID, independent of formation, before granting free access.
    # All other cases use the saved native bit, including Instruction after leaving Sage.
    start=0x209ac90
    hook=asm("""
        cmp r1,#254
        bne original
        add r2,r0,#0x500
        ldrh r2,[r2,#0x68]
        cmp r2,#0
        bne original
        ldr r2,[r0,#0x950]
        sub r2,r2,#1
        cmp r2,#11
        movls r0,#1
        bxls lr
      original:
        asr r2,r1,#2
        b 0x02083b14
    """,start)
    assert start+len(hook)<=0x209acec
    section=next(s for s in img.sections if s.ramAddress==0x2000000)
    ix=start-section.ramAddress
    patch(start,bytes(section.data[ix:ix+len(hook)]),hook,'Reconversion / Jack’s Knack')
    # Preserve pre-v61 non-player costs. Pack the old 4-byte lookup rows into
    # 10-bit action IDs + 6-bit costs to stay inside the same reserved block.
    table=b''.join(struct.pack('<HBB',a,*pair) for a,pair in sorted(eb.MP_CHANGES.items()))
    npc={a:v[0] for a,v in eb.MP_CHANGES.items()}
    for a,c in OLD.items():
        if c: npc.setdefault(a,c)
    assert len(table)==208 and len(npc)==58 and all(0<=a<1024 and 0<=c<64 for a,c in npc.items())
    packed=b''.join(struct.pack('<H',(a<<6)|c) for a,c in sorted(npc.items()))
    assert len(packed)<=len(table)
    patch(eb.MP_TABLE,table,packed.ljust(len(table),b'\0'),'non-player costs')
    for addr,before,after in [(0x23d4c64,'mov r6,#52',f'mov r6,#{len(npc)}'),
                             (0x23d4c6c,'cmp r2,r1','cmp r1,r2,lsr #6'),
                             (0x23d4c74,'add r5,r5,#4','add r5,r5,#2'),
                             (0x23d4c84,'ldrb r2,[r5,#2]','and r2,r2,#63')]:
        patch(addr,asm(before,addr),asm(after,addr),'non-player lookup')
    return sorted(patches)

def stream(path,patches,dest=None):
    digest=hashlib.sha256()
    def emit(b):
        digest.update(b)
        if dest:dest.write(b)
    with path.open('rb') as f:
        for pos,before,after,why in patches:
            assert f.tell()<=pos and len(before)==len(after)
            while f.tell()<pos:
                block=f.read(min(pos-f.tell(),2**20))
                assert block
                emit(block)
            assert f.read(len(before))==before,why
            emit(after)
        while block:=f.read(2**20):emit(block)
    return digest.hexdigest()
