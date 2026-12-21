# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v92. Full definition vocation badges and taller dual job panels."""
from build_v91 import *
import ndspy.code
V91='8690207589777ca43f8aa78390c960d4bb4eb2a375534c0da529759f282d0d47'
OUT=safe_dir(STAGE/'v92')
QA=safe_dir(STAGE/'qa'/'v92')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v92_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v91.nds'
PRIOR=ROOT/'build/party6/v91_release/manifest.json'
SOURCES=['build_v92.py','panels92.c','dual79.c','party6_field_hud.py','build_v91.py','build_v89.py','build_v80.py','party6_vocation_icon_colours.py']
from party6_vocation_icon_colours import resources,pixel,palettes
TILES92=0x27b5000
COLORS92=0x27b5600
UPLOAD92=0x27b5680
PREP92=0x27b56c0
PAL92=0x27b5720
KEYS92=0x27b5760

def tiles():
    # The field uses tiled 4bpp. A glyph is row-major 16x16 4bpp.
    raw=resources()[1]
    result=bytearray()
    for v in range(1,13):
        t=raw[v*128:v*128+128]
        for y in range(16):
            for x in range(0,16,2):
                result.append(pixel(t,x,y)|(pixel(t,x+1,y)<<4))
    return bytes(result)

def plan(source):
    assert sha(source)==V91 and sha(original())==ORIGINAL_SHA
    previous=read(PRIOR)
    assert previous['installed'] and previous['sha256']==V91
    syms=previous['navigation']
    edits=[]
    with source.open('rb') as f:
        reader=Reader(f)
        offset,block=resident(f,reader)
        armoff,_,va,n=struct.unpack_from('<4I',reader.head,32)
        arm=fetch(f,armoff,n)
        pool,=[s.data for s in ndspy.code.MainCodeFile(arm,va).sections if s.ramAddress==0x23d5000]
        assert arm.count(pool)==1
        def put(pos,old,new):
            assert len(new)==len(old)>0 and fetch(f,pos,len(old))==old,(hex(pos),old[:8].hex(),fetch(f,pos,8).hex())
            edits.append((pos,len(old),new))
        def fix(a,old,new):
            pos=(offset+a-BASE if a>=BASE else armoff+a-va)
            put(pos,asm(old,a),asm(new,a))
        def add(a,data,limit):
            if isinstance(data,str):data=asm(data+'; .ltorg',a)
            assert a+len(data)<=limit
            put(offset+a-BASE,bytes(len(data)),data)
        # 64 bytes immediately below the existing protected font. Keep all
        # model leases below both palettes, including across scene reloads.
        assert U(pool,0x2c0)==0xe59f207c
        put(armoff+arm.index(pool)+0x344,pack32(0x3fe0),pack32(0x3fa0))
        font=fetch(f,armoff+0x20e7b08-va,32)
        assert font.hex()=='0000c618c618ff7f0a0f0a0fb5565a6bff7fff7fff7fff7fff7fa5140000ff7f'
        add(TILES92,tiles(),COLORS92)
        add(COLORS92,palettes()+font,UPLOAD92)
        # Same upload count, same font offset and length. Only the 8MiB
        # path gets the extra two 16-colour palettes.
        fix(0x2043320,'bl 0x20dc0f0',f'bl {UPLOAD92}')
        add(UPLOAD92,f"""
            ldr ip,=0x3fe0
            cmp r2,ip
            ldreq r1,={COLORS92}
            subeq r2,r2,#64
            moveq r3,#96
            b 0x20dc0f0
        """,PREP92)
        fix(0x27b9a0c,'b 0x27ba9a0',f'b {PREP92}')
        add(PREP92,f"""
            ldr r4,=0x27ae880
            sub r0,r0,r4
            ldr r1,={TILES92}
            add r0,r0,r1
            str r0,[sp]
            ldr r4,={KEYS92}
            ldr r1,=0x27bb600
            cmp r2,r1
            addne r4,r4,#4
            ldr r1,=0x27aee80
            cmp r3,r1
            ldr r1,=0x3fa0
            addne r1,r1,#32
            str r1,[r4]
            b 0x27b9aa8
        """,PAL92)
        assert not any(block[KEYS92-BASE:KEYS92-BASE+8])
        fix(0x27ba734,'moveq r7,#0x7c000000',f'beq {PAL92}')
        add(PAL92,f"""
            ldr r8,=0x27bb580
            ldr r8,[r8]
            cmp r5,r8
            ldr r8,={KEYS92}
            addne r8,r8,#4
            b 0x27ba738
        """,KEYS92)
        fix(0x27ba708,'addeq r0,r0,#0;addeq r2,r2,#1','addeq r0,r0,#1;addeq r2,r2,#2')
        fix(0x2041824,'b 0x27ba960','mov r2,#0x1000')
        panel92(f,reader,put,add,fix,syms)
    return sorted(edits),dict(syms,tiles92=TILES92,keys92=KEYS92,upload92=UPLOAD92)

