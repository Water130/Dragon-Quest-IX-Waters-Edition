# Historical Water’s Edition patch source. See README.md in this directory.
"""Vocation badges and matching small type for each victory gauge."""
from build_v109 import *
V109='1e8c4e677f06655ed9ac9056b2d85fdfb5b821ca2664687798ed0265b0825912'
OUT=safe_dir(STAGE/'v110')
QA=safe_dir(STAGE/'qa'/'v110')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v110_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v109.nds'
PRIOR=ROOT/'build/party6/v109_release/manifest.json'
SOURCES=['badges110.h','bars110.c','build_v110.py','build_v109.py','build_v82.py']
def compile110():
    ENTRY=0x27c5400
    tools=ROOT/'tools'
    LIMIT=0x27c5f00
    (OUT/'xp.ld').write_text('ENTRY(init110) SECTIONS { . = 0x027c5400; .mod : { KEEP(*(.text.init110)) KEEP(*(.text.*110)) *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')
    zig=ROOT.parent/'tools/zig-x86_64-windows-0.15.2/zig.exe'
    cache=STAGE/'v58'
    env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(cache/'global'),ZIG_LOCAL_CACHE_DIR=str(cache/'local'),HOME=str(OUT))
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Oz','-g','-fno-sanitize=all',
        '-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin',
        '-ffunction-sections','-fdata-sections','-I',tools,'-I',OUT,'-Txp.ld','-Wl,--gc-sections,-e,init110','-o','xp.elf',str(tools/'bars110.c')],
        cwd=OUT,env=env,check=True)
    elf=(OUT/'xp.elf').read_bytes()
    assert elf[:6]==b'\x7fELF\x01\x01' and U(elf,24)==ENTRY
    stride,count=struct.unpack_from('<HH',elf,46)
    sections=[struct.unpack_from('<10I',elf,U(elf,32)+i*stride) for i in range(count)]
    symbols={};code=None
    for _,kind,flags,addr,offset,size,link,_,__,ent in sections:
        if flags&2 and size:
            assert code is None and kind==1 and addr==ENTRY and addr+size<=LIMIT,(hex(addr),size,LIMIT-ENTRY)
            code=elf[offset:offset+size]
        if kind==2:
            for j in range(offset,offset+size,ent):
                name,value=struct.unpack_from('<2I',elf,j)
                a=sections[link][4]+name
                if ENTRY<=value<LIMIT:symbols[elf[a:elf.index(0,a)].decode()]=value
    return code,{k:v for k,v in symbols.items() if k.endswith('110')}


def edits(source):
    assert sha(source)==V109 and sha(original())==ORIGINAL_SHA
    changes=[]
    with source.open('rb') as f:
        r=Reader(f)
        pos,block=resident(f,r)
        def put(at,old,new):
            assert fetch(f,at,len(old))==old and old!=new and len(new)==len(old)>0,hex(at)
            changes.append((at,len(old),new))
        xp,names=compile110()
        prior=read(PRIOR)
        assert prior['installed'] and prior['sha256']==V109
        previous=prior['animated_levels']
        start=0x27c5400
        # The previous code ends before the separate per-lane state area.
        pad=0x27c5f00-start
        assert len(xp)<=pad
        put(pos+start-BASE,block[start-BASE:start-BASE+pad],xp.ljust(pad,b'\0'))
        for site,key in [(0x27c82dc,'init'),(0x27c82f4,'paint')]:
            before=asm(f"bl {previous[key+'109']}",site)
            after=asm(f"bl {names[key+'110']}",site)
            if before!=after:put(pos+site-BASE,before,after)
        off,_,ram,size=struct.unpack_from('<4I',r.head,32)
        arm=fetch(f,off,size)
        img=ndspy.code.MainCodeFile(arm,ram)
        sec,=[i.data for i in img.sections if i.ramAddress==0x23d3000]
        assert arm.count(sec)==1
        # Reuse the existing lead-in and preserve the original reward timing.
        assert fetch(f,off+arm.index(sec)+0x4c4,4)==asm('blo 0x27c5f40',0x23d34c4)
        for site,a,c in [(0x23d3200,f"b {previous['row109']}",f"b {names['row110']}"),
                        (0x23d34ec,f"bl {previous['progress109']}",f"bl {names['progress110']}")]:
            if a!=c:put(off+arm.index(sec)+site-0x23d3000,asm(a,site),asm(c,site))
    return sorted(changes)
