# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v100. Native turn priority for three defensive commands."""
from build_v99 import *
import build_v99 as icons
V99='01adf186a8ffffd2c1774bf66afba119400f60fe7275fd101f48ef35ff690781'
OUT=safe_dir(STAGE/'v100')
QA=safe_dir(STAGE/'qa'/'v100')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v100_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v99.nds'
PRIOR=icons.MANIFEST
SOURCES=['build_v100.py','build_v99.py','build_v98.py','build_v97.py','extract_skill_text.py']
ACTIONS={134:'Contre-offensive',146:'Bouclier humain',476:'Hérixe'}
def source99():
    p=TARGET if read(PRIOR)['installed'] else icons.CANDIDATE
    assert sha(p)==read(PRIOR)['sha256']==V99
    return p

def edits(source):
    assert sha(source)==V99 and sha(original())==ORIGINAL_SHA
    changes=[]
    with source.open('rb') as f:
        r=Reader(f)
        start,end=r.spans[r.fs.idOf('data/prm/actdt_b.gp2')]
        gp=fetch(f,start,end-start)
        members=dict(est.archive(gp)[1])
        for lang in ('fr','en','de','es','it'):
            raw=members['actdt_b_'+lang+'.nat']
            assert gp.count(raw)==1
            base=start+gp.index(raw)
            records={U(raw,8+60*i)&4095:4+60*i for i in range(U(raw,0)&4095)}
            # Native action priority is bits 14..19 of word 11. The scheduler
            # promotes class 10 (Mercurial Thrust) ahead of ordinary actions.
            priority=(U(raw,records[69]+44)>>14)&63
            assert priority==10
            for aid in ACTIONS:
                off=records[aid]
                assert U(raw,off+8)&(1<<28) # independent start-of-turn stance
                pos=off+44
                w=U(raw,pos)
                assert w==(0x0800089b if aid==134 else 0)
                data=struct.pack('<I',w|(priority<<14))
                assert raw[pos:pos+1]==data[:1] and raw[pos+3]==data[3]
                changes.append((base+pos+1,2,data[1:3]))
    assert len(changes)==15
    return sorted(changes)
