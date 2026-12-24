"""Water’s Edition • native ARM modules and Build 127–139 edits."""
from pathlib import Path
import os
import struct
import subprocess

from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM
import ndspy.code
import ndspy.narc
import ndspy.rom
from ndspy import codeCompression

from formats import LANGS, SIG, Reader, archive, fetch, parts, rows, tagged, u32 as U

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

# Build 130 (v0.11.5). Public bugfix rollup (DeSmuME + melonDS 1.1 8 MiB):
#  - Story guest (actor 206) NULL monster-table guard in ov000 block/evasion
#    rolls (Issue #3 / PR #5 by simplysanatori).
#  - 16-entry Bounce & Cover queues/actor lists in autoload[7] + ov000 bounds
#    checks + 12 ov024/ov025 ally-ID checks (Issue #4).
#  - Field Tactics cursor hook for cells 18..20 (Issue #6a).
#  - ov017 VRAM descriptor ID check for reordered allies 233/234 (Issue #6b).
#  - 9 legacy 4-member battle Tactics/order loops in ov000 via SIDE (Issue #6c).
BOUNCE_QUEUE130  = 0x027CB800  # 16 x 0x1C (0x027CB800..0x027CB9C0)
BOUNCE_ACTORS130 = 0x027CB9C0  # 16 x s16  (0x027CB9C0..0x027CB9E0)
COVER_QUEUE130   = 0x027CBA00  # 16 x 0x20 (0x027CBA00..0x027CBC00)
COVER_ACTORS130  = 0x027CBC00  # 16 x s16  (0x027CBC00..0x027CBC20)
CODE1_130, CODE1_130_END = 0x027CBC40, 0x027CC000
CODE2_130, CODE2_130_END = 0x027CC680, 0x027CCA00
GET_PARTY_LIST130 = 0x023D53E8
TACTICS_ACTIVE130 = 0x023D9FFC
TACTICS_COUNT130  = 0x0216DFC8
TACTICS_GUARD130  = 0x02181BD0
TACTICS_MAGIC130  = 0x542D3650
TACTICS_RECTS130  = 0x021818BC  # EXTRA_RECTS (0x021818E0) - 36


class _Arena130:
    def __init__(self, base, limit):
        self.base, self.limit, self.cursor = base, limit, base
        self.buf = bytearray(limit - base)

    def emit(self, name, source):
        at = self.cursor
        blob = asm(source + "\n.ltorg\n", at)
        assert len(blob) % 4 == 0 and at + len(blob) <= self.limit, (name, hex(at), len(blob))
        self.buf[at - self.base : at - self.base + len(blob)] = blob
        self.cursor += len(blob)
        return at


def _patch130(buf, base, at, old, new, desc):
    off = at - base
    assert 0 <= off and off + len(old) <= len(buf) and len(old) == len(new), desc
    assert bytes(buf[off : off + len(old)]) == old, (desc, hex(at))
    buf[off : off + len(new)] = new


