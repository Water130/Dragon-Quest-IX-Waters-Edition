# Historical Water’s Edition patch source. See README.md in this directory.
"""v87. Dual vocation interface, skill pages and DQ8 skill cap."""
from build_v86 import *
V86='896bbf15f349ea04940d9d6f45ce798255a124e0d4246dce7060d90f9e61374e'
OUT=safe_dir(STAGE/'v87')
QA=safe_dir(STAGE/'qa'/'v87')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v87_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v86.nds'
PRIOR=ROOT/'build/party6/v86_release/manifest.json'
SOURCES=['build_v87.py','vocations87.c','dual79.c','descriptions87.py']
ENTRY=0x27b9000
def compile87(before):
    tools=ROOT/'tools'
    from build_v80 import encode
    import json
    labels=[["None","Warrior","Priest","Mage","Martial Artist","Thief","Minstrel","Gladiator","Armamentalist","Paladin","Sage","Luminary","Ranger"],["Aucune","Guerrier","Prêtre","Mage","Artiste martial","Voleur","Troubadour","Gladiateur","Armagicien","Paladin","Sage","Sommité","Ranger"]]
    rows=['{'+','.join(json.dumps(encode(x).decode())for x in row)+'}'for row in labels]
    (OUT/'voc87.h').write_text('#define PROMPT86 %d\nstatic const char* const names[2][13]={%s};\n'%(before['navigation']['prompt86'],','.join(rows)))
    (OUT/'menu.ld').write_text('ENTRY(prompt87) SECTIONS { . = 0x027b9000; .mod : { KEEP(*(.text.prompt87)) KEEP(*(.text.*87)) *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')
    zig=ROOT.parent/'tools/zig-x86_64-windows-0.15.2/zig.exe'
    cache=STAGE/'v58'
    env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(cache/'global'),ZIG_LOCAL_CACHE_DIR=str(cache/'local'),HOME=str(OUT))
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-g','-fno-sanitize=all',
        '-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin',
        '-ffunction-sections','-fdata-sections','-I',tools,'-I',OUT,'-Tmenu.ld','-Wl,--gc-sections,-e,prompt87','-o','menu.elf',str(tools/'vocations87.c')],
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
    return code,{k:v for k,v in symbols.items() if k.endswith('87')}