ENTRY=0x27b2800
LIMIT92=0x27b3800
def compile92():
    tools=ROOT/'tools'
    LIMIT=LIMIT92
    (OUT/'menu.ld').write_text('ENTRY(begin92) SECTIONS { . = 0x027b2800; .mod : { KEEP(*(.text.begin92)) KEEP(*(.text.*92)) *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')
    zig=ROOT.parent/'tools/zig-x86_64-windows-0.15.2/zig.exe'
    cache=STAGE/'v58'
    env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(cache/'global'),ZIG_LOCAL_CACHE_DIR=str(cache/'local'),HOME=str(OUT))
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-g','-fno-sanitize=all',
        '-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin',
        '-ffunction-sections','-fdata-sections','-I',tools,'-I',OUT,'-Tmenu.ld','-Wl,--gc-sections,-e,begin92','-o','menu.elf',str(tools/'panels92.c')],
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
    return code,{k:v for k,v in symbols.items() if k.endswith('92')}

def panel92(f,reader,put,add,fix,syms):
    from build_v77 import spans,FIELD,RAISED
    from party6_field_hud import pixel as getpx,set_pixel
    code,s=compile92()
    assert all(k in s for k in ('begin92','top92','upload92','sprite92','card92'))
    print('panel',len(code),s)
    syms.update(s)
    add(ENTRY,code,LIMIT92)
    anchors=spans(reader)
    # Share a 4-tile footer between all six actors without moving the
    # minimap markers or the job icons. The first 64 rows stay per actor.
    # The digit writer skips transparent pixels, including the final
    # row. Never let a digit request a write past the 64-row raster.
    for anchor in (anchors[RAISED],anchors[FIELD]):
        digits=fetch(f,anchor+0x5b00,320)
        assert all(not any(digits[i+28:i+32]) for i in range(0,320,32))
    frame=fetch(f,anchors[RAISED]+0x2800,2048)
    assert fetch(f,anchors[FIELD]+0x2800,2048)==frame
    footer=bytearray(128)
    for y in range(8):
        for x in range(32):
            set_pixel(footer,x,y,getpx(frame,x if x<24 else x+11,48+y),32)
    add(0x27b5800,bytes(footer),0x27b5880)
    for base,a,stub in ((FIELD,0x27ba744,0x27b3800),(RAISED,0x27ba7ac,0x27b3880)):
        def field(o,old,new):
            put(anchors[base]+o,asm(old,base+o),asm(new,base+o))
        assert not any(fetch(f,anchors[base]+0x27c0,4))
        field(0x30,'mov r5,#0',f'b {stub}')
        add(stub,f"ldr r0,={base}; bl {s['begin92']}; mov r5,#0; b {base+0x34}",stub+0x40)
        field(0xd4,'mov r8,r0,lsl #12',f'b {stub+0x40}')
        add(stub+0x40,f"bl {s['top92']};mov r8,r0,lsl #12;b {base+0xd8}",stub+0x80)
        field(0x1d1c,'bl 0x20c5a90',f"bl {s['upload92']}")
        fix(a+8,f"bl {syms['card87']}",f"bl {s['card92']}")
        fix(a+0x1c,f"bl {syms['sprite87']}",f"bl {s['sprite92']}")
