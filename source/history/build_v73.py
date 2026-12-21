# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v73. Rescale earned base MP independently for each job."""
from build_v72 import (ROOT,TARGET,original,ORIGINAL_SHA,LEVELS,Reader,pack32,stream,
    STAGE,worker,safe_dir,stats,sha,read,write,U)
from inspect_rom import tagged
from pathlib import Path
import os,hashlib
V72='c66c8a333c2a5cd776e6f5918329d679ccf3643a887fb85b7025c244d0a6959e'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v72.nds'
SRC=TARGET if sha(TARGET)==V72 else PREV
OUT=safe_dir(STAGE/'v73')
QA73=safe_dir(STAGE/'qa'/'growth73')
REPORT=ROOT/'build/party6/v73_release'
CANDIDATE=OUT/TARGET.name
# Native vocation IDs 1..12 (independent of party or menu order).
JOBS=[
 ('Guerrier','Warrior',255,325),
 ('Prêtre','Priest',472,540),
 ('Mage','Mage',600,579),
 ('Artiste martial','Martial Artist',195,285),
 ('Voleur','Thief',300,350),
 ('Troubadour','Minstrel',405,450),
 ('Gladiateur','Gladiator',210,310),
 ('Armagicien','Armamentalist',390,400),
 ('Paladin','Paladin',322,410),
 ('Sage','Sage',750,700),
 ('Sommité','Luminary',450,478),
 ('Ranger','Ranger',343,374),
]
def levels(r,id):
    data=r.getFileByName(LEVELS[id-1])
    rows=[row for row in tagged(data)['records'] if row['tag']==102]
    assert len(rows)==99
    return data,rows
def plan(src):
    assert sha(src)==V72
    edits=[]
    with src.open('rb') as f:
        r=Reader(f)
        for id,(_,_,end,target) in enumerate(JOBS,1):
            start=r.spans[r.fs.idOf(LEVELS[id-1])][0]
            raw,rows=levels(r,id)
            first=rows[0]['values'][9]
            assert rows[-1]['values'][9]==end and first<min(end,target)
            span=end-first
            for row in rows:
                old=row['values'][9]
                pos=((row['offset']+9)&~3)+36
                assert U(raw,pos)==old
                value=first+((old-first)*(target-first)+span//2)//span
                if old!=value:edits.append((start+pos,4,pack32(value)))
    return sorted(edits)
