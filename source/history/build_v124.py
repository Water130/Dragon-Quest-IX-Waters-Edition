# Historical Water’s Edition patch source. See README.md in this directory.
"""v124. Bounded guest heap and deterministic repair of generated visitors."""
from build_v113 import *
import guest_heap124, visitors124, palette_bounds124
V123='7e01d6ef01cdb62edfc10fb319030ba8de930eedd2982a07c5a5bfb681839ebb'
OUT=safe_dir(STAGE/'v124')
QA=safe_dir(STAGE/'qa'/'audit123'/'v124')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v124_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v123.nds'
PRIOR=ROOT/'build/party6/v123_release/manifest.json'
SOURCES=['build_v124.py','guest_heap124.py','palette_bounds124.py','visitors124.py','audit_memory_map.py']

def edits(source):
    assert sha(source)==V123==read(PRIOR)['candidate_sha256'] and sha(original())==ORIGINAL_SHA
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
        for triple in guest_heap124.patches()+palette_bounds124.patches():put(*triple)
        start,end=r.spans[r.fs.idOf('water/qmark.bin')]
        old=fetch(f,start,end-start)
        new=visitors124.patch_qmark(old)
        assert len(new)==len(old)
        changes.append((start,len(old),new))
    changes.sort()
    assert all(p+n<=q for (p,n,_),(q,_,_) in zip(changes,changes[1:]))
    return changes
