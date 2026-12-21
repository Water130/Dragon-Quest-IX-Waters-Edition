# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v99. Menu glyphs follow each active ability's own tree."""
from build_v98 import *
from build_v80 import TREE
from build_v64 import hkey
from analyze_scaling import clean
from collections import Counter

V98='ad6c77efdcc0a252f243d99b78f77824a641b787ebf83070c074c711cb2f25dc'
OUT=safe_dir(STAGE/'v99')
QA=safe_dir(STAGE/'qa'/'v99')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v99_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v98.nds'
PRIOR=ROOT/'build/party6/v98_release/manifest.json'
SOURCES=['build_v99.py','build_v98.py','build_v94.py','build_v80.py','build_v68.py',
         'actions67.py','glyphs67.py','extract_skill_text.py','build_v64.py']

def ability_names(source):
    # The last column is the job-specific panel. Read its owning vocation
    # directly from ARM9, independent of order in old human-readable labels.
    img=parts(source)[2]
    section,=[s for s in img.sections if s.ramAddress<=TREE and TREE+65<=s.ramAddress+len(s.data)]
    p=TREE-section.ramAddress
    owners={section.data[p+5*v+4]:v for v in range(1,13)}
    assert set(owners)==set(range(15,27))
    with source.open('rb') as f:
        r=Reader(f)
        skill=[t['values'] for t in tagged(r.getFileByName('data/prm/skilltable.bin'))['records']
               if t['tag']==102 and t['values'][1] in owners and t['values'][4]==1]
        assert len(skill)==65
        labels=dict(est.archive(r.getFileByName('data/bin/menu/sta_skl.gp2'))[1])
        localized={}
        for lang in ('fr','en'):
            records,strings=est.tagged(labels['sta_skl_'+lang+'.bin'])
            localized[lang]={a[0]:est.cstr(strings,a[1]) for tag,a in records if tag==103 and len(a)==2}
    result={}
    for pid,tree,cost,aid,*_ in skill:
        for lang in ('fr','en'):
            raw=localized[lang][pid].encode().lower()
            key=hkey(raw)
            # Three identical FR/EN names share one lookup entry.
            entry=(raw,owners[tree]-1,pid,tree)
            assert raw and result.setdefault(key,(*entry,[]))[:4]==entry,(pid,lang,raw)
            result[key][4].append(lang)
    return result

def mapping(source):
    # Keep v94's spell glyphs, including its separate Zam and Zap families.
    _,before=family()
    after=before.copy()
    rows=ability_names(source)
    assert {k for k,(_,i) in before.items() if i<12}==set(rows)
    for k,(raw,glyph,pid,tree,langs) in rows.items():
        assert before[k][0]==raw
        after[k]=(raw,glyph)
    return before,after,rows

def plan99(source):
    assert sha(source)==V98 and sha(original())==ORIGINAL_SHA
    previous=read(PRIOR)
    assert previous['installed'] and previous['sha256']==V98
    before,after,rows=mapping(source)
    patches=[];changes=[]
    with source.open('rb') as f:
        start=spans(Reader(f))[MAP]+HASH-MAP
        assert fetch(f,start,5*len(before))==table(before)
        for i,k in enumerate(sorted(before)):
            if before[k]==after[k]:continue
            raw,glyph,pid,tree,langs=rows[k]
            pos=start+4*len(before)+i
            assert fetch(f,pos,1)==bytes([before[k][1]])
            patches.append((pos,1,bytes([glyph])))
            for lang in langs:changes.append(dict(panel=pid,tree=tree,lang=lang,label=clean(raw.decode()),old=before[k][1]+1,job=glyph+1))
    for lang in ('fr','en'):
        assert Counter((c['old'],c['job']) for c in changes if c['lang']==lang)=={(10,12):5,(11,10):5,(12,11):6}
    return patches,changes

def edits(source):
    return plan99(source)[0]
