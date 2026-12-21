# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v93. Full-size job art on all six field cards."""
from build_v92 import *
import ndspy.code
V92='58051b3e679832665a8e1f31583f33e941e0435f35f83ca129661db7b07892f2'
OUT=safe_dir(STAGE/'v93')
QA=safe_dir(STAGE/'qa'/'v93')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v93_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v92.nds'
PRIOR=ROOT/'build/party6/v92_release/manifest.json'
from build_v77 import spans,FIELD,RAISED
from party6_vocation_icon_colours import offset
from journal93 import journal93
SOURCES=['levels93.c','journal93.py','build_v93.py','panels93.c','panels92.c','dual79.c','party6_field_hud.py','build_v92.py','party6_vocation_icon_colours.py']
ART93=0x27b3900
SHIFT93=0x27b3f80
def field_art():
    # Keep the actual 12x12 tiled icons. Reinforce the lightest strokes
    # against the ivory background using the existing palette exclusively.
    # No change to the font, battle, minimap, or shared 9px HUD resource.
    src=resources()[1]
    result=bytearray(src)
    for job in range(1,13):
        t=src[job*128:(job+1)*128]
        for y in range(12):
            for x in range(12):
                c=pixel(t,x,y)
                if c<=1 or job==6:continue
                edge=any(not(0<=i<12 and 0<=j<12) or pixel(t,i,j)<2
                         for i,j in ((x-1,y),(x+1,y),(x,y-1),(x,y+1)))
                if job==3:
                    c={11:9,9:10,10:11}.get(c,c)
                elif job in (1,5):
                    c={4:3,5:4,11:9}.get(c,c)
                elif edge:
                    c={5:4,8:7,11:9,13:12}.get(c,c)
                a=job*128+offset(x,y)
                sh=4*(x&1)
                result[a]=(result[a]&~(15<<sh))|(c<<sh)
    return bytes(result)

ENTRY=0x27b3000
LIMIT93=0x27b37f0
def compile93(syms):
    (OUT/'hud93.h').write_text('#define ORIGINAL_CARD92 %d\n'%syms['card92'])
    tools=ROOT/'tools'
    LIMIT=LIMIT93
    (OUT/'menu.ld').write_text('ENTRY(card93) SECTIONS { . = 0x027b3000; .mod : { KEEP(*(.text.card93)) KEEP(*(.text.*93)) *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')
    zig=ROOT.parent/'tools/zig-x86_64-windows-0.15.2/zig.exe'
    cache=STAGE/'v58'
    env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(cache/'global'),ZIG_LOCAL_CACHE_DIR=str(cache/'local'),HOME=str(OUT))
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-g','-fno-sanitize=all',
        '-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin',
        '-ffunction-sections','-fdata-sections','-I',tools,'-I',OUT,'-Tmenu.ld','-Wl,--gc-sections,-e,card93','-o','menu.elf',str(tools/'panels93.c')],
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
    return code,{k:v for k,v in symbols.items() if k.endswith('93')}


def comp_up93():
    ENTRY=0x27c2000
    import json
    from build_v80 import encode
    labels=[['None','Warrior','Priest','Mage','Martial Artist','Thief','Minstrel','Gladiator','Armamentalist','Paladin','Sage','Luminary','Ranger'],['Aucune','Guerrier','Prêtre','Mage','Artiste martial','Voleur','Troubadour','Gladiateur','Armagicien','Paladin','Sage','Sommité','Ranger']]
    rows=['{'+','.join(json.dumps(encode(x).decode())for x in row)+'}'for row in labels]
    (OUT/'up93.h').write_text('static const char*const names[2][13]={%s};\n'%','.join(rows))
    tools=ROOT/'tools'
    LIMIT=0x27c6000
    (OUT/'xp.ld').write_text('ENTRY(receive93) SECTIONS { . = 0x027c2000; .mod : { KEEP(*(.text.receive93)) KEEP(*(.text.*93)) *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')
    zig=ROOT.parent/'tools/zig-x86_64-windows-0.15.2/zig.exe'
    cache=STAGE/'v58'
    env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(cache/'global'),ZIG_LOCAL_CACHE_DIR=str(cache/'local'),HOME=str(OUT))
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-g','-fno-sanitize=all',
        '-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin',
        '-ffunction-sections','-fdata-sections','-I',tools,'-I',OUT,'-Txp.ld','-Wl,--gc-sections,-e,receive93','-o','xp.elf',str(tools/'levels93.c')],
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
    return code,{k:v for k,v in symbols.items() if k.endswith('93')}


