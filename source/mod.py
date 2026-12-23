"""Water’s Edition • native ARM modules and Build 127–132 edits."""
from pathlib import Path
import struct
import subprocess

from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM
import ndspy.code
from ndspy import codeCompression

from formats import LANGS, SIG, Reader, fetch, parts, rows, tagged, u32 as U

NATIVE = Path(__file__).resolve().parent / "native"
engine = Ks(KS_ARCH_ARM, KS_MODE_ARM)


def asm(source, address):
    return bytes(engine.asm(source, addr=address)[0])


CODE127,BRIDGE127,DATA127=0x027cc300,0x027cca00,0x027ccf00
GROW127=0x027bc000

LEARN = 0x027c1000
VOCATION_TABLE=0x23d3558
EXTRA96=[(8,71,16),(8,25,42),(3,68,66),(10,66,46),(10,69,72),(2,70,68)]
EXTRA97=[(3,71,10),(3,25,34)]+EXTRA96[2:]
PAIRED97=EXTRA97[:2]
REFRESH=0x27c6c84
SOLO=0x27c1400

def enum_bytes(items):
    return b''.join(bytes(t)+bytes(1) for t in items)+bytes(4)

EXEMPT={165,215}  # Half-Inch, Jack's Knack
COSTS={146:0,208:0,156:5,160:0,165:0,167:2,172:1,177:4,476:0,215:0,477:0,198:2}

# Fixed entry points used by assembly hooks and later overlays. Editing the
# older unit must not move any of these without porting the callers too.
BASE = 0x027b0000
ENTRY = BASE + 0x4000
DUAL = {
    'save_duo': 0x0000, 'load_duo': 0x0058, 'add_growth': 0x00b8, 'award': 0x01b0,
    'refresh': 0x03c0, 'switch_main': 0x0478, 'request': 0x04e4, 'confirm': 0x0638,
    'secondary_label': 0x073c, 'monster_init': 0x07ac, 'monster_copy': 0x0964,
    'monster_form': 0x09c8, 'monster_factor': 0x0aec, 'thief': 0x0b78,
    'weights': 0x0c20, 'allure': 0x0dec, 'charm': 0x0e7c, 'sage_rate': 0x0fa0,
    'defence': 0x1064, 'evade': 0x1280, 'counter': 0x135c, 'dodge': 0x1518,
    'share': 0x16b0, 'encore': 0x1900, 'impact': 0x1aec,
    'init_gauges': 0x1ee4, 'progress': 0x20f8, 'row79': 0x2164, 'paint79': 0x2274,
}


def compile79(zig, work):
    (work/'mod.ld').write_text('ENTRY(award) SECTIONS { . = 0x027b0000; .mod : { *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-g','-fno-sanitize=all','-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin','-Tmod.ld','-Wl,-e,award','-o','mod.elf',str(NATIVE/'dual79.c')],cwd=work,check=True)
    elf=(work/'mod.elf').read_bytes()
    assert elf[:6]==b'\x7fELF\x01\x01'
    stride,count=struct.unpack_from('<HH',elf,46)
    sections=[struct.unpack_from('<10I',elf,U(elf,32)+i*stride) for i in range(count)]
    blob=bytearray(0x245a);names={}
    for _,kind,flags,addr,offset,size,link,_,__,ent in sections:
        if flags&2 and size:
            assert kind==1 and BASE<=addr and addr+size<=BASE+len(blob)
            blob[addr-BASE:addr-BASE+size]=elf[offset:offset+size]
        if kind==2:
            for j in range(offset,offset+size,ent):
                name,value=struct.unpack_from('<2I',elf,j)
                a=sections[link][4]+name
                if BASE<=value<BASE+len(blob):names[elf[a:elf.index(0,a)].decode()]=value
    assert names['award']==U(elf,24)

    for name, offset in DUAL.items():
        if names[name] != BASE + offset:
            raise ValueError(f"{name} moved. Revisit the fixed-address hooks.")
    return blob


