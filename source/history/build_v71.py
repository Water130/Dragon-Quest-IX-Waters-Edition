# Historical Water’s Edition patch source. See README.md in this directory.
"""v71. Keep v69 byte-for-byte except the two Charm selectors and four translated help strings."""
from build_v70 import ROOT, STAGE, TARGET, worker, safe_dir, stats, read, write, sha, stream, eb, V69, label, NAMES
import build_v70 as v70
import os,struct
V70='667799493e7d6804bf63f4abd7b20d54254f9c9ffcc79dde0eb2404d914ee472'
SRC=v70.PREV if v70.PREV.exists() else STAGE/'build'/v70.PREV.name
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v70.nds'
OUT=safe_dir(STAGE/'v71')
REPORT=ROOT/'build/party6/v71_release'
CANDIDATE=OUT/TARGET.name
QA71=safe_dir(STAGE/'qa/charm71')
CURVES={167:(50,720,20,250),195:(200,750,210,700)}
RESTORED=(477,804,479)
def record(aid):
    lo,hi,b,p=CURVES[aid]
    return struct.pack('<H6B6H',aid,0,0,11,0,0,0,lo*10,hi*10,b,p,2,0)

def plan(path):
    # Reuse v70's location and text guards. No code change from v69.
    previous=v70.plan(path)
    assert stream(path,previous)==V70
    edits=[]
    for pos,before,after,why in previous:
        for i in CURVES:
            if why==f'Charm {i}':
                row=record(i)
                assert before[:4]==row[:4] and before[4:6]==bytes((7,3)) and before[6:]==row[6:]
                edits.append((pos+4,before[4:6],row[4:6],why))
            elif why in (f'fr {i}',f'en {i}'):
                edits.append((pos,before,after,why))
    assert len(edits)==6 and len(set(k for *_,k in edits))==6
    return sorted(edits)
