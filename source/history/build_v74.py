# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v74. Minstrel and Luminary base stat progression."""
from build_v72 import (ROOT,TARGET,original,ORIGINAL_SHA,LEVELS,Reader,pack32,stream,
    STAGE,worker,safe_dir,stats,sha,read,write,U)
from inspect_rom import tagged
from pathlib import Path
import os,hashlib
V73='f0c0936bc4177b7367e3dc98cdeac3a868ff6cd03bdceea5eb79c37edb69ee07'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v73.nds'
SRC=TARGET if sha(TARGET)==V73 else PREV
OUT=safe_dir(STAGE/'v74')
QA74=safe_dir(STAGE/'qa'/'growth74')
REPORT=ROOT/'build/party6/v74_release'
CANDIDATE=OUT/TARGET.name
from build_v73 import levels
# (Native job ID, level table column, prior value at 99, new value at 99).
CURVES=[(6,1,246,340),(11,1,148,320),(11,5,370,420)]
SPELLS='data/prm/spelltable.bin'
def wind(raw):
    # Keep the existing spell slots and the learned spell bitmap intact.
    # Move the level 64 row, drop ONLY the five erroneous final Ranger rows.
    table=tagged(raw)
    n,end,tail,kind=table['header']
    rows=table['records']
    assert [r['values'] for r in rows[-7:]]==[
        [6,67,64],[6,15,54],[12,12,12],[12,13,28],[12,14,38],[12,15,54],[12,67,64]]
    assert all(r['tag']==103 for r in rows[-7:])
    cut=rows[-5]['offset']
    assert cut+80==end-4 and raw[end-4:end]==b'\xff'*4
    result=bytearray(pack32(n-5,end-80,tail,kind)+raw[16:cut]+raw[end-4:])
    pos=rows[-7]['offset']+4
    assert U(result,pos)==6
    result[pos:pos+4]=pack32(11)
    assert len(tagged(result)['records'])==n-5
    return bytes(result)
def plan(src):
    assert sha(src)==V73
    edits=[]
    with src.open('rb') as f:
        r=Reader(f)
        i=r.fs.idOf(SPELLS)
        lo,hi=r.spans[i]
        data=wind(r.getFileByName(SPELLS))
        assert hi-lo==len(data)+80
        edits.append((lo,hi-lo,data.ljust(hi-lo,b'\xff')))
        edits.append((r.t+8*i+4,4,pack32(lo+len(data))))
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
