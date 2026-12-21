# Historical Water’s Edition patch source. See README.md in this directory.
"""v113. Raise only the base EXP of v112's eleven protected metal slime rows."""
from build_v112 import *
V112='f158732e40b2b1d8e9c6db8bce193423fbf426c831e15139177485e615d7a186'
OUT=safe_dir(STAGE/'v113')
QA=safe_dir(STAGE/'qa'/'v113')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v113_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v112.nds'
PRIOR=ROOT/'build/party6/v112_release/manifest.json'
SOURCES=['build_v113.py','build_v112.py','build_v82.py']
MON113='data/prm/mon_btldata.nat'
BASE_XP113={3:4096,27:40200,76:12288,77:960,181:120040,185:6000,242:240000,
            294:40200,295:120040,296:240000,297:4096}

def records113(path):
    with path.open('rb') as f:
        reader=Reader(f)
        start,end=reader.spans[reader.fs.idOf(MON113)]
        table=reader.getFileByName(MON113)
    assert end-start==len(table) and (len(table)-4)//132==438
    rows={}
    for pos in range(4,len(table)-131,132):
        rec=table[pos:pos+132]
        mid=U(rec,0)&0x7fff
        if mid in METAL112:
            assert mid not in rows and struct.unpack_from('<H',rec,0x5c)[0]==METAL112[mid]
            rows[mid]=(start+pos,rec)
    assert rows.keys()==METAL112.keys()==BASE_XP113.keys()
    return rows

def edits(source):
    assert sha(source)==V112 and sha(original())==ORIGINAL_SHA
    changes=[]
    for mid,(pos,rec) in records113(source).items():
        xp=U(rec,8)
        assert xp==BASE_XP113[mid] and xp%2==0
        # Apply the bonus to this monster's term before mixed encounters
        # are summed. Keep the existing individual award and dual-job code.
        changes.append((pos+8,4,pack32(xp*3//2)))
    return sorted(changes)
