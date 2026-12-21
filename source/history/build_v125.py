# Historical Water’s Edition patch source. See README.md in this directory.
"""v125. Resolve the names of automatic fighters and preserve the two live HUD borders."""
from build_v124 import *
import guest_names125, hud_border125, sky126, order126
V124='d032ce86b91f38739230c9f7fc0cc66c7a49fe3429ed396f665604ff0380b48e'
OUT=safe_dir(STAGE/'v125final')
QA=safe_dir(STAGE/'qa'/'endurance125')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v125_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v124.nds'
PRIOR=ROOT/'build/party6/v124_release/manifest.json'
SOURCES=['build_v125.py','guest_names125.py','hud_border125.py','audit_memory_map.py','sky126.py','order126.py','party6_order.py']

def edits(source):
    assert sha(source)==V124==read(PRIOR)['candidate_sha256'] and sha(original())==ORIGINAL_SHA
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
        for triple in guest_names125.patches()+hud_border125.patches()+sky126.patches():put(*triple)
        table_at=struct.unpack_from('<I',r.head,0x50)[0]
        oid,va,length,_,_,_,fid,flags=struct.unpack('<8I',fetch(f,table_at+32*order126.OVERLAY,32))
        assert oid==17 and va==0x218b5a0 and flags==length
        start,end=r.spans[fid]
        assert end-start==length
        for pc,before,after in order126.patches():
            assert va<=pc and pc+len(before)<=va+length and len(before)==len(after)
            pos=start+pc-va
            assert fetch(f,pos,len(before))==before and before!=after
            changes.append((pos,len(before),after))
    changes.sort()
    assert all(p+n<=q for (p,n,_),(q,_,_) in zip(changes,changes[1:]))
    return changes
