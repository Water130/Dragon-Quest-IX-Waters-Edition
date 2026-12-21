# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v104. Replay the recovery cloud on the shared recipient's name."""
from build_v103 import *
import ndspy.narc
import subprocess
from pathlib import Path

V103='d888ef482763aee4bd22898398cfea178298e5092205414a385f366f91608bb9'
OUT=safe_dir(STAGE/'v104')
QA=safe_dir(STAGE/'qa'/'v104')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v104_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v103.nds'
PRIOR=ROOT/'build/party6/v103_release/manifest.json'
SOURCES=['build_v104.py','cloud104.c','build_v103.py','build_v102.py','build_v101.py','build_v79.py']
CODE104=0x27c9a00
LIMIT104=0x27cc000
TICKS=29
COL104=0x50004b2
TILES104=0x620b600

def art(r,arm):
    # Reuse both sprites of the battle archive. Each frame has a 16-byte
    # descriptor, linear low-nibble-first texels, then one shared palette.
    arc=ndspy.narc.NARC(r.getFileByName('data/bin/btarc.nsarc'))
    def sprite(k,count,w,h):
        b=arc.getFileByName('recovery_'+k+'.spr')
        assert struct.unpack_from('<HH',b,0)==(count,3)
        pos=4
        frames=[]
        for i in range(count):
            assert struct.unpack_from('<HH',b,pos)==(w,h)
            pos+=16
            frames.append([v for t in b[pos:pos+w*h//2] for v in (t&15,t>>4)])
            pos+=w*h//2
        assert U(b,pos)==16
        return frames,struct.unpack_from('<16H',b,pos+4)
    (cloud,),cp=sprite('waku',1,32,32)
    nums,np=sprite('num',10,8,16)
    assert all(not any(d[:32]) for d in nums)
    # Choose the closest of the native shades in the seven free slots.
    colors=[np[1],np[3],np[6],cp[1],cp[11],cp[9],cp[4]]
    def rgb(x):return [(x>>k)&31 for k in (0,5,10)]
    def convert(p,first,last):
        def match(x):
            return 9+min(range(first,last),key=lambda j:sum((a-b)**2 for a,b in zip(rgb(x),rgb(colors[j]))))
        return [match(x) if i else 0 for i,x in enumerate(p)]
    cloud_map=convert(cp,3,7)
    num_map=convert(np,0,3)
    # The upper screen uses 3D. Read its spring constants and five digit
    # keyframes from this ROM and tabulate the same progression for BG3_B.
    v=U(arm,0x3a558)
    decay=struct.unpack_from('<f',arm,0x3a0c0)[0]
    key=U(arm,0x3a468)-0x2000000
    pulse=struct.unpack_from('<5I',arm,key)
    assert v==0x1333 and pulse==(2048,4096,4096,4096,2048)
    speed=0x333
    samples=[]
    for remaining in range(36,5,-1):
        v+=speed
        speed=int(decay*(speed+((4096-v)>>1)))
        if remaining>34:continue
        side=min(28,(26*v+2048)>>12)
        def coord(x):
            i=x-(32-side)//2
            return (32*i+16)//side if 0<=i<side else 0
        # Horizontal centre x=40. Vertical centre y=row+14. A transparent
        # top/left source edge allows padding without any scratch mask.
        samples.append([coord(x) for x in range(32)])
    assert len(samples)==TICKS and not any(cloud[:32]) and not any(cloud[::32])
    def faded(c,a):
        return sum(((j*a+6*(31-a)+15)//31)<<(5*k) for k,j in enumerate(rgb(c)))
    def indices(n,m):
        return [[(n*x+n//2)//(n+zoom*m) for x in range(n+zoom*m)] for zoom in range(4)]
    def fmt(data):
        if isinstance(data,int):return str(data)
        return '{'+','.join(fmt(x) for x in data)+'}'
    tables={
        'u16 places[4]':[1000,100,10,1],
        'u8 pulse[5]':[round(p*3/4096) for p in pulse],
        'u8 sx[4][14]':indices(8,2),
        'u8 sy[4][21]':indices(12,3),
        'u8 sample[29][32]':samples,
        'u8 puff[1024]':[cloud_map[x] for x in cloud],
        'u8 digits[10][96]':[[num_map[x] for x in d[32:]] for d in nums],
        'u16 fade[5][7]':[[faded(c,a) for c in colors] for a in (31,28,21,14,7)]
    }
    return ''.join(f'static const {k}={fmt(t)};\n' for k,t in tables.items())

def compile104(header):
    zig=ROOT.parent/'tools/zig-x86_64-windows-0.15.2/zig.exe'
    cache=STAGE/'v58'
    os.environ.update(ZIG_GLOBAL_CACHE_DIR=str(cache/'global'),ZIG_LOCAL_CACHE_DIR=str(cache/'local'),HOME=str(OUT))
    (OUT/'cloud104.h').write_text(header,encoding='ascii')
    (OUT/'cloud.ld').write_text(f'ENTRY(animate) SECTIONS {{ . = {CODE104}; .mod : {{ *(.text*) *(.rodata*) }} /DISCARD/ : {{ *(.ARM.exidx*) *(.eh_frame*) *(.comment*) }} }}')
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-g','-fno-sanitize=all','-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin','-I.','-Wl,-T,cloud.ld','-Wl,-e,animate','-o','cloud.elf',str(ROOT/'tools/cloud104.c')],cwd=OUT,check=True)
    elf=(OUT/'cloud.elf').read_bytes()
    assert elf[:6]==b'\x7fELF\x01\x01'
    stride,count=struct.unpack_from('<HH',elf,46)
    entries=[struct.unpack_from('<10I',elf,U(elf,32)+i*stride) for i in range(count)]
    names={};body=b''
    for _,kind,flags,addr,offset,size,link,_,__,ent in entries:
        if flags&2 and size:
            assert kind==1 and addr==CODE104 and addr+size<=LIMIT104 and not body,(kind,flags,hex(addr),size)
            body=elf[offset:offset+size]
        if kind==2:
            for j in range(offset,offset+size,ent):
                name,value=struct.unpack_from('<2I',elf,j)
                a=entries[link][4]+name
                if CODE104<=value<LIMIT104:names[elf[a:elf.index(0,a)].decode()]=value
    assert names['animate']==U(elf,24) and 'prepare' in names and body
    return body,names

def edits(source):
    assert sha(source)==V103 and sha(original())==ORIGINAL_SHA
    off,arm,img,_=parts(source)
    sect,=[s for s in img.sections if s.ramAddress==0x27b0000]
    assert arm.count(bytes(sect.data))==1 and LIMIT104<=sect.ramAddress+len(sect.data)
    pos=off+arm.index(bytes(sect.data))-sect.ramAddress
    with source.open('rb') as f:
        blob,names=compile104(art(Reader(f),arm))
        old=bytearray(LIMIT104-TRIGGER)
        for a,b in sections103():old[a-TRIGGER:a-TRIGGER+len(b)]=b
        assert fetch(f,pos+TRIGGER,len(old))==old
        updated=bytearray(old)
        def setcode(a,last,data):
            assert a+len(data)<=last
            updated[a-TRIGGER:last-TRIGGER]=data.ljust(last-a,b'\0')
        def change(a,last,op,new):
            # Locations of v103 instructions are fixed by the ROM digest.
            for site in range(a,last,4):
                if old[site-TRIGGER:site-TRIGGER+4]==asm(op,site):
                    updated[site-TRIGGER:site-TRIGGER+4]=asm(new,site)
                    return
            raise ValueError(op)
        # A second tagged result may arrive while our first bubble is still
        # in front. Keep the menu guard unless the map contains our tiles.
        old_trigger=dict(sections103())[TRIGGER]
        test=TRIGGER+old_trigger.index(asm('cmp r7,r8',TRIGGER))
        change(TRIGGER,FILTER,'cmp r7,r8',f'b {GLYPHS}')
        change(TRIGGER,FILTER,'mov r0,#36',f'mov r0,#{TICKS}')
        # Filter only the name run (x=40, y=top+1); show both action lines.
        change(FILTER,RENDER,'cmp r1,#179','cmp r1,#40')
        change(FILTER,RENDER,'cmpne r2,#13','mov r2,r2')
        setcode(RENDER,COMPOSE,asm(f"""
            ldr ip,={STATE103}
            ldr r0,[ip]
            ldr r1,[ip,#16]
            orrs r0,r0,r1
            popeq {{r4-r11,pc}}
            sub sp,sp,#4
            bl {names['animate']}
            add sp,sp,#4
            pop {{r4-r11,pc}}
            .ltorg
        """,RENDER))
        setcode(COMPOSE,NEWROUND,asm(f"b {names['prepare']}",COMPOSE))
        setcode(GLYPHS,STATE103,asm(f"""
            cmp r7,r8
            beq resume
            sub r8,r8,#2
            cmp r7,r8
            bne resume
            ldr ip,={STATE103}
            ldr ip,[ip,#16]
            cmp ip,#0
            moveq ip,#0
            ldrhne ip,[ip]
            ldr r8,=0x51b0
            cmp ip,r8
          resume:
            b {test+4}
            .ltorg
        """,GLYPHS))
        setcode(CODE104,LIMIT104,blob)
        assert len(updated)==len(old)
        return [(pos+TRIGGER,len(old),bytes(updated))]