def compile_impact(zig, work):
    # Keep the 79 input files immutable. Replace only the old weapon bonus at
    # its original point in the calculation. The Ranger dodge path stays original.
    tools=NATIVE
    oldcode=(tools/'combat79.inc').read_text(encoding='utf-8')
    match="""            u32 type=weapon(p,a);
            if((type==1&&has(p,5))||(type==2&&has(p,12)))n=percent(n,105,32767);"""
    assert oldcode.count(match)==1
    code=oldcode.replace('KEEP void impact(', '#include "affinity81.inc"\nKEEP void impact(')
    code=code.replace(match,'            n=percent(n,100+affinity_bonus(p,a),32767);')
    main=(tools/'dual79.c').read_text(encoding='utf-8')
    unit=main.replace('#include "combat79.inc"',code)
    assert '100+affinity_bonus(' in unit
    (work/'impact.c').write_text(unit,encoding='utf-8')
    (work/'impact.ld').write_text('ENTRY(impact) SECTIONS { . = 0x027b4000; .mod : { *(.text.impact) *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')

    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-fno-sanitize=all',
        '-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin',
        '-ffunction-sections','-fdata-sections','-I',tools,'-Timpact.ld','-Wl,--gc-sections,-e,impact','-o','impact.elf','impact.c'],
        cwd=work,check=True)
    elf=(work/'impact.elf').read_bytes()
    assert elf[:6]==b'\x7fELF\x01\x01' and U(elf,24)==ENTRY
    stride,count=struct.unpack_from('<HH',elf,46)
    sections=[struct.unpack_from('<10I',elf,U(elf,32)+i*stride) for i in range(count)]
    sec,=[s for s in sections if s[2]&2 and s[5]]
    assert sec[1]==1 and sec[3]==ENTRY and 0<sec[5]<=0x800
    return elf[sec[4]:sec[4]+sec[5]]

def compile127(zig, work):
    (work/'mod.ld').write_text('ENTRY(capture127) SECTIONS { . = 0x027cc300; .mod : { *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Oz','-g','-fno-sanitize=all','-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin','-Tmod.ld','-Wl,-e,capture127','-o','mod.elf',str(NATIVE/'ratio127.c')],cwd=work,check=True)
    elf=(work/'mod.elf').read_bytes()
    assert elf[:6]==b'\x7fELF\x01\x01'
    stride,count=struct.unpack_from('<HH',elf,46)
    sections=[struct.unpack_from('<10I',elf,U(elf,32)+i*stride) for i in range(count)]
    blob=bytearray(BRIDGE127-CODE127);names={}
    for _,kind,flags,addr,offset,size,link,_,__,ent in sections:
        if flags&2 and size:
            assert kind==1 and CODE127<=addr and addr+size<=BRIDGE127
            blob[addr-CODE127:addr-CODE127+size]=elf[offset:offset+size]
        if kind==2:
            for j in range(offset,offset+size,ent):
                name,value=struct.unpack_from('<2I',elf,j)
                a=sections[link][4]+name
                if CODE127<=value<BRIDGE127:names[elf[a:elf.index(0,a)].decode()]=value
    assert names['capture127']==U(elf,24)
    return bytes(blob),names

def compile110(zig, work):
    tools = NATIVE
    ENTRY = 0x027c5400
    LIMIT = 0x027c5f00
    (work/'xp.ld').write_text('ENTRY(init110) SECTIONS { . = 0x027c5400; .mod : { KEEP(*(.text.init110)) KEEP(*(.text.*110)) *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')

    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Oz','-g','-fno-sanitize=all',
        '-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin',
        '-ffunction-sections','-fdata-sections','-I',tools,'-I',work,'-Txp.ld','-Wl,--gc-sections,-e,init110','-o','xp.elf',str(tools/'bars110.c')],
        cwd=work,check=True)
    elf=(work/'xp.elf').read_bytes()
    assert elf[:6]==b'\x7fELF\x01\x01' and U(elf,24)==ENTRY
    stride,count=struct.unpack_from('<HH',elf,46)
    sections=[struct.unpack_from('<10I',elf,U(elf,32)+i*stride) for i in range(count)]
    symbols={};code=None
    for _,kind,flags,addr,offset,size,link,_,__,ent in sections:
        if flags&2 and size:
            assert code is None and kind==1 and addr==ENTRY and addr+size<=LIMIT,(hex(addr),size,LIMIT-ENTRY)
            code=elf[offset:offset+size]
        if kind==2:
            for j in range(offset,offset+size,ent):
                name,value=struct.unpack_from('<2I',elf,j)
                a=sections[link][4]+name
                if ENTRY<=value<LIMIT:symbols[elf[a:elf.index(0,a)].decode()]=value
    return code,{k:v for k,v in symbols.items() if k.endswith('110')}

