# Historical Water’s Edition patch source. See README.md in this directory.
"""v83. Distribute 450 skill points over all 98 level-ups, without touching saves."""
from build_v82 import table,resident
from pathlib import Path
from build_v81 import (ROOT,TARGET,Reader,pack32,stream,STAGE,worker,safe_dir,stats,sha,read,write,
    U,fetch,original,ORIGINAL_SHA,BASE,GROW)
import os,struct
V82='384234f0858119b2e77d2d882be8000cd15186904ea993f79a9880081cec66a8'
OUT=safe_dir(STAGE/'v83')
QA=safe_dir(STAGE/'qa'/'v83')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v83_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v82.nds'
PRIOR=ROOT/'build/party6/v82_release/manifest.json'

def progression():
    # Round cumulative points to the nearest integer to avoid rounding drift.
    curve=[(450*n+49)//98 for n in range(99)]
    assert curve[0]==0 and curve[-1]==450
    assert {b-a for a,b in zip(curve,curve[1:])}=={4,5}
    return curve

def plan(source):
    assert sha(source)==V82 and sha(original())==ORIGINAL_SHA
    before=read(PRIOR)
    assert before['installed'] and before['sha256']==V82
    curve=progression()
    edits=[]
    with source.open('rb') as f:
        reader=Reader(f)
        pos,block=resident(f,reader)
        for v in range(1,13):
            start,rows=table(reader,v)
            prior=[r['values'][10] for r in rows]
            assert prior==before['curve']==[round(i*400/98) for i in range(99)]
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