def plan(source):
    assert sha(source)==V86 and sha(original())==ORIGINAL_SHA
    before=read(PRIOR)
    assert before['installed'] and before['sha256']==V86
    edits=[]
    with source.open('rb') as f:
        r=Reader(f)
        info=struct.unpack('<8I',fetch(f,U(r.head,0x50)+3*32,32))
        assert info[:3]==(3,0x21536e0,199520) and info[6:]==(3,199520)
        def loc(a):return r.spans[3][0]+a-info[1]
        def edit(a,old,new):
            x=asm(old,a);y=asm(new,a)
            assert len(x)==len(y)==4 and fetch(f,loc(a),4)==x
            edits.append((loc(a),4,y))
        # Only the extended selector runs this path (count r8 in {5,6}).
        # Native dialog name plate starts at y=98; previous 12 tiles ended at y=104.
        edit(0x2183648,'mov r2,#12','add r2,r8,#4')
        edit(0x21836b0,'mov r1,#14','mov r1,#12')
        assert fetch(f,loc(0x21836b4),12)==asm('mul r1,r6,r1;add r1,r1,#6;strh r1,[r0,#8]',0x21836b4)
        from descriptions87 import panel
        from build_v80 import DAJ
        ident=r.fs.idOf(DAJ);a,b=r.spans[ident]
        out=panel(r.getFileByName(DAJ))
        stop=max(b,a+len(out))
        print("Job descriptions",len(out),min(x for x,y in r.spans if x>=b)-a)
        assert stop<=min(x for x,y in r.spans if x>=b)
        assert all(x in [0,255] for x in fetch(f,b,stop-b))
        edits.extend([(r.t+8*ident+4,4,pack32(a+len(out))),(a,stop-a,out.ljust(stop-a,b'\xff'))])
        pos,block=resident(f,r)
        code,syms=compile87(before)
        def replace(at,old,new):
            assert len(old)==len(new) and fetch(f,at,len(old))==old,(hex(at),old[:4])
            edits.append((at,len(old),new))
        print("resident",len(code),syms)
        replace(pos+ENTRY-BASE,bytes(len(code)),code)
        cursor=(ENTRY+len(code)+3)&~3
        def stub(src):
            nonlocal cursor
            a=cursor
            q=asm(src+'; .ltorg',a)
            replace(pos+a-BASE,bytes(len(q)),q)
            cursor+=len(q)
            assert cursor<=LIMIT
            return a
        edit(0x2155494,f"bl {before['navigation']['prompt86']}",f"bl {syms['prompt87']}")
        import ndspy.codeCompression as blz
        oa=U(r.head,0x50)+13*32
        va=0x21842a0
        start,end=r.spans[13]
        packed=fetch(f,start,end-start)
        ov=bytearray(blz.decompress(packed))
        assert len(ov)==0x4440
        def patch(a,old,new):
            i=a-va
            b,c=asm(old,a),asm(new,a)
            assert len(b)==len(c) and ov[i:i+len(b)]==b,(hex(a),ov[i:i+4].hex(),b.hex())
            ov[i:i+len(c)]=c
        def hook(a,old,src):patch(a,old,f'b {stub(src)}')
        hook(0x2184b84,'ldr r2,[r6,#0x950]',f"push {{r0-r3,ip,lr}};mov r0,r8;mov r1,r6;bl {syms['first87']};pop {{r0-r3,ip,lr}};ldr r2,[r6,#0x950];b 0x2184b88")
        patch(0x21849b8,'bl 0x2186160',f"bl {syms['tick87']}")
        patch(0x2185448,'bl 0x20e0444',f"bl {syms['title87']}")
        for a in (0x2187a8c,):
            hook(a,'ldr r0,[r5,#0x950]',f"push {{r1-r3,lr}};mov r0,r5;bl {syms['page87']};pop {{r1-r3,lr}};b {a+4}")
        hook(0x2187838,'cmp r0,r1','push {r3,ip};ldr ip,=0x27bb408;ldr r3,[ip];cmp r3,#0;movne r3,#0;strne r3,[ip];cmpeq r0,r1;pop {r3,ip};b 0x218783c')
        hook(0x2186354,'cmp r0,#100',f"push {{r0-r3,ip,lr}};mov r1,r0;mov r0,r8;bl {syms['check87']};cmp r0,#0;pop {{r0-r3,ip,lr}};beq 0x21863f4;b 0x218635c")
        patch(0x218748c,'bl 0x208df30',f"bl {syms['details87']}")
        patch(0x2185dc4,'bl 0x20421c0',f"bl {syms['tile87']}")
        patch(0x2186e6c,'bl 0x21884a0',f"bl {syms['job87']}")
        a=0x2043f74
        replace(U(r.head,32)+a-0x2000000,asm("bl 0x2041764",a),asm(f"bl {syms['glyph87']}",a))
        a=0x2041800
        addr=stub("push {r3,ip};ldr ip,=0x27bb580;ldr r3,[ip];cmp r5,r3;ldrne r3,[ip,#4];cmpne r5,r3;pop {r3,ip};ldr r0,[r5,#12];ldr r2,[r5,#16];addeq r0,r0,#2;addeq r2,r2,#2;b 0x2041808")
        replace(U(r.head,32)+a-0x2000000,asm("ldr r0,[r5,#12]",a),asm(f"b {addr}",a))
        a=0x204187c
        addr=stub("push {r3,ip};ldr ip,=0x27bb580;ldr r3,[ip];cmp r5,r3;ldrne r3,[ip,#4];cmpne r5,r3;pop {r3,ip};moveq r7,#0x7c000000;orr r7,r7,r9,lsr #3;b 0x2041880")
        replace(U(r.head,32)+a-0x2000000,asm("orr r7,r7,r9,lsr #3",a),asm(f"b {addr}",a))
        from build_v77 import spans,FIELD,RAISED
        anchors=spans(r)
        for base in (FIELD,RAISED):
            def field(off,old,new):
                replace(anchors[base]+off,asm(old,base+off),asm(new,base+off))
            field(0xe08,'mov r5,r1','mov r8,r1')
            field(0xe10,'mov r1,r5','mov r1,r8')
            a=stub(f"mov r1,r8;ldr r2,={base};bl {syms['card87']};b {base+0xe9c}")
            field(0xe98,f'bl {base+0x1500}',f'b {a}')
            a=stub(f"ldrb r2,[r6,r5];mov r3,r11;bl {syms['sprite87']};b {base+0x164}")
            field(0x160,'bl 0x205ac50',f'b {a}')
            # Include second job and level in the dirty check. Unused word at cache+40.
            a=stub(f"push {{r0-r3,ip,lr}};ldr r0,[r6,#0x150];ldrb r2,[r0,#0x193];sub r3,r2,#0xd0;cmp r3,#12;movhi r3,#0;add r0,r0,r3,lsl #1;add r0,r0,#0x100;ldrh r0,[r0,#0x6c];orr r2,r2,r0,lsl #8;ldr ip,[r1,#40];cmp ip,r2;str r2,[r1,#40];movne r8,#1;pop {{r0-r3,ip,lr}};cmp r8,#0;b {base+0x4c0}")
            field(0x4bc,'cmp r8,#0',f'b {a}')
        # Reuse the two v77 relocation records. Neither inline literal
        # refers to the moving battle bundle. Its normal exit stays intact.
        pair=stub(f"push {{r2-r3,ip,lr}};mov r0,r8;mov r2,r9;bl {syms['pair87']};mov r1,r0;pop {{r2-r3,ip,pc}}")
        for size0 in range(1,7):
            for lang in ('fr','en'):
                key=f'water/btl{size0}_{lang}.bin'
                z=r.getFileByName(key)
                off=r.spans[r.fs.idOf(key)][0]
                base=U(z,12);table=U(z,20)-base
                def locate(site):
                    j,=[i for i in range(table+4,table+4+16*U(z,table),16) if U(z,i+4)==site]
                    return site+8+((U(z,j+12)&0xffffff)<<2)-base
                a=locate(0x2174814);c=locate(0x2181358)
                assert a+28==c and z[a:a+4]==bytes.fromhex('04c02de5')
                rel=[U(z,j)&0x3fffffff for j in range(U(z,40),U(z,40)+U(z,44)*4,4)]
                assert not any(a<=i<a+20 or c+16<=i<c+44 for i in rel)
                replace(off+a,z[a:a+20],asm(f'ldr r1,[pc,#16];ldr ip,[pc];b go;.word {pair};go: blx ip',base+a))
                replace(off+c+16,z[c+16:c+44],asm(f"ldr r1,[sp,#4];ldr ip,[pc];b go;.word {syms['align87']};go: blx ip;mov r2,r0;nop",base+c+16))
        new=blz.compress(bytes(ov))
        size=len(new)
        print('ov13',size,len(packed),'remaining',LIMIT-cursor)
        assert blz.decompress(new)==ov and start+size<=r.spans[14][0]
        area=max(size,len(packed))
        replace(start,packed.ljust(area,b'\xff'),new.ljust(area,b'\xff'))
        replace(U(r.head,0x48)+13*8+4,struct.pack('<I',end),struct.pack('<I',start+size))
        replace(oa+28,struct.pack('<I',0x1000000+len(packed)),struct.pack('<I',0x1000000+size))
    return sorted(edits),dict(before['navigation'],**syms)