def apply130(source):
    """Apply Build 130 changes in place on a Build 129 ROM image."""
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    c1 = _Arena130(CODE1_130, CODE1_130_END)
    c2 = _Arena130(CODE2_130, CODE2_130_END)
    syms = {}

    syms["add_cover_actor"] = c1.emit("add_cover_actor", f"""
        push {{r3, r4, lr}}
        add r2, r0, #0x6e00
        ldrsh lr, [r2, #0xfa]
        ldr r4, ={COVER_ACTORS130}
        mov ip, #0
        b ac_chk
      ac_loop:
        lsl r3, ip, #1
        ldrsh r3, [r4, r3]
        cmp r1, r3
        popeq {{r3, r4, pc}}
        add ip, ip, #1
      ac_chk:
        cmp ip, lr
        blt ac_loop
        cmp lr, #0
        poplt {{r3, r4, pc}}
        cmp lr, #16
        popge {{r3, r4, pc}}
        lsl r3, lr, #1
        strh r1, [r4, r3]
        add r3, lr, #1
        strh r3, [r2, #0xfa]
        pop {{r3, r4, pc}}
    """)

    syms["add_bounce_actor"] = c1.emit("add_bounce_actor", f"""
        push {{r3, r4, lr}}
        add r2, r0, #0x6f00
        ldrsh lr, [r2, #0xc2]
        ldr r4, ={BOUNCE_ACTORS130}
        mov ip, #0
        b ab_chk
      ab_loop:
        lsl r3, ip, #1
        ldrsh r3, [r4, r3]
        cmp r1, r3
        popeq {{r3, r4, pc}}
        add ip, ip, #1
      ab_chk:
        cmp ip, lr
        blt ab_loop
        cmp lr, #0
        poplt {{r3, r4, pc}}
        cmp lr, #16
        popge {{r3, r4, pc}}
        lsl r3, lr, #1
        strh r1, [r4, r3]
        add r3, lr, #1
        strh r3, [r2, #0xc2]
        pop {{r3, r4, pc}}
    """)

    syms["init_cover"] = c1.emit("init_cover", f"""
        push {{r4, lr}}
        mov r4, r0
        mov ip, #0
        add r3, r4, #0x6000
        strb ip, [r3, #0xe4d]
        strb ip, [r3, #0xe4c]
        ldr r0, ={COVER_ACTORS130}
        mvn r1, #0
        mov r2, #32
        bl 0x02001aac
        add r0, r4, #0x6e00
        mov r1, #0
        strh r1, [r0, #0xfa]
        pop {{r4, pc}}
    """)

    syms["init_bounce"] = c1.emit("init_bounce", f"""
        push {{r4, lr}}
        mov r4, r0
        mov ip, #0
        add r3, r4, #0x6000
        strb ip, [r3, #0xf00]
        strb ip, [r3, #0xeff]
        ldr r0, ={BOUNCE_ACTORS130}
        mvn r1, #0
        mov r2, #32
        bl 0x02001aac
        add r0, r4, #0x6f00
        mov r1, #0
        strh r1, [r0, #0xc2]
        add r0, r4, #0x6000
        str r1, [r0, #0xfc4]
        str r1, [r0, #0xfc8]
        str r1, [r0, #0xfcc]
        str r1, [r0, #0xfd0]
        pop {{r4, pc}}
    """)

    syms["enqueue_cover"] = c1.emit("enqueue_cover", f"""
        push {{r3, r4, r5, r6, lr}}
        mov r5, r0
        mov r4, r1
        add r0, r5, #0x6000
        ldrb r2, [r0, #0xe4d]
        cmp r2, #16
        pophs {{r3, r4, r5, r6, pc}}
        ldr r6, ={COVER_QUEUE130}
        add r6, r6, r2, lsl #5
        mov r0, r6
        bl 0x021dcd28
        ldrsh r3, [r4, #0x18]
        strh r3, [r6, #0x18]
        ldrsh r3, [r4, #0x1a]
        strh r3, [r6, #0x1a]
        mov r2, #0
        strh r2, [r6, #0x1c]
        strh r2, [r6, #0x1e]
        add r0, r5, #0x6000
        ldrb r2, [r0, #0xe4d]
        cmp r2, #0
        beq ec_inc
        ldrh r1, [r6, #-4]
        strh r1, [r6, #0x1e]
      ec_inc:
        add r2, r2, #1
        strb r2, [r0, #0xe4d]
        pop {{r3, r4, r5, r6, pc}}
    """)

    syms["enqueue_bounce"] = c1.emit("enqueue_bounce", f"""
        push {{r4, r5, lr}}
        mov r4, r0
        add r0, r4, #0x6000
        ldrb r3, [r0, #0xf00]
        cmp r3, #16
        pophs {{r4, r5, pc}}
        ldr r2, ={BOUNCE_QUEUE130}
        mov r0, #0x1c
        mla r5, r3, r0, r2
        mov r0, r5
        bl 0x021dcd28
        mov ip, #0
        strh ip, [r5, #0x18]
        strh ip, [r5, #0x1a]
        add r0, r4, #0x6000
        ldrb r3, [r0, #0xf00]
        cmp r3, #0
        beq eb_inc
        ldrh r2, [r5, #-4]
        strh r2, [r5, #0x1a]
      eb_inc:
        add r3, r3, #1
        strb r3, [r0, #0xf00]
        pop {{r4, r5, pc}}
    """)

    syms["btick_timers"] = c1.emit("btick_timers", f"ldr r5, ={BOUNCE_QUEUE130}; mov r6, #0; b 0x021de158")
    syms["btick_entry"] = c1.emit("btick_entry", f"ldr r2, ={BOUNCE_QUEUE130}; mov r0, #0x1c; mla r6, r1, r0, r2; b 0x021de1c0")
    syms["btick_s6_base"] = c1.emit("btick_s6_base", f"ldr r0, ={BOUNCE_QUEUE130}; mov r7, #0; b 0x021deb34")
    syms["btick_s6_item"] = c1.emit("btick_s6_item", f"""
        add r0, sl, #0x6000
        ldrb r0, [r0, #0xf00]
        cmp r7, r0
        bhs 0x021dec14
        ldr r1, ={BOUNCE_QUEUE130}
        add r1, r1, sb
        str r1, [sp, #0x14]
        ldr r1, [r1, #0x0c]
        mov r0, fp
        bl 0x021600f8
        movs r4, r0
        beq 0x021dec14
        add r0, r4, #0x14
        str r0, [sp, #0x0c]
        mov r8, #1
        b 0x021deb84
    """)
    syms["btick_s8_clean"] = c1.emit("btick_s8_clean", f"""
      s8_loop:
        ldr r2, ={BOUNCE_ACTORS130}
        lsl r3, r5, #1
        ldrsh r1, [r2, r3]
        mov r0, r4
        bl 0x0200fe78
        cmp r0, #0
        blne 0x02033fec
        ldr r2, ={BOUNCE_ACTORS130}
        lsl r3, r5, #1
        strh r6, [r2, r3]
        add r5, r5, #1
        cmp r5, #16
        blt s8_loop
        b 0x021decdc
    """)

    syms["ctick_timers"] = c1.emit("ctick_timers", f"ldr r5, ={COVER_QUEUE130}; mov r6, #0; b 0x021dcf48")
    syms["ctick_entry"] = c1.emit("ctick_entry", f"ldr r3, ={COVER_QUEUE130}; add r0, sp, #0x298; mov r1, #0x14; add r5, r3, r2, lsl #5; b 0x021dcfa4")
    syms["ctick_delay0"] = c1.emit("ctick_delay0", f"ldr r0, ={COVER_QUEUE130}; ldrh r0, [r0, #0x1e]; b 0x021dd73c")
    syms["ctick_clean"] = c1.emit("ctick_clean", f"""
      cc_loop:
        ldr r2, ={COVER_QUEUE130}
        add r2, r2, r6, lsl #5
        ldrsh r1, [r2, #0x18]
        mov r0, r4
        bl 0x0200fe78
        cmp r0, #0
        blne 0x02033fec
        ldr r2, ={COVER_QUEUE130}
        add r2, r2, r6, lsl #5
        strh r5, [r2, #0x18]
        strh r5, [r2, #0x1a]
        add r6, r6, #1
        ldrb r0, [r7, #0xe4d]
        cmp r6, r0
        blt cc_loop
        b 0x021de0f4
    """)

    cover_reads = [
        ("ca_rd0", 0x021DD070, "r7", "r1", 0x021DD07C),
        ("ca_rd1", 0x021DD380, "r5", "r3", 0x021DD38C),
        ("ca_rd2", 0x021DD3F8, "r6", "r1", 0x021DD404),
        ("ca_rd3", 0x021DD534, "r7", "r1", 0x021DD540),
        ("ca_rd4", 0x021DDB2C, "r8", "r1", 0x021DDB38),
        ("ca_rd5", 0x021DDCD0, "r7", "r3", 0x021DDCDC),
    ]
    for name, _, idx, dst, ret in cover_reads:
        syms[name] = c2.emit(name, f"ldr r0, ={COVER_ACTORS130}; lsl {dst}, {idx}, #1; ldrsh {dst}, [r0, {dst}]; b {ret}")

    syms["tactics_cursor"] = c2.emit("tactics_cursor", f"""
        push {{r1, ip, lr}}
        mrs lr, cpsr
        cmp r0, #18
        blt tc_native
        cmp r0, #21
        bge tc_native
        ldr ip, ={TACTICS_ACTIVE130}
        ldr ip, [ip]
        cmp ip, #2
        bne tc_native
        ldrb ip, [sl, #0xc4]
        cmp ip, #24
        bne tc_native
        ldr ip, ={TACTICS_COUNT130}
        ldrb ip, [ip]
        cmp ip, #4
        bls tc_native
        ldr ip, ={TACTICS_GUARD130}
        ldr ip, [ip]
        ldr r1, ={TACTICS_MAGIC130}
        cmp ip, r1
        bne tc_native
        ldr ip, ={TACTICS_RECTS130}
        add r0, ip, r0, lsl #1
        msr cpsr_f, lr
        pop {{r1, ip, lr}}
        b 0x0204de30
      tc_native:
        msr cpsr_f, lr
        pop {{r1, ip, lr}}
        add r0, sl, r0, lsl #1
        b 0x0204de30
    """)

    syms["ov17_appearance_id"] = c2.emit("ov17_appearance_id", "cmp r1, #233; cmpne r1, #234; cmpne r1, #3; b 0x021b3958")
    syms["ov0_e774"] = c2.emit("ov0_e774", f"push {{r0, r1, r2, r3, lr}}; bl {GET_PARTY_LIST130}; mov r6, r0; mov r8, r1; pop {{r0, r1, r2, r3, lr}}; b 0x0217e778")
    syms["ov0_e96c"] = c2.emit("ov0_e96c", f"push {{r0, r1, r2, r3, lr}}; bl {GET_PARTY_LIST130}; mov r6, r0; mov r7, r1; pop {{r0, r1, r2, r3, lr}}; b 0x0217e970")
    syms["ov0_ea74"] = c2.emit("ov0_ea74", f"push {{r1, r2, r3, lr}}; bl {GET_PARTY_LIST130}; mov r6, r0; mov r0, r1; pop {{r1, r2, r3, lr}}; b 0x0217ea78")
    syms["ov0_cc_read"] = c2.emit("ov0_cc_read", f"push {{r0, r2, r3, lr}}; bl {GET_PARTY_LIST130}; ldrb r1, [r0, r7]; pop {{r0, r2, r3, lr}}; mov r0, r6; b 0x0217ccac")
    syms["ov0_ec_read"] = c2.emit("ov0_ec_read", f"push {{r0, r1, r2, r3, lr}}; bl {GET_PARTY_LIST130}; ldrb r6, [r0, r5]; pop {{r0, r1, r2, r3, lr}}; mov r0, sb; b 0x0217ece8")

    ally_sites = [
        ("ov25_de4c0", "overlay25", 0x021DE4C0, "r2"),
        ("ov25_de5c8", "overlay25", 0x021DE5C8, "r0"),
        ("ov25_de630", "overlay25", 0x021DE630, "r0"),
        ("ov25_de658", "overlay25", 0x021DE658, "r0"),
        ("ov25_debcc", "overlay25", 0x021DEBCC, "r5"),
        ("ov25_dec2c", "overlay25", 0x021DEC2C, "r5"),
        ("ov25_eac2c", "overlay25", 0x021EAC2C, "r0"),
        ("ov25_eac54", "overlay25", 0x021EAC54, "r0"),
        ("ov25_eace0", "overlay25", 0x021EACE0, "r7"),
        ("ov24_ea080", "overlay24", 0x021EA080, "r2"),
        ("ov24_ec084", "overlay24", 0x021EC084, "r1"),
        ("ov24_ec124", "overlay24", 0x021EC124, "r0"),
    ]
    for name, _, at, reg in ally_sites:
        syms[name] = c2.emit(name, f"cmp {reg}, #233; cmpne {reg}, #234; cmpne {reg}, #206; cmpne {reg}, #3; b {at + 4}")

    # 1. Patch ARM9 in-place (autoload[5] PR #5, autoload[7] code arenas, core Tactics cursor)
    arm9 = bytearray(rom.arm9)
    code = ndspy.code.MainCodeFile(bytes(arm9), 0x02000000)
    sec_offs = {}
    off_cur = 0
    for s in code.sections:
        sec_offs[s.ramAddress] = off_cur
        off_cur += len(s.data)
    al5_off = sec_offs[0x023D2000]
    al7_off = sec_offs[0x027B0000]

    for va, site, regs in ((0x023D2250, 0x0215615C, "r3-r7"), (0x023D2270, 0x021562B4, "r4-r8")):
        old_b = asm(f"push {{ip}}; mov ip, r6; cmp ip, #233; cmpne ip, #234; moveq ip, #0; cmp ip, #3; pop {{ip}}; b {site + 4}", va)
        new_b = asm(f"cmp r6, #233; cmpne r6, #234; cmpne r6, #3; ble {site + 4}; ldrsh r0, [r4, #2]; adds r0, r0, #1; popeq {{{regs}, pc}}; b {site + 4}", va)
        _patch130(arm9, 0x023D2000 - al5_off, va, old_b, new_b, f"PR#5 {hex(va)}")

    for at, buf_in, label in ((CODE1_130, c1.buf, "code1"), (CODE2_130, c2.buf, "code2")):
        _patch130(arm9, 0x027B0000 - al7_off, at, bytes(len(buf_in)), bytes(buf_in), label)
    for zva, zsz in ((BOUNCE_QUEUE130, 0x1E0), (COVER_QUEUE130, 0x220)):
        zpos = al7_off + (zva - 0x027B0000)
        assert arm9[zpos : zpos + zsz] == bytes(zsz)

    _patch130(arm9, 0x02000000, 0x0204DE2C, asm("add r0, sl, r0, lsl #1", 0x0204DE2C),
              asm(f"b {syms['tactics_cursor']}", 0x0204DE2C), "Issue#6a tactics cursor")
    rom.arm9 = bytes(arm9)

    # 2. Patch overlays 0, 17, 24, 25
    ovs = rom.loadArm9Overlays()

    ov0 = bytearray(ovs[0].data)
    b0 = ovs[0].ramAddress
    assert ov0[0x02156118 - b0 : 0x0215611C - b0] == asm("push {r3, r4, r5, r6, r7, lr}", 0x02156118)
    assert ov0[0x02156270 - b0 : 0x02156274 - b0] == asm("push {r4, r5, r6, r7, r8, lr}", 0x02156270)
    _patch130(ov0, b0, 0x0216346C, asm("push {r3, lr}", 0x0216346C), asm(f"b {syms['add_cover_actor']}", 0x0216346C), "ov0 add_cover_actor")
    _patch130(ov0, b0, 0x021634C8, asm("push {r3, lr}", 0x021634C8), asm(f"b {syms['add_bounce_actor']}", 0x021634C8), "ov0 add_bounce_actor")

    ov0_loops = [
        (0x02175638, "bl 0x02010838; mov r6, r0; ldrb r7, [r6, #0xf7c]", f"bl {GET_PARTY_LIST130}; mov r6, r0; mov r7, r1"),
        (0x02175650, "add r0, r6, r8; add r0, r0, #0xf00; ldrsb sb, [r0, #0x78]", "ldrb sb, [r6, r8]; nop; nop"),
        (0x021756C8, "bl 0x02010838; mov r8, r0; ldrb sb, [r8, #0xf7c]", f"bl {GET_PARTY_LIST130}; mov r8, r0; mov sb, r1"),
        (0x021756E0, "add r0, r8, sl; add r0, r0, #0xf00; ldrsb r6, [r0, #0x78]", "ldrb r6, [r8, sl]; nop; nop"),
        (0x0217591C, "bl 0x02010838; mov r5, r0; ldrb r6, [r5, #0xf7c]", f"bl {GET_PARTY_LIST130}; mov r5, r0; mov r6, r1"),
        (0x02175934, "add r0, r5, r7; add r0, r0, #0xf00; ldrsb r1, [r0, #0x78]", "ldrb r1, [r5, r7]; nop; nop"),
        (0x0217E640, "bl 0x02010838; mov r6, r0; mov r8, #0; ldrb r7, [r6, #0xf7c]", f"bl {GET_PARTY_LIST130}; mov r6, r0; mov r8, #0; mov r7, r1"),
        (0x0217E65C, "add r0, r6, r8; add r0, r0, #0xf00; ldrsb r1, [r0, #0x78]", "ldrb r1, [r6, r8]; nop; nop"),
        (0x0217E774, "ldrb r8, [r6, #0xf7c]", f"b {syms['ov0_e774']}"),
        (0x0217E78C, "add r0, r6, sb; add r0, r0, #0xf00; ldrsb r1, [r0, #0x78]", "ldrb r1, [r6, sb]; nop; nop"),
        (0x0217E96C, "ldrb r7, [r6, #0xf7c]", f"b {syms['ov0_e96c']}"),
        (0x0217E974, "add r0, r6, r8; add r0, r0, #0xf00; ldrsb r1, [r0, #0x78]", "ldrb r1, [r6, r8]; nop; nop"),
        (0x0217EA74, "ldrb r0, [r6, #0xf7c]", f"b {syms['ov0_ea74']}"),
        (0x0217EA84, "add r0, r6, sb; add r0, r0, #0xf00; ldrsb r1, [r0, #0x78]", "ldrb r1, [r6, sb]; nop; nop"),
        (0x0217CC8C, "bl 0x02010838; ldrb r5, [r0, #0xf7c]", f"bl {GET_PARTY_LIST130}; mov r5, r1"),
        (0x0217CCA0, "add r0, r6, r7", f"b {syms['ov0_cc_read']}"),
        (0x0217ECCC, "bl 0x02010838; ldrb r4, [r0, #0xf7c]", f"bl {GET_PARTY_LIST130}; mov r4, r1"),
        (0x0217ECDC, "add r0, sb, r5", f"b {syms['ov0_ec_read']}"),
    ]
    for at, old_s, new_s in ov0_loops:
        _patch130(ov0, b0, at, asm(old_s, at), asm(new_s, at), f"ov0 {hex(at)}")
    ovs[0].data = bytes(ov0)
    rom.files[ovs[0].fileID] = ovs[0].save(compress=True)

    ov17 = bytearray(ovs[17].data)
    _patch130(ov17, ovs[17].ramAddress, 0x021B3954, asm("cmp r1, #3", 0x021B3954),
              asm(f"b {syms['ov17_appearance_id']}", 0x021B3954), "Issue#6b ov017")
    ovs[17].data = bytes(ov17)
    rom.files[ovs[17].fileID] = ovs[17].save(compress=False)

    ov24 = bytearray(ovs[24].data)
    b24 = ovs[24].ramAddress
    for name, mod, at, reg in ally_sites:
        if mod == "overlay24":
            _patch130(ov24, b24, at, asm(f"cmp {reg}, #3", at), asm(f"b {syms[name]}", at), name)
    ovs[24].data = bytes(ov24)
    rom.files[ovs[24].fileID] = ovs[24].save(compress=False)

    ov25 = bytearray(ovs[25].data)
    b25 = ovs[25].ramAddress
    ov25_hooks = [
        (0x021DCC70, "push {r3, r4, r5, lr}", f"b {syms['enqueue_cover']}"),
        (0x021DCD5C, "push {r4, lr}", f"b {syms['init_cover']}"),
        (0x021DCD98, "push {r4, lr}", f"b {syms['init_bounce']}"),
        (0x021DCDE8, "push {r4, lr}", f"b {syms['enqueue_bounce']}"),
        (0x021DE14C, "add r1, sl, #0x308", f"b {syms['btick_timers']}"),
        (0x021DE1B0, "add r0, sl, #0x308", f"b {syms['btick_entry']}"),
        (0x021DEB28, "add r0, sl, #0x308", f"b {syms['btick_s6_base']}"),
        (0x021DEB54, "add r1, sl, sb", f"b {syms['btick_s6_item']}"),
        (0x021DEBA4, "str r1, [r0, #0xf0c]", "str r1, [r0, #4]"),
        (0x021DECA4, "add r0, sl, r5, lsl #1", f"b {syms['btick_s8_clean']}"),
        (0x021DCF3C, "add r1, sl, #0xe50", f"b {syms['ctick_timers']}"),
        (0x021DCF90, "add r0, sl, #0xe50", f"b {syms['ctick_entry']}"),
        (0x021DD734, "add r0, sl, #0x6e00", f"b {syms['ctick_delay0']}"),
        (0x021DE0B4, "add r0, sl, r6, lsl #5", f"b {syms['ctick_clean']}"),
    ]
    for at, old_s, new_s in ov25_hooks:
        _patch130(ov25, b25, at, asm(old_s, at), asm(new_s, at), f"ov25 {hex(at)}")
    for name, at, idx, _, _ in cover_reads:
        _patch130(ov25, b25, at, asm(f"add r0, sl, {idx}, lsl #1", at), asm(f"b {syms[name]}", at), name)
    for name, mod, at, reg in ally_sites:
        if mod == "overlay25":
            _patch130(ov25, b25, at, asm(f"cmp {reg}, #3", at), asm(f"b {syms[name]}", at), name)
    ovs[25].data = bytes(ov25)
    rom.files[ovs[25].fileID] = ovs[25].save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))

