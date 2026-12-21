# Historical Water’s Edition patch source. See README.md in this directory.
"""v72. Split Divine Dagger artwork from the vanilla bronze knife, all languages."""
from v57_stage import worker, STAGE, safe_dir, stats
from install_party6 import ROOT,TARGET,read,sha,write,original,ORIGINAL_SHA
from build_v69 import Reader,fetch,U
from build_v61 import parts
from build_v64 import MARK,hkey,asm
from extract_skill_text import archive,region
import ndspy.fnt,ndspy._common,ndspy.lz10,ndspy.codeCompression,struct,hashlib,os,zlib
from divine72 import sprite,weapon,glyph,BRONZE,DIVINE,SPR

V71='94936a03a104b776a08d2e11f107c036709f86c30d164b7c6dee92b7fd5961d0'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v71.nds'
SRC=TARGET if sha(TARGET)==V71 else PREV
OUT=safe_dir(STAGE/'v72')
QA72=safe_dir(STAGE/'qa'/'divine72')
REPORT=ROOT/'build/party6/v72_release'
CANDIDATE=OUT/TARGET.name
PACKS={'data/pack_lv5/chara_pc.gp2':'p','data/pack_lv5/chara_pd.gp2':'d'}
ITEMS=('data/prm/itemdt.gp2','data/prm/itemdt_w.gp2')
PRESPR=SPR.replace('052','051')
OLD=0x0770cc33
NEW=(OLD&~0xfffff)|52|(52<<10)
SCRIPTS=('build_v72.py','divine72.py')
def pack32(*x):return struct.pack('<'+'I'*len(x),*x)
def pad(x,n=4,fill=b'\0'):return x+fill*((-len(x))%n)
def lz(x):
    z=pack32(len(x)*8+1)+ndspy.lz10.compress(x)[4:]
    assert region(z)==x
    return z
def row(data,ident):
    n=U(data,0)&4095
    i,=[12+j*32 for j in range(n) if (U(data,36+j*32)&65535)==ident]
    assert U(data,i+16)==OLD
    p=len(data)-U(data,8)+U(data,i+4)
    return i,data[p:data.index(0,p)]