def edits127(source, zig, work):
    """Build the HP/MP module and EXP renderer, then map their entry points."""
    dual = compile79(zig, work)
    impact = compile_impact(zig, work)
    xp, entries = compile110(zig, work)
    changes = []
    with source.open('rb') as f:
        r=Reader(f)
        off,_,ram,size=struct.unpack_from('<4I',r.head,32)
        arm=fetch(f,off,size)
        sections=ndspy.code.MainCodeFile(arm,ram).sections
        def put(va,before,after):
            assert len(before)==len(after)>0 and before!=after
            sec,=[s for s in sections if s.ramAddress<=va and va+len(before)<=s.ramAddress+len(s.data)]
            assert arm.count(sec.data)==1
            pos=off+arm.index(sec.data)+va-sec.ramAddress
            assert fetch(f,pos,len(before))==before,hex(va)
            changes.append((pos,len(before),after))
        # Rebuild the dual-vocation unit while preserving the three detours
        # installed by the affinity and healing revisions (81 and 101).
        old_dual = fetch(f, r.locate(BASE, len(dual)), len(dual))
        for at, original in ((0x14f0, 'blx r3'), (0x18e8, 'blx r6'), (0x1aec, 'cmp r2,#0')):
            assert dual[at:at+4] == asm(original, BASE + at)
            dual[at:at+4] = old_dual[at:at+4]
        assert dual[0x3c0:0x3c4] == old_dual[0x3c0:0x3c4]  # overwritten by 127
        if dual != old_dual:
            for begin, end in [(0, 0x3c0), (0x3c4, len(dual))]:
                if old_dual[begin:end] != dual[begin:end]:
                    put(BASE + begin, old_dual[begin:end], bytes(dual[begin:end]))
        old_impact = fetch(f, r.locate(ENTRY, 0x800), 0x800)
        assert not any(old_impact[0x6a8:])  # the next hook begins at 0x027b4800
        if impact.ljust(0x800, b'\0') != old_impact:
            put(ENTRY, old_impact, impact.ljust(0x800, b'\0'))
        # The release already contains the v110 renderer. Compile it again
        # and update all four call sites if a source edit moves the symbols.
        start, limit = 0x027c5400, 0x027c5f00
        before_xp = fetch(f, r.locate(start, limit-start), limit-start)
        after_xp = xp.ljust(limit-start, b'\0')
        if after_xp != before_xp:
            put(start, before_xp, after_xp)
        for site, op, label, old in [
            (0x027c82dc, 'bl', 'init110',     41702400),
            (0x027c82f4, 'bl', 'paint110',    41703100),
            (0x023d3200, 'b',  'row110',      41702892),
            (0x023d34ec, 'bl', 'progress110', 41702744),
        ]:
            if old != entries[label]:
                put(site, asm(f"{op} {old}", site), asm(f"{op} {entries[label]}", site))
        blob,names=compile127(zig, work)
        put(CODE127,bytes(len(blob)),blob)
        def hook(a,old,body,overlay=False):
            pc=BRIDGE127+len(bridges)*0x30
            bridges.append(pc)
            code=asm(body,pc)
            assert len(code)<=0x30 and pc+len(code)<=DATA127
            put(pc,bytes(len(code)),code)
            prev,branch=asm(old,a),asm('b '+hex(pc),a)
            if overlay:
                start,end=r.spans[3]
                pos=start+a-0x021536e0
                assert start<=pos<end-4 and fetch(f,pos,4)==prev
                changes.append((pos,4,branch))
            else: put(a,prev,branch)
        bridges=[]
        hook(0x02155880,'ldr r1,[r5,#0x134]',f"mov r0,r5;mov r1,r10;bl {names['capture127']};b 0x021558e0",True)
        hook(0x0215576c,'ldr r6,[r4,#0x134]',f"mov r0,r4;mov r1,r5;bl {names['restore127']};b 0x02155800",True)
        for a in [0x027b03c0,0x027b6b28]:
            put(a,asm('push {r4-r9,r11,lr}',a),asm('b '+hex(names['refresh127']),a))
        for a,fn in [(0x023da0cc,'save127'),(0x023da430,'load127')]:
            hook(a,'pop {r4-r10,pc}',f"mov r0,r4;bl {names[fn]};pop {{r4-r10,pc}}")
        # Regenerate from the actual level curves. The packed sheet stores
        # Mending before Might, unlike the data/prm records.
        before,after=bytearray(),bytearray()
        for v in range(1,13):
            rows=[t['values'] for t in tagged(r.getFileByName('data/prm/level%d.bin'%v))['records'] if t['tag']==102]
            assert len(rows)==99
            for row in rows:
                for buf,order in [(before,(1,3,2,4,5,6,7,8,9)),(after,(1,3,2,4,5,7,6,8,9))]:
                    buf.extend(struct.pack('<IH9Bx',row[0],row[10],*(row[i]//4 for i in order)))
        assert sum(a!=b for a,b in zip(before,after))==1732
        put(GROW127,bytes(before),bytes(after))
    changes.sort()
    assert all(p+n<=q for (p,n,_),(q,_,_) in zip(changes,changes[1:]))
    return changes

def edits128(source, original):
    before=parts(source)[3]
    clean=parts(original)[3]
    assert set(COSTS)=={aid for _,_,aid,_ in SIG.values()}
    for entries in (before,clean):
        records=[r['values'] for r in tagged(entries['skilltable.bin'][1])['records'] if r['tag']==102]
        for tree,(panel,sp,aid,_) in SIG.items():
            assert min((r[2],r[0],r[3]) for r in records if r[1]==tree and r[4]==1 and r[2]>0)==(sp,panel,aid)
    vanilla={(l,a):rec[8] for l,a,_,rec in rows(clean) if a in COSTS}
    assert len(vanilla)==len(COSTS)*len(LANGS)
    seen=set()
    changes=[]
    for lang,aid,at,rec in rows(before):
        if aid not in COSTS:continue
        assert (lang,aid) not in seen and rec[8]==0
        seen.add((lang,aid))
        cost=0 if aid in EXEMPT else vanilla[lang,aid]
        assert cost==COSTS[aid]
        if cost:changes.append((at+8,1,bytes([cost])))
    assert seen==set(vanilla) and len(changes)==25
    # The 20-slot limit only affects the primary native list. Copy all
    # overflow entries to the existing, zero-terminated dual learning list.
    off,arm,img,_=parts(source)
    def address(a):
        s,=[s for s in img.sections if s.ramAddress<=a<s.ramAddress+len(s.data)]
        assert arm.count(s.data)==1
        return off+arm.index(s.data)+a-s.ramAddress
    with source.open('rb') as f:
        r=Reader(f)
        native=[tuple(t['values']) for t in tagged(r.getFileByName('data/prm/spelltable.bin'))['records']
                if t['tag']==103 and 1<=t['values'][0]<=12]
        assert fetch(f,address(VOCATION_TABLE),28)==enum_bytes(EXTRA97)
        assert len(native)==113 and len(EXTRA97)==6 and EXTRA97[:2]==PAIRED97
        assert set(j for _,j,_ in native+EXTRA97)==set(range(72))-{60}
        assert len(set((v,j) for v,j,_ in native+EXTRA97))==119
        old=b''.join(bytes(t) for t in native+PAIRED97)
        more=b''.join(bytes(t) for t in EXTRA97[2:])
        pos=address(LEARN)
        assert LEARN+len(old)+len(more)+3<SOLO
        assert fetch(f,pos,len(old)+len(more)+3)==old+bytes(len(more)+3)
        changes.append((pos+len(old),len(more),more))
    return sorted(changes)

# Build 129. These constants describe the existing Build 126 encounter hooks.
# Each row contains HP, finite MP, Attack, Defence, Agility and base spell
# power as percentages of the original values at full strength.
GATE112=0x023d2000
REGION112=0x027b3600
RATE_HP112=0x027b3740
ORDINARY112=[150,120,140,125,130,140]
BOSS112=[250,120,200,200,130,150]
PARTY=0x023d6aa4
TIER=GATE112+4
TABLE=GATE112+0x28
STATS=0x027b6ea4
FORM=0x027b6974
FACTOR=0x027b6a4c
WEIGHTS=[0,0,0,15,50,100]

# Six pairs of indices in order: ordinary 4/5/6, boss 4/5/6.
# The least common denominator is 400 (4-member DEF is exactly 415/400).
def rates():
    rows=[]
    for baseline in (ORDINARY112,BOSS112):
        for weight in WEIGHTS[3:]:
            row=[]
            for v in baseline:
                q,r=divmod((v-100)*weight,25)
                assert r==0
                row.append(400+q)
            rows.append(row)
    return rows

RATES=rates()

def bodies():
    # ENROLL clears this word on every encounter and counts bits 0..5 only.
    # An absent/invalid count or a restricted encounter defaults to vanilla.
    # Stay in the previous 104-byte regional stub. The live gate is untouched.
    tier=asm(f"""
        ldr r0,={PARTY}
        ldrb r0,[r0]
        sub r0,r0,#3
        cmp r0,#3
        movhi r0,#0
        bx lr
        .ltorg
    """,TIER)
    yield TIER,TABLE,tier
    yield TABLE,GATE112+104,b''.join(struct.pack('<5H',*r[:5]) for r in RATES)

    # Init and clone set five halfwords. A transformation gets only rolled
    # HP/MP here; leave the v115 RNG fix and the form's rebind path in place.
    yield FORM,0x027b69fc,asm(f"""
        add r0,r4,#0x188
        add r1,r6,#0x2c
        mov r2,#4
        bl {STATS+4}
        b 0x027b69fc
    """,FORM)
    # HP exception helper in the v112 payload returns 100 for the eleven
    # protected records only. Use its result as a predicate. All EU packed
    # magic attributes are zero (verified below); never modify their flags.
    # Exact half-up rounding once: floor((x*rate+200)/400). The reciprocal
    # is exact here for all 16-bit inputs and rates <= 1000.
    yield STATS,0x027b6fb4,asm(f"""
        mov r2,#10
        push {{r4-r8,lr}}
        mov r4,r0
        mov r5,r1
        mov r6,r2
        bl {TIER}
        cmp r0,#0
        popeq {{r4-r8,pc}}
        sub r1,r0,#1
        ldrb r0,[r5,#-5]
        tst r0,#16
        addne r1,r1,#3
        add r1,r1,r1,lsl #2
        ldr r7,={TABLE}
        add r7,r7,r1,lsl #1
        sub r2,r5,#0x2c
        bl {RATE_HP112}
        cmp r3,#100
        moveq r5,#2
        movne r5,#0
        ldr r8,={(2**40+399)//400}
      next:
        ldrh r0,[r4,r5]
        cmp r5,#2
        bne scale
        cmp r0,#255
        bhs skip
      scale:
        ldrh r1,[r7,r5]
        mul r2,r0,r1
        add r2,r2,#200
        umull r0,r1,r2,r8
        lsr r0,r1,#8
        ldr r3,=65535
        cmp r5,#2
        moveq r3,#254
        cmp r5,#8
        ldreq r3,=999
        cmp r0,r3
        movhi r0,r3
        strh r0,[r4,r5]
      skip:
        add r5,r5,#2
        cmp r5,r6
        blo next
        pop {{r4-r8,pc}}
        .ltorg
    """,STATS)

    # Keep the existing spell eligibility and source lookup. Apply the
    # interpolated coefficient only to the same fixed-base magic as v128.
    floats=0x027b6ac4-24
    yield FACTOR,floats,asm(f"""
        push {{r4-r6,lr}}
        mov r4,r0
        bl {GATE112}
        cmp r0,#0
        blne {TIER}
        cmp r0,#0
        moveq r0,#0x3f800000
        popeq {{r4-r6,pc}}
        sub r5,r0,#1
        bl 0x0200f398
        cmp r0,#0
        beq ordinary
        mov r1,r4
        bl 0x0200fe78
        cmp r0,#0
        ldrne r0,[r0,#0x148]
        cmpne r0,#0
        ldrbne r1,[r0,#0x27]
        tstne r1,#16
        addne r5,r5,#3
      ordinary:
        ldr r1,={floats}
        ldr r0,[r1,r5,lsl #2]
        pop {{r4-r6,pc}}
        .ltorg
    """,FACTOR)
    yield floats,0x027b6ac4,struct.pack('<6f',*(r[5]/400 for r in RATES))

def edits129(source):
    # The source image has already passed through edits127 and edits128.
    assert len(WEIGHTS)==6 and WEIGHTS[:3]==[0,0,0]
    assert all(type(v) is int and 0<=v<=100 for v in WEIGHTS)
    assert len(RATES)==6 and all(len(r)==6 and all(400<=n<=1000 for n in r) for r in RATES)
    with source.open('rb') as f:
        reader=Reader(f)
        def original_at(va,size):
            return fetch(f,reader.locate(va,size),size)
        table=reader.getFileByName('data/prm/mon_btldata.nat')
        entries=[table[i:i+132] for i in range(4,len(table)-131,132)]
        assert len(entries)==438 and all(U(r,0x68)&0x3fffffff==0 for r in entries)
        assert original_at(GATE112,104)==asm(f'b {REGION112}',GATE112).ljust(104,bytes(1))
        assert original_at(0x23dad6c,8)==struct.pack('<2I',PARTY,PARTY)
        changes=[]
        for start,end,code in bodies():
            size=end-start
            assert 0<len(code)<=size
            changes.append((reader.locate(start,size),size,code.ljust(size,bytes(1))))
    assert len(changes)==6
    return changes


# Battle guests (actor 206) have no monster record: the index at +2 is -1.
# The block and evasion rolls send every actor outside 0..3, 233 and 234 down
# the monster path, where the lookup for -1 returns null and is then read.
# Keep the player test and leave the roll with 0 when there is no record.
GUESTS=[
    (0x023d2250,0x0215615c,'r3-r7'),  # block
    (0x023d2270,0x021562b4,'r4-r8'),  # evasion
]

def edits130(source):
    # The source image has already passed through edits127 to edits129.
    changes=[]
    with source.open('rb') as f:
        reader=Reader(f)
        for at,site,saved in GUESTS:
            old=asm(f"""push {{ip}}; mov ip,r6
                cmp ip,#233; cmpne ip,#234; moveq ip,#0
                cmp ip,#3; pop {{ip}}; b {site+4}""",at)
            # r6 is the target ID and r4 its actor. Both callers push {saved,lr}.
            new=asm(f"""cmp r6,#233; cmpne r6,#234; cmpne r6,#3; ble {site+4}
                ldrsh r0,[r4,#2]; adds r0,r0,#1
                popeq {{{saved},pc}}; b {site+4}""",at)
            assert len(old)==len(new)==32
            pos=reader.locate(at,32)
            assert fetch(f,pos,32)==old,hex(at)
            changes.append((pos,32,new))
    return changes


# The loops that mark computer-controlled allies as ready still walked the
# native four-slot party list, so a fifth or sixth ally on any tactic but
# Follow Orders left the round waiting forever. SIDE holds all six IDs, with
# the count at +6. The formation writer fills both lists together.
SIDE=0x023dbf00
READY=[  # Loop setup, loop load, list register, count register, ID register
    (0x02175638,0x02175658,'r6','r7','sb'),
    (0x021756c8,0x021756e8,'r8','sb','r6'),
]

def edits131(source):
    # Overlay 0 is compressed. These instructions keep its stored size.
    with source.open('rb') as f:
        start,end=Reader(f).spans[0]
        packed=fetch(f,start,end-start)
    code=bytearray(codeCompression.decompress(packed))
    def put(at,before,after):
        old,new=asm(before,at),asm(after,at)
        pos=at-0x021536e0
        assert len(old)==len(new) and code[pos:pos+len(old)]==old,hex(at)
        code[pos:pos+len(new)]=new
    for setup,load,party,count,actor in READY:
        put(setup,f'bl 0x02010838; mov {party},r0; ldrb {count},[{party},#0xf7c]',
            f'mov r0,#{SIDE&0xfff00000}; add {party},r0,#{SIDE&0xff000}; '
            f'ldrb {count},[{party},#{(SIDE&0xfff)+6}]')
        # The two instructions before this one already add the index and #0xf00.
        put(load,f'ldrsb {actor},[r0,#0x78]',f'ldrb {actor},[r0]')
    blob=codeCompression.compress(bytes(code))
    assert len(blob)==len(packed)
    return [(start,len(blob),blob)]


# A group spell that meets Bounce queues one result per target. The original
# queue stops at five, and its fifth record overlaps the effect settings at
# scene+0x6f78. The scene still waits for every target, so a sixth ally left
# the battle waiting forever, and an overwritten record could crash it. The
# list of allies that reflected had four slots with its own count right after.
# Both now live in unused resident memory, with room for eight targets.
QUEUE132=0x027cbc00    # 8 records of 28 bytes
MIRRORS132=0x027cbd00  # 8 actor IDs, -1 when empty

def edits132(source):
    hi=QUEUE132&0xfffc0000
    queue,mirrors=QUEUE132-hi,MIRRORS132-hi
    base=0x021d8a40
    changes=[]
    with source.open('rb') as f:
        start,end=Reader(f).spans[25]
        assert end-start==0x171a0  # overlay 25 is stored uncompressed
        def put(at,before,after):
            old,new=asm(before,at),asm(after,at)
            new+=asm('nop',at)*((len(old)-len(new))//4)
            assert len(old)==len(new) and fetch(f,start+at-base,len(old))==old,hex(at)
            changes.append((start+at-base,len(new),new))
        # Clear all eight IDs before each action.
        put(0x021dcda0,'add r0,r4,#0xba',f'mov r0,#{hi}')
        put(0x021dcdb0,'add r0,r0,#0x6f00',f'add r0,r0,#{mirrors}')
        put(0x021dcdb8,'mov r2,#8','mov r2,#16')
        # Add a record. The delay field starts from the previous record.
        put(0x021dcdf8,'cmp r3,#5','cmp r3,#8')
        put(0x021dce00,'add r0,r4,#0x308; add r2,r0,#0x6c00',
            f'mov r0,#{hi}; add r2,r0,#{queue}')
        put(0x021dce14,"""add r2,r4,#0x6000; ldrb r3,[r2,#0xf00]
            mov r1,#0x1c; mov ip,#0
            mla r0,r3,r1,r4; add r0,r0,#0x6f00; strh ip,[r0,#0x20]
            ldrb r3,[r2,#0xf00]
            mla r0,r3,r1,r4; add r0,r0,#0x6f00; strh ip,[r0,#0x22]
            ldrb r3,[r2,#0xf00]; cmp r3,#0; beq 0x021dce68
            sub r2,r3,#1; mla r0,r2,r1,r4; mla r1,r3,r1,r4
            add r0,r0,#0x6f00; ldrh r2,[r0,#0x20]
            add r0,r1,#0x6f00; strh r2,[r0,#0x22]
            add r0,r4,#0x6000; ldrb r1,[r0,#0xf00]
            add r1,r1,#1; strb r1,[r0,#0xf00]; pop {r4,pc}""",f"""
            add r2,r4,#0x6000; ldrb r3,[r2,#0xf00]
            mov r1,#0x1c; mov r0,#{hi}; add r0,r0,#{queue}
            mla r0,r3,r1,r0; mov ip,#0; strh ip,[r0,#0x18]
            cmp r3,#0; ldrhne ip,[r0,#-4]; strh ip,[r0,#0x1a]
            add r3,r3,#1; strb r3,[r2,#0xf00]; pop {{r4,pc}}
            mov r0,#{hi}; add r0,r0,#{mirrors}; mov r2,#8
            ldrsh r3,[r0],#2; cmp r3,r1; bxeq lr
            cmp r3,#0; strhlt r1,[r0,#-2]; bxlt lr
            subs r2,r2,#1; bne 0x021dce58; bx lr""")
        # Everything that reads the records.
        put(0x021de14c,'add r1,sl,#0x308',f'mov r1,#{hi}')
        put(0x021de154,'add r5,r1,#0x6c00',f'add r5,r1,#{queue}')
        for at,dest in ((0x021de1b0,'r2'),(0x021deb28,'r0')):
            put(at,'add r0,sl,#0x308',f'mov r0,#{hi}')
            put(at+(4 if dest=='r2' else 8),f'add {dest},r0,#0x6c00',f'add {dest},r0,#{queue}')
        put(0x021deb54,'add r1,sl,sb; add r1,r1,#0x6000; ldr r1,[r1,#0xf14]',
            'ldr r1,[sp,#0x10]; add r1,r1,sb; ldr r1,[r1,#0xc]')
        put(0x021deb74,'add r0,sl,sb; add r0,r0,#0x6000','ldr r0,[sp,#0x10]; add r0,r0,sb')
        put(0x021deba4,'str r1,[r0,#0xf0c]','str r1,[r0,#4]')
        # Remember who reflected, then restore each of them afterwards.
        put(0x021ebee8,'bl 0x021634c8','bl 0x021dce4c')
        put(0x021deca0,'b 0x021decd4',f'mov r7,#{hi}')
        for at in (0x021deca4,0x021decc4):
            put(at,'add r0,sl,r5,lsl #1; add r0,r0,#0x6f00',
                f'add r0,r7,r5,lsl #1; add r0,r0,#{mirrors}')
        put(0x021decac,'ldrsh r1,[r0,#0xba]','ldrsh r1,[r0]')
        put(0x021deccc,'strh r6,[r0,#0xba]','strh r6,[r0]')
        put(0x021decd4,'cmp r5,#4','cmp r5,#8')
    return sorted(changes)