from party6_battle_parchment import backgrounds
battle_qa93=ROOT/'qa/party6/battle_ui_fixed_fr'
def rows93(n,lang,top):
 maps,tiles,pal=backgrounds((battle_qa93/'vanilla_bg_texture.bin').read_bytes(),(battle_qa93/'vanilla_bg_palette.bin').read_bytes(),2 if lang=='fr' else 1,n,top)
 rows=[];indices=bytearray()
 for data in maps:
    for i in range(0,len(data),64):
        row=data[i:i+64]
        if row not in rows:rows.append(row)
        indices.append(rows.index(row))
 return rows,indices
def encode93(rows):
 offsets=[];encoded=bytearray(len(rows)*2)
 for row in rows:
    offsets.append(len(encoded));words=struct.unpack('<32H',row);i=0
    while i<32:
        n=1
        while i+n<32 and words[i+n]==words[i]:n+=1
        encoded.extend(struct.pack('<HH',n,words[i]));i+=n
 struct.pack_into('<'+'H'*len(rows),encoded,0,*offsets)
 return bytes(encoded)

def combat93(z,n,lang,entry):
    base=U(z,12);table=U(z,20)-base
    def locate(site):
        j,=[i for i in range(table+4,table+4+16*U(z,table),16) if U(z,i+4)==site]
        return site+8+((U(z,j+12)&0xffffff)<<2)-base
    a=locate(0x2181358)+28
    assert U(z,a)==0x27ba364
    yield a,pack32(entry)
    # Shift the Niv./Lv. label one tile to the right in every layout,
    # leaving existing dynamic row colours and the texture bank alone.
    rows,idx=rows93(n,lang,True)
    move=set()
    for sel in range(n+1):
        y=24 if sel==n else 0
        for row in range(n):
            # The installed parchment renderer uses +14 in both row heights.
            line=y+14
            for k in range(line//8,(line+7)//8+1):move.add(idx[24*sel+k])
            y+=52 if sel==row else 28
    old=encode93(rows)
    assert z.count(old)==1 and idx in z
    for j in move:
        t=rows[j]
        assert t[14:16]==t[12:14],(n,lang,j,t[:16].hex())
        rows[j]=t[:8]+t[12:14]+t[8:12]+t[14:]
    new=encode93(rows)
    assert len(new)<=len(old),(n,lang,len(old),len(new))
    yield z.index(old),new
    # Regular and status paths draw the same primary level digits.
    off=locate(0x2181200)
    push='push {r0-r12,lr}; mrs ip,cpsr; push {ip,lr}; '
    old=asm(push+'ldr r0,[sp,#12];and r0,r0,#255',base+off)
    assert z[off:off+20]==old,(z[off:off+20].hex(),old.hex())
    yield off,asm('mov r2,#49;'+push+'ldrb r0,[sp,#12]',base+off)

def plan(source):
    assert sha(source)==V92 and sha(original())==ORIGINAL_SHA
    previous=read(PRIOR)
    assert previous['installed'] and previous['sha256']==V92
    syms=previous['navigation']
    code,s=compile93(syms)
    assert s['card93']==ENTRY
    edits=[]
    with source.open('rb') as f:
        reader=Reader(f)
        pos,block=resident(f,reader)
        def put(at,old,new):
            assert len(new)==len(old)>0 and fetch(f,at,len(old))==old,(hex(at),old[:8].hex(),fetch(f,at,8).hex())
            edits.append((at,len(old),new))
        def add(a,data,limit):
            if isinstance(data,str):data=asm(data+'; .ltorg',a)
            assert a+len(data)<=limit
            put(pos+a-BASE,bytes(len(data)),data)
        add(ENTRY,code,LIMIT93)
        add(ART93,field_art(),SHIFT93)
        # One unscaled 16x16 sprite per job, with a 12x12 visible tile.
        # The secondary sits 14 px below the first, with two clear rows.
        a=0x27b2c1c
        put(pos+a-BASE,asm('add r2,r2,#0xc000',a),asm('add r2,r2,#0xe000',a))
        a=0x27ba820
        put(pos+a-BASE,asm('bl 0x27ba170',a),asm(f"bl {s['pair93']}",a))
        a=0x27b37f0
        add(a,f"ldr r2,[sp]; b {s['align93']}",ART93)
        for n in range(1,7):
            for lang in ('fr','en'):
                name=f'water/btl{n}_{lang}.bin'
                off=reader.spans[reader.fs.idOf(name)][0]
                z=reader.getFileByName(name)
                for j,new in combat93(z,n,lang,a):
                    put(off+j,z[j:j+len(new)],new)
        def overlay(n,changes):
            info=struct.unpack('<8I',fetch(f,U(reader.head,0x50)+32*n,32))
            low,high=reader.spans[info[6]]
            assert high-low==info[2]==info[7]
            for a,data in changes:
                out=low+a-info[1]
                assert low<=out and out+len(data)<=high
                put(out,fetch(f,out,len(data)),data)
        xp,s2=comp_up93()
        s.update(s2)
        add(0x27c2000,xp,0x27c6000)
        a=0x27c8120
        put(pos+a-BASE,asm('bl 0x27b01b0',a),asm(f"bl {s['receive93']}",a))
        armoff,_,va,n=struct.unpack_from('<4I',reader.head,32)
        def arm(a,old,new):
            put(armoff+a-va,asm(old,a),asm(new,a))
        arm(0x205ae94,'bl 0x205ac50',f"bl {s['journalDraw93']}")
        arm(0x20dd198,'ldr r0,[r0,#0x950];mov r1,r4;and r0,r0,#255;bl 0x20dd1ac',
            f"mov r1,r4;bl {s['equip93']};nop;nop")
        arm(0x20dd444,'ldr r0,[r0,#0x950];and r7,r0,#255','mov r7,r0;nop')
        arm(0x20dd45c,'bl 0x20dd1ac',f"bl {s['equip93']}")
        arm(0x20dd62c,'ldr r0,[r0,#0x950];cmp r0,#0;moveq r0,#2',
            f"ldr r1,[r5];bl {s['armor93']}; b 0x20dd660")
        a=0x27c6c00
        arm(0x2083b10,'b 0x209ac90',f'b {a}')
        add(a,f"""
            cmp r0,#0
            beq 0x209ac90
            cmp r1,#54
            blo 0x209ac90
            cmp r1,#288
            bhs 0x209ac90
            push {{r0-r3,ip,lr}}
            bl 0x209ac90
            cmp r0,#0
            strne r0,[sp]
            pop {{r0-r3,ip,lr}}
            bxne lr
            b {s['manual93']}
        """,a+0x80)
        a+=0x80
        arm(0x2083e38,'push {r3-r11,lr}',f'b {a}')
        add(a,f"""
            push {{r0-r3,ip,lr}}
            bl {s['spells93']}
            pop {{r0-r3,ip,lr}}
            push {{r3-r11,lr}}
            b 0x2083e3c
        """,a+0x80)
        overlay(4,journal93(s))
        nxt=0x27c6000
        def hooks93():
            nonlocal nxt
            def hook(site,old,body):
                nonlocal nxt
                orig=asm(old,site)
                t=U(reader.head,0x50)+23*32
                at=reader.spans[23][0]+site-U(fetch(f,t+4,4),0)
                assert fetch(f,at,4)==orig,(hex(site),fetch(f,at,4).hex(),orig.hex())
                dest=nxt
                payload=asm(body+f'; b {site+4}; .ltorg',dest)
                nxt+=len(payload)
                add(dest,payload,0x27c6c00)
                return site,asm(f'b {dest}',site)
            yield hook(0x21f0998,'ldrsb r0,[r6,#0x11]',f"""
                push {{r0-r3,ip,lr}}
                mov r0,r5
                bl {s['secondary93']}
                cmp r0,#0
                addne r1,r6,r5
                movne r2,#1
                strbne r2,[r1,#0x12]
                pop {{r0-r3,ip,lr}}
                ldrsb r0,[r6,#0x11]""")
            yield hook(0x21f0c00,'ldrh r1,[r8,#4]',"""
                ldr r1,=0x27c77d0
                str r8,[r1]
                ldrh r1,[r8,#4]""")
            yield hook(0x21f0d08,'str r9,[r4]',f"""
                push {{r0-r3,ip,lr}}
                mov r0,r6
                bl {s['secondary93']}
                cmp r0,#0
                pop {{r0-r3,ip,lr}}
                bne 0x21f0d10
                str r9,[r4]""")
            yield hook(0x21f0d9c,'ldr r0,[r4]',f"""
                push {{r0-r3,ip,lr}}
                ldr r0,[r4,#0x18]
                mov r1,fp
                ldr r2,=0x27c77d0
                ldr r2,[r2]
                bl {s['done93']}
                pop {{r0-r3,ip,lr}}
                ldr r0,[r4]""")
            yield hook(0x21d9734,'add r4,sp,#12',f"""
                add r4,sp,#12
                push {{r0-r3,ip,lr}}
                ldr r0,[r10,#0xec]
                mov r1,r4
                bl {s['values93']}
                pop {{r0-r3,ip,lr}}""")
            yield hook(0x21f0f10,'ldrh r0,[r9,#4]',f"""
                mov r0,r7
                add r1,sp,#0x164
                bl {s['text93']}
                cmp r0,#0
                bne 0x21f0fac
                ldrh r0,[r9,#4]""")
            yield hook(0x21f105c,'bl 0x21f4fc8',f"""
                bl 0x21f4fc8
                cmp r0,#0
                beq 0x21f1060
                ldr r0,[r4,#0x18]
                bl {s['again93']}
                cmp r0,#0
                movne r0,#2
                strne r0,[r4]
                bne 0x21f1214
                mov r0,#1""")
        overlay(23,hooks93())
        anchors=spans(reader)
        for base,stub,call in ((FIELD,SHIFT93,0x27ba74c),(RAISED,SHIFT93+0x40,0x27ba7b4)):
            put(pos+call-BASE,asm(f"bl {syms['card92']}",call),asm(f'bl {ENTRY}',call))
            # The comparison sentinel, cache flush and upload each use an
            # independent literal. Preserve the small artwork in place for other screens.
            anchor=anchors[base]
            for off,lit in ((0x1c24,0x1d48),(0x1d04,0x1d68),(0x1d10,0x1d6c)):
                word=U(fetch(f,anchor+off,4),0)
                assert off+8+(word&0xfff)==lit
                put(anchor+lit,pack32(base+0x5400),pack32(ART93))
            put(anchor+0x124,asm('add r1,r8,#0x2b000',base+0x124),asm(f'b {stub}',base+0x124))
            add(stub,f"""
                ldr r2,=0x27b5780
                ldr r2,[r2]
                add r1,r8,#0x28000
                add r1,r1,r2,lsl #12
                b {base+0x128}
            """,stub+0x40)
    return sorted(edits),dict(syms,**s,field_art93=ART93)
