# Historical Water’s Edition patch source. See README.md in this directory.
"""v82. Distribute 400 skill points over all 98 level-ups, without touching saves."""
from build_v81 import (ROOT,TARGET,Reader,pack32,stream,STAGE,worker,safe_dir,stats,sha,read,write,
    U,fetch,original,ORIGINAL_SHA,BASE,END,GROW,ndspy,tagged,Path)
import os,struct
V81='42d642105fd4e6f1e51f3a5ce953e8c462ba42fc41cf928c4da909dab8657dd1'
OUT=safe_dir(STAGE/'v82')
QA=safe_dir(STAGE/'qa'/'v82')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v82_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v81.nds'
PRIOR=ROOT/'build/party6/v81_release/manifest.json'

def progression():
    # Round cumulative points to the nearest integer to avoid rounding drift.
    curve=[(400*n+49)//98 for n in range(99)]
    assert curve[0]==0 and curve[-1]==400
    assert {b-a for a,b in zip(curve,curve[1:])}=={4,5}
    return curve

def table(reader,v):
    name=f'data/prm/level{v}.bin'
    start=reader.spans[reader.fs.idOf(name)][0]
    raw=reader.getFileByName(name)
    rows=[row for row in tagged(raw)['records'] if row['tag']==102]
    assert len(rows)==99
    return start,rows

def resident(f,reader):
    offset,_,addr,size=struct.unpack_from('<4I',reader.head,32)
    raw=fetch(f,offset,size)
    section,=[s.data for s in ndspy.code.MainCodeFile(raw,addr).sections if s.ramAddress==BASE]
    assert len(section)==END-BASE and raw.count(section)==1
    return offset+raw.index(section),section

def plan(source):
    assert sha(source)==V81 and sha(original())==ORIGINAL_SHA
    before=read(PRIOR)
    assert before['installed'] and before['sha256']==V81
    curve=progression()
    edits=[]
    with source.open('rb') as f:
        reader=Reader(f)
        pos,block=resident(f,reader)
        for v in range(1,13):
            start,rows=table(reader,v)
            prior=[r['values'][10] for r in rows]
            assert prior[0]==0 and prior[64:]==[300]*35
            if v==1:previous=prior
            assert prior==previous
            for j,(row,points) in enumerate(zip(rows,curve)):
                old=prior[j]
                # Primary cumulative SP in level*.bin and secondary in resident Growth.sp.
                loc=start+((row['offset']+9)&~3)+40
                off=GROW-BASE+16*((v-1)*99+j)
                assert fetch(f,loc,4)==pack32(old)
                assert struct.unpack_from('<IH',block,off)==(row['values'][0],old)
                if old!=points:
                    edits.extend([(loc,4,pack32(points)),(pos+off+4,2,struct.pack('<H',points))])
    return sorted(edits)
