# Historical Water’s Edition patch source. See README.md in this directory.
"""v66. Restore the original title backgrounds before drawing the label closer.
Keep the v65 sources frozen to allow reproducible archival builds."""
from v57_stage import worker, STAGE, stats, safe_dir
from build_v62 import fetch,locations,U,stream,SOURCE,ROOT
from party6_battle_ui_assets import pac_entries,pack_pac
from extract_skill_text import archive
from install_party6 import sha,read,write
from title65_lz import encode
from pathlib import Path
import tempfile, struct, os, sys, hashlib, subprocess
import ndspy.fnt,ndspy._common

from install_party6 import original,ORIGINAL_SHA
from dialogue66 import patches as text_edits,verify_speed
V65='c1775c380ac6c371b5636b5311518bfa6e20d07c2a0d9f7096e50dee4ec2092d'
OUT=STAGE/'v66'
Q=STAGE/'qa/speed66'
CANDIDATE=OUT/'Dragon Quest IX - Water Mod v66.nds'
FILES=['data/menu/bg_up'+s+'.gp2' for s in ('','1','2')]
SRC=['dialogue66.py','title66.cjs','title65_lz.py','build_v66.py']
LANGS=['fr','en','it','de','es']
def bounds(a,b):
    # The 768 8x8 tiles are stored sequentially. Protect every pixel outside
    # the title label and require identical tilemap, palette and PAC headers.
    left=255;right=0;top=191;bottom=0;count=0
    assert len(a)==len(b)==51568
    assert a[:96]==b[:96] and a[96+49152:]==b[96+49152:]
    for i,(before,after) in enumerate(zip(a[96:96+49152],b[96:96+49152])):
        if before==after:continue
        x=(i//64%32)*8+i%8;y=i//2048*8+(i//8)%8
        assert 60<=x<=195 and 102<=y<=122 and after!=0
        left=min(left,x);right=max(right,x);top=min(top,y);bottom=max(bottom,y)
        count+=1
    assert 1350<count<=3000 and abs(left+right-255)<=2
    return dict(pixels=count,rect=[left,top,right,bottom])
def mapfiles(f):
    head,t,fat,spans,ids=locations(f)
    start,l=struct.unpack_from('<II',head,64)
    fs=ndspy.fnt.load(fetch(f,start,l))
    return head,t,fat,spans,[fs.idOf(n) for n in FILES]
def prepare_labels(raws,work):
    for path,raw in zip(FILES,raws):
        codec,items=archive(raw)
        assert codec==0 and set(n for n,v in items)=={Path(path).stem+'_'+l+'.pac' for l in LANGS}
        for name,pac in items:
            es,tail=pac_entries(pac)
            art,pal,layout=[x[2] for x in es]
            assert pack_pac(es,tail)==pac and art[:4]==b'CHAR' and pal[:4]==b'PALT' and layout[:4]==b'SCRN'
            assert struct.unpack_from('<768H',layout,16)==tuple(range(768))
            (work/(name+'.test')).write_bytes(art[16:]+pal[12:]+layout[16:])
    runtime=Path(sys.executable).parent.parent/'node'
    env={**os.environ,'NODE_PATH':str(runtime/'node_modules')}
    subprocess.run([runtime/'bin/node.exe',ROOT/'tools/title66.cjs'],cwd=work,env=env,check=True,timeout=40)
def pack(raw,work):
    # Preserve the original name table, archive order and per-member LZ10 codec.
    offset=struct.unpack_from('<H',raw,10)[0]*4
    meta=U(raw,16)
    assert offset==128 and meta*4+offset==len(raw)
    out=bytearray(raw[:offset])
    items=archive(raw)[1]
    result={}
    for i,(name,pac) in enumerate(items):
        data=(work/(name[:-4]+'.tiles')).read_bytes()
        assert len(data)==49152
        target=pac[:96]+data+pac[96+49152:]
        result[name]=bounds(pac,target)
        chunk=encode(target)
        a,b=struct.unpack_from('<II',raw,28+12*i)
        assert U(raw,offset+4*(a&0xffffff))==len(pac)*8+1
        struct.pack_into('<II',out,28+i*12,(a&0xff000000)|((len(out)-offset)//4),(b&0xff000000)|len(chunk))
        out.extend(chunk)
        out.extend(bytes((-len(out))%4))
    struct.pack_into('<I',out,16,(len(out)-offset)//4)
    check=dict(archive(bytes(out))[1])
    assert len(check)==5
    for name,pac in items:
        assert bounds(pac,check[name])==result[name]
        assert check[name][96:96+49152]==(work/(name[:-4]+'.tiles')).read_bytes()
    return bytes(out),result
def build():
    start=worker.check()
    assert sha(SOURCE)==V65
    safe_dir(OUT);safe_dir(Q)
    if CANDIDATE.exists():
        m=read(OUT/'manifest.json')
        assert not m['installed'] and sha(CANDIDATE)==m['candidate_sha256']
    assert sha(original())==ORIGINAL_SHA
    with original().open('rb') as f:
        _,_,_,source_spans,source_ids=mapfiles(f)
        old=[fetch(f,lo,hi-lo) for lo,hi in (source_spans[i] for i in source_ids)]
    with SOURCE.open('rb') as f:
        head,t,fat,spans,ids=mapfiles(f)
        first=spans[ids[0]][0]
        tail=spans[ids[-1]+1][0]
        for i in ids:
            lo,hi=spans[i]
            pad=spans[i+1][0]-hi
            assert 0<=pad<512 and lo%512==0 and fetch(f,hi,pad)==b'\xff'*pad
    with tempfile.TemporaryDirectory(dir=Q,prefix='labels-') as tmp:
        work=Path(tmp)
        prepare_labels(old,work)
        packed=[pack(r,work) for r in old]
    table=bytearray(fat)
    data=bytearray()
    for i,(payload,report) in zip(ids,packed):
        off=first+len(data)
        struct.pack_into('<II',table,i*8,off,off+len(payload))
        data.extend(payload)
        data.extend(b'\xff'*((-len(data))%512))
    delta=first+len(data)-tail
    assert abs(delta)<16384 and delta%512==0
    for i,(lo,hi) in enumerate(spans):
        if i in ids:continue
        assert hi<=first or lo>=tail
        if lo>=tail:struct.pack_into('<II',table,i*8,lo+delta,hi+delta)
    end=max(r for _,r in spans)
    assert U(head,0x80)==U(head,0x1000)==end and end+delta<2**(17+head[0x14])
    header=bytearray(head)
    for pos in (128,4096):struct.pack_into('<I',header,pos,end+delta)
    struct.pack_into('<H',header,0x15e,ndspy._common.crc16(header[:0x15e]))
    patches=[(0,len(head),header),(t,t+len(fat),table),(first,tail,data)]
    patches=sorted(patches+text_edits(SOURCE))
    partial=OUT/'title.partial'
    assert not partial.exists()
    try:
        worker.check()
        with partial.open('xb') as f:digest=stream(patches,f)
        assert sha(partial)==digest==stream(patches) and sha(SOURCE)==V65
        assert partial.stat().st_size==SOURCE.stat().st_size+delta
        with partial.open('rb') as f:
            h,_,_,newspans,newids=mapfiles(f)
            assert ids==newids and len(spans)==len(newspans)
            assert ndspy._common.crc16(h[:0x15e])==struct.unpack_from('<H',h,0x15e)[0]
            for i,(lo,hi) in enumerate(spans):
                a,b=newspans[i]
                if i in ids:
                    assert fetch(f,a,b-a)==packed[ids.index(i)][0]
                else:
                    adj=delta if lo>=tail else 0
                    assert (lo+adj,hi+adj)==(a,b)
        arm=verify_speed(SOURCE,partial)
        os.replace(partial,CANDIDATE)
    finally:
        if partial.exists():partial.unlink()
    m=dict(installed=False,version=66,base_sha256=V65,candidate_sha256=digest,delta=delta,arm=arm,
           archives=FILES,changes={k:v for _,report in packed for k,v in report.items()},
           unchanged_file_count=len(spans)-len(ids),resources=[start,worker.check()],
           source_files={n:sha(ROOT/'tools'/n)for n in SRC})
    write(OUT/'manifest.json',m)
    print(digest,delta,arm,m['changes']['bg_up_fr.pac'])
