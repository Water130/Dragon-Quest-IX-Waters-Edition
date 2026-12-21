# Historical Water’s Edition patch source. See README.md in this directory.
"""v79 private EU candidate. Rebuild only from the verified v78. No in-place installation."""
from build_v78 import (ROOT,TARGET,Reader,pack32,stream,STAGE,worker,safe_dir,stats,
    sha,read,write,U,MARK,fetch,asm,MAP,est,lz,pad)
from inspect_rom import tagged
from pathlib import Path
import ndspy.code,ndspy.codeCompression,ndspy._common
import struct,os,subprocess,json
V78='847cd81f219fc545a73776b6817bb9baa32ae3a53cf548e9c0b40bd015874ab6'
OUT=safe_dir(STAGE/'v79')
QA=safe_dir(STAGE/'qa'/'v79')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
BASE=0x27b0000
END=0x27cd000
BRIDGE=0x27c8000
GROW=0x27bc000
LEARN=0x27c1000
DAM='data/bin/menu/str_dam.gp2'
LABELS={
 'fr':{
  9:'//P<\x60e>re Blaise// <Cap><TARGET> - Secondaire<:> <str_4>.\nA<:> principale. R + A<:> secondaire.\nRefais R + A pour la retirer.<PAD_WAIT><ADD>',
  11:'//P<\x60e>re Blaise// Secondaire<:> <str_4>.\nA<:> principale. R + A<:> secondaire.<PAD_WAIT><ADD>',
  68:'//P<\x60e>re Blaise// Attribuer <str_2> comme vocation secondaire <\x60a> <TARGET><?><ADD>',
  69:'//P<\x60e>re Blaise// Retirer la vocation secondaire de <TARGET><?><ADD>',
  70:'//P<\x60e>re Blaise// <Cap><TARGET> - Secondaire<:> <str_4>.\nElle gagne la moiti<\x27e> des points d<1>exp<\x27e>rience et ses propres points de comp<\x27e>tence.<PAD_WAIT><ADD>',
  71:'//P<\x60e>re Blaise// Secondaire retir<\x27e>e. Les niveaux acquis restent inchang<\x27e>s.<PAD_WAIT><ADD>',
  72:'aucune'},
 'en':{
  9:'//Jack of Alltrades// <Cap><TARGET> - Secondary: <str_4>.\nA: primary. R + A: secondary.\nRepeat R + A to remove it.<PAD_WAIT><ADD>',
  11:'//Jack of Alltrades// Secondary: <str_4>.\nA: primary. R + A: secondary.<PAD_WAIT><ADD>',
  68:'//Jack of Alltrades// Set <str_2> as the secondary vocation for <TARGET>?<ADD>',
  69:'//Jack of Alltrades// Remove the secondary vocation from <TARGET>?<ADD>',
  70:'//Jack of Alltrades// <Cap><TARGET> - Secondary: <str_4>.\nIt earns half the experience and its own skill points.<PAD_WAIT><ADD>',
  71:'//Jack of Alltrades// Secondary vocation removed. All levels are retained.<PAD_WAIT><ADD>',
  72:'none'}}
