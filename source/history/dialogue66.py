# Historical Water’s Edition patch source. See README.md in this directory.
"""Double normal text only. Verify ARM9 execution on both sides of the patch."""
from v57_stage import worker
from build_v62 import fetch,U
from build_mod import asm
import ndspy.code
import itertools,struct

START=0x02065ce8
END=0x02065d34
# Keep the two fast paths at 16 and 24. R4 is reassigned at 02065d68.
# Only the fixed-point character accumulator uses the doubled step. The
# elapsed-time argument and the pause/choice interpreter are left intact.
EDITS=[
    (0x02065d00,'movne r4, #16','movne r4, #8'),
    (0x02065d10,'movne r4, #24','movne r4, #12'),
    (0x02065d14,'add r2, r3, r4, lsl #4','add r2, r3, r4, lsl #5'),
]
def locate(path):
    with path.open('rb') as f:
        header=fetch(f,0,48)
        start=U(header,32)
        arm=fetch(f,start,U(header,44))
    image=ndspy.code.MainCodeFile(arm,U(header,40))
    sec=next(s for s in image.sections if s.ramAddress<=START and END<=s.ramAddress+len(s.data))
    assert arm.count(sec.data)==1
    offset=arm.index(sec.data)+START-sec.ramAddress
    return start+offset,arm[offset:offset+END-START]

def patches(path):
    pos,block=locate(path)
    changes=[]
    for addr,before,after in EDITS:
        i=addr-START
        old,new=asm(before,addr),asm(after,addr)
        assert block[i:i+4]==old and len(new)==4 and new!=old
        changes.append((pos+i,pos+i+4,new))
    return changes
