# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v98. Raise only the player ceiling of Superglace / Crackle."""
from build_v97 import *

V97='35354ba23cc3ffe7e1d0659c103e55ed65893adc69a963030f373339b4afe75c'
OUT=safe_dir(STAGE/'v98')
QA=safe_dir(STAGE/'qa'/'v98')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v98_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v97.nds'
PRIOR=ROOT/'build/party6/v97_release/manifest.json'
SOURCES=['build_v98.py','build_v97.py','build_v96.py','extract_skill_text.py']
ICE_ID=16
ICE_SLOT=8
ICE_MAX=185

def edits(source):
    assert sha(source)==V97 and sha(original())==ORIGINAL_SHA
    previous=read(PRIOR)
    assert previous['installed'] and previous['sha256']==V97
    result=[]
    with source.open('rb') as f:
        r=Reader(f)
        def file(key):
            pos,end=r.spans[r.fs.idOf(key)]
            return pos,fetch(f,pos,end-pos)
        def put(at,old,new):
            assert fetch(f,at,len(old))==old and old!=new and len(new)==len(old)>0
            result.append((at,len(old),new))
        start,gp=file('data/prm/actdt_b.gp2')
        members=dict(est.archive(gp)[1])
        for lang in ('fr','en','de','es','it'):
            raw=members['actdt_b_'+lang+'.nat']
            owners=[]
            for i in range(U(raw,0)&4095):
                w=struct.unpack_from('<15I',raw,4+60*i)
                if (w[2]>>14)&255!=ICE_SLOT:continue
                owners.append(w[1]&4095)
                assert w[1]==ICE_ID|(100<<12)|(999<<22)
                assert w[2]&255==8 and w[2]>>22&31==2 and w[5]>>28==4
            assert owners==[ICE_ID],(lang,owners)
        data=members['actdamage_b.nat']
        assert gp.count(data)==1
        i,=[i for i in range(U(data,0)) if data[4+8*i]==ICE_SLOT]
        o=8+8*i
        word=U(data,o)
        assert (U(data,o-4)>>8)&1023==8
        assert (word&1023,(word>>10)&1023,(word>>20)&1023)==(33,50,150)
        # Preserve spread, monster value, player minimum and the two reserved high bits.
        put(start+gp.index(data)+o,pack32(word),pack32((word&~(1023<<20))|(ICE_MAX<<20)))
        start,gp=file('data/prm/actexp.gp2')
        members=dict(est.archive(gp)[1])
        for lang,magic in [('fr','PMag'),('en','MMig')]:
            raw=members['actexp_'+lang+'.nat']
            assert gp.count(raw)==1
            old=est.nat(raw)[str(ICE_ID)].encode()+b'\0'
            tail=f' <PLTT=7>{magic} 50-150<PLTT=15>'.encode()+b'\0'
            assert old.endswith(tail) and raw.count(old)==1
            revised=f'\n<PLTT=7>{magic} 50-{ICE_MAX}<PLTT=15>'.encode()+b'\0'
            put(start+gp.index(raw)+raw.index(old)+len(old)-len(tail),tail,revised)
    assert len(result)==3
    return sorted(result)