SIDE132 = 0x023DBF00
GPL132_ENTRY = 0x023D53E8
GPL132_TARGET = 0x027CC900
OV17_POOLS132 = (0x021A065C, 0x021A0820, 0x021A09F4, 0x021A0C38, 0x021A0DFC, 0x021A0FD0)


# Builds 133-137 (ov006 Alchemy v136, ov025 battle buff speedup v134,
# actspl sp954 Crame 1-group camera v135, and Issue #8 Equip-exit slots 5 & 6 v137).
OV6_BASE136 = 0x021536E0
OV6_VAN_DATA136 = 0xCCA0
OV6_VAN_BSS136 = 0x20
OV6_CODE_BASE136 = 0x02160400
OV6_LIMIT136 = 0x02184000

OV25_BASE134 = 0x021D8A40
OV25_BASE_DATA134 = 0x171A0
OV25_CODE_BASE134 = 0x021EFBE0
OV25_LIMIT134 = 0x02200000

STEP137_OV17_R8 = 0x027CC960
STEP137_ARM9_R4 = 0x027CC970
CODE2_TAIL_END137 = 0x027CCA00


def _compile_zig137(zig, work, name, src_path, entry_sym, base_addr, limit_addr, magic, sym_names):
    ld_file = work / f"{name}.ld"
    elf_file = work / f"{name}.elf"
    bin_file = work / f"{name}.bin"
    ld = (
        f"ENTRY({entry_sym}) SECTIONS {{ "
        f". = 0x{base_addr:08x}; "
        f".mod : {{ KEEP(*(.start)) *(.text*) *(.rodata*) *(.data*) "
        f". = ALIGN(4); __bss_start = .; *(.bss*) *(COMMON) . = ALIGN(4); __bss_end = .; }} "
        f"/DISCARD/ : {{ *(.ARM.exidx*) *(.eh_frame*) *(.comment*) }} }}"
    )
    ld_file.write_text(ld, encoding="ascii")
    env = os.environ.copy()
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))
    subprocess.run(
        [
            str(zig), "cc",
            "-target", "arm-freestanding-eabi",
            "-mcpu=arm946e_s",
            "-Os",
            "-fno-sanitize=all",
            "-ffreestanding",
            "-fno-stack-protector",
            "-fno-unwind-tables",
            "-marm",
            "-nostdlib",
            "-fno-builtin",
            f"-I{NATIVE}",
            f"-T{ld_file.name}",
            f"-Wl,-e,{entry_sym}",
            "-o", elf_file.name,
            str(src_path),
        ],
        cwd=work,
        env=env,
        check=True,
    )
    subprocess.run(
        [str(zig), "objcopy", "-O", "binary", elf_file.name, bin_file.name],
        cwd=work,
        env=env,
        check=True,
    )
    raw = bin_file.read_bytes()
    fields = struct.unpack_from(f"<{1 + len(sym_names) + 2}I", raw, 0)
    assert fields[0] == magic, (name, hex(fields[0]), hex(magic))
    syms = {sym_names[i]: fields[1 + i] for i in range(len(sym_names))}
    bss_start, bss_end = fields[-2], fields[-1]
    assert base_addr <= bss_start <= bss_end < limit_addr
    total = (bss_end - base_addr + 3) & ~3
    return raw + bytes(total - len(raw)), syms


