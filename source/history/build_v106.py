# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v106. A single shared wing glyph for Egg On / Accompagnement."""
from build_v105 import *
from actions67 import HASH,ART,LOOK,PAINT
from build_v64 import hkey
from build_v68 import archive,table
V105='18e5f83ff61120c795d573933e68769833b892623a5977b8c07ad263bf6a2277'
OUT=safe_dir(STAGE/'v106')
QA=safe_dir(STAGE/'qa'/'v106')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v106_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v105.nds'
PRIOR=ROOT/'build/party6/v105_release/manifest.json'
SOURCES=['build_v106.py','build_v105.py','actions67.py','build_v64.py','build_v68.py']
HERO_LABELS={'fr':'Accompagnement','en':'Egg On'}
WING_ID=39
OLD_COUNT=273
def wings():
    # 10x10 indexed glyph. White wings and a small golden halo in the
    # existing font palette. Keep the centre open at native resolution.
    rows=('000dddd000',
          '00db00bd00',
          'f00dddd00f',
          'ff000000ff',
          'fff0000fff',
          '8fff00fff8',
          '0fffddfff0',
          '00ffddff00',
          '000fbbf000',
          '0000000000')
    assert all(len(r)==10 for r in rows)
    return bytes(int(row[j:j+2][::-1],16) for row in rows for j in range(0,10,2))

def hero_names(r):
    active=[t['values'] for t in tagged(r.getFileByName('data/prm/skilltable.bin'))['records']
            if t['tag']==102 and t['values'][4]==1 and t['values'][1]==0]
    assert len(active)==1 and active[0][:4]==[286,0,0,168]
    files=dict(archive(r.getFileByName('data/prm/actdt_b.gp2'))[1])
    for lang,label in HERO_LABELS.items():
        data=files['actdt_b_'+lang+'.nat']
        count=U(data,0)&4095
        row,=[j for j in range(count) if U(data,8+60*j)&4095==active[0][3]]
        start=4+count*60+U(data,4+60*row)
        actual=data[start:start+80].split(b'\0')[0]
        assert actual==label.encode()
        yield actual.lower()

def existing(data):
    keys=struct.unpack_from('<273I',data)
    assert list(keys)==sorted(set(keys))
    out={k:(None,data[4*OLD_COUNT+i]) for i,k in enumerate(keys)}
    assert max(g for _,g in out.values())==WING_ID-1 and table(out)==data
    return out

def edits(source):
    assert sha(source)==V105 and sha(original())==ORIGINAL_SHA
    changes=[]
    with source.open('rb') as f:
        r=Reader(f)
        mark,tail=r.spans[r.fs.idOf(MARK)]
        assert tail-mark==0x30000
        def put(addr,old,new):
            at=mark+addr-0x2780000
            assert mark<=at<at+len(old)<=tail and len(old)==len(new) and old!=new
            assert fetch(f,at,len(old))==old,hex(addr)
            changes.append((at,len(old),new))
        old=fetch(f,mark+HASH-0x2780000,OLD_COUNT*5)
        names=existing(old)
        for label in hero_names(r):
            key=hkey(label)
            assert key not in names
            names[key]=(label,WING_ID)
        count=len(names)
        assert count==OLD_COUNT+2 and HASH+5*count<=0x2791800
        put(HASH,old+bytes(10),table(names))
        a=0x2790410
        put(a,asm(f'ldrb r0,[r3,#{4*OLD_COUNT}]',a),asm(f'ldrb r0,[r3,#{4*count}]',a))
        put(0x279042c,pack32(OLD_COUNT),pack32(count))
        assert ART+50*(WING_ID+1)<0x27afffc
        put(ART+50*WING_ID,bytes(50),wings())
    return sorted(changes)
