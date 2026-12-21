# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v90. Centre the SP icon and size the description pool for both jobs."""
from build_v89 import *
V89='eab0a37d1bde79162ccbe0163638cd9056daa4395bd483485500719224315954'
OUT=safe_dir(STAGE/'v90')
QA=safe_dir(STAGE/'qa'/'v90')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v90_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v89.nds'
PRIOR=ROOT/'build/party6/v89_release/manifest.json'
SOURCES=['build_v90.py','build_v89.py']
VA=0x21842a0
XY=(0x2186e30,0x2186e40)
def plan(source):
    import ndspy.codeCompression as blz
    assert sha(source)==V89 and sha(original())==ORIGINAL_SHA
    previous=read(PRIOR)
    assert previous['installed'] and previous['sha256']==V89
    syms=previous['navigation']
    with source.open('rb') as f:
        reader=Reader(f)
        start,end=reader.spans[13]
        packed=fetch(f,start,end-start)
        ov=bytearray(blz.decompress(packed))
        assert len(ov)==0x4440 and blz.compress(bytes(ov))==packed
        # The same draw call handles both screens and the L/R selection.
        # These are pixel constants added to the game's dynamic text anchors,
        # before converting to the renderer's 20.12 fixed-point coordinates.
        call=0x2186e6c
        assert ov[call-VA:call-VA+4]==asm(f"bl {syms['job87']}",call)
        for a,reg,value in [(XY[0],'r3',4),(XY[1],'r2',5)]:
            k=a-VA
            assert ov[k:k+4]==asm(f'add {reg},{reg},#3',a)
            ov[k:k+4]=asm(f'add {reg},{reg},#{value}',a)
        # Slot 2 of the five subheaps stores the tree descriptions. The
        # original 0xc00 can't hold 8-10 trees of 11 entries at 36 B each.
        # 0x1200 covers ten independent trees and the allocator header.
        pool=0x2187de0-VA
        assert U(ov,pool)==0xc00
        ov[pool:pool+4]=pack32(0x1200)
        new=blz.compress(bytes(ov))
        assert blz.decompress(new)==ov
        size=len(new)
        assert start+size<=reader.spans[14][0] and size>=len(packed)
        assert fetch(f,end,size-len(packed))==b'\xff'*(size-len(packed))
        fat=U(reader.head,0x48)+13*8+4
        overlay=U(reader.head,0x50)+13*32+28
        assert fetch(f,fat,4)==pack32(end)
        assert fetch(f,overlay,4)==pack32(0x1000000+len(packed))
    return sorted([(fat,4,pack32(start+size)),(overlay,4,pack32(0x1000000+size)),(start,size,new)]),syms
