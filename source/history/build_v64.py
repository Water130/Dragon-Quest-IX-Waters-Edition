# Historical Water’s Edition patch source. See README.md in this directory.
"""Generate per-item miniatures directly from the current DQ9 sprite and localized item tables."""
from v57_stage import STAGE,worker,stats
from build_loot_rates import ROOT,SOURCE
from build_mod import asm
from install_party6 import sha,read,write
from build_v62 import fetch,locations,stream,MARK,U
from extract_skill_text import archive
from party6_weapon_skill_icons import ICONS_8X8
import struct,os,subprocess,hashlib,ndspy.fnt,ndspy._common,ndspy.code,ndspy.codeCompression
V63='d722e19d2e0b27aaa48193fd4c2ba08dbaca6039c4075e7aa4ed9c6374d3ca50'
out=STAGE/'v64'
CANDIDATE=out/'Dragon Quest IX - Water Mod v64.nds'
BASE=0x2790000
END=0x27b0000
SHOP=BASE+0x800
GATE=0x23d6358
ARMOUR=0x21755bc
zig=ROOT.parent/'tools/zig-x86_64-windows-0.15.2/zig.exe'
def hkey(b):
    h=2166136261
    for ch in b.lower():h=((h^ch)*16777619)&0xffffffff
    return h
def rgb(v):return (v&31,v>>5&31,v>>10&31)
def colour(r,g,b):
    hi,lo=max(r,g,b),min(r,g,b)
    if hi<8:return 2
    if hi<13 and lo<5:return 4
    if lo>=19 and hi-lo<10:return 15
    if hi-lo<5:
        return 2 if hi<11 else 4 if hi<18 else 8 if hi<25 else 15
    if r>=b and r>=g:
        if b>g+3:return 12
        if g*4<r:return 9
        return 11 if g*4<r*3 else 13
    if g>=r and g>b and g*4>b*5:return 5 if g<26 else 13
    return 12 if r>g+3 else 7

