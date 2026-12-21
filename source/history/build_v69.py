# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v69. Keep Nitro 8 MiB mapping, validate battler, hide exhausted books."""
from melon68 import TARGET,ROM_SHA,MPU,MPU_4,MPU_8,STAGE,ROOT,safe_dir,worker,sha,read,write,banks,struct,hashlib,os,sys
from build_v62 import fetch,locations,U,MARK
from build_mod import asm
from party6_books import shelves
import ndspy.fnt,ndspy.codeCompression
OUT=safe_dir(STAGE/'v69')
CANDIDATE=OUT/TARGET.name
QBASE=0x2780000
SAFE=QBASE+0x9000
FILTER=QBASE+0x9040
TABLE=QBASE+0x9180
SHELF=QBASE+0x4240
SOURCE=TARGET if sha(TARGET)==ROM_SHA else ROOT/'build/rollback/Dragon Quest IX - Water Mod v68.nds'
class Reader:
    def __init__(self,f):
        self.f=f
        self.head,self.t,self.fat,self.spans,self.ids=locations(f)
        self.fs=ndspy.fnt.load(fetch(f,U(self.head,64),U(self.head,68)))
    def getFileByName(self,name):
        lo,hi=self.spans[self.fs.idOf(name)]
        return fetch(self.f,lo,hi-lo)
def payload(rec):
    # Parallel table of byte offsets into zero-terminated recipe ID lists.
    # A book stays visible until ALL its entries are in the active Alchenomicon.
    keys=bytearray(2*len(rec));row=bytearray()
    for i,e in enumerate(rec):
        struct.pack_into('<H',keys,2*i,len(keys)+len(row))
        assert e['recipes'] and all(0<x<512 for x in e['recipes'])
        for x in e['recipes']:row+=struct.pack('<H',x)
        row+=bytes(2)
    return bytes(keys+row)
def filter_code():
    # Reads the same 471 words as ARM9 020ac244. Low bits mark learned/made.
    # Temporary bitmap on the stack, no stale map cache and no save flag changes.
    return asm(f"""
        push {{r0-r9,ip,lr}}
        sub sp,sp,#64
        ldr r0,=0x0200f3a0
        ldr r0,[r0]
        cmp r0,#0
        beq visible
        add r0,r0,#0x7800
        add r0,r0,#0x2c4
        mov r1,#64
        mov r2,#0
      zero:
        subs r1,r1,#4
        str r2,[sp,r1]
        bne zero
        mov r2,#1
        ldr r3,=471
      record:
        ldrh r1,[r0],#2
        tst r1,#3
        beq advance
        mov r1,r1,lsr #2
        cmp r1,#512
        bhs advance
        mov r5,r1,lsr #3
        and r1,r1,#7
        ldrb r6,[sp,r5]
        orr r6,r6,r2,lsl r1
        strb r6,[sp,r5]
      advance:
        subs r3,r3,#1
        bne record
        ldr r0,={SHELF}
        sub r1,r10,r0
        ldr r0,={TABLE}
        add r1,r0,r1,lsr #3
        ldrh r1,[r1]
        add r1,r0,r1
      item:
        ldrh r3,[r1],#2
        cmp r3,#0
        beq complete
        ldrb r0,[sp,r3,lsr #3]
        and r3,r3,#7
        tst r0,r2,lsl r3
        bne item
      visible:
        add sp,sp,#64
        pop {{r0-r9,ip,lr}}
        ldr r0,[r10,#4]
        b 0x27809a4
      complete:
        add sp,sp,#64
        pop {{r0-r9,ip,lr}}
        add r10,r10,#16
        b 0x2780988
        .ltorg
    """,FILTER)
def battler():
    # The stock lookup may return null for an unused slot after orders are selected.
    # Use the function's normal 'no participant' return rather than reading a null actor.
    return asm('movs r4,r0; beq 0x215f670; b 0x215f5bc',SAFE)

