# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v75. Minstrel strength, agility and deftness."""
from build_v72 import (ROOT,TARGET,original,ORIGINAL_SHA,LEVELS,Reader,pack32,stream,
    STAGE,worker,safe_dir,stats,sha,read,write,U)
from pathlib import Path
import os
V74='6e81d2cc92d89aedcaf8b40e9ba3f1455ed339a006dc8b9429919a7af6e3fa69'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v74.nds'
SRC=TARGET if sha(TARGET)==V74 else PREV
OUT=safe_dir(STAGE/'v75')
QA75=safe_dir(STAGE/'qa'/'growth75')
REPORT=ROOT/'build/party6/v75_release'
CANDIDATE=OUT/TARGET.name
from build_v73 import levels
# (Native job ID, level table column, prior value at 99, new value at 99).
CURVES=[(6,1,340,360),(6,3,359,400),(6,4,304,350)]
def plan(src):
    assert sha(src)==V74
    edits=[]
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