def miniature(z):
    # Four native OAM rectangles, stored in scanline order within each cell.
    assert struct.unpack_from('<HHH',z,4)==(24,24,4)
    pal=[rgb(x)for x in struct.unpack_from('<16H',z,336)]
    def pixel(x,y):
        a=(20 if x<16 else 156) if y<16 else (228 if x<16 else 300)
        b=z[a+(y%16)*(8 if x<16 else 4)+(x%16)//2]
        return b>>((x&1)*4)&15
    dst=[]
    for j in range(10):
        for i in range(10):
            # Integer coverage of each source pixel within a 2.4 by 2.4 footprint.
            total=opaque=0
            c=[0,0,0]
            brightest=0
            for y in range(j*12//5,(j*12+16)//5):
                dy=min(y*5+5,j*12+12)-max(y*5,j*12)
                for x in range(i*12//5,(i*12+16)//5):
                    a=pixel(x,y)
                    if not a:continue
                    area=dy*(min(x*5+5,i*12+12)-max(x*5,i*12))
                    opaque+=area
                    if a==1:continue
                    total+=area
                    for k,v in enumerate(pal[a]):c[k]+=v*area
                    brightest=max(brightest,min(pal[a]))
            if opaque<30:v=0
            elif total<22:v=1
            elif brightest>=27 and total<44:v=15
            else:v=colour(*(v//total for v in c))
            dst.append(v)
    return bytes(x|(y<<4) for x,y in zip(dst[::2],dst[1::2]))
def skill_pixel(k,x,y):
    # Keep every original mask bit. Contrast the edge, grip and fittings.
    if k in (1,2,3):return (11 if y>=5 else 13) if x+y>7 and y>=4 or y>=5 else (15 if x+y<=7 else 7)
    if k==4:return (13 if y<=3 else 11)
    if k==5:return 11 if y<6 else 13
    if k==6:return 13 if y<2 or y>=6 else 11
    if k==7:return 15 if y<4 else (13 if y<6 else 11)
    if k==8:return (12 if x%3 else 15) if y<5 else 13
    if k in (9,10):return 11 if y>=4 else (15 if y<2 or x==1 else 8)
    if k==11:return 11 if y>1 else 13
    if k==12:return 15 if x==y or x+y==7 else 11
    if k==13:return 13 if x in (0,7) or y in (0,7) else 7
    return 13 if y<3 else 11
def art(get):
    names={};imgs={};pix=bytearray();missing=set();ambiguous=set()
    counts={}
    categories=["<'E>p<'e>es|Swords","Lances|Spears","Poignards|Knives","Baguettes|Wands",
        "Fouets|Whips","B<^a>tons|Staves|Staffs","Griffes|Claws","<'E>ventails|Fans",
        "Haches|Axes","Masses|Hammers","Boomerangs","Arcs|Bows","Boucliers|Shields",
        "Mains nues|Fisticuffs|Bare hands"]
    for k,icon in enumerate(ICONS_8X8):
        tile=[0]*100
        for y,line in enumerate(icon):
            for x,ch in enumerate(line):
                if ch=='#':tile[(y+1)*10+x+1]=skill_pixel(k+1,x,y)
        pix.extend(x|y<<4 for x,y in zip(tile[::2],tile[1::2]))
        for label in categories[k].lower().encode().split(b'|'):
            names[hkey(label)]=(k,label)
    tables=archive(get('data/prm/itemdt.gp2'))[1]
    for lang,d in tables:
        n=U(d,0)&4095
        base=len(d)-U(d,8)
        assert base==83684 and n==1423
        used=0
        for i in range(n):
            pos=12+i*32
            off=U(d,pos+4)
            if off==0xffffffff:continue
            label=d[base+off:d.index(0,base+off)]
            if not label:continue
            v=U(d,pos+16)
            ident=struct.unpack_from('<H',d,pos+24)[0]
            num=v&1023
            if num==999:num=(v>>10)&1023
            spr='data/ani/d_%c%03d.spr'%((v>>20)&255,num)
            if spr not in imgs:
                z=get(spr)
                if z is None:
                    missing.add(ident)
                    continue
                imgs[spr]=len(imgs)+14
                pix.extend(miniature(z))
            key=hkey(label)
            value=(imgs[spr],label.lower())
            if key in names and names[key]!=value:
                assert names[key][1]==label.lower(),(ident,label,names[key])
                ambiguous.add(key)
            else:names[key]=value
            used+=1
        counts[lang]=used
    assert len(tables)==5 and missing=={22125,22126}
    for key in ambiguous:del names[key]
    packed=b''.join(struct.pack('<IHH',k,v,len(label))for k,(v,label) in sorted(names.items()))
    return packed,bytes(pix),dict(counts=counts,sprites=len(imgs),names=len(names),ambiguous=len(ambiguous),missing=sorted(missing))
def compile_arm(keys,pix,meta):
    cache=STAGE/'v58'
    os.environ.update(ZIG_GLOBAL_CACHE_DIR=str(cache/'global'),ZIG_LOCAL_CACHE_DIR=str(cache/'local'),HOME=str(out))
    p=BASE+0x1800
    (out/'art64.h').write_text(f'#define COUNT {meta["names"]}\n#define IMAGES {meta["sprites"]+14}\n#define names ((const Name*){p:#x})\n#define pixels ((const u8*){p+len(keys):#x})\n')
    (out/'mod.ld').write_text('ENTRY(menu) SECTIONS { . = 0x02790000; .entry : { KEEP(*(.start)) } . = 0x02790800; .buy : { KEEP(*(.shop)) } . = 0x02790c00; .mod : { KEEP(*(.icons)) *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-fno-sanitize=all','-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin','-Tmod.ld','-I.', '-Wl,-e,menu','-o','mod.elf',str(ROOT/'tools/miniatures64.c')],cwd=out,check=True)
    elf=(out/'mod.elf').read_bytes()
    assert elf[:6]==b'\x7fELF\x01\x01' and U(elf,24)==BASE
    stride,count=struct.unpack_from('<HH',elf,46)
    code=bytearray(p-BASE)
    entries=[]
    for i in range(count):
        _,kind,flags,addr,offset,size=struct.unpack_from('<6I',elf,U(elf,32)+i*stride)
        if not flags&2:continue
        assert kind==1 and 0<size<={BASE:0x800,SHOP:0x400,BASE+0xc00:0xc00}[addr]
        code[addr-BASE:addr-BASE+size]=elf[offset:offset+size]
        entries.append(addr)
    assert entries==[BASE,SHOP,BASE+0xc00] and all(U(code,z-BASE) for z in entries)
    blob=bytes(code)+keys+pix
    assert len(blob)<END-BASE-4
    return blob.ljust(END-BASE-4,b'\0')+struct.pack('<I',0x64000000)
def plan():
    with SOURCE.open('rb') as f:
        head,t,fat,spans,ids=locations(f)
        fs=ndspy.fnt.load(fetch(f,U(head,0x40),U(head,0x44)))
        def get(name):
            i=fs.idOf(name)
            if i is None:return
            a,b=spans[i]
            return fetch(f,a,b-a)
        keys,pix,meta=art(get)
        blob=compile_arm(keys,pix,meta)
        start,end=spans[ids[MARK]]
        assert end-start==65536 and end==max(e for _,e in spans)
        assert U(head,0x80)==U(head,0x1000)==end and get(MARK)[-4:]==b'P6MQ'
        assert ndspy._common.crc16(head[:0x15e])==struct.unpack_from('<H',head,0x15e)[0]
        new=bytearray(head)
        for i in [0x80,0x1000]:struct.pack_into('<I',new,i,end+len(blob))
        struct.pack_into('<H',new,0x15e,ndspy._common.crc16(new[:0x15e]))
        assert end+len(blob)<2**(17+head[0x14])
        p=t+8*ids[MARK]+4
        changes=[(0,len(head),bytes(new)),(p,p+4,struct.pack('<I',end+len(blob))),(end,end,blob)]
        a9=fetch(f,U(head,32),U(head,44))
        img=ndspy.code.MainCodeFile(a9,U(head,40))
        def patch(a,b,c,overlay=None):
            if isinstance(b,str):b=asm(b,a)
            if isinstance(c,str):c=asm(c,a)
            if overlay is None:
                sec=next(s for s in img.sections if s.ramAddress<=a and a+len(c)<=s.ramAddress+len(s.data))
                assert a9.count(sec.data)==1
                pos=U(head,32)+a9.index(sec.data)+a-sec.ramAddress
            else:
                flags=struct.unpack('<8I',fetch(f,U(head,0x50)+32*overlay,32))
                lo,hi=spans[flags[6]]
                assert hi-lo==flags[7]==flags[2]
                pos=lo+a-flags[1]
                assert lo<=pos and pos+len(c)<=hi
            assert len(b)==len(c) and fetch(f,pos,len(b))==b,(hex(a),b.hex(),fetch(f,pos,len(b)).hex())
            changes.append((pos,pos+len(c),c))
        # Gate all calls from resident code. Before the marker resource loads,
        # every path keeps the original title, cursor and rendering behavior.
        first=asm(f'''ldrb ip,[r9,#1]; cmp ip,#78; cmpne ip,#88; bne done
            ldr ip,={END-4}; ldr ip,[ip]; cmp ip,#0x64000000; bne done
            push {{r0-r3,ip,lr}}; mov r0,r10; mov r1,r9; mov r2,r5; mov r3,r6
            bl {BASE}; mov r5,r0; pop {{r0-r3,ip,lr}}
          done: ldr r0,[sp,#0x34]; b 0x204dce8; .ltorg''',GATE)
        mid=GATE+len(first)
        second=asm(f'''ldr ip,={END-4}; ldr ip,[ip]; cmp ip,#0x64000000; bne original
            push {{r0-r3,ip,lr}}; bl {SHOP}; str r0,[sp,#4]; pop {{r0-r3,ip,lr}}
          original: b 0x204f42c; .ltorg''',mid)
        last=mid+len(second)
        third=asm(f'''ldr ip,={END-4}; ldr ip,[ip]; cmp ip,#0x64000000
            bxeq lr; b 0x217585c; .ltorg''',last)
        # VPC's catalogue has its own six category sprites. Limit suppression
        # to those six entries on the left side of overlay 4.
        vc=0x23d918c
        hide=asm(f'''ldr ip,={END-4}; ldr ip,[ip]; cmp ip,#0x64000000; bne keep
            ldr ip,=0x23d9ffc; ldr ip,[ip]; cmp ip,#4; bne keep
            ldr ip,[r1,#0x14]; cmp ip,#0x16000; bne keep
            ldrb ip,[r1,#0x22]; sub ip,ip,#5; cmp ip,#6; bxlo lr
          keep: b 0x205ac50; .ltorg''',vc)
        patch(vc,bytes(len(hide)),hide)
        patch(0x21fb010,'bl 0x205ac50',f'bl {vc}',23)
        patch(0x21f8480,'bl 0x204f42c',f'bl {mid}',23)
        # Disabled skills retain the original gray glyph and its palette.
        ic=GATE+len(first+second+third)
        gate=asm(f'''ldr ip,={END-4}; ldr ip,[ip]; cmp ip,#0x64000000
            beq 0x2790600; and r2,r2,#15; b 0x23d5dbc; .ltorg''',ic)
        stub=first+second+third+gate
        bridge=asm('''and r2,r2,#15; cmp r2,#15; bne 0x23d5dbc
            push {r0-r3,ip,lr}; mov r1,r0; mov r0,r10; mov r2,r5; mov r3,r6
            bl 0x2790c00; pop {r0-r3,ip,lr}; b 0x23d5e70''',0x2790600)
        assert not any(blob[0x600:0x600+len(bridge)])
        blob=blob[:0x600]+bridge+blob[0x600+len(bridge):]
        changes[2]=(end,end,blob)
        patch(0x23d5db8,'and r2,r2,#15',f'b {ic}')
        # Two more tiles for the equipment summary. Its left edge remains
        # at tile 9, so 23 tiles fit exactly on the 256 px display.
        table=U(head,0x50)
        ov=struct.unpack('<8I',fetch(f,table,32))
        lo,hi=spans[0]
        assert ov[0]==ov[6]==0 and ov[7]==0x1000000+hi-lo
        original=ndspy.codeCompression.decompress(fetch(f,lo,hi-lo))
        index=0x2177c24-ov[1]
        assert original[index:index+4]==asm('mov r2,#21',0x2177c24)
        wide=original[:index]+bytes([23])+original[index+1:]
        compact=ndspy.codeCompression.compress(wide)
        assert len(compact)==hi-lo-4 and ndspy.codeCompression.decompress(compact)==wide
        changes.extend([(lo,hi,compact+b'\xff'*4),(t+4,t+8,struct.pack('<I',hi-4)),
                        (table+28,table+32,struct.pack('<I',ov[7]-4))])
        assert table+28>=len(new)
        assert len(stub)<=168
        patch(GATE,bytes(len(stub)),stub)
        patch(0x204dce4,'ldr r0,[sp,#0x34]',f'b {GATE}')
        patch(0x2081cec,'bl 0x204f42c',f'bl {mid}')
        patch(ARMOUR,'bl 0x217585c',f'bl {last}',3)
        patch(0x23d58cc,'mov r1,#0x10000','mov r1,#0x30000')
        return sorted(changes),meta
