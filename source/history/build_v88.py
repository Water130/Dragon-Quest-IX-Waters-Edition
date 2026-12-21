# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v88. 25 + floor(3*job_level/2), capped at 100."""
from build_v87 import *
V87='517aaef3503f180d94ad8292020fe2c9a5a515d77cf412d2d31f36479d7e91b0'
OUT=safe_dir(STAGE/'v88')
QA=safe_dir(STAGE/'qa'/'v88')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v88_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v87.nds'
PRIOR=ROOT/'build/party6/v87_release/manifest.json'
SOURCES=['build_v88.py']
def cap88(level):
    assert 1<=level<=99
    return min(100,25+3*level//2)

def plan(source):
    assert sha(source)==V87 and sha(original())==ORIGINAL_SHA
    previous=read(PRIOR)
    assert previous['installed'] and previous['sha256']==V87
    syms=previous['navigation']
    assert syms['title87']==0x27b9298 and syms['check87']==0x27b9784
    edits=[]
    with source.open('rb') as f:
        pos,block=resident(f,Reader(f))
        def patch(addr,expected,new):
            old=asm(expected,addr)
            payload=asm(new,addr)
            off=addr-BASE
            assert len(old)==len(payload) and block[off:off+len(old)]==old
            edits.append((pos+off,len(old),payload))
        # Two inlined reads of the displayed page level in vocations87.c.
        # Both leave the native 100 clamp and already-spent SP alone.
        patch(0x27b9398,'mov r3,#25;ldr r2,[r4,#0x90];add r2,r3,r2,lsl #1',
              'ldr r2,[r4,#0x90];add r2,r2,r2,lsr #1;add r2,r2,#25')
        patch(0x27b9788,'mov r2,#25;add r2,r2,r0,lsl #1',
              'add r2,r0,r0,lsr #1;add r2,r2,#25')
    return edits,syms
