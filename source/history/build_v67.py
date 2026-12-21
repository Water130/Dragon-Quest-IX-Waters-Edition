# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v67. Exact-size edits in the existing ROM and resident image."""
from v57_stage import worker, STAGE, safe_dir, stats
from build_v62 import fetch,locations,U,stream,SOURCE,ROOT,MARK
from install_party6 import sha,read,write
from journal67 import journal
from walk67 import walk
from actions67 import actions
import ndspy.code,ndspy.fnt,ndspy.codeCompression,os,struct,hashlib
V66='383810215279321c61f0a332a3828e1dc48a859ba4bc255a16e15323f1da9d3e'
OUT=STAGE/'v67'
Q=STAGE/'qa/journal67'
CANDIDATE=OUT/'Dragon Quest IX - Water Mod v67.nds'
SRC=['build_v67.py','journal67.py','walk67.py','swamp67.py','actions67.py','glyphs67.py','party6_field_hud.py','party6_field_hud_rom.py','party6_vocation_icon_colours.py']
def plan():
    edits=[]
    with SOURCE.open('rb') as f:
        head,t,fat,spans,ids=locations(f)
        a9=fetch(f,U(head,32),U(head,44))
        img=ndspy.code.MainCodeFile(a9,U(head,40))
        fs=ndspy.fnt.load(fetch(f,U(head,0x40),U(head,0x44)))
        start,end=spans[ids[MARK]]
        assert end-start==0x30000 and fetch(f,end-4,4)==bytes.fromhex('00000064')
        def ov(n):
            info=struct.unpack('<8I',fetch(f,U(head,0x50)+32*n,32))
            low,high=spans[info[6]]
            return info,low,high
        def put(a,old,new,overlay=None):
            if overlay is not None:
                info,lo,hi=ov(overlay)
                assert hi-lo==info[7]==info[2]
                pos=lo+a-info[1]
                assert lo<=pos and pos+len(new)<=hi
            elif 0x2790000<=a<0x27afffc:
                pos=start+a-0x2780000
                assert pos+len(new)<=end-4
            else:
                sec=next(s for s in img.sections if s.ramAddress<=a and a+len(new)<=s.ramAddress+len(s.data))
                assert a9.count(sec.data)==1
                pos=U(head,32)+a9.index(sec.data)+a-sec.ramAddress
            check=fetch(f,pos,len(old))
            assert len(new)==len(old) and check==old,(hex(a),old[:16].hex(),check[:16].hex())
            edits.append((pos,pos+len(old),bytes(new)))
        def empty(a,blob):put(a,bytes(len(blob)),blob)
        journal(put,empty)
        info,lo,hi=ov(2)
        assert hi-lo==info[2]==info[7] and info[1]==0x21536e0
        walk(put,empty,fetch(f,lo,hi-lo))
        actions(put,empty,fetch(f,start+0x10000,0x1800))
    patches=sorted(edits)
    assert all(x[1]<=y[0] for x,y in zip(patches,patches[1:]))
    return patches
