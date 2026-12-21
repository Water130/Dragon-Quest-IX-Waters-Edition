# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v89. 10 + floor(9*job_level/5), capped at 100."""
from build_v88 import *
V88='a1865bb06fd1ae183a4d886cac86bedbdb19f1622b1f31c45ac04e5a774da80c'
OUT=safe_dir(STAGE/'v89')
QA=safe_dir(STAGE/'qa'/'v89')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v89_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v88.nds'
PRIOR=ROOT/'build/party6/v88_release/manifest.json'
SOURCES=['build_v89.py']
def cap89(level):
    assert 1<=level<=99
    return min(100,10+9*level//5)

def plan(source):
    assert sha(source)==V88 and sha(original())==ORIGINAL_SHA
    previous=read(PRIOR)
    assert previous['installed'] and previous['sha256']==V88
    syms=previous['navigation']
    assert syms['title87']==0x27b9298 and syms['check87']==0x27b9784
    edits=[]
    with source.open('rb') as f:
        pos,block=resident(f,Reader(f))
        # Reuse the tail of the v87 resident menu reservation. Neither
        # call site can be assumed to have a free link register.
        stub=LIMIT-40
        assert block[stub-BASE:LIMIT-BASE]==bytes(40)
        # 205/1024 exceeds 1/5 by 1/5120. Even for 9*99 the
        # error is < 1/5, so every floor is exact on levels 1..99.
        for addr,reg in ((0x27b939c,'r2'),(0x27b9788,'r0')):
            old=asm(f'add r2,{reg},{reg},lsr #1;add r2,r2,#25',addr)
            off=addr-BASE
            assert block[off:off+8]==old
            head=asm(f'add r2,{reg},{reg},lsl #3;b {stub}',addr)
            # r3 is dead here in both title87 and check87. Keep their
            # original clamp to 100 and their existing handling of old SP.
            tail=asm(f'mov r3,#205;mul r2,r3,r2;mov r2,r2,lsr #10;add r2,r2,#10;b {addr+8}',stub)
            assert len(head)==8 and len(tail)==20
            edits.extend([(pos+off,8,head),(pos+stub-BASE,20,tail)])
            stub+=20
        assert stub==LIMIT
    return sorted(edits),syms
