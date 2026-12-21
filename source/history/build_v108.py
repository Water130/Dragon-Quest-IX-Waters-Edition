# Historical Water’s Edition patch source. See README.md in this directory.
"""Clear the two stale menu maps at the black hand-off to portable alchemy."""
from build_v107 import *
import subprocess
V107='f85ba759ecc0657987b9d548ca232ead516b91ab50e118705b56fa5db027681c'
OUT=safe_dir(STAGE/'v108')
QA=safe_dir(STAGE/'qa'/'v108')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v108_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v107.nds'
PRIOR=ROOT/'build/party6/v107_release/manifest.json'
SOURCES=['bars108.c','build_v108.py','build_v107.py','build_v82.py']
RESET_MAPS=0x27c5300
POT_SITE=0x21b1918
def clear_code():
    # State 3 -> 4, once after the main display has switched to the top
    # and before overlay 6 brings up BG1 & BG2. The old Misc. maps persist
    # until the first normal redraw. Leave BG3, palettes and tiles intact.
    return asm("""
        ldrb ip,[sl,#0x49]
        cmp ip,#2
        bne original
        ldr ip,=0x400006c
        ldrh ip,[ip]
        sub ip,ip,#0x8000
        cmp ip,#16
        bne original
        push {r0-r4,lr}
        mov r4,#256
        mov r0,#0
        mov r1,#0
        mov r2,#0
        mov r3,#0
        ldr ip,=0x600e800
      fill:
        stmia ip!,{r0-r3}
        subs r4,r4,#1
        bne fill
        pop {r0-r4,lr}
      original:
        b 0x203b4b0
        .ltorg
    """,RESET_MAPS)

def compile108():
    ENTRY=0x27c5400
    tools=ROOT/'tools'
    LIMIT=0x27c5f00
    (OUT/'xp.ld').write_text('ENTRY(init108) SECTIONS { . = 0x027c5400; .mod : { KEEP(*(.text.init108)) KEEP(*(.text.*108)) *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')
    zig=ROOT.parent/'tools/zig-x86_64-windows-0.15.2/zig.exe'
    cache=STAGE/'v58'
    env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(cache/'global'),ZIG_LOCAL_CACHE_DIR=str(cache/'local'),HOME=str(OUT))
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-g','-fno-sanitize=all',
        '-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin',
        '-ffunction-sections','-fdata-sections','-I',tools,'-I',OUT,'-Txp.ld','-Wl,--gc-sections,-e,init108','-o','xp.elf',str(tools/'bars108.c')],
        cwd=OUT,env=env,check=True)
    elf=(OUT/'xp.elf').read_bytes()
    assert elf[:6]==b'\x7fELF\x01\x01' and U(elf,24)==ENTRY
    stride,count=struct.unpack_from('<HH',elf,46)
    sections=[struct.unpack_from('<10I',elf,U(elf,32)+i*stride) for i in range(count)]
    symbols={};code=None
    for _,kind,flags,addr,offset,size,link,_,__,ent in sections:
        if flags&2 and size:
            assert code is None and kind==1 and addr==ENTRY and addr+size<=LIMIT
            code=elf[offset:offset+size]
        if kind==2:
            for j in range(offset,offset+size,ent):
                name,value=struct.unpack_from('<2I',elf,j)
                a=sections[link][4]+name
                if ENTRY<=value<LIMIT:symbols[elf[a:elf.index(0,a)].decode()]=value
    return code,{k:v for k,v in symbols.items() if k.endswith('108')}


def edits(source):
    assert sha(source)==V107 and sha(original())==ORIGINAL_SHA
    changes=[]
    with source.open('rb') as f:
        r=Reader(f)
        pos,block=resident(f,r)
        def put(at,old,new):
            assert fetch(f,at,len(old))==old and old!=new and len(new)==len(old)>0,hex(at)
            changes.append((at,len(old),new))
        code=clear_code()
        assert RESET_MAPS+len(code)<=0x27c5400
        put(pos+RESET_MAPS-BASE,bytes(len(code)),code)
        ov=struct.unpack('<8I',fetch(f,U(r.head,0x50)+32*17,32))
        lo,hi=r.spans[ov[6]]
        assert hi-lo==ov[2]==ov[7]
        put(lo-ov[1]+POT_SITE,asm('bl 0x203b4b0',POT_SITE),asm(f'bl {RESET_MAPS}',POT_SITE))
        xp,names=compile108()
        assert not any(block[0x27c5400-BASE:0x27c5f30-BASE])
        put(pos+0x27c5400-BASE,bytes(len(xp)),xp)
        # Reuse the same result widget and its VRAM upload and sound timing.
        for site,orig,name in [(0x27c82dc,0x27b1ee4,'init108'),(0x27c82f4,0x27b2274,'paint108')]:
            put(pos+site-BASE,asm(f'bl {orig}',site),asm(f'bl {names[name]}',site))
        off,_,ram,size=struct.unpack_from('<4I',r.head,32)
        arm=fetch(f,off,size)
        img=ndspy.code.MainCodeFile(arm,ram)
        sec,=[i.data for i in img.sections if i.ramAddress==0x23d3000]
        assert arm.count(sec)==1
        site=0x23d34ec
        put(off+arm.index(sec)+0x4ec,asm('bl 0x27b20f8',site),asm(f"bl {names['progress108']}",site))
    return sorted(changes)
