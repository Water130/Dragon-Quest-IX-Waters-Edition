# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v97. Mage learns the fire line. Preserve all 72 learned bits."""
from build_v96 import *

V96='d2195c1ab4cab29c90b1a9e6ceba20c1b2686168f8d9e8825efd32f9d376ea86'
OUT=safe_dir(STAGE/'v97')
QA=safe_dir(STAGE/'qa'/'v97')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v97_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v96.nds'
PRIOR=ROOT/'build/party6/v96_release/manifest.json'
SOURCES=['build_v97.py','build_v96.py','build_v93.py','build_v79.py','dual79.c','levels93.c']
# Extra native entries are 4 bytes, with a different layout from the
# 3-byte secondary list. Never append to the Mage's full 20 native slots.
VOCATION_TABLE=0x23d3558
EXTRA96=[(8,71,16),(8,25,42),(3,68,66),(10,66,46),(10,69,72),(2,70,68)]
EXTRA97=[(3,71,10),(3,25,34)]+EXTRA96[2:]
PAIRED97=EXTRA97[:2]
REFRESH=0x27c6c84
SOLO=0x27c1400
FIRE={954:[6,50,999,34,135],955:[16,150,999,74,310]}
GROUPS97={k:v[:]for k,v in GROUPS96.items()}
assert GROUPS97['attack'][:7]==[0,1,2,3,68,71,25]
GROUPS97['attack'][:7]=[0,71,1,25,2,3,68]
ORDER97=bytes(sum(GROUPS97.values(),[]))
assert sorted(ORDER97)==list(range(72))

def enum_bytes(items):
    return b''.join(bytes(t)+bytes(1) for t in items)+bytes(4)

def solo_refresh(original):
    # The v93 routine ignores solo characters. A returning Mage without
    # a secondary must also recover the two spells after passing the levels.
    # Touch only the 2 relevant bits on active party members, never guests.
    return asm(f"""
        cmp r0,#0
        beq old
        ldr r1,[r0,#0x950]
        cmp r1,#3
        bne old
        add ip,r0,#0x500
        ldrh r1,[ip,#0x68]
        cmp r1,#3
        bls mage
        sub r1,r1,#233
        cmp r1,#1
        bhi old
    mage:
        add ip,r0,#0x100
        ldrh r1,[ip,#0x72]
        cmp r1,#{EXTRA97[0][2]}
        blo old
        cmp r1,#99
        bhi old
        ldrb ip,[r0,#0x918]
        orr ip,ip,#128
        strb ip,[r0,#0x918]
        cmp r1,#{EXTRA97[1][2]}
        ldrbhs ip,[r0,#0x913]
        orrhs ip,ip,#2
        strbhs ip,[r0,#0x913]
    old:
        b {original}
    """,SOLO)

def edits(source):
    assert sha(source)==V96 and sha(original())==ORIGINAL_SHA
    assert read(PRIOR)['installed'] and read(PRIOR)['sha256']==V96
    off,arm,img,_=parts(source)
    result=[]
    with source.open('rb') as f:
        r=Reader(f)
        def put(pos,prev,new):
            assert fetch(f,pos,len(prev))==prev and len(prev)==len(new)>0,(hex(pos),prev.hex())
            if prev!=new:result.append((pos,len(new),new))
        def address(a):
            section,=[s for s in img.sections if s.ramAddress<=a<s.ramAddress+len(s.data)]
            assert arm.count(section.data)==1
            return off+arm.index(section.data)+a-section.ramAddress
        def file(key):
            pos,end=r.spans[r.fs.idOf(key)]
            return pos,fetch(f,pos,end-pos)
        put(address(VOCATION_TABLE),enum_bytes(EXTRA96),enum_bytes(EXTRA97))
        rows=[t['values']for t in tagged(r.getFileByName('data/prm/spelltable.bin'))['records']
              if t['tag']==103 and 1<=t['values'][0]<=12]
        assert len([x for x in rows if x[0]==3])==20
        assert not {j for v,j,l in rows}&{j for v,j,l in EXTRA97}
        pos,block=resident(f,r)
        expected=bytes(sum(rows,[]))
        offset=LEARN-BASE
        assert block[offset:offset+len(expected)]==expected
        extra=b''.join(bytes(t) for t in PAIRED97)+bytes(3)
        assert LEARN+len(expected)+len(extra)<SOLO
        put(pos+offset+len(expected),bytes(len(extra)),extra)
        ptr=read(PRIOR)['navigation']['spells93']
        code=solo_refresh(ptr)
        assert SOLO+len(code)<0x27c2000
        put(pos+SOLO-BASE,bytes(len(code)),code)
        put(pos+REFRESH-BASE,asm(f'bl {ptr}',REFRESH),asm(f'bl {SOLO}',REFRESH))
        put(address(ORDER_PTR),ORDER96,ORDER97)
        start,gp=file('data/prm/actdt_b.gp2')
        members=dict(est.archive(gp)[1])
        ids={954:140,955:141}
        for lang in ('fr','en','de','es','it'):
            raw=members['actdt_b_'+lang+'.nat']
            assert gp.count(raw)==1
            base=start+gp.index(raw)
            seen=set()
            for i in range(U(raw,0)&4095):
                o=4+60*i
                w=struct.unpack_from('<15I',raw,o)
                aid=w[1]&4095
                if aid not in ids:continue
                assert w[2]>>14&255==ids[aid] and w[4]==0x7451 and aid not in seen
                assert w[2]>>22&31==1 and w[5]>>28==(4 if aid==954 else 3)
                seen.add(aid)
                mp,lo,hi,_,_=FIRE[aid]
                put(base+o+4,raw[o+4:o+9],pack32(aid|(lo<<12)|(hi<<22))+bytes([mp]))
            assert seen==set(ids)
        raw=members['actdamage_b.nat']
        assert gp.count(raw)==1
        for aid,idx in ids.items():
            slot,=[i for i in range(U(raw,0)&4095) if raw[4+i*8]==idx]
            o=8+slot*8
            low,high=FIRE[aid][3:]
            put(start+gp.index(raw)+o,raw[o:o+4],pack32((U(raw,o)&1023)|(low<<10)|(high<<20)))
        start,gp=file('data/prm/actexp.gp2')
        members=dict(est.archive(gp)[1])
        for lang,magic in [('fr','PMag'),('en','MMig')]:
            raw=members['actexp_'+lang+'.nat']
            assert gp.count(raw)==1
            helptext=est.nat(raw)
            for aid in FIRE:
                old=helptext[str(aid)]
                assert old.count('<PLTT=7>')==1 and old.endswith('<PLTT=15>')
                lo,hi=FIRE[aid][3:]
                desc=old.split('<PLTT=7>')[0].rstrip()
                if aid==955:
                    desc={'fr':"Embrase tous les ennemis.",'en':"A wall of fire burns all foes."}[lang]
                new=desc+f'\n<PLTT=7>{magic} {lo}-{hi}<PLTT=15>'
                s=old.encode()+bytes(1)
                assert raw.count(s)==1 and len(new.encode())<len(s)
                put(start+gp.index(raw)+raw.index(s),s,new.encode().ljust(len(s),b'\0'))
    return sorted(result)
