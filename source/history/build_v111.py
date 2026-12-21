# Historical Water’s Edition patch source. See README.md in this directory.
"""Set only the player costs of Psyche Up and Egg On to zero."""
from build_v110 import *
from build_v61 import parts,rows,LANGS
V110='d5491fe388f09a271d94f50ca9dac8c6b227ede744a38158947435abba78a8df'
OUT=safe_dir(STAGE/'v111')
QA=safe_dir(STAGE/'qa'/'v111')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v111_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v110.nds'
PRIOR=ROOT/'build/party6/v110_release/manifest.json'
SOURCES=['build_v111.py','build_v61.py','build_v110.py','build_v82.py']
FREE={161:5,168:3}
NAMES={161:{'fr':'Tension','en':'Psyche Up'},168:{'fr':'Accompagnement','en':'Egg On'}}
def edits(source):
    assert sha(source)==V110 and sha(original())==ORIGINAL_SHA
    entries=parts(source)[3]
    records=[rec['values'][:5] for rec in tagged(entries['skilltable.bin'][1])['records']
             if rec['tag']==102 and rec['values'][3] in FREE and rec['values'][4]==1]
    assert sorted(records)==[[145,18,16,161,1],[286,0,0,168,1]]
    seen=set()
    changes=[]
    for lang,aid,at,rec in rows(entries):
        if aid not in FREE:continue
        assert (lang,aid) not in seen and rec[8]==FREE[aid]
        seen.add((lang,aid))
        changes.append((at+8,1,bytes(1)))
    assert seen=={(l,a) for l in LANGS for a in FREE}
    return sorted(changes)
