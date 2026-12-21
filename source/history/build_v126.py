# Historical Water’s Edition patch source. See README.md in this directory.
"""v126. Preserve the active extended formation on a locked order refresh."""
from build_v125 import *
import locked_order126
V125='af73b6d387776317ec4b741918d0fd2df49f761a76cc66c119e142fc53925f9a'
OUT=safe_dir(STAGE/'v126')
QA=safe_dir(STAGE/'qa'/'endurance126')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v126_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v125.nds'
PRIOR=ROOT/'build/party6/v125_release/manifest.json'
SOURCES=['build_v126.py','locked_order126.py','audit_memory_map.py','party6_order.py']

def edits(source):
    assert sha(source)==V125==read(PRIOR)['candidate_sha256'] and sha(original())==ORIGINAL_SHA
    changes=[]
    with source.open('rb') as f:
        r=Reader(f)
        off,_,ram,size=struct.unpack_from('<4I',r.head,32)
        arm=fetch(f,off,size)
        sections=ndspy.code.MainCodeFile(arm,ram).sections
        def put(va,before,after):
            assert len(before)==len(after)>0 and before!=after
            sec,=[s for s in sections if s.ramAddress<=va and va+len(before)<=s.ramAddress+len(s.data)]
            assert arm.count(sec.data)==1
            pos=off+arm.index(sec.data)+va-sec.ramAddress
            assert fetch(f,pos,len(before))==before,hex(va)
            changes.append((pos,len(before),after))
        for triple in locked_order126.patches():put(*triple)
    changes.sort()
    assert all(p+n<=q for (p,n,_),(q,_,_) in zip(changes,changes[1:]))
    return changes
