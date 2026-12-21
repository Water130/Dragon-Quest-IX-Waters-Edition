# Historical Water’s Edition patch source. See README.md in this directory.
"""V86. Native two-row navigation for Jack's Knack and Alltrades Abbey."""
import os
os.environ['DQ9_SINGLE_MENU_WORKER']='1'
from build_v85 import *
V85='21772672a9602f5ab96c738207ab7b76e811bf71bd5158dc4ef6bf81a86940ca'
OUT=safe_dir(STAGE/'v86')
QA=safe_dir(STAGE/'qa'/'v86')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v86_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v85.nds'
PRIOR=ROOT/'build/party6/v85_release/manifest.json'

ENTRY=0x27b8000
BRIDGE=0x27bb080
SOURCES=['build_v86.py','menu86.c','dual79.c','combat79.inc','gauges79.inc']
def compile86(before):
    tools=ROOT/'tools'
    old=before['refund']
    (OUT/'menu86.h').write_text('#define START85 %d\n#define LABEL85 %d\n#define VOICE85 %d\n'%(old['start84'],old['label85'],old['voice85']))
    (OUT/'menu.ld').write_text('ENTRY(dispatch86) SECTIONS { . = 0x027b8000; .mod : { KEEP(*(.text.dispatch86)) KEEP(*(.text.*86)) *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')
    zig=ROOT.parent/'tools/zig-x86_64-windows-0.15.2/zig.exe'
    cache=STAGE/'v58'
    env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(cache/'global'),ZIG_LOCAL_CACHE_DIR=str(cache/'local'),HOME=str(OUT))
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-g','-fno-sanitize=all',
        '-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin',
        '-ffunction-sections','-fdata-sections','-I',tools,'-I',OUT,'-Tmenu.ld','-Wl,--gc-sections,-e,dispatch86','-o','menu.elf',str(tools/'menu86.c')],
        cwd=OUT,env=env,check=True)
    elf=(OUT/'menu.elf').read_bytes()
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
    return code,{k:symbols[k] for k in ('dispatch86','request86','cancel86','label86','prompt86')}
def plan(source):
    assert sha(source)==V85 and sha(original())==ORIGINAL_SHA
    before=read(PRIOR)
    assert before['installed'] and before['sha256']==V85
    edits=[]
    with source.open('rb') as f:
        r=Reader(f)
        pos,block=resident(f,r)
        def change(at,b,c):
            assert len(b)==len(c) and fetch(f,at,len(b))==b,(hex(at),b[:6])
            if b!=c:edits.append((at,len(b),c))
        assert not any(block[ENTRY-BASE:LIMIT-BASE])
        assert not any(block[BRIDGE-BASE:0xbb00])
        code,syms=compile86(before)
        change(pos+ENTRY-BASE,bytes(len(code)),code)
        info=struct.unpack('<8I',fetch(f,U(r.head,0x50)+3*32,32))
        assert info[:3]==(3,0x21536e0,199520) and info[6:]==(3,199520)
        def hook(a,old,new):
            loc=pos+a-BASE if a>=BASE else r.spans[3][0]+a-info[1]
            change(loc,asm(old,a),asm(new,a))
        for a,k,dest in [(0x27c80bc,'start84','request86'),(0x2155494,'voice85','prompt86'),(0x27c8108,'label85','label86')]:
            hook(a,f"bl {before['refund'][k]}",f"bl {syms[dest]}")
        cursor=BRIDGE
        def thunk(a,old,src):
            nonlocal cursor
            hook(a,old,f'b {cursor}')
            b=asm(src+'; .ltorg',cursor)
            change(pos+cursor-BASE,bytes(len(b)),b)
            cursor+=len(b)
        thunk(0x2157058,'bl 0x200f398',f"bl {syms['dispatch86']};cmp r0,#0;bne 0x21575c4;bl 0x200f398;b 0x215705c")
        thunk(0x21571fc,'mov r0,#0',f"mov r0,r7;bl {syms['cancel86']};b 0x21575c4")
        # A on row two and B are distinct outcomes in the new menus only.
        thunk(0x21556a0,'mvn r5,#0','ldr r5,=0x27bb200;ldr ip,[r5];cmp ip,r4;ldreq ip,[r5,#12];cmpeq ip,#1;moveq r5,#2;mvnne r5,#0;b 0x21556a4')
        assert cursor<=0x27bb200
    return sorted(edits),syms