def apply137(source, vanilla, zig, work):
    """Apply Builds 132-137 cleanly on top of a Build 130 ROM image.

    Includes:
      - Build 132: Aquila new-game tutorial fix (GET_PARTY_LIST) + Issue #7 ov017 extended heap pools
      - Build 134: ov025 6-party battle buff/debuff/expiration speedup (native/battle_buff_speed134.c)
      - Build 135: Crame / Sizz (sp954.bact) 1-group-only damage camera framing in actspl.nsarc
      - Builds 131/133/134/136: ov006 Alchemy UI badges, exclusive highlight, Craft-from-Equipped with
        confirmation & auto-re-equip, and 6-party ingredient handling (native/alchemy136.c)
      - Build 137: Issue #8 Equipment-exit 3D appearance & palette refresh for characters 5 & 6 (233/234)
    """
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    van_rom = ndspy.rom.NintendoDSRom.fromFile(str(vanilla))

    # --- 1. ARM9: Build 132 GET_PARTY_LIST + Build 137 Issue #8 Equip-exit palette refresh ---
    arm9 = bytearray(rom.arm9)
    idx = bytes(arm9).find(struct.pack("<I", 0xDEC00621))
    assert idx >= 0x1C
    al_start, al_end, al_data = struct.unpack_from("<3I", arm9, idx - 0x1C)
    cur = al_data - 0x02000000
    secs = {}
    for i in range((al_end - al_start) // 12):
        addr, sz, _ = struct.unpack_from("<3I", arm9, (al_start - 0x02000000) + i * 12)
        secs[addr] = (cur, sz)
        cur += sz

    al7_off, al7_sz = secs[0x027B0000]
    assert al7_sz == 0x1D000
    gpl_blob = asm(
        f"""
        push {{r2, r3, ip, lr}}
        bl 0x0200f398
        cmp r0, #0
        beq gpl_side_only
        bl 0x02010838
        ldrb r3, [r0, #0xf7c]
        ldr r2, ={SIDE132}
        ldrb r1, [r2, #7]
        cmp r1, #1
        bne gpl_native
        ldrb r1, [r2, #6]
        cmp r3, r1
        bhi gpl_native
        mov r0, r2
        pop {{r2, r3, ip, pc}}
      gpl_native:
        mov r1, r3
        add r0, r0, #0xf00
        add r0, r0, #0x78
        pop {{r2, r3, ip, pc}}
      gpl_side_only:
        ldr r0, ={SIDE132}
        ldrb r1, [r0, #6]
        pop {{r2, r3, ip, pc}}
        .ltorg
        """,
        GPL132_TARGET,
    )
    assert len(gpl_blob) == 96 and GPL132_TARGET + len(gpl_blob) == STEP137_OV17_R8
    step_ov17 = asm("cmp r8, #3; moveq r8, #233; addne r8, r8, #1; b 0x021A173C", STEP137_OV17_R8)
    step_arm9 = asm("cmp r4, #3; moveq r4, #233; addne r4, r4, #1; b 0x020732D0", STEP137_ARM9_R4)
    code2_blob = gpl_blob + step_ov17 + step_arm9
    assert GPL132_TARGET + len(code2_blob) <= CODE2_TAIL_END137

    o7 = al7_off + (GPL132_TARGET - 0x027B0000)
    o7_end = al7_off + (CODE2_TAIL_END137 - 0x027B0000)
    assert all(b == 0 for b in arm9[o7:o7_end])
    arm9[o7 : o7 + len(code2_blob)] = code2_blob

    al3_off, al3_sz = secs[0x023D5000]
    assert al3_sz == 0x1000
    old_gpl = asm(
        f"""
        push {{r2, r3, lr}}
        ldr r0, ={SIDE132}
        ldrb r2, [r0, #7]
        cmp r2, #1
        ldrbeq r1, [r0, #6]
        beq gpl_done
        bl 0x0200f398
        bl 0x02010838
        ldrb r1, [r0, #0xf7c]
        add r0, r0, #0xf00
        add r0, r0, #0x78
      gpl_done:
        pop {{r2, r3, pc}}
        .ltorg
        """,
        GPL132_ENTRY,
    )
    new_gpl = asm(f"b {GPL132_TARGET}", GPL132_ENTRY) + b"\x00\x00\xa0\xe1" * 12
    _patch130(arm9, 0x023D5000 - al3_off, GPL132_ENTRY, old_gpl, new_gpl, "v132 GET_PARTY_LIST")

    _patch130(arm9, 0x02000000, 0x020732CC, asm("add r4, r4, #1", 0x020732CC), asm(f"b 0x{STEP137_ARM9_R4:08X}", 0x020732CC), "v137 arm9 pal step")
    _patch130(arm9, 0x02000000, 0x020732D0, asm("cmp r4, #4", 0x020732D0), asm("cmp r4, #235", 0x020732D0), "v137 arm9 pal bound")
    rom.arm9 = bytes(arm9)

    ovs = rom.loadArm9Overlays()

    # --- 2. ov017: Build 132 Issue #7 extended heap pools + Build 137 Issue #8 Equip-exit 3D rebuild ---
    ov17 = ovs[17]
    assert not ov17.compressed
    ov17_buf = bytearray(ov17.data)
    b17 = ov17.ramAddress
    for pc in OV17_POOLS132:
        _patch130(ov17_buf, b17, pc, asm("bl 0x02012d98", pc), asm("bl 0x023dc2c0", pc), f"ov17 {hex(pc)}")
    _patch130(ov17_buf, b17, 0x021A1738, asm("add r8, r8, #1", 0x021A1738), asm(f"b 0x{STEP137_OV17_R8:08X}", 0x021A1738), "v137 ov17 equip step")
    _patch130(ov17_buf, b17, 0x021A173C, asm("cmp r8, #4", 0x021A173C), asm("cmp r8, #235", 0x021A173C), "v137 ov17 equip bound")
    ov17.data = bytes(ov17_buf)
    rom.files[ov17.fileID] = ov17.save(compress=False)

    # --- 3. ov006: Build 136 Alchemy UI, badges & Craft-from-Equipped (rebuilt from vanilla ov006) ---
    alch_payload, asyms = _compile_zig137(
        zig, work, "alchemy136", NATIVE / "alchemy136.c", "alchemy136_api",
        OV6_CODE_BASE136, OV6_LIMIT136, 0x36333141,
        [
            "decorate_row", "on_highlight", "header_init", "count_ingr_eq",
            "scan_pockets_6p", "consume_one_6p", "can_craft_recipe", "can_craft_qty",
            "confirm_or_start", "state10_sub20_21", "msg_lookup", "exec_craft_by_recipe",
        ],
    )
    van_ov6 = van_rom.loadArm9Overlays()[6]
    assert van_ov6.ramAddress == OV6_BASE136 and len(van_ov6.data) == OV6_VAN_DATA136 and van_ov6.bssSize == OV6_VAN_BSS136
    ov6 = ovs[6]
    buf6 = bytearray(van_ov6.data)
    buf6.extend(bytes(OV6_CODE_BASE136 - (OV6_BASE136 + len(buf6))))
    buf6.extend(alch_payload)
    t6_cur = OV6_BASE136 + len(buf6)
    t6 = {}

    def emit6(name, src):
        nonlocal t6_cur
        code = asm(src, t6_cur)
        assert len(code) % 4 == 0
        buf6.extend(code)
        t6[name] = t6_cur
        t6_cur += len(code)

    emit6("row", f"mov r0, sl; mov r1, r5; mov r2, r8; b {asyms['decorate_row']}")
    emit6("ingr_eq", f"""
        push {{r0, r1, r2, r3, ip, lr}}
        mov r0, r5; mov r1, r6; mov r2, r4; add r3, sp, #0x20
        bl {asyms['count_ingr_eq']}
        pop {{r0, r1, r2, r3, ip, lr}}
        b 0x02155cd8
    """)
    emit6("pockets", f"""
        push {{r0, r1, r2, r3, ip, lr}}
        mov r0, sl; mov r1, r4; mov r2, r6
        bl {asyms['scan_pockets_6p']}
        pop {{r0, r1, r2, r3, ip, lr}}
        b 0x02158f24
    """)
    emit6("state10", f"""
        ldrb r1, [r6, #0x390]
        cmp r1, #0x20
        cmpne r1, #0x21
        beq sub20_go
        cmp r1, #0
        b 0x0215def8
      sub20_go:
        mov r0, r6
        bl {asyms['state10_sub20_21']}
        pop {{r3, r4, r5, r6, r7, pc}}
    """)
    emit6("confirm_sub7", f"mov r0, r6; mov r1, #1; mov r2, #8; bl {asyms['confirm_or_start']}; pop {{r3, r4, r5, r6, r7, pc}}")
    emit6("confirm_sub9", f"mov r0, r6; ldrb r1, [r6, #0x387]; mov r2, #7; bl {asyms['confirm_or_start']}; pop {{r3, r4, r5, r6, r7, pc}}")
    assert OV6_BASE136 + len(buf6) < OV6_LIMIT136

    _patch130(buf6, OV6_BASE136, 0x0215F92C, asm("ldr r0, [sl, #4]; ldr sb, [r0, r8, lsl #2]", 0x0215F92C), asm(f"bl {t6['row']}; mov sb, r0", 0x0215F92C), "ov6 row")
    for site in (0x0215B6DC, 0x0215E054):
        _patch130(buf6, OV6_BASE136, site, asm("bl 0x021555b0", site), asm(f"bl {asyms['on_highlight']}", site), f"ov6 {hex(site)}")
    _patch130(buf6, OV6_BASE136, 0x0215FA40, asm("bl 0x02080b50", 0x0215FA40), asm(f"bl {asyms['header_init']}", 0x0215FA40), "ov6 hdr")
    _patch130(buf6, OV6_BASE136, 0x02155C00, asm("mov r7, #0; b 0x02155ccc", 0x02155C00), asm(f"mov r7, #0; b {t6['ingr_eq']}", 0x02155C00), "ov6 ingr")
    _patch130(buf6, OV6_BASE136, 0x02158EB8, asm("b 0x02158f18", 0x02158EB8), asm(f"b {t6['pockets']}", 0x02158EB8), "ov6 pock")
    for site in (0x02157614, 0x02157640, 0x0215766C):
        _patch130(buf6, OV6_BASE136, site, asm("bl 0x02086d98", site), asm(f"bl {asyms['consume_one_6p']}", site), f"ov6 cons {hex(site)}")
    _patch130(buf6, OV6_BASE136, 0x021537D0, asm("push {r3, r4, r5, lr}", 0x021537D0), asm(f"b {asyms['can_craft_recipe']}", 0x021537D0), "ov6 can_rec")
    _patch130(buf6, OV6_BASE136, 0x02153A78, asm("push {r3, r4, r5, lr}", 0x02153A78), asm(f"b {asyms['can_craft_qty']}", 0x02153A78), "ov6 can_qty")
    _patch130(buf6, OV6_BASE136, 0x0215DEF0, asm("ldrb r1, [r6, #0x390]; cmp r1, #0", 0x0215DEF0), asm(f"b {t6['state10']}; nop", 0x0215DEF0), "ov6 st10")
    _patch130(buf6, OV6_BASE136, 0x0215E424, asm("mov r1, #8", 0x0215E424), asm(f"b {t6['confirm_sub7']}", 0x0215E424), "ov6 sub7")
    _patch130(buf6, OV6_BASE136, 0x0215E508, asm("mov r0, #0xb", 0x0215E508), asm(f"b {t6['confirm_sub9']}", 0x0215E508), "ov6 sub9")
    for site in (0x0215A070, 0x0215A1B0):
        _patch130(buf6, OV6_BASE136, site, asm("bl 0x020e0444", site), asm(f"bl {asyms['msg_lookup']}", site), f"ov6 msg {hex(site)}")
    for site in (0x0215EA80, 0x0215F038):
        _patch130(buf6, OV6_BASE136, site, asm("bl 0x0215759c", site), asm(f"bl {asyms['exec_craft_by_recipe']}", site), f"ov6 craft {hex(site)}")

    ov6.data = bytes(buf6)
    ov6.ramSize = len(buf6)
    ov6.bssSize = 0
    rom.files[ov6.fileID] = ov6.save(compress=False)

    # --- 4. ov025: Build 134 6-party battle buff/debuff/expiration speedup ---
    buff_payload, bsyms = _compile_zig137(
        zig, work, "battle_buff_speed134", NATIVE / "battle_buff_speed134.c", "battle_buff_speed134_api",
        OV25_CODE_BASE134, OV25_LIMIT134, 0x34333142,
        ["on_action_start", "on_msg_show", "get_msg_hold", "cap_min_dur", "cap_msg_time", "filter_cam_zoom", "scale_op8_wait"],
    )
    ov25 = ovs[25]
    assert ov25.ramAddress == OV25_BASE134 and len(ov25.data) == OV25_BASE_DATA134 and ov25.bssSize == 0
    buf25 = bytearray(ov25.data)
    buf25.extend(buff_payload)
    t25_cur = OV25_BASE134 + len(buf25)
    t25 = {}

    def emit25(name, src):
        nonlocal t25_cur
        code = asm(src, t25_cur)
        assert len(code) % 4 == 0
        buf25.extend(code)
        t25[name] = t25_cur
        t25_cur += len(code)

    emit25("action_start", f"str r0, [sl, #8]; push {{r0, r1, r2, r3, ip, lr}}; mov r1, r0; ldrsh r0, [r4]; bl {bsyms['on_action_start']}; pop {{r0, r1, r2, r3, ip, pc}}")
    emit25("msg_show", f"push {{r0, r1, r2, r3, ip, lr}}; mov r0, r5; ldr r1, [sp, #0x6c]; bl {bsyms['on_msg_show']}; pop {{r0, r1, r2, r3, ip, lr}}; add r1, r4, #0x1000; bx lr")
    emit25("msg_hold", f"push {{r0, r1, r3, r4, ip, lr}}; ldrh r0, [r1, #0x62]; bl {bsyms['get_msg_hold']}; mov r2, r0; pop {{r0, r1, r3, r4, ip, pc}}")
    emit25("min_dur", f"push {{r1, r2, r3, r4, ip, lr}}; ldr r0, [r5, #4]; mov r1, r4; bl {bsyms['cap_min_dur']}; pop {{r1, r2, r3, r4, ip, pc}}")
    emit25("msg_time", f"push {{r1, r2, r3, r4, ip, lr}}; ldr r0, [r5, #0xc]; mov r1, r4; bl {bsyms['cap_msg_time']}; pop {{r1, r2, r3, r4, ip, pc}}")
    emit25("cam_zoom", f"push {{r0, r2, r3, r4, ip, lr}}; mov r4, r0; mov r0, r1; ldrb r1, [fp, #0x300]; bl {bsyms['filter_cam_zoom']}; mov r1, r0; strh r1, [r4, #2]; pop {{r0, r2, r3, r4, ip, pc}}")
    emit25("op8_wait", f"push {{r0, r1, r3, r4, ip, lr}}; ldr r0, [r4, #8]; bl {bsyms['scale_op8_wait']}; mov r2, r0; pop {{r0, r1, r3, r4, ip, pc}}")
    assert OV25_BASE134 + len(buf25) < OV25_LIMIT134

    _patch130(buf25, OV25_BASE134, 0x021E8E4C, asm("str r0, [sl, #8]", 0x021E8E4C), asm(f"bl {t25['action_start']}", 0x021E8E4C), "ov25 act")
    _patch130(buf25, OV25_BASE134, 0x021EE338, asm("add r1, r4, #0x1000", 0x021EE338), asm(f"bl {t25['msg_show']}", 0x021EE338), "ov25 mshow")
    _patch130(buf25, OV25_BASE134, 0x021EE388, asm("ldrh r2, [r1, #0x62]", 0x021EE388), asm(f"bl {t25['msg_hold']}", 0x021EE388), "ov25 mhold")
    _patch130(buf25, OV25_BASE134, 0x021ECEAC, asm("ldr r0, [r5, #4]", 0x021ECEAC), asm(f"bl {t25['min_dur']}", 0x021ECEAC), "ov25 mindur")
    _patch130(buf25, OV25_BASE134, 0x021ECEB4, asm("ldr r0, [r5, #0xc]", 0x021ECEB4), asm(f"bl {t25['msg_time']}", 0x021ECEB4), "ov25 mtime")
    _patch130(buf25, OV25_BASE134, 0x021ED094, asm("strh r1, [r0, #2]", 0x021ED094), asm(f"bl {t25['cam_zoom']}", 0x021ED094), "ov25 cam")
    _patch130(buf25, OV25_BASE134, 0x021E30F8, asm("ldr r2, [r4, #8]", 0x021E30F8), asm(f"bl {t25['op8_wait']}", 0x021E30F8), "ov25 op8")

    ov25.data = bytes(buf25)
    ov25.ramSize = len(buf25)
    ov25.bssSize = 0
    rom.files[ov25.fileID] = ov25.save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)

    # --- 5. actspl.nsarc/sp954.bact: Build 135 Crame / Sizz 1-group damage camera framing ---
    narc = ndspy.narc.NARC(rom.getFileByName("data/skill/actspl.nsarc"))
    raw954 = narc.getFileByName("sp954.bact")
    op_cnt, old_sb, str_len, u3 = struct.unpack_from("<4I", raw954, 0)
    assert op_cnt == 27 and u3 == 3
    words = list(struct.unpack_from(f"<{(old_sb - 16) // 4}I", raw954, 16))
    while words and words[-1] == 0xFFFFFFFF:
        words.pop()
    anchor = [0x05020016, 6, 1, 0x0101000C, 3]
    hit = next(i for i in range(len(words) - len(anchor) + 1) if words[i : i + len(anchor)] == anchor)
    insert = [0x0502004F, 0x03, 0x33, 0x05020016, 0x04, 0x00, 0x05020016, 0x33, 0x01]
    new_words = words[: hit + 3] + insert + words[hit + 3 :]
    code_bytes = struct.pack(f"<{len(new_words)}I", *new_words)
    str_base = 16 + len(code_bytes)
    pad = (-str_base) % 16
    str_base += pad
    strings = bytearray(raw954[old_sb : old_sb + str_len])
    while len(strings) % 16 != 0:
        strings.append(0xFF)
    narc.setFileByName("sp954.bact", struct.pack("<4I", op_cnt + 3, str_base, str_len, u3) + code_bytes + (b"\xFF" * pad) + bytes(strings))
    rom.setFileByName("data/skill/actspl.nsarc", narc.save())

    rom.saveToFile(str(source))