def path_nodes():
    # The first node is on the stack, immediately after 15 records of 12 bytes.
    # This node and ALL heap copies need 16 cell bytes, then a link at +16.
    # The old +0xf0 was still pointing at the abandoned stack layout.
    return [
        (0x21e0684,'str r1,[sp,#0xf0]','str r1,[sp,#0x304]'),
        (0x21e06a8,'add fp,sp,#0x2ec','add fp,sp,#0x2f4'),
        (0x21e0738,'add r5,sp,#0x2ec','add r5,sp,#0x2f4'),
        (0x21e0a64,'addeq r7,sp,#0x2ec','addeq r7,sp,#0x2f4'),
        (0x21e0a6c,'ldr r7,[sp,#0xf0]','ldr r7,[sp,#0x304]'),
        (0x21e0a84,'ldr r7,[r7,#12]','ldr r7,[r7,#16]'),
        (0x21e0b40,'mov r1,#16','mov r1,#20'),
        (0x21e0b54,'mov r2,#16','mov r2,#20'),
        (0x21e0b60,'str r0,[r7,#12]','str r0,[r7,#16]'),
        (0x21e0b64,'ldr r0,[r5,#12]','ldr r0,[r5,#16]'),
        (0x21e0b6c,'streq r7,[r5,#12]','streq r7,[r5,#16]'),
        (0x21e0b7c,'ldr r1,[r0,#12]','ldr r1,[r0,#16]'),
        (0x21e0b88,'str r7,[r0,#12]','str r7,[r0,#16]')]
XP_TEMPLATE=0x2863000
XP_BIASES={-0x5758:6,-0x5400:3,0x400-0x5000:3,0x428-0x5400:3,
           0x414-0x5400:2,0x43c-0x5400:1,0x400-0x5770:3}
def rewards(x):
    # The linker recognised pointers within the reward segment, but missed
    # biased literals used BEFORE the native +0x5758 etc. addressing modes.
    from collections import Counter
    assert x[:8]==b'P6BT0001' and x[-16:]==b'P6-BUNDLE-END!!\0'
    p,c,t=struct.unpack_from('<III',x,40)
    assert t==len(x)==p+c*4+16 and U(x,0x1114)==0x678
    xp=U(x,0x1110)
    assert U(x,12)<xp<xp+0x678<=U(x,12)+p
    entries=struct.unpack_from(f'<{c}I',x,p)
    slots={j:U(x,j)-XP_TEMPLATE for j in range(0,p,4) if U(x,j)-XP_TEMPLATE in XP_BIASES}
    assert Counter(slots.values())==XP_BIASES and 0x1110 in entries
    assert not set(slots).intersection(v&0x3fffffff for v in entries)
    new=bytearray(x[:-16])
    for j,bias in slots.items():
        struct.pack_into('<I',new,j,xp+bias)
        new.extend(struct.pack('<I',j))
    new.extend(x[-16:])
    struct.pack_into('<II',new,44,c+len(slots),len(new))
    assert len(new)<=0xb000
    return new
def battle_files(r,put):
    shift=0
    names={f'water/btl{n}_{lang}.bin' for n in range(1,7) for lang in ('fr','en')}
    seen=set()
    for i,(lo,hi) in sorted(enumerate(r.spans),key=lambda pair:pair[1]):
        if lo<r.spans[r.fs.idOf('water/btl1_en.bin')][0]:continue
        name=r.fs.filenameOf(i)
        start=lo+shift
        end=hi+shift
        if name in names:
            seen.add(name)
            new=rewards(r.getFileByName(name))
            pad=(hi+511)&~511
            assert lo%512==0 and pad<=min(a for a,b in r.spans if a>=hi)
            old=fetch(r.f,lo,pad-lo)
            assert old[hi-lo:]==b'\xff'*(pad-hi)
            end=start+len(new)
            change=new.ljust((len(new)+511)&~511,b'\xff')
            put(lo,old,change)
            shift+=len(change)-len(old)
        put(r.t+8*i,struct.pack('<II',lo,hi),struct.pack('<II',start,end))
    assert seen==names and shift==512
    h=bytearray(r.head)
    assert U(h,128)==U(h,0x1000) and U(h,128)+shift<2**(17+h[0x14])
    for pos in (128,0x1000):struct.pack_into('<I',h,pos,U(h,pos)+shift)
    struct.pack_into('<H',h,0x15e,ndspy._common.crc16(h[:0x15e]))
    put(0,r.head,h)