def dialogue(gp):
    codec,content=est.archive(gp)
    assert codec==0 and len(content)==5
    start=struct.unpack_from('<H',gp,10)[0]*4
    prefix=bytearray(gp[:start]);body=bytearray()
    for i,(name,raw) in enumerate(content):
        n=U(raw,0)&4095
        assert n==67
        lang=name[-6:-4]
        old=est.nat(raw)
        labels=LABELS.get(lang,LABELS['en'])
        table=bytearray();strings=bytearray(raw[4+8*n:])
        for j in range(73):
            key,off=struct.unpack_from('<II',raw,4+8*j) if j<n else (j,0)
            if key==67:off=U(raw,8+9*8)
            if key in labels:
                off=len(strings)
                strings+=labels[key].encode('ascii')+b'\0'
            table+=pack32(key,off)
        data=pack32(len(strings)<<12|73)+table+strings
        assert est.nat(data)=={**old,'67':old['9'],**{str(k):v for k,v in labels.items()}}
        chunk=lz(data)
        a,b=struct.unpack_from('<II',prefix,28+12*i)
        struct.pack_into('<II',prefix,28+12*i,(a&0xff000000)|len(body)//4,(b&0xff000000)|len(chunk))
        body.extend(pad(chunk))
    struct.pack_into('<I',prefix,16,len(body)//4)
    return bytes(prefix+body)

def compile79(r):
    zig=ROOT.parent/'tools/zig-x86_64-windows-0.15.2/zig.exe'
    cache=STAGE/'v58'
    os.environ.update(ZIG_GLOBAL_CACHE_DIR=str(cache/'global'),ZIG_LOCAL_CACHE_DIR=str(cache/'local'),HOME=str(OUT))
    (OUT/'mod.ld').write_text('ENTRY(award) SECTIONS { . = 0x027b0000; .mod : { *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-g','-fno-sanitize=all','-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin','-Tmod.ld','-Wl,-e,award','-o','mod.elf',str(ROOT/'tools/dual79.c')],cwd=OUT,check=True)
    elf=(OUT/'mod.elf').read_bytes()
    assert elf[:6]==b'\x7fELF\x01\x01'
    stride,count=struct.unpack_from('<HH',elf,46)
    sections=[struct.unpack_from('<10I',elf,U(elf,32)+i*stride) for i in range(count)]
    blob=bytearray(END-BASE);names={}
    for _,kind,flags,addr,offset,size,link,_,__,ent in sections:
        if flags&2 and size:
            assert kind==1 and BASE<=addr and addr+size<=GROW
            blob[addr-BASE:addr-BASE+size]=elf[offset:offset+size]
        if kind==2:
            for j in range(offset,offset+size,ent):
                name,value=struct.unpack_from('<2I',elf,j)
                a=sections[link][4]+name
                if BASE<=value<GROW:names[elf[a:elf.index(0,a)].decode()]=value
    assert names['award']==U(elf,24)
    pos=GROW-BASE
    for v in range(1,13):
        rows=[x['values'] for x in tagged(r.getFileByName('data/prm/level%d.bin'%v))['records'] if x['tag']==102]
        assert len(rows)==99 and rows[0][0]==0 and rows[-1][-1]==300
        for row in rows:
            struct.pack_into('<IH9Bx',blob,pos,row[0],row[10],*(row[i]//4 for i in [1,3,2,4,5,6,7,8,9]))
            pos+=16
    assert pos<LEARN-BASE
    pos=LEARN-BASE
    for row in tagged(r.getFileByName('data/prm/spelltable.bin'))['records']:
        if row['tag']==103:
            v,idx,lv=row['values']
            if 1<=v<=12:
                assert idx<72
                struct.pack_into('3B',blob,pos,v,idx,lv);pos+=3
    assert pos<BRIDGE-BASE-4
    return blob,names

def hooks(names,blob):
    edits=[];cursor=BRIDGE
    def edit(i,addr,old,code):
        def asbytes(x):return asm(x,addr) if isinstance(x,str) else x
        a,b=asbytes(old),asbytes(code)
        assert len(a)==len(b)
        edits.append((i,addr,a,b))
    def hook(i,addr,old,src):
        nonlocal cursor
        code=asm(src+f'; b {addr+4}; .ltorg',cursor)
        edit(i,addr,old,f'b {cursor}')
        blob[cursor-BASE:cursor-BASE+len(code)]=code
        cursor+=len(code)
    hook(-1,0x2082898,'str r1,[r4,#0x950]','str r1,[r4,#0x950];strb r1,[r4,#0x193]')
    hook(-1,0x2082db8,'strh r2,[r1,#0x54]',f"""strh r2,[r1,#0x54];push {{r0-r3,ip,lr}}
        mov r0,r5;mov r1,r4;bl {names['load_duo']};pop {{r0-r3,ip,lr}}""")
    hook(-1,0x2083128,'strh r0,[r4,#0x54]',f"""strh r0,[r4,#0x54];push {{r0-r3,ip,lr}}
        mov r0,r5;mov r1,r4;bl {names['save_duo']};pop {{r0-r3,ip,lr}}""")
    hook(-1,0x2083f2c,'b 0x23d1c40',f"""push {{r1-r3,lr}}
        add r0,r7,#0x850;ldr r1,=0x23d1e60;bl 0x23d1b20
        mov r2,r1;ldr r1,[r7,#0x950];mov r0,r7;bl {names['add_growth']}
        ldr r9,[r0];pop {{r1-r3,lr}};b 0x2083f38""")
    hook(3,0x2153d80,'b 0x23d1d20',f"""push {{r0-r3,ip,lr}}
        mov r0,fp;ldr r1,=0x23d1e60;bl 0x23d1b20
        mov r2,r1;and r1,r9,#255;mov r0,r5;bl {names['add_growth']}
        mov r9,r0;pop {{r0-r3,ip,lr}}""")
    edit(3,0x21559c0,'bl 0x2083cb0',f"bl {names['switch_main']}")
    hook(3,0x2157188,'mov r1,#10',f"""push {{r0,r2,r3,lr}}
        mov r0,r7;ldr r1,=0x4000130;ldrh r1,[r1];mvn r1,r1
        bl {names['request']};mov r1,r0;pop {{r0,r2,r3,lr}}""")
    hook(3,0x2157278,'add r0,r7,#0x100',f"""mov r0,r7;bl {names['confirm']};mov r1,r0;add r0,r7,#0x100
        cmp r1,#0;beq 0x215727c;ldr r2,[r7,#0x1fc];orr r2,r2,#2;str r2,[r7,#0x1fc]
        b 0x21572c4""")
    hook(3,0x2155468,'add r0,r6,#0x34',f"""mov r0,r9;mov r1,r5;mov r2,r6;bl {names['secondary_label']}""")
    hook(23,0x21f51d4,'str r0,[r3,r2,lsl #2]',f"""str r0,[r3,r2,lsl #2]
        push {{r0-r3,ip,lr}};sub r1,r0,r1;sub r0,r3,#0x138;bl {names['award']};pop {{r0-r3,ip,lr}}""")
    # Replace v78 helpers, not their already scaled outputs.
    for a,old,n in [(0x23d280c,'push {r4-r8,lr}','monster_copy'),(0x23d28e4,'push {r4-r8,lr}','monster_init'),(0x23d2958,'push {r4-r8,lr}','monster_form')]:
        edit(-1,a,old,f'b {names[n]}')
    # r4 holds the enemy ID here, but the spread roll replaces it at 021e8044.
    hook(-1,0x23d2a90,'mov r9,r0',f"""cmp r0,#0;movne r0,r4;blne {names['monster_factor']};mov r9,r0""")
    hook(-1,0x23d2aa0,'push {r4,lr}',"""push {r4,lr};bl 0x200c6b8;cmp r9,#0;popeq {r4,pc}
        mov r1,r9;bl 0x200c7d4;pop {r4,pc}""")
    # Battle passives. Each branch has an exact v78 instruction guard.
    hook(-1,0x23d4f14,'ldr r0,[r0,#0x950]',f"push {{r1-r3,lr}};bl {names['thief']};pop {{r1-r3,lr}}")
    hook(-2,MAP+0x8a00,'push {r4-r8,lr}',f"""mov r0,sp;mov r1,r5;mov r2,r9
        bl {names['weights']};mov r9,r0;ldr r0,[sp];b 0x21550ec""")
    # 12 bytes for living players. The 12-byte result at +8 is built only
    # after a successful roll, when iteration is over.
    edit(0,0x21570a0,'mov r2,#4','mov r2,#6')
    hook(0,0x2157164,'mov r1,#100',f"""add r0,sp,r7,lsl #1;ldrh r0,[r0];mov r1,r6
        bl {names['charm']};cmn r0,#1;moveq r1,#100;beq charm_done
        bl 0x200c670;mov r9,r0;ldr r1,=10000
        charm_done: mov r0,r8""")
    edit(0,0x2156a20,'bl 0x2156b38',f"bl {names['sage_rate']}")
    edit(0,0x215701c,'bl 0x2156270',f"bl {names['evade']}")
    hook(0,0x215ce9c,'str r1,[r3,#0xe20]',"""str r1,[r3,#0xe20]
        push {r0,r2};ldr r0,=0x27cc040;mov r2,#0
        str r2,[r0,#16];str r2,[r0,#20];str r2,[r0,#12];pop {r0,r2}""")
    hook(24,0x21ebe30,'mov r0,#0',"""mov r0,#0;ldr ip,=0x27cc040
        str r0,[ip];str r0,[ip,#4];str r0,[ip,#8]""")
    hook(24,0x21ec0f8,'str r0,[sp,#0x4c]',f"""mov r1,sl;mov r2,sp;mov r3,r4
        bl {names['counter']};str r0,[sp,#0x4c]""")
    hook(24,0x21ec388,'bl 0x2156f98',f"ldrh r3,[sp,#0xd2];bl {names['dodge']}")
    hook(24,0x21e80cc,'bl 0x23d4ae0',f"""push {{r0,r2}}
        mov r0,r1;mov r1,r4;mov r2,r6;mov r3,r8;bl {names['defence']}
        mov r1,r0;pop {{r0,r2}};bl 0x23d4ae0""")
    hook(24,0x21ec8d8,'mov r0,#1',f"""mov r0,sl;mov r1,sp;mov r2,r6;mov r3,fp
        bl {names['impact']};mov r0,#1""")
    hook(24,0x21ec930,'str r0,[sp,#0x34]',f"""str r0,[sp,#0x34];cmp r0,#0;beq 0x21ec934
        ldr r1,[sp,#0x48];cmp r1,#0;beq 0x21ec934
        ldrh r0,[sp,#0xd2];ldrh r1,[sp,#0xd0];mov r2,r6;bl {names['encore']};ldr r0,[sp,#0x34]""")
    hook(24,0x21db478,'ldrsh r1,[sp,#0x18]',f"""ldrh r1,[sp,#0x18]
        push {{r0,lr}};sub sp,sp,#8;str r6,[sp];str r1,[sp,#4]
        mov r0,sl;mov r1,r9;mov r2,r8;mov r3,r7;bl {names['share']}
        add sp,sp,#8;pop {{r0,lr}};ldrsh r1,[sp,#0x18]""")
    # Reuse v78's own 24-bit thresholds, easing, chime, blit and completion gate.
    hook(-1,0x23d3114,'pop {r4-r10,pc}',f"mov r0,r4;bl {names['init_gauges']};pop {{r4-r10,pc}}")
    edit(-1,0x23d3200,'push {r4-r7,lr}',f"b {names['row79']}")
    edit(-1,0x23d34ec,'bl 0x23d35a0',f"bl {names['progress']}")
    hook(-1,0x23d32f0,'cmp r8,r5',f"""sub sp,sp,#4;mov r0,r4;mov r1,r5;bl {names['paint79']}
        add sp,sp,#4;b 0x23d3394""")
    assert cursor<=0x27cc000
    return edits

def plan(source):
    assert sha(source)==V78
    with source.open('rb') as f:
        r=Reader(f);h=bytearray(r.head)
        code,names=compile79(r)
        ops=hooks(names,code)
        off,_,ram,size=struct.unpack_from('<4I',h,32)
        old=fetch(f,off,size)
        img=ndspy.code.MainCodeFile(old,ram)
        assert img.save(compress=False)==old
        patches=[];ovs={};table=U(h,80)
        for i,a,orig,new in ops:
            if i==-1:
                s,=[s for s in img.sections if s.ramAddress<=a and a+len(new)<=s.ramAddress+len(s.data)]
                data=s.data;p=a-s.ramAddress
            elif i==-2:
                at=r.spans[r.fs.idOf(MARK)][0]+a-MAP
                assert fetch(f,at,len(orig))==orig
                patches.append((at,len(orig),new));continue
            else:
                if i not in ovs:
                    inf=struct.unpack('<8I',fetch(f,table+i*32,32))
                    x,y=r.spans[inf[6]]
                    z=fetch(f,x,y-x)
                    ovs[i]=(inf,bytearray(ndspy.codeCompression.decompress(z) if inf[7]>>24 else z))
                inf,data=ovs[i];p=a-inf[1]
            assert p>=0 and data[p:p+len(orig)]==orig,(i,hex(a),orig.hex(),data[p:p+len(orig)].hex())
            data[p:p+len(orig)]=new
        img.sections.append(ndspy.code.MainCodeFile.Section(code,BASE,0))
        newarm=img.save(compress=False)
        assert len(newarm)-size==len(code)+12
        shift=(len(code)+12+511)&~511
        # Preserve the SDK footer immediately after ARM9.
        end=table
        assert fetch(f,off+size,4)==pack32(0xdec00621)
        tail=fetch(f,off+size,end-off-size)
        patches.append((off,end-off,newarm+tail+b'\xff'*(shift-12-len(code))))
        struct.pack_into('<I',h,44,len(newarm))
        for p in (48,64,72,80,88,104):
            if U(h,p):
                assert U(h,p)>=end
                struct.pack_into('<I',h,p,U(h,p)+shift)
        changes={}
        for i,(inf,data) in ovs.items():
            assert len(data)==inf[2]
            enc=bytes(data)
            if inf[7]>>24:
                enc=ndspy.codeCompression.compress(enc)
                assert ndspy.codeCompression.decompress(enc)==data
                patches.append((table+32*i+28,4,pack32(0x1000000+len(enc))))
            changes[inf[6]]=enc
        changes[r.fs.idOf(DAM)]=dialogue(r.getFileByName(DAM))
        fat=bytearray(r.fat)
        for j,(lo,hi) in sorted(enumerate(r.spans),key=lambda t:t[1]):
            if not lo and not hi:continue
            assert lo>=table,(j,lo)
            newstart=lo+shift
            if j in changes:
                stop=(hi+511)&~511
                assert lo%512==0 and fetch(f,hi,stop-hi)==b'\xff'*(stop-hi)
                assert stop<=min([x for x,y in r.spans if x>=hi]+[source.stat().st_size])
                packed=pad(changes[j],512,b'\xff')
                patches.append((lo,stop-lo,packed))
                shift+=len(packed)-(stop-lo)
                newend=newstart+len(changes[j])
            else:newend=hi+shift
            struct.pack_into('<II',fat,8*j,newstart,newend)
        patches.append((r.t,len(r.fat),fat))
        struct.pack_into('<I',h,128,U(h,128)+shift)
        struct.pack_into('<H',h,0x15e,ndspy._common.crc16(h[:0x15e]))
        patches.append((0,len(h),h))
        return sorted(patches),names,[(i,hex(a))for i,a,_,_ in ops]
