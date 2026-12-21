# Historical Water’s Edition patch source. See README.md in this directory.
"""Compile/review the six-pair revision without duplicating any full ROM.

Keep the pinned party-six emulator fixtures and the installed V2 untouched.
The next full build_party6.py consumes the same CURRENT_DESIGN directly.
"""
import hashlib,json
from build_v2 import ROOT,images,TREE_TABLE,EQUIPMENT_PREDICATE,progression
from vocation_profiles import CURRENT_DESIGN,load_profile
import ndspy.code

OUT=ROOT/'build/party6/vocations'


def revision_delta():
    spec,rows,masks=load_profile()
    old,old_overlay,_=images()
    arm,overlay,_=images(CURRENT_DESIGN)
    assert overlay==old_overlay and len(arm)==len(old)
    # These are data-only edits: no new hooks, no changed save/progression code.
    allowed=set(range(TREE_TABLE+5,TREE_TABLE+65))
    allowed.update(range(EQUIPMENT_PREDICATE+0x3c,EQUIPMENT_PREDICATE+0x54))
    differences=[i for i,(a,b) in enumerate(zip(old,arm)) if a!=b]
    assert differences and all(0x02000000+i in allowed for i in differences)
    edits=[]
    for i in differences:
        if edits and edits[-1][1]==i:
            edits[-1][1]=i+1
        else:
            edits.append([i,i+1])
    delta=[dict(address=hex(0x02000000+a),before=old[a:b].hex(),after=arm[a:b].hex()) for a,b in edits]
    return spec,rows,masks,arm,delta


def main():
    spec,rows,masks,arm,delta=revision_delta()
    # Check applicability against the actual pinned experimental ARM9, which
    # also contains the separate field/save/battle foundations.
    candidate=ROOT/'build/party6/Dragon Quest IX - Party6 experimental.nds'
    with candidate.open('rb') as f:
        header=f.read(0x40)
        offset=int.from_bytes(header[0x20:0x24],'little')
        size=int.from_bytes(header[0x2c:0x30],'little')
        f.seek(offset);raw=f.read(size)
    parsed=ndspy.code.MainCodeFile(raw,0x02000000)
    for item in delta:
        a=int(item['address'],16);before=bytes.fromhex(item['before'])
        section=next(s for s in parsed.sections if s.ramAddress<=a and a+len(before)<=s.ramAddress+len(s.data))
        pos=a-section.ramAddress
        assert section.data[pos:pos+len(before)]==before,(item,section.ramAddress)
        section.data[pos:pos+len(before)]=bytes.fromhex(item['after'])
    patched=parsed.save(compress=True)
    check=ndspy.code.MainCodeFile(patched,0x02000000)
    for item in delta:
        a=int(item['address'],16);after=bytes.fromhex(item['after'])
        section=next(s for s in check.sections if s.ramAddress<=a and a+len(after)<=s.ramAddress+len(s.data))
        assert section.data[a-section.ramAddress:a-section.ramAddress+len(after)]==after
    assert progression()[-1]==300
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'arm9.bin').write_bytes(arm)
    (OUT/'party6_arm9_compressed.bin').write_bytes(patched)
    report=dict(passed=True,installed=False,design=CURRENT_DESIGN.name,
        design_sha256=hashlib.sha256(CURRENT_DESIGN.read_bytes()).hexdigest(),
        arm9_sha256=hashlib.sha256(arm).hexdigest(),
        pinned_arm9_sha256=hashlib.sha256(raw).hexdigest(),
        patched_party6_arm9_sha256=hashlib.sha256(patched).hexdigest(),
        changed_bytes=sum(len(bytes.fromhex(d['after'])) for d in delta),delta=delta,skill_tree_rows=rows,equipment_masks=masks,
        profiles=spec['profiles'],all_trees_covered=26,progression_total_per_vocation=300,
        save_migration_required=False,
        scope='Compiled data revision and compressed ARM9 round-trip only; full ROM and user saves untouched.')
    (OUT/'manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ('delta','profiles','skill_tree_rows','equipment_masks')},indent=2))