# Build 138.
# Part 1 (PR #9 by @simplysanatori): IDs 233 and 234 and the last two rows still
# met four-member code:
# - The name bar draws by row, but its text color followed the native ID, and
#   the last two rows copied the leader's.
# - Signed as bytes, 233 and 234 are negative, which the color loader takes as
#   "all four members", so they got the leader's frame.
# - The party overview and skill screens had fixed colors for both.
# - Divination asked for the native list, so the priest skipped both of them.
COLORS138=0x027ccc00   # Unused, between the bridges and data of Build 127
ACTOR_RGB=0x023d1880   # Actor ID to border color, -1 when absent


def helpers138():
    # The same limits as the native four: none, 8% and 25% of the maximum HP.
    name=asm(f"""
        strh r0,[r1]; push {{r1,lr}}
        bl 0x0200f398; ldrb r1,[r4,r6]; bl 0x0200fe00
        cmp r0,#0; blne 0x02053c7c; cmp r0,#0; beq normal
        ldrh r1,[r0,#0x1c]; ldrh r2,[r0,#0x6c]; cmp r2,#0; beq normal
        cmp r1,#0; moveq r0,#0x1f; beq done
        add r3,r1,r1,lsl #3; add r3,r3,r1,lsl #4; cmp r3,r2,lsl #1
        movls r0,#0x1900; addls r0,r0,#0xdf; bls done
        cmp r2,r1,lsl #2; movhs r0,#0x31c; addhs r0,r0,#3; bhs done
      normal: mov r0,#0x8000; sub r0,r0,#1
      done: pop {{r1,lr}}; strh r0,[r1,#0x1a]; bx lr
    """,COLORS138)
    load=COLORS138+len(name)
    one=asm('cmn r1,#23; cmnne r1,#22; andeq r1,r1,#255; cmp r1,#0; b 0x020dc8c8',load)
    border=load+len(one)
    skill=asm(f"""
        strh r0,[r5,#0x1a]; push {{r4,lr}}
        add r0,r7,#233; bl {ACTOR_RGB}; cmn r0,#1; strhne r0,[r5,#0x1a]
        pop {{r4,pc}}
    """,border)
    return name+one+skill,load,border