def table(gp,labels):
    codec,content=archive(gp)
    assert codec==0 and len(content)==5
    at=struct.unpack_from('<H',gp,10)[0]*4
    prefix=bytearray(gp[:at])
    body=bytearray()
    for i,(name,raw) in enumerate(content):
        p,label=row(raw,DIVINE)
        q,bronze=row(raw,BRONZE)
        assert label!=bronze
        lang=name[-6:-4]
        assert labels.setdefault(lang,(label,bronze))==(label,bronze)
        changed=raw[:p+16]+pack32(NEW)+raw[p+20:]
        chunk=lz(changed)
        r,s=struct.unpack_from('<2I',prefix,28+12*i)
        struct.pack_into('<2I',prefix,28+12*i,(r&0xff000000)|len(body)//4,(s&0xff000000)|len(chunk))
        body.extend(pad(chunk))
    struct.pack_into('<I',prefix,16,len(body)//4)
    return bytes(prefix+body)

def huffman8(src,plain):
    # Streaming character banks are decoded in chunks. Keep the original
    # full 8-bit Huffman tree, repacking the updated CRC-sorted index.
    size=2*(src[0]+1)
    codes={}
    def visit(node,bits,length):
        desc=src[node]
        for i in (0,1):
            child=(node&~1)+((desc&63)+1)*2+i
            assert child<size
            if desc&(128>>i):codes[src[child]]=(2*bits+i,length+1)
            else:visit(child,2*bits+i,length+1)
    visit(1,0,0)
    out=bytearray(src[:size]);v=n=0
    for ch in plain:
        bits,l=codes[ch]
        v=v<<l|bits
        n+=l
        while n>=32:
            n-=32
            out.extend(pack32(v>>n))
            v&=(1<<n)-1
    if n:out.extend(pack32(v<<(32-n)))
    return bytes(out)
def pack(gp,k):
    # Keep every existing compressed member verbatim and append one model.
    n=U(gp,4)&4095
    name=k+'_w052.nsbmd'
    raw=dict(archive(gp)[1])
    assert name not in raw and len(raw)==n
    model=weapon(raw[k+'_w051.nsbmd'],k)
    no,do=struct.unpack_from('<HH',gp,8)
    no*=4;do*=4
    from extract_skill_text import decode
    assert U(gp,20)==n*96+3 and U(gp,16)*4==len(gp)-do
    idx=decode(gp[24:no],12*n,3)
    records=list(struct.iter_unpack('<III',idx))
    names=region(gp[no:do])
    at=len(names)
    assert at<65536
    names=pad(names+name.encode()+b'\0')
    compressed=pad(lz(names))
    body=gp[do:]
    chunk=lz(model)
    records.append((zlib.crc32(name.encode()),(len(body)//4)|((at&255)<<24),len(chunk)|((at>>8)<<24)))
    records.sort()
    plain=b''.join(pack32(*t) for t in records)
    n+=1
    head=bytearray(gp[:24])
    encoded=huffman8(gp[24:no],plain)
    assert decode(encoded,len(plain),3)==plain
    offset=24+len(encoded)
    struct.pack_into('<H',head,4,0xb000|n)
    struct.pack_into('<4HII',head,8,offset//4,(offset+len(compressed))//4,n*3,len(names)//4,
                     (len(body)+len(pad(chunk)))//4,len(plain)*8+3)
    return bytes(head)+encoded+compressed+body+pad(chunk)

def miniatures(data,labels):
    z=bytearray(data)
    at=0x10000
    keys=at+0x1800
    count=5841
    pix=keys+count*8
    lookup={h:(keys+i*8+4,v,l) for i,(h,v,l) in enumerate(struct.iter_unpack('<IHH',z[keys:pix]))}
    assert len(lookup)==count
    changes=set()
    for divine,bronze in labels.values():
        adr,idx,length=lookup[hkey(divine)]
        assert length==len(divine) and idx==lookup[hkey(bronze)][1]==568
        changes.add(adr)
    assert len(changes)==4
    # These two tiles are identical. Merge their name references without
    # changing any pixels outside the dagger. Keep both ARM bounds untouched.
    assert z[pix+512*50:pix+513*50]==z[pix+514*50:pix+515*50]
    for adr,idx,length in lookup.values():
        if idx==514:struct.pack_into('<H',z,adr,512)
    for p in changes:struct.pack_into('<H',z,p,514)
    assert len(glyph())==50
    z[pix+514*50:pix+515*50]=glyph()
    return bytes(z)

WALK='water/walk6.bin'
LEVELS=[f'data/prm/level{i}.bin' for i in range(1,13)]
def raise_mp(data):
    from inspect_rom import tagged
    z=bytearray(data)
    rows=[r for r in tagged(data)['records'] if r['tag']==102]
    assert len(rows)==99
    for row in rows:
        p=((row['offset']+9)&~3)+36
        n=row['values'][9]
        assert U(z,p)==n and 0<n<=500
        struct.pack_into('<I',z,p,n*3//2)
    return bytes(z)
def bank13(count):
    for j in range(count):
        tile=(0x100,0x120,0x128)[j]
        yield 8*j,struct.pack('<HH',tile|0x9000,0x8080),struct.pack('<HH',tile|0xd000,0x8080)
def graphics(z,pos,count):
    z=bytearray(z)
    for j,old,new in bank13(count):
        assert z[pos+j:pos+j+4]==old
        z[pos+j:pos+j+4]=new
    return bytes(z)
def transitions():
    # Three UI scans use physical IDs, not six consecutive array indices.
    # 0..3, E9, EA. Skip the automatic guest CE. The native lookup ignores
    # absent actors. The status diff path retains native command reformatting.
    for reg,cave,sites in [('r6',0x23d6228,[0x217456c,0x217579c]),('r5',0x23d6238,[0x2176028])]:
        fn=asm(f'add {reg},{reg},#1; cmp {reg},#4; moveq {reg},#233; bx lr',cave)
        yield None,cave,bytes(len(fn)),fn
        for at in sites:
            yield 0,at,asm(f'add {reg},{reg},#1; cmp {reg},#4',at),asm(f'bl {cave}; cmp {reg},#235',at)
    # Church left-hand list only. Preserve four-member and smaller layouts.
    # Bring the extended box above the dialogue and remove excess bottom padding.
    site=0x215b8c8
    yield 3,site,asm('''smulbb r0,r0,ip; add r2,r0,#31; asr r0,r2,#2
        add r0,r2,r0,lsr #29; strh ip,[r1,#0x94]; asr r0,r0,#3
        strh r0,[r1,#0x96]; mov r3,#1; strh r3,[r1,#0x98]; mov r2,#2
        strh r2,[r1,#0x9a]''',site),asm('''cmp r0,#5; smulbb r0,r0,ip
        addlo r0,r0,#31; addhs r0,r0,#23; strh ip,[r1,#0x94]; lsr r0,r0,#3
        strh r0,[r1,#0x96]; mov r3,#1; str r3,[r1,#0x98]; mov r2,#2
        strhlo r2,[r1,#0x9a]''',site)
    # Sub OBJ 9 belongs to the scrolling treasure map label. Move only
    # companion five to unused bank 13, including both relocated renderers.
    yield None,0x23d1960,pack32(0x5000720),pack32(0x50007a0)
    site=0x23d18f8
    yield None,site,asm('strh r3,[r1,#32]',site),asm('strh r3,[r1,#-96]',site)
    yield None,0x23d1958,bytes([9,10,0,0]),bytes([13,10,0,0])
    for module,start,count in [(2,0x2170804,3),(3,0x2182064,2)]:
        for j,old,new in bank13(count):
            yield module,start+j,old,new
    # Events occupy overlay 1. Its dialogue bar must use the relocatable
    # walk renderer just like overlay 0. Keep native visibility and 1-4 paths.
    gate=0x23d9f58
    yield None,gate,asm('cmp r0,#0; beq 0x23dff08',gate),asm('cmp r0,#1; bls 0x23dff08',gate)
    # Mode 2 is the field shortcut. Fade both displays before the original
    # state 1 waits for completion and starts VRAM reassignment. Modes 0/1
    # still take the original inn / recipe branches. Use the verified free
    # bytes after world_hud.FREE, ending before 023D6A00.
    cave,site=0x23d69d0,0x21b15f8
    code=asm('''cmp r0,#2; beq shortcut
        cmp r0,#0; b 0x21b15fc
      shortcut:
        mov r0,r5; mvn r1,#15; mov r2,#8
        bl 0x203b238; b 0x21b1654''',cave)
    assert cave+len(code)<=0x23d6a00
    yield None,cave,bytes(len(code)),code
    yield 17,site,asm('cmp r0,#0',site),asm(f'b {cave}',site)

def plan(src):
    assert sha(src)==V71
    with src.open('rb') as f:
        r=Reader(f)
        h=bytearray(r.head)
        s,l,t,n=struct.unpack_from('<4I',h,64)
        assert ndspy.fnt.save(r.fs)==fetch(f,s,l)
        labels={}
        replacements={r.fs.idOf(k):table(r.getFileByName(k),labels) for k in ITEMS}
        replacements.update({r.fs.idOf(k):raise_mp(r.getFileByName(k)) for k in LEVELS})
        assert set(labels)=={'fr','en','es','de','it'}
        for key,prefix in PACKS.items():
            replacements[r.fs.idOf(key)]=pack(r.getFileByName(key),prefix)
        replacements[r.fs.idOf(MARK)]=graphics(miniatures(r.getFileByName(MARK),labels),0x2b844,3)
        replacements[r.fs.idOf(WALK)]=graphics(r.getFileByName(WALK),0x1424,2)
        # Reassign only overlay 34's file number, preserving its overlay ID,
        # addresses and contents. All existing named NitroFS file IDs stay fixed.
        ani=r.fs['data/ani']
        ov=U(h,80)+34*32
        assert U(h,84)==35*32 and ani.firstID==35 and r.fs.idOf(SPR) is None
        assert fetch(f,ov+24,4)==pack32(34)
        ani.firstID=34
        ani.files.insert(0,'d_w052.spr')
        assert r.fs.idOf(SPR)==34
        fnt=ndspy.fnt.save(r.fs)
        assert s+len(fnt)<=t and fetch(f,s+l,len(fnt)-l)==b'\xff'*(len(fnt)-l)
        fat=list(r.spans)
        assert fetch(f,t+n,8)==b'\xff'*8
        fat.append(fat[34])
        changes=[(s,len(fnt),fnt),(ov+24,4,pack32(len(fat)-1))]
        off,arm,img,_=parts(src)
        header=U(h,80)
        start,end=r.spans[0]
        assert U(fetch(f,header,32),24)==0 and U(fetch(f,header,32),28)==(end-start)|0x1000000
        battle=bytearray(ndspy.codeCompression.decompress(fetch(f,start,end-start)))
        for module,addr,old,new in transitions():
            if module==0:
                pos=addr-U(fetch(f,header,32),4)
                assert pos>=0 and len(old)==len(new) and battle[pos:pos+len(old)]==old
                battle[pos:pos+len(old)]=new
                continue
            if module is None:
                sec=next(s for s in img.sections if s.ramAddress<=addr<s.ramAddress+len(s.data))
                assert arm.count(sec.data)==1
                pos=off+arm.index(sec.data)+addr-sec.ramAddress
            else:
                info=struct.unpack('<8I',fetch(f,U(h,80)+32*module,32))
                low,high=r.spans[info[6]]
                assert high-low==info[2]==info[7]
                pos=low+addr-info[1]
                assert low<=pos<high
            assert len(old)==len(new) and fetch(f,pos,len(old))==old
            changes.append((pos,len(old),new))
        comp=ndspy.codeCompression.compress(bytes(battle))
        assert ndspy.codeCompression.decompress(comp)==battle
        room=min(x for x,y in fat if x>=end)-start
        assert len(comp)<=room and fetch(f,end,start+room-end)==b'\xff'*(start+room-end)
        fat[0]=start,start+len(comp)
        changes.extend([(header+28,4,pack32(0x1000000|len(comp))),(start,room,comp.ljust(room,b'\xff'))])
        spr=sprite(r.getFileByName(PRESPR))
        shift=0
        # Repack the affected FAT entries in order. Never retain a second full
        # copy of the large character banks inside the resulting cartridge.
        for i in sorted(range(len(fat)),key=lambda i:fat[i]):
            lo,hi=fat[i]
            if i==34:continue
            if i in replacements:
                assert lo%512==0 and lo>=227000000
                oldsize=(hi-lo+511)&~511
                assert fetch(f,hi,lo+oldsize-hi)==b'\xff'*(lo+oldsize-hi)
                new=replacements[i]
                payload=pad(new,512,b'\xff')
                if i==r.fs.idOf(MARK):
                    assert hi==U(h,128) and len(new)==hi-lo
                    payload+=pad(spr,512,b'\xff')
                    fat[34]=(lo+shift+len(new),lo+shift+len(new)+len(spr))
                changes.append((lo,oldsize,payload))
                fat[i]=(lo+shift,lo+shift+len(new))
                shift+=len(payload)-oldsize
            else:
                fat[i]=(lo+shift,hi+shift)
        changes.append((t,n+8,b''.join(pack32(*x) for x in fat)))
        assert U(h,128)==U(h,0x1000) and U(h,128)+shift<2**(17+h[0x14])
        for pos in (128,0x1000):struct.pack_into('<I',h,pos,U(h,pos)+shift)
        struct.pack_into('<I',h,68,len(fnt))
        struct.pack_into('<I',h,76,n+8)
        struct.pack_into('<H',h,0x15e,ndspy._common.crc16(h[:0x15e]))
        changes.append((0,len(h),bytes(h)))
    return sorted(changes)

def stream(src,edits,out=None):
    digest=hashlib.sha256()
    def emit(b):
        digest.update(b)
        if out is not None:out.write(b)
    with src.open('rb') as f:
        for i,n,b in edits+[(src.stat().st_size,0,b'')]:
            assert i>=f.tell()
            while f.tell()<i:
                block=f.read(min(1024**2,i-f.tell()))
                assert block
                emit(block)
            f.seek(n,1)
            emit(b)
    return digest.hexdigest()