def plan():
    assert sha(SOURCE)==ROM_SHA
    changes=[]
    def put(pos,old,new):
        assert len(new)-len(old) in (0,512) and fetch(f,pos,len(old))==old,(hex(pos),old[:16].hex())
        changes.append((pos,new,len(old)))
    with SOURCE.open('rb') as f:
        r=Reader(f);h=r.head
        assert U(h,32)==0x4000
        put(MPU,MPU_4,MPU_8)
        m=r.spans[r.ids[MARK]][0]
        db,rec=shelves(r)
        assert fetch(f,m+0x4240,len(db))==db
        assert fetch(f,m+0x990,4)==asm('beq 0x2788800',QBASE+0x990)
        put(m+0x9a0,asm('ldr r0,[r10,#4]',QBASE+0x9a0),asm(f'b {FILTER}',QBASE+0x9a0))
        for addr,data,end in [(SAFE,battler(),FILTER),(FILTER,filter_code(),TABLE),(TABLE,payload(rec),QBASE+0xa000)]:
            assert addr+len(data)<end
            put(m+addr-QBASE,bytes(len(data)),data)
        tab=U(h,0x50)
        path=struct.unpack('<8I',fetch(f,tab+25*32,32))
        assert path[0]==25 and path[7]==path[2] and 0x240+15*12==0x2f4 and 0x2f4+20==0x308
        for pc,old,new in path_nodes():
            put(r.spans[path[6]][0]+pc-path[1],asm(old,pc),asm(new,pc))
        ov=struct.unpack('<8I',fetch(f,tab,32))
        assert ov[0]==0 and ov[1]==0x21536e0 and ov[7]>>24==1
        lo,hi=r.spans[ov[6]]
        raw=bytearray(ndspy.codeCompression.decompress(fetch(f,lo,hi-lo)))
        pos=0x215f5b8-ov[1]
        assert raw[pos:pos+8]==asm('mov r4,r0; ldr r0,[r4,#0x138]',0x215f5b8)
        raw[pos:pos+4]=asm(f'b {SAFE}',0x215f5b8)
        enc=ndspy.codeCompression.compress(raw)
        assert ndspy.codeCompression.decompress(enc)==raw
        assert len(enc)+lo<=min(start for start,end in r.spans if start>=hi)
        total=max(hi-lo,len(enc))
        before=fetch(f,lo,total)
        assert before[hi-lo:]==b'\xff'*(total+lo-hi)
        put(lo,before,enc.ljust(total,b'\xff'))
        put(tab+28,struct.pack('<I',ov[7]),struct.pack('<I',0x1000000+len(enc)))
        put(r.t+8*ov[6]+4,struct.pack('<I',hi),struct.pack('<I',lo+len(enc)))
        battle_files(r,put)
    return sorted(changes),rec
def stream(changes,out=None):
    digest=hashlib.sha256()
    def emit(b):
        digest.update(b)
        if out is not None:out.write(b)
    with SOURCE.open('rb') as f:
        for i,b,n in changes+[(SOURCE.stat().st_size,b'',0)]:
            assert i>=f.tell()
            while f.tell()<i:emit(f.read(min(1024**2,i-f.tell())))
            f.seek(n,1);emit(b)
    return digest.hexdigest()
def build():
    worker.check()
    changes,records=plan()
    name=OUT/'manifest.json'
    if CANDIDATE.exists():
        assert name.exists() and sha(CANDIDATE)==read(name)['sha256'] and not read(name)['installed']
    tmp=OUT/'building.tmp'
    assert not tmp.exists()
    try:
        with tmp.open('xb') as f:val=stream(changes,f)
        assert sha(tmp)==val==stream(changes) and sha(SOURCE)==ROM_SHA
        os.replace(tmp,CANDIDATE)
    finally:
        if tmp.exists():tmp.unlink()
    src=['melon68.py','build_v69.py','party6_books.py']
    write(name,dict(sha256=val,base=ROM_SHA,installed=False,books=records,changes=[(a,len(b),n) for a,b,n in changes],files={x:sha(ROOT/'tools'/x)for x in src},resources=worker.check()))
    print('v69',val,'books',len(records),'recipes',sum(len(r['recipes']) for r in records))