def edits138(source):
    changes=[]
    with source.open('rb') as f:
        reader=Reader(f)
        def put(at,before,after,overlay=None):
            old,new=asm(before,at),asm(after,at)
            if overlay is None: pos=reader.locate(at,len(old))
            else:              # Stored uncompressed
                number,base,size=overlay
                start,end=reader.spans[number]
                assert end-start==size
                pos=start+at-base
            assert len(old)==len(new) and fetch(f,pos,len(old))==old,hex(at)
            changes.append((pos,len(new),new))
        code,load,border=helpers138()
        pos=reader.locate(COLORS138,len(code))
        assert COLORS138+len(code)<=DATA127 and not any(fetch(f,pos,len(code)))
        changes.append((pos,len(code),code))
        # Name bar: keep the leader's text color out of the last two rows,
        # then color each row's name from its own HP.
        put(0x023d18f0,'mov r2,#0x1e','mov r2,#0x1c')
        put(0x023d1944,'strh r0,[r1]',f'bl {COLORS138}')
        put(0x020dc8c4,'cmp r1,#0',f'b {load}')
        # Divination, overlay 3: read the six IDs the church window already has.
        church=(3,0x021536e0,199520)
        put(0x0215a630,"""add r0,sp,#0; mov r1,#4; ldr r4,[sl,#0x7c]; bl 0x0200f374
            mov r0,r6; add r1,sp,#0; bl 0x020114fc; mov r7,r0""",
            """ldrb r7,[sl,#0x590]; ldr r4,[sl,#0x7c]; mov r8,#0; b 0x0215a6d0
            mov r0,r0; mov r0,r0; mov r0,r0; mov r0,r0""",church)
        put(0x0215a658,'add r0,sp,#0; ldrb r1,[r0,r8]',
            'add r0,sl,r8; ldrb r1,[r0,#0x591]',church)
        # Party overview, overlay 2. Stored uncompressed.
        start,end=reader.spans[2]
        assert end-start==198496
        at,base=0x021753c0,0x021536e0
        old=asm("""push {r0-r3,ip}; ldr r0,[pc,#0x3c]; ldr r1,[pc,#0x3c]; mov r2,#16
            ldrh r3,[r0],#2; strh r3,[r1]; strh r3,[r1,#0x20]; add r1,r1,#2
            subs r2,r2,#1; bne 0x021753d0
            ldr r0,[pc,#0x20]; ldr r1,[pc,#0x20]; strh r1,[r0]
            ldr r1,[pc,#0x1c]; strh r1,[r0,#0x20]; pop {r0-r3,ip}
            push {r4-fp,lr}; b 0x0215e450""",at)+struct.pack('<5I',0x50000c0,0x5000140,0x500015c,0x199d,0x2aea)
        new=asm(f"""push {{r0-r4,lr}}; mov r4,#0x5000000; add r4,r4,#0x140
            sub r1,r4,#0x80; mov r2,#30
          copy: ldrh r3,[r1,r2]; strh r3,[r4,r2]; add r0,r4,r2; strh r3,[r0,#0x20]
            subs r2,r2,#2; bpl copy
            mov r0,#233; bl {ACTOR_RGB}; cmn r0,#1; strhne r0,[r4,#0x1c]
            mov r0,#234; bl {ACTOR_RGB}; cmn r0,#1; strhne r0,[r4,#0x3c]
            pop {{r0-r4,lr}}; push {{r4-fp,lr}}; b 0x0215e450""",at).ljust(len(old),bytes(1))
        assert len(new)==len(old)==92 and fetch(f,start+at-base,len(old))==old
        changes.append((start+at-base,len(new),new))
        # Skill screen, overlay 13. One instruction, so its compressed size stays the same.
        start,end=reader.spans[13]
        packed=fetch(f,start,end-start)
    skill=bytearray(codeCompression.decompress(packed))
    pos=0x02188060-0x021842a0
    assert skill[pos:pos+4]==asm('strh r0,[r5,#0x1a]',0x02188060)
    skill[pos:pos+4]=asm(f'bl {border}',0x02188060)
    blob=codeCompression.compress(bytes(skill))
    assert len(blob)==len(packed),(len(blob),len(packed))
    changes.append((start,len(blob),blob))
    return sorted(changes)


# Part 2 (PR #9 by @simplysanatori): Text that ran over the edge of its window:
# - Church Status box height (+8px for 5/6 members), Whole Party dynamic 6/5-tile
#   columns, 6-column close, hide-before-draw, English long vocation wraps,
#   name bar vocation icon/level X/first-digit fix/white line/second-vocation digits.
COLUMN_DEFS=0x02175bc0  # Party overview windows, seven bytes each, from Build 53
LAYOUT138=0x02175530    # Unused, between its code and the table above
ICON138=0x027CCCB0      # Unused, after the code of edits138
TEMPLATES138={'fr':0x021763c0,'en':0x021767c0}  # Wide, then narrow at +0x200
VOCATIONS138=(0x021773c0,0x021774c0)  # First and second line, 13 English then 13 French
STRINGS138=0x02177700   # Unused, after the strings of Build 53
NARROW138={7:('Gladia-','tor'),8:('Armam-','entalist'),11:('Lumi-','nary')}


def overview138(lang,tiles):
    names={'fr':('PV','PM','Niv.','Att.',"D<'e>f.",'Agi.'),
           'en':('HP','MP','Lv.','Atk.','Def.','Agi.')}[lang]
    hp,mp,level,attack,defence,agility=names
    wide=tiles==6
    x,number,middle=(4,18,4) if wide else (3,11,0)
    name='<SDRC=14,2,2,44,14><SDRC=1,6,2,36,14>' if wide else '<SDRC=14,2,2,36,14><SDRC=1,2,5,36,9>'
    line=f'<LINEX=15,{number+8},{number+24},%d>'
    return (name+line%31+line%56+'<LINE=16><LINE=69><LINE=112>'
        f'<XY=%d,{4 if wide else 3}><str_1>'
        f'<XY={x},114>{attack}<XY={x},125>{defence}<XY={x},136>{agility}'
        f'<XY={x},27>{hp}<XY={x},52>{mp}<XY={5+middle},101>{level}'
        '<XY=%d,71><str_2><XY=%d,81><str_4>'
        f'<XY={16+middle},91><str_3>'
        f'<XY={number},20><val_1><XY={number},32><val_2><XY={number},45><val_3><XY={number},57><val_4>'
        f'<XY={16+middle},101><val_5><XY={number},115><val_6><XY={number},126><val_7><XY={number},137><val_8>'
        ).encode()+b'\0'


def layout138(widths):
    """Code for the party overview. widths: the six window widths in COLUMN_DEFS."""
    code=b'';entry={}
    def add(name,source):
        nonlocal code
        at=LAYOUT138+len(code);entry[name]=at
        code+=asm(source+'; .ltorg',at)
    first=widths[0]
    add('place',f"""cmp r0,#5; movhi r1,#5; movls r1,#6; ldr r2,={first}
        {';'.join(f'strb r1,[r2,#{at-first}]' for at in widths)}
        mul r8,r1,r0; rsb r8,r8,#32; asr r8,r8,#1; b 0x0215e4a0""")
    add('step',f'ldr r0,={first}; ldrb r0,[r0]; add r8,r8,r0; b 0x0215e5c4')
    add('name',f"""ldr r1,={first}; ldrb r1,[r1]; sub r1,r1,#5; add r0,r0,r1,lsl #3
        asr r7,r0,#1; cmp r7,#2; movlt r7,#2; b 0x0215e6b8""")
    add('vocation',f'ldr r1,={first}; ldrb r1,[r1]; rsb r1,r0,r1,lsl #3; b 0x0215e79c')
    for line,scratch,back in ((0,'r3',0x021754c8),(1,'r0',0x02175510)):
        table=VOCATIONS138[line]
        add(f'line{line}',f"""ldr {scratch},={first}; ldrb {scratch},[{scratch}]; cmp {scratch},#5
            addeq r2,r2,#26; ldr {scratch},={table}; b {back}""")
    add('second',f"""mov r5,r2; mov r0,r4; mov r1,#3; bl 0x02046584
        mov r0,r5; mov r1,#0; bl 0x020420f8; ldr r1,={first}; ldrb r1,[r1]
        rsb r0,r0,r1,lsl #3; asr r0,r0,#1; str r0,[sp,#24]
        pop {{r1-r3,r5,ip,lr}}; add r0,r10,#0x20; b 0x0215e8b0""")
    add('template',f"""ldreq r1,={TEMPLATES138['fr']}; ldrne r1,={TEMPLATES138['en']}
        ldr r0,={first}; ldrb r0,[r0]; cmp r0,#5; addeq r1,r1,#0x200
        pop {{r0,r2,r3,ip,lr}}; b 0x0215e8bc""")
    return code,entry


def icon138():
    """The icon's X for a card at r7, the X of its "Lv." and the step between digits."""
    french='bl 0x0200f398; ldrb r0,[r0,#5]; cmp r0,#2'
    icon=asm(f'push {{r4,lr}}; {french}; addne r0,r7,#0x4000; addeq r0,r7,#0x3000; pop {{r4,pc}}',ICON138)
    level=ICON138+len(icon)
    icon+=asm(f'push {{r0,r2,r3,lr}}; {french}; movne r1,#14; moveq r1,#13; pop {{r0,r2,r3,pc}}',level)
    digit=ICON138+len(icon)
    return icon+asm('cmp r6,#57; subne r7,r7,#6; subeq r7,r7,#5; bx lr',digit),level,digit


def windows138(source):
    changes=[]
    with source.open('rb') as f:
        reader=Reader(f)
        def spot(number,at,size):
            start,end=reader.spans[number]
            assert end-start=={2:198496,3:199520}[number]
            return start+at-0x021536e0
        def put(number,at,old,new):
            pos=spot(number,at,len(old))
            assert len(old)==len(new) and fetch(f,pos,len(old))==old,hex(at)
            changes.append((pos,len(new),new))
        def code(number,at,before,after):put(number,at,asm(before,at),asm(after,at))
        code(3,0x0215b8d4,'addhs r0,r0,#0x17','addhs r0,r0,#0x1f')
        table=fetch(f,spot(2,COLUMN_DEFS,0x200),0x200);widths={}
        for at in range(0,0x200,7):
            if table[at]==255:break
            if 44<=table[at]<=49:
                assert table[at+1:at+7]==bytes([1,1,5,18,10,1])
                widths[table[at]]=COLUMN_DEFS+at+3
                put(2,COLUMN_DEFS+at+4,b'\x12',b'\x13')
        assert sorted(widths)==[*range(44,50)]
        block,entry=layout138([widths[k] for k in sorted(widths)])
        assert LAYOUT138+len(block)<=COLUMN_DEFS
        put(2,LAYOUT138,bytes(len(block)),block)
        code(2,0x0217541c,'add r8,r0,r0,lsl #2',f"b {entry['place']}")
        code(2,0x0215e5c0,'add r8,r8,#5',f"b {entry['step']}")
        code(2,0x02175474,'asr r7,r0,#1',f"b {entry['name']}")
        code(2,0x0215e798,'rsb r1,r0,#0x28',f"b {entry['vocation']}")
        code(2,0x02175514,'mov r0,r4',f"b {entry['second']}")
        code(2,0x02175494,'ldreq r1,[pc,#8]',f"b {entry['template']}")
        draw='mov r0,r6; bl 0x0215e44c'
        hide="""mov sb,#0; add r4,r6,#0x2c8; mov r8,sb; ldr r7,[pc,#{}]; b {}
          next: ldrb r2,[r7,sb]; mov r1,r8; add r0,r4,#0xc00; bl 0x0205df08; add sb,sb,#1
          test: cmp sb,#3; blt next"""
        code(2,0x0216513c,draw+'; '+hide.format(0x218,'test'),hide.format(0x220,'test')+'; '+draw)
        helper,level,digit=icon138()
        pos=reader.locate(ICON138,len(helper))
        assert ICON138+len(helper)<=DATA127 and not any(fetch(f,pos,len(helper)))
        changes.append((pos,len(helper),helper))
        code(2,0x0216e4e0,'add r0,r7,#0x2000',f'bl {ICON138}')
        code(2,0x0216eebc,'mov r1,#12',f'bl {level}')
        code(2,0x0216f550,'sub r7,r7,#6',f'bl {digit}')
        pos=reader.locate(0x027b31d4,4)
        assert fetch(f,pos,4)==asm('add fp,r0,#27',0x027b31d4)
        changes.append((pos,4,asm('add fp,r0,#26',0x027b31d4)))
        start,end=reader.spans[reader.fs.idOf('water/qmark.bin')]
        assert end-start==0x30000
        for at,before,to in ((0x027a9520,'add r0,r7,#0x2000',ICON138),(0x027a9efc,'mov r1,#12',level),
                             (0x027aa590,'sub r7,r7,#6',digit)):
            pos=start+at-0x02780000
            assert fetch(f,pos,4)==asm(before,at),hex(at)
            changes.append((pos,4,asm(f'bl {to}',at)))
        for pos in (spot(2,0x02170bc0,0x800),spot(3,0x02182240,0x800),start+0x2bc00,
                    reader.spans[reader.fs.idOf('water/walk6.bin')][0]+0x1600):
            for at,old,new in ((0x114,'be211111','be221111'),(0x118,'be211111','be221111'),
                               (0x194,'11111111','11111112'),(0x198,'11111111','11111112'),
                               (0x11c,'bce11111','bceeeeee'),*((k,'11111111','eeeeeeee') for k in (0x13c,0x15c,0x17c,0x19c))):
                old,new=(bytes.fromhex(''.join(t[k+1]+t[k] for k in range(0,8,2))) for t in (old,new))
                assert fetch(f,pos+at,4)==old,(hex(at),fetch(f,pos+at,4).hex())
                changes.append((pos+at,4,new))
        code(2,0x02156ed8,'cmp r2,#0x2f','cmp r2,#0x31')
        code(2,0x02156f0c,'cmp r7,#0x2f','cmp r7,#0x31')
        code(2,0x021754c4,'ldr r3,[pc,#0xc]',f"b {entry['line0']}")
        code(2,0x0217550c,'ldr r0,[pc,#0x18]',f"b {entry['line1']}")
        blob=b''
        for line,table in enumerate(VOCATIONS138):
            old=fetch(f,spot(2,table,208),208);wide=[]
            assert not any(old[104:])
            for at in struct.unpack('<26I',old[:104]):
                text=fetch(f,spot(2,at,40),40).split(b'\0')[0]
                assert not line or not text or text.startswith(b'<XY=')
                wide.append(at+text.find(b'>')+1 if line else at)
            narrow=wide[:]
            for job,text in NARROW138.items():
                narrow[job]=STRINGS138+len(blob);blob+=text[line].encode()+b'\0'
            put(2,table,old,struct.pack('<52I',*wide,*narrow))
        put(2,STRINGS138,bytes(len(blob)),blob)
        for lang,at in TEMPLATES138.items():
            for tiles in (6,5):
                text=overview138(lang,tiles)
                here=at+(0x200 if tiles==5 else 0)
                old=fetch(f,spot(2,here,0x200),0x200)
                assert len(text)<=0x200 and (not any(old) if tiles==5 else old.startswith(b'<SDRC=14,2,2,36,14>'))
                put(2,here,old,text.ljust(0x200,b'\0'))
    return sorted(changes)


# Part 3 (Issue #10 by @yungcesco): 0x02079ef0 searches actdamage_a.nat before
# actdamage_b.nat. Vanilla actdamage_a.nat uses did=133 for Yggdrasil dew (999-999),
# shadowing Zapple (aid=947, did=133). Move Zapple to free did=142 in-place.
def zapple138(source):
    changes=[]
    with source.open('rb') as f:
        reader=Reader(f)
        a_start,a_end=reader.spans[reader.fs.idOf('data/prm/actdt_a.gp2')]
        dmg_a=dict(archive(fetch(f,a_start,a_end-a_start))[1])['actdamage_a.nat']
        dids_a={dmg_a[4+i*8] for i in range(U(dmg_a,0)&0xfff)}
        assert 133 in dids_a and 142 not in dids_a
        b_start,b_end=reader.spans[reader.fs.idOf('data/prm/actdt_b.gp2')]
        gp_b=fetch(f,b_start,b_end-b_start)
        members=dict(archive(gp_b)[1])
        for lang in LANGS:
            raw=members[f'actdt_b_{lang}.nat']
            assert gp_b.count(raw)==1
            origin=b_start+gp_b.index(raw);seen=0
            for i in range(U(raw,0)&0xfff):
                o=4+60*i
                w1,w2=struct.unpack_from('<2I',raw,o+4)
                if (w1&4095)!=947:continue
                assert ((w2>>14)&255)==133
                changes.append((origin+o+8,4,struct.pack('<I',(w2&~(255<<14))|(142<<14))))
                seen+=1
            assert seen==1
        dmg_b=members['actdamage_b.nat']
        assert gp_b.count(dmg_b)==1
        origin=b_start+gp_b.index(dmg_b)
        recs=[dmg_b[4+i*8:4+(i+1)*8] for i in range(U(dmg_b,0)&0xfff)]
        dids_b=[r[0] for r in recs]
        assert all(x<y for x,y in zip(dids_b,dids_b[1:])) and 142 not in dids_b
        slot=dids_b.index(133)
        w0,w1=struct.unpack('<2I',recs[slot])
        assert (w0&255)==133 and ((w0>>8)&1023)==12 and (w1&1023,(w1>>10)&1023,(w1>>20)&1023)==(95,95,340)
        new_recs=recs[:slot]+recs[slot+1:]+[struct.pack('<2I',(w0&~255)|142,w1)]
        assert all(x[0]<y[0] for x,y in zip(new_recs,new_recs[1:]))
        new_dmg_b=dmg_b[:4]+b''.join(new_recs)
        assert len(new_dmg_b)==len(dmg_b)
        changes.append((origin,len(new_dmg_b),new_dmg_b))
    return sorted(changes)


# Build 139. Whole Party shows both vocations with their levels. The four text
# templates of Build 138 make room for native/overview139.c, which writes the text
# of a column for each member.
# - The columns start two rows higher and are three taller.
# - Up to four members get eight tiles each, five get six and six get five.
OVERVIEW139,OVERVIEW_END139=0x021763c0,0x021773c0


def vocations139(source,zig,work):
    changes=[]
    payload,symbols=_compile_zig137(zig,work,'overview139',NATIVE/'overview139.c','overview',
        OVERVIEW139,OVERVIEW_END139,0x39333150,['overview'])
    with source.open('rb') as f:
        start,end=Reader(f).spans[2]
        assert end-start==198496
        def put(at,old,new):
            assert len(old)==len(new) and fetch(f,start+at-0x021536e0,len(old))==old,hex(at)
            changes.append((start+at-0x021536e0,len(new),new))
        def code(at,before,after):put(at,asm(before,at),asm(after,at))
        table=fetch(f,start+COLUMN_DEFS-0x021536e0,0x200)
        rows=[at for at in range(0,0x200,7) if 44<=table[at]<=49]
        assert [table[at] for at in rows]==[*range(44,50)]
        widths=[COLUMN_DEFS+at+3 for at in rows]
        for at in widths:put(at+1,b'\x13',b'\x16')
        first=widths[0]
        place=OVERVIEW139+(len(payload)+3&~3)
        block=payload.ljust(place-OVERVIEW139,b'\0')+asm(f"""
            cmp r0,#5; movhi r1,#5; moveq r1,#6; movlo r1,#8; ldr r2,={first}
            {';'.join(f'strb r1,[r2,#{at-first}]' for at in widths)}
            mul r8,r1,r0; rsb r8,r8,#32; asr r8,r8,#1; b 0x0215e4a0; .ltorg""",place)
        write=OVERVIEW139+len(block)
        block+=asm(f"""pop {{r0,r2,r3,ip,lr}}; add r0,sp,#0x40; add r1,sl,#0x1c00; ldrb r1,[r1,#0x20]
            ldr r2,={first}; ldrb r2,[r2]; bl {symbols['overview']}; b 0x0215e8cc; .ltorg""",write)
        assert OVERVIEW139+len(block)<=OVERVIEW_END139
        size=max(len(block),0x800)
        old=fetch(f,start+OVERVIEW139-0x021536e0,size)
        for at in range(0,0x800,0x200):assert old[at:].startswith(b'<SDRC=14,2,2,')
        assert not any(old[0x800:])
        put(OVERVIEW139,old,block.ljust(size,b'\0'))
        layout=layout138(widths)[1]
        code(0x0217541c,f"b {layout['place']}",f'b {place}')
        code(0x02175494,f"b {layout['template']}",f'b {write}')
        code(0x0215e4cc,'mov r3,#3','mov r3,#1')
    return sorted(changes)
