"""Water’s Edition • native ARM modules and Build 127–150 edits."""
from pathlib import Path
import os
import struct
import subprocess
import zlib

from keystone import Ks, KS_ARCH_ARM, KS_MODE_ARM
import ndspy.code
import ndspy.narc
import ndspy.rom
from ndspy import codeCompression

import battle_cards
import battle_icons
import battle_popup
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

def compile110(zig, work, build=127):
    tools = NATIVE
    ENTRY = 0x027c5400
    LIMIT = 0x027c5f00
    (work/'xp.ld').write_text('ENTRY(init110) SECTIONS { . = 0x027c5400; .mod : { KEEP(*(.text.init110)) KEEP(*(.text.*110)) *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')

    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Oz','-g','-fno-sanitize=all',
        '-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin',
        '-ffunction-sections','-fdata-sections','-I',tools,'-I',work,'-Txp.ld','-Wl,--gc-sections,-e,init110',f'-DBUILD={build}','-o','xp.elf',str(tools/'bars110.c')],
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


def _compile_zig137(zig, work, name, src_path, entry_sym, base_addr, limit_addr, magic, sym_names, flags=()):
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
            *flags,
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


# Builds 139-141.
# - Build 139: Relooking / Makeover at Patty's Inn (native/makeover139.c -> autoload[7] + ov009,
#   ov003 hooks, data/bin/menu/bm_lui.gp2).
# - Build 140: Global Wardrobe-Based Transmog System (native/transmog140.c -> autoload[7] + ov005,
#   ARM9 + ov002/ov017/ov023/ov025 hooks, backward-compatible DQ9WTMG1 save trailer @ +0x74E4).
# - Build 141:
#   * Issue #12 (@simplysanatori): Armamentalist +20% Magical Might passive preserved when a
#     landed physical hit rolls 0 base damage against high Defence (native/arm141.c @ 0x027C0A80).
#   * PR #13 (@simplysanatori, Layout 3): Whole Party displays both vocations, levels and
#     revocations separated by a character-coloured bar (native/overview141.c @ 0x021763C0).

MK_CODE_BASE139, MK_CODE_LIMIT139 = 0x027C1500, 0x027C1EC0
MK_BSS_BASE139, MK_BSS_LIMIT139 = 0x027C1F00, 0x027C2000
OV9_BASE139, OV9_VAN_SIZE139, OV9_CODE_BASE139, OV9_LIMIT139 = 0x021842A0, 0x00006AC0, 0x0218AD60, 0x0218B5A0
SID_MAKEOVER139, LBL_MK_SOLO139, LBL_MK_PARTY139 = 0x00CA, 0x00D6, 0x00D7

TM_CODE_BASE140, TM_CODE_LIMIT140 = 0x027C6100, 0x027C6C00
TM_CODE2_BASE140, TM_CODE2_LIMIT140 = 0x027B78C0, 0x027B8000
TM_CODE3_BASE140, TM_CODE3_LIMIT140 = 0x027B4900, 0x027B5000
TM_BSS_BASE140, TM_BSS_LIMIT140 = 0x027C6D00, 0x027C6E00
TM_VIS_BASE140, TM_VIS_LIMIT140 = 0x027B5880, 0x027B6000
OV5_BASE140, OV5_VAN_SIZE140, OV5_CODE_BASE140, OV5_LIMIT140 = 0x021536E0, 0x00009740, 0x0215CE20, 0x021842A0

ARM141_BASE, ARM141_LIMIT, ARM141_MAGIC = 0x027C0A80, 0x027C0F80, 0x31343141
OVERVIEW141_BASE, OVERVIEW141_LIMIT, OVERVIEW141_MAGIC = 0x021763C0, 0x021773C0, 0x39333150


def _compact101(data):
    n = len(data)
    cost = [0] * (n + 1)
    tokens = [None] * n
    for i in range(n - 1, -1, -1):
        chosen = (1, 0)
        best = 9 + cost[i + 1]
        for j in range(3, min(18, n - i) + 1):
            k = data.rfind(data[i : i + j], max(0, i - 4096), i)
            if k < 0:
                break
            if 17 + cost[i + j] <= best:
                chosen = (j, i - k)
                best = 17 + cost[i + j]
        cost[i] = best
        tokens[i] = chosen
    out = bytearray(struct.pack("<I", n * 8 + 1))
    i = 0
    while i < n:
        idx = len(out)
        out.append(0)
        for bit in range(7, -1, -1):
            if i >= n:
                break
            length, dist = tokens[i]
            if length == 1:
                out.append(data[i])
            else:
                out[idx] |= 1 << bit
                out.extend(struct.pack(">H", ((length - 3) << 12) | (dist - 1)))
            i += length
    return bytes(out)


def _pad4(x):
    return x + b"\0" * ((-len(x)) % 4)


def _encode_cfgbin139(tag, vals, types=None):
    cnt = len(vals)
    if types is None:
        types = [1] * cnt
    n_tbytes = (cnt + 3) // 4
    tbytes = bytearray(n_tbytes)
    for i, t in enumerate(types):
        tbytes[i // 4] |= (t & 3) << ((i % 4) * 2)
    hdr = bytearray(struct.pack("<HB", tag, cnt)) + tbytes
    while len(hdr) & 3:
        hdr.append(0xFF)
    body = b"".join(struct.pack("<i" if v < 0 else "<I", v) for v in vals)
    return bytes(hdr) + body


def _parse_cfgbin139(data, end_off):
    entries = []
    pos = 16
    while pos + 4 <= end_off:
        tag = struct.unpack_from("<H", data, pos)[0]
        if tag == 0xFFFF:
            break
        cnt = data[pos + 2]
        n_tbytes = (cnt + 3) // 4
        types = [(data[pos + 3 + (i // 4)] >> ((i % 4) * 2)) & 3 for i in range(cnt)]
        vstart = (pos + 3 + n_tbytes + 3) & ~3
        vals = list(struct.unpack_from(f"<{cnt}I", data, vstart))
        entries.append((tag, vals, types))
        pos = vstart + cnt * 4
    return entries


def _pad16_ff139(b):
    rem = len(b) & 15
    return b if rem == 0 else b + b"\xff" * (16 - rem)


def _patch_bm_lui_gp2_139(gp):
    codec, members = archive(gp)
    assert codec == 0 and len(members) == 7
    start = struct.unpack_from("<H", gp, 10)[0] * 4
    prefix = bytearray(gp[:start])
    body = bytearray()

    def patch_wnd(raw):
        entry_cnt, file_len, u2, u3 = struct.unpack_from("<4I", raw, 0)
        assert file_len == len(raw)
        entries = _parse_cfgbin139(raw, len(raw))
        assert len(entries) == entry_cnt
        out_entries, i = [], 0
        saw_1d = saw_1e = False
        while i < len(entries):
            tag, vals, types = entries[i]
            if tag == 0x65 and len(vals) == 9 and vals[0] in (0x1D, 0x1E):
                wid = vals[0]
                assert i + 1 < len(entries) and entries[i + 1][0] == 0x66
                _, lbls, _ = entries[i + 1]
                vals = list(vals)
                if wid == 0x1D:
                    assert vals[4] == 7 and vals[7] == 4 and lbls == [0xB4, 0xBE, 0xB5, 0xB6]
                    vals[4], vals[7] = 9, 5
                    lbls = [0xB4, 0xBE, 0xB5, 0xB6, LBL_MK_SOLO139]
                    saw_1d = True
                else:
                    assert vals[4] == 9 and vals[7] == 5 and lbls == [0xB7, 0xBF, 0xB8, 0xB9, 0xBA]
                    vals[4], vals[7] = 11, 6
                    lbls = [0xB7, 0xBF, 0xB8, 0xB9, 0xBA, LBL_MK_PARTY139]
                    saw_1e = True
                out_entries.append((tag, vals, types))
                out_entries.append((0x66, lbls, [1] * len(lbls)))
                i += 2
                continue
            out_entries.append((tag, vals, types))
            i += 1
        assert saw_1d and saw_1e
        b = b"".join(_encode_cfgbin139(t, v, ty) for t, v, ty in out_entries)
        tot = _pad16_ff139(bytes(16) + b)
        return struct.pack("<4I", len(out_entries), len(tot), u2, u3) + tot[16:]

    def patch_txt(raw):
        entry_cnt, file_len, u2, u3 = struct.unpack_from("<4I", raw, 0)
        assert file_len == len(raw)
        entries = _parse_cfgbin139(raw, len(raw))
        assert len(entries) == entry_cnt
        y_updates = {0xB4: 5, 0xBE: 18, 0xB5: 31, 0xB6: 57, 0xB7: 5, 0xB8: 18, 0xBF: 31, 0xB9: 44, 0xBA: 70}
        nav_updates = {
            0xB5: (0xBE, LBL_MK_SOLO139, 0xFFFFFFFF, 0xFFFFFFFF),
            0xB6: (LBL_MK_SOLO139, 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF),
            0xB9: (0xBF, LBL_MK_PARTY139, 0xFFFFFFFF, 0xFFFFFFFF),
            0xBA: (LBL_MK_PARTY139, 0xFFFFFFFF, 0xFFFFFFFF, 0xFFFFFFFF),
        }
        out_entries, i, touched, saw_64 = [], 0, set(), False
        while i < len(entries):
            tag, vals, types = entries[i]
            if tag == 0x64 and len(vals) == 1 and not saw_64:
                out_entries.append((tag, [vals[0] + 2], types))
                saw_64 = True
                i += 1
                continue
            if tag == 0x65 and len(vals) == 7 and vals[0] in y_updates:
                lid = vals[0]
                vals = list(vals)
                vals[2] = y_updates[lid]
                out_entries.append((tag, vals, types))
                touched.add(lid)
                if lid in nav_updates:
                    assert i + 1 < len(entries) and entries[i + 1][0] == 0x66
                    out_entries.append((0x66, list(nav_updates[lid]), [1, 1, 1, 1]))
                    i += 2
                    continue
                i += 1
                continue
            out_entries.append((tag, vals, types))
            i += 1
        assert saw_64 and touched == set(y_updates)
        sample_ty = next(ty for t, v, ty in entries if t == 0x65 and len(v) == 7 and v[0] == 0xB4)
        out_entries.append((0x65, [LBL_MK_SOLO139, 12, 44, 0, 10, 15, SID_MAKEOVER139], sample_ty))
        out_entries.append((0x66, [0xB5, 0xB6, 0xFFFFFFFF, 0xFFFFFFFF], [1, 1, 1, 1]))
        out_entries.append((0x65, [LBL_MK_PARTY139, 12, 57, 0, 10, 15, SID_MAKEOVER139], sample_ty))
        out_entries.append((0x66, [0xB9, 0xBA, 0xFFFFFFFF, 0xFFFFFFFF], [1, 1, 1, 1]))
        b = b"".join(_encode_cfgbin139(t, v, ty) for t, v, ty in out_entries)
        tot = _pad16_ff139(bytes(16) + b)
        return struct.pack("<4I", len(out_entries), len(tot), u2, u3) + tot[16:]

    def patch_lang(raw, label_text):
        entry_cnt, str_off, str_sz, str_cnt = struct.unpack_from("<4I", raw, 0)
        entries = _parse_cfgbin139(raw, str_off)
        assert len(entries) == entry_cnt
        saw_66 = False
        for idx, (t, vals, ty) in enumerate(entries):
            if t == 0x66 and len(vals) == 1:
                entries[idx] = (t, [vals[0] + 1], ty)
                saw_66 = True
                break
        assert saw_66
        pool = bytearray(raw[str_off : str_off + str_sz])
        new_rel = len(pool)
        pool.extend(label_text.encode("ascii") + b"\x00")
        entries.append((0x67, [SID_MAKEOVER139, new_rel], [1, 0]))
        ent_bytes = b"".join(_encode_cfgbin139(t, v, ty) for t, v, ty in entries)
        ent_sec = _pad16_ff139(bytes(16) + ent_bytes)
        full = _pad16_ff139(ent_sec + bytes(pool))
        return struct.pack("<4I", len(entries), len(ent_sec), len(pool), str_cnt + 1) + full[16:]

    for i, (name, raw_bin) in enumerate(members):
        a, b = struct.unpack_from("<II", prefix, 28 + 12 * i)
        if name == "bm_lui_wnd.bin":
            new_bin = patch_wnd(raw_bin)
        elif name == "bm_lui_txt.bin":
            new_bin = patch_txt(raw_bin)
        elif name == "bm_lui_fr.bin":
            new_bin = patch_lang(raw_bin, "Relooking")
        else:
            new_bin = patch_lang(raw_bin, "Makeover")
        chunk = _compact101(new_bin)
        struct.pack_into("<II", prefix, 28 + 12 * i, (a & 0xFF000000) | (len(body) // 4), (b & 0xFF000000) | len(chunk))
        body.extend(_pad4(chunk))
    struct.pack_into("<I", prefix, 16, len(body) // 4)
    return bytes(prefix + body)


def _al7_file_off(arm9_bytes):
    idx = arm9_bytes.find(struct.pack("<I", 0xDEC00621))
    assert idx >= 0x1C
    al_start, al_end, al_data = struct.unpack_from("<3I", arm9_bytes, idx - 0x1C)
    cur = al_data - 0x02000000
    for i in range((al_end - al_start) // 12):
        addr, sz, _ = struct.unpack_from("<3I", arm9_bytes, (al_start - 0x02000000) + i * 12)
        if i == 7:
            assert addr == 0x027B0000
            return cur, sz
        cur += sz
    raise KeyError("autoload[7]")


def _patch_mem(buf, base, va, old_b, new_b, desc):
    off = va - base
    assert len(old_b) == len(new_b) and bytes(buf[off : off + len(old_b)]) == old_b, (desc, hex(va))
    buf[off : off + len(new_b)] = new_b


def apply139(source, zig, work):
    """Apply Build 139 (Relooking / Makeover at Patty's Inn) in-place onto Build 138."""
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))
    wdir = work / "mk139"
    wdir.mkdir(parents=True, exist_ok=True)
    ld = (
        f"ENTRY(makeover139_api) SECTIONS {{ "
        f". = 0x{OV9_CODE_BASE139:08x}; .ov9 : {{ *(.ov9.text*) *(.ov9.rodata*) . = ALIGN(4); }} "
        f". = 0x{MK_CODE_BASE139:08x}; .mod : {{ KEEP(*(.start)) *(.text*) *(.rodata*) *(.data*) . = ALIGN(4); }} "
        f". = 0x{MK_BSS_BASE139:08x}; .bss (NOLOAD) : {{ __bss_start = .; *(.bss.mkstate*) *(.bss*) *(COMMON) . = ALIGN(4); __bss_end = .; }} "
        f"/DISCARD/ : {{ *(.ARM.exidx*) *(.eh_frame*) *(.comment*) }} }}"
    )
    (wdir / "makeover139.ld").write_text(ld, encoding="ascii")
    subprocess.run(
        [
            str(zig), "cc", "-target", "arm-freestanding-eabi", "-mcpu=arm946e_s", "-Oz",
            "-fno-sanitize=all", "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables",
            "-marm", "-nostdlib", "-fno-builtin", "-Tmakeover139.ld", "-Wl,-e,makeover139_api",
            "-o", "makeover139.elf", str(NATIVE / "makeover139.c"),
        ],
        cwd=wdir, env=env, check=True,
    )
    subprocess.run([str(zig), "objcopy", "-O", "binary", "-j", ".mod", "makeover139.elf", "makeover139_mod.bin"], cwd=wdir, env=env, check=True)
    subprocess.run([str(zig), "objcopy", "-O", "binary", "-j", ".ov9", "makeover139.elf", "makeover139_ov9.bin"], cwd=wdir, env=env, check=True)
    raw_mod = (wdir / "makeover139_mod.bin").read_bytes()
    raw_ov9 = (wdir / "makeover139_ov9.bin").read_bytes()
    sym_names = ["on_menu_sel", "state3_title", "on_pick_member", "on_state0_ret", "msg_lookup", "ov9_prefill", "ov9_commit"]
    fields = struct.unpack_from(f"<{1 + len(sym_names) + 3}I", raw_mod, 0)
    assert fields[0] == 0x3933314D
    syms = {sym_names[i]: fields[1 + i] for i in range(len(sym_names))}

    blob = bytearray(raw_mod)
    while len(blob) & 3:
        blob.append(0)
    tramps = {}

    def emit(buf, cur, name, code):
        at = cur[0]
        mc = asm(code, at)
        buf.extend(mc)
        cur[0] += len(mc)
        tramps[name] = at

    cur_mod = [MK_CODE_BASE139 + len(blob)]
    emit(blob, cur_mod, "menu_sel", f"""push {{r0,r1,r2,r3,ip,lr}}; mov r2,r0; mov r0,r8; mov r1,r7; bl {syms['on_menu_sel']}
        cmp r0,#0; pop {{r0,r1,r2,r3,ip,lr}}; bne 0x0216247c; sub r0,r0,#0xb4; b 0x02162158""")
    emit(blob, cur_mod, "pick_member", f"""push {{r0,r1,r2,r3,ip,lr}}; mov r0,r6; mov r1,r4; bl {syms['on_pick_member']}
        cmp r0,#0; pop {{r0,r1,r2,r3,ip,lr}}; beq 0x02161544; pop {{r3,r4,r5,r6,r7,pc}}""")
    emit(blob, cur_mod, "state0_ret", f"""push {{r0,r1,r2,r3,ip,lr}}; mov r0,sl; bl {syms['on_state0_ret']}
        cmp r0,#0; pop {{r0,r1,r2,r3,ip,lr}}; bne 0x02161fc4; ldrb r0,[sl,#0x4a1]; b 0x02161e30""")
    assert MK_CODE_BASE139 + len(blob) <= MK_CODE_LIMIT139

    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9 = bytearray(rom.arm9)
    al7_off, _ = _al7_file_off(bytes(arm9))
    rel_code = MK_CODE_BASE139 - 0x027B0000
    rel_bss = MK_BSS_BASE139 - 0x027B0000
    assert all(b == 0 for b in arm9[al7_off + rel_code : al7_off + rel_bss + (MK_BSS_LIMIT139 - MK_BSS_BASE139)])
    arm9[al7_off + rel_code : al7_off + rel_code + len(blob)] = blob
    rom.arm9 = bytes(arm9)

    ovs = rom.loadArm9Overlays()
    ov3 = ovs[3]
    ov3_buf = bytearray(ov3.data)
    _patch_mem(ov3_buf, ov3.ramAddress, 0x02162154, asm("sub r0,r0,#0xb4", 0x02162154), asm(f"b {tramps['menu_sel']}", 0x02162154), "ov3")
    _patch_mem(ov3_buf, ov3.ramAddress, 0x02162C08, asm("bl 0x020813fc", 0x02162C08), asm(f"bl {syms['state3_title']}", 0x02162C08), "ov3")
    _patch_mem(ov3_buf, ov3.ramAddress, 0x02162D3C, asm("bl 0x02161544", 0x02162D3C), asm(f"bl {tramps['pick_member']}", 0x02162D3C), "ov3")
    _patch_mem(ov3_buf, ov3.ramAddress, 0x02161E2C, asm("ldrb r0,[sl,#0x4a1]", 0x02161E2C), asm(f"b {tramps['state0_ret']}", 0x02161E2C), "ov3")
    for site in (0x02161100, 0x02161128):
        _patch_mem(ov3_buf, ov3.ramAddress, site, asm("bl 0x020e0444", site), asm(f"bl {syms['msg_lookup']}", site), "ov3")
    ov3.data = bytes(ov3_buf)
    rom.files[ov3.fileID] = ov3.save(compress=ov3.compressed)

    ov9 = ovs[9]
    assert ov9.ramAddress == OV9_BASE139 and len(ov9.data) == OV9_VAN_SIZE139 and ov9.bssSize == 0
    ov9_buf = bytearray(ov9.data) + bytearray(raw_ov9)
    while len(ov9_buf) & 3:
        ov9_buf.append(0)
    cur_ov9 = [OV9_BASE139 + len(ov9_buf)]
    emit(ov9_buf, cur_ov9, "ov9_prefill", f"""push {{r0,r1,r2,r3,ip,lr}}; mov r0,sb; bl {syms['ov9_prefill']}
        pop {{r0,r1,r2,r3,ip,lr}}; ldr r0,[sb,#0xd88]; bx lr""")
    emit(ov9_buf, cur_ov9, "ov9_commit", f"""cmp r0,#1; bne 0x02187b00; push {{r0,r1,r2,r3,ip,lr}}; mov r0,sl
        bl {syms['ov9_commit']}; cmp r0,#0; pop {{r0,r1,r2,r3,ip,lr}}; bne 0x02187b00; b 0x021876ac""")
    assert OV9_BASE139 + len(ov9_buf) <= OV9_LIMIT139
    _patch_mem(ov9_buf, OV9_BASE139, 0x02185940, asm("ldr r0,[sb,#0xd88]", 0x02185940), asm(f"bl {tramps['ov9_prefill']}", 0x02185940), "ov9")
    _patch_mem(ov9_buf, OV9_BASE139, 0x021876A4, asm("cmp r0,#1", 0x021876A4), asm(f"b {tramps['ov9_commit']}", 0x021876A4), "ov9")
    ov9.data = bytes(ov9_buf)
    ov9.ramSize = len(ov9_buf)
    ov9.bssSize = 0
    rom.files[ov9.fileID] = ov9.save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)

    rom.setFileByName("data/bin/menu/bm_lui.gp2", _patch_bm_lui_gp2_139(rom.getFileByName("data/bin/menu/bm_lui.gp2")))
    rom.saveToFile(str(source))


def apply140(source, zig, work):
    """Apply Build 140 (Global Wardrobe-Based Transmog System) in-place onto Build 139."""
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))
    wdir = work / "tm140"
    wdir.mkdir(parents=True, exist_ok=True)
    ld_path = wdir / "transmog140.ld"
    ld_path.write_text(
        f"SECTIONS {{ . = 0x{OV5_CODE_BASE140:08X}; .ov5 : {{ *(.ov5.text .ov5.text.*) *(.ov5.rodata .ov5.rodata.*) *(.ov5.data .ov5.data.*) . = ALIGN(4); }} "
        f". = 0x{TM_CODE3_BASE140:08X}; .mod3 : {{ *(.mod3.text .mod3.text.*) . = ALIGN(4); }} "
        f". = 0x{TM_VIS_BASE140:08X}; .bss.tmvis (NOLOAD) : {{ __vis_bss_start = .; *(.bss.tmvis) . = ALIGN(4); __vis_bss_end = .; }} "
        f". = 0x{TM_CODE2_BASE140:08X}; .mod2 : {{ *(.mod2.text .mod2.text.*) . = ALIGN(4); }} "
        f". = 0x{TM_CODE_BASE140:08X}; .mod : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) . = ALIGN(4); }} "
        f". = 0x{TM_BSS_BASE140:08X}; .bss.tmstate (NOLOAD) : {{ __tm_bss_start = .; *(.bss.tmstate) . = ALIGN(4); __tm_bss_end = .; }} "
        f"/DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }} }}\n",
        encoding="utf-8",
    )
    subprocess.run(
        [
            str(zig), "cc", "-target", "arm-freestanding-eabi", "-mcpu=arm946e_s", "-marm", "-Oz",
            "-fno-builtin", "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables",
            "-fno-asynchronous-unwind-tables", "-fno-jump-tables", "-Wall", "-Wextra", "-Werror",
            "-c", str(NATIVE / "transmog140.c"), "-o", str(wdir / "transmog140.o"),
        ],
        env=env, check=True,
    )
    subprocess.run([str(zig), "ld.lld", "-T", str(ld_path), str(wdir / "transmog140.o"), "-o", str(wdir / "transmog140.elf")], env=env, check=True)
    secs = {}
    for sec in (".mod", ".mod2", ".mod3", ".ov5"):
        outp = wdir / f"tm_{sec[1:]}.bin"
        subprocess.run([str(zig), "objcopy", "-O", "binary", f"--only-section={sec}", str(wdir / "transmog140.elf"), str(outp)], env=env, check=True)
        secs[sec] = outp.read_bytes()
    payload_mod, payload_mod2, payload_mod3, payload_ov5 = secs[".mod"], secs[".mod2"], secs[".mod3"], secs[".ov5"]
    api = struct.unpack_from("<34I", payload_mod, 0)
    assert api[0] == 0x30343154
    names = [
        "save_pack", "load_unpack", "ov17_extract_vis", "vis11_build",
        "vis_find_rec", "vis_head_rec", "vis_arms_torso_rec", "battle_weap_rec",
        "ov23_apply_vis10", "ov23_arms_is_bare", "ov2_misc_str", "ov2_misc_select",
        "ov2_clear_mode", "on_sex_change",
        "tm5_on_init", "tm5_on_teardown", "tm5_on_tick", "tm5_fill_grid",
        "tm5_get_eq_save_arr", "tm5_empty_slot_str", "tm5_can_equip_ui", "tm5_allow_state5",
        "tm5_popup_rows", "tm5_popup_label", "tm5_popup_confirm", "tm5_on_cursor",
        "tm5_on_char_switch", "g_tm", "g_tm_vis",
        "tm_bss_start", "tm_bss_end", "vis_bss_start", "vis_bss_end",
    ]
    syms = {k: api[i + 1] for i, k in enumerate(names)}

    blob = bytearray(payload_mod)
    while len(blob) & 3:
        blob.append(0)
    cur_mod = [TM_CODE_BASE140 + len(blob)]
    tramps = {}

    def emit(buf, cur, name, code):
        va = cur[0]
        mc = asm(code, va)
        buf.extend(mc)
        while len(buf) & 3:
            buf.append(0)
        cur[0] = (va + len(mc) + 3) & ~3
        tramps[name] = va

    emit(blob, cur_mod, "save_hook", f"ldr r0,[sp]; push {{r0-r3,r12,lr}}; ldr r0,[r0,#4]; cmp r0,#0; blne {syms['save_pack']}; pop {{r0-r3,r12,lr}}; b 0x023d5f34")
    emit(blob, cur_mod, "load_hook", f"push {{r4,lr}}; mov r4,r0; bl 0x023da6c0; mov r0,r4; bl {syms['load_unpack']}; mov r0,#1; pop {{r4,pc}}")
    emit(blob, cur_mod, "ov17_extract", f"push {{r4,r5,lr}}; sub sp,sp,#4; mov r4,#0xb; str r4,[sp]; bl 0x020def04; ldrsh r0,[r6,#8]; mov r1,sb; ldr r2,[sp,#0x18]; bl {syms['ov17_extract_vis']}; add sp,sp,#4; pop {{r4,r5,pc}}")
    emit(blob, cur_mod, "load_vis_head", f"push {{r1-r3,r12,lr}}; add r0,fp,#0x500; ldrsh r0,[r0,#0x68]; mov r1,r6; bl {syms['vis_head_rec']}; mov r6,r0; pop {{r1-r3,r12,lr}}; cmp r6,#0; mvn r0,#0; beq 0x02072f9c; b 0x02072f84")
    emit(blob, cur_mod, "load_vis_arms", f"push {{r1-r3,r12,lr}}; add r0,fp,#0x500; ldrsh r0,[r0,#0x68]; mov r1,r7; ldrsh r2,[r4,#8]; bl {syms['vis_arms_torso_rec']}; cmp r0,#0; movne r7,r0; pop {{r1-r3,r12,lr}}; bne 0x02073050; b 0x02073060")
    emit(blob, cur_mod, "ov17_face_hide", f"push {{r1,r2,r3,r12,lr}}; add r0,r1,#0x500; ldrsh r0,[r0,#0x68]; add r1,r1,#0x274; bl {syms['vis_head_rec']}; pop {{r1,r2,r3,r12,lr}}; cmp r0,#0; bx lr")
    emit(blob, cur_mod, "ov25_weap", f"push {{r0,r1,r2,r12,lr}}; mov r0,r1; mov r1,r3; bl {syms['battle_weap_rec']}; mov r3,r0; pop {{r0,r1,r2,r12,lr}}; b 0x02072ea4")
    emit(blob, cur_mod, "ov23_vis10_sl", f"push {{r0,r1,r2,r3,r12,lr}}; bl 0x021e5fdc; ldm sp,{{r0,r1,r2}}; ldr r3,[sl,#0xc0c]; bl {syms['ov23_apply_vis10']}; pop {{r0,r1,r2,r3,r12,pc}}")
    emit(blob, cur_mod, "ov23_vis10_r5", f"push {{r0,r1,r2,r3,r12,lr}}; bl 0x021e5fdc; ldm sp,{{r0,r1,r2}}; ldr r3,[r5,#0xc0c]; bl {syms['ov23_apply_vis10']}; pop {{r0,r1,r2,r3,r12,pc}}")
    emit(blob, cur_mod, "ov23_bare_arms", f"push {{r0,r2,r3,r12,lr}}; ldrb r0,[sl,#0xc15]; mov r1,r4; bl {syms['ov23_arms_is_bare']}; mov r1,r0; pop {{r0,r2,r3,r12,pc}}")
    emit(blob, cur_mod, "ov2_misc_case8", f"mov r0,r8; mov r1,r5; bl {syms['ov2_misc_select']}; cmp r0,#2; beq 0x021664d0; cmp r0,#1; beq 0x02166460; b 0x0216659c")
    emit(blob, cur_mod, "ov2_s2_cancel", f"push {{r0-r3,r12,lr}}; bl {syms['ov2_clear_mode']}; pop {{r0-r3,r12,lr}}; b 0x02156e90")
    assert TM_CODE_BASE140 + len(blob) <= TM_CODE_LIMIT140

    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9 = bytearray(rom.arm9)
    al7_off, _ = _al7_file_off(bytes(arm9))
    for base_va, data in ((TM_CODE_BASE140, blob), (TM_CODE2_BASE140, payload_mod2), (TM_CODE3_BASE140, payload_mod3)):
        rel = base_va - 0x027B0000
        assert all(b == 0 for b in arm9[al7_off + rel : al7_off + rel + len(data)])
        arm9[al7_off + rel : al7_off + rel + len(data)] = data
    _patch_mem(arm9, 0x02000000, 0x020AACBC, asm("b 0x023d5f34", 0x020AACBC), asm(f"b {tramps['save_hook']}", 0x020AACBC), "arm9")
    _patch_mem(arm9, 0x02000000, 0x020A95B4, asm("b 0x023da6c0", 0x020A95B4), asm(f"b {tramps['load_hook']}", 0x020A95B4), "arm9")
    for va in (0x020AAF88, 0x020AB9C4, 0x020ABD28):
        _patch_mem(arm9, 0x02000000, va, struct.pack("<I", 0x74E4), struct.pack("<I", 0x75E4), "arm9")
    for va in (0x020AB318, 0x020AB5D8):
        _patch_mem(arm9, 0x02000000, va, struct.pack("<I", 0x7460), struct.pack("<I", 0x7560), "arm9")
    _patch_mem(arm9, 0x02000000, 0x0207315C, asm("bl 0x02072b0c", 0x0207315C), asm(f"bl {syms['vis11_build']}", 0x0207315C), "arm9")
    _patch_mem(arm9, 0x02000000, 0x02073178, asm("bl 0x02083564", 0x02073178), asm(f"bl {syms['vis_find_rec']}", 0x02073178), "arm9")
    _patch_mem(arm9, 0x02000000, 0x02072F78, asm("cmp r6,#0", 0x02072F78), asm(f"b {tramps['load_vis_head']}", 0x02072F78), "arm9")
    _patch_mem(arm9, 0x02000000, 0x02073038, asm("ldrsh r1,[r4,#8]", 0x02073038), asm(f"b {tramps['load_vis_arms']}", 0x02073038), "arm9")
    rom.arm9 = bytes(arm9)

    ovs = rom.loadArm9Overlays()
    ov2 = ovs[2]
    ov2_buf = bytearray(ov2.data)
    _patch_mem(ov2_buf, ov2.ramAddress, 0x02156124, asm("movne r0,#0", 0x02156124), asm("mov r0,#1", 0x02156124), "ov2")
    for va in (0x0215F5E0, 0x0215F68C, 0x0215C3A8):
        _patch_mem(ov2_buf, ov2.ramAddress, va, asm("bl 0x020e0444", va), asm(f"bl {syms['ov2_misc_str']}", va), "ov2")
    _patch_mem(ov2_buf, ov2.ramAddress, 0x02166370, asm("b 0x021664d0", 0x02166370), asm(f"b {tramps['ov2_misc_case8']}", 0x02166370), "ov2")
    _patch_mem(ov2_buf, ov2.ramAddress, 0x02162700, asm("bl 0x02156e90", 0x02162700), asm(f"bl {tramps['ov2_s2_cancel']}", 0x02162700), "ov2")
    ov2.data = bytes(ov2_buf)
    rom.files[ov2.fileID] = ov2.save(compress=ov2.compressed)

    ov17 = ovs[17]
    ov17_buf = bytearray(ov17.data)
    _patch_mem(ov17_buf, ov17.ramAddress, 0x021B35FC, asm("bl 0x020def04", 0x021B35FC), asm(f"bl {tramps['ov17_extract']}", 0x021B35FC), "ov17")
    for va in (0x0218F67C, 0x021B34B4, 0x021B3994):
        _patch_mem(ov17_buf, ov17.ramAddress, va, asm("bl 0x02072b0c", va), asm(f"bl {syms['vis11_build']}", va), "ov17")
    _patch_mem(ov17_buf, ov17.ramAddress, 0x021B3B2C, asm("bl 0x02083564", 0x021B3B2C), asm(f"bl {syms['vis_find_rec']}", 0x021B3B2C), "ov17")
    _patch_mem(ov17_buf, ov17.ramAddress, 0x021B4690, asm("adds r0,r1,#0x274", 0x021B4690), asm(f"bl {tramps['ov17_face_hide']}", 0x021B4690), "ov17")
    ov17.data = bytes(ov17_buf)
    rom.files[ov17.fileID] = ov17.save(compress=ov17.compressed)

    ov23 = ovs[23]
    ov23_buf = bytearray(ov23.data)
    _patch_mem(ov23_buf, ov23.ramAddress, 0x021E59E0, asm("bl 0x021e5fdc", 0x021E59E0), asm(f"bl {tramps['ov23_vis10_sl']}", 0x021E59E0), "ov23")
    _patch_mem(ov23_buf, ov23.ramAddress, 0x021E53C0, asm("bl 0x021e5fdc", 0x021E53C0), asm(f"bl {tramps['ov23_vis10_sl']}", 0x021E53C0), "ov23")
    _patch_mem(ov23_buf, ov23.ramAddress, 0x021E54C4, asm("bl 0x021e5fdc", 0x021E54C4), asm(f"bl {tramps['ov23_vis10_r5']}", 0x021E54C4), "ov23")
    _patch_mem(ov23_buf, ov23.ramAddress, 0x021E5C64, asm("ldrsh r1,[r4,#8]", 0x021E5C64), asm(f"bl {tramps['ov23_bare_arms']}", 0x021E5C64), "ov23")
    ov23.data = bytes(ov23_buf)
    rom.files[ov23.fileID] = ov23.save(compress=ov23.compressed)

    ov25 = ovs[25]
    ov25_buf = bytearray(ov25.data)
    _patch_mem(ov25_buf, ov25.ramAddress, 0x021E6444, asm("bl 0x02072ea4", 0x021E6444), asm(f"bl {tramps['ov25_weap']}", 0x021E6444), "ov25")
    ov25.data = bytes(ov25_buf)
    rom.files[ov25.fileID] = ov25.save(compress=ov25.compressed)

    ov5 = ovs[5]
    assert ov5.ramAddress == OV5_BASE140 and len(ov5.data) == OV5_VAN_SIZE140 and ov5.bssSize == 0
    ov5_buf = bytearray(ov5.data) + bytearray(payload_ov5)
    while len(ov5_buf) & 3:
        ov5_buf.append(0)
    cur_ov5 = [OV5_BASE140 + len(ov5_buf)]
    emit(ov5_buf, cur_ov5, "ov5_init", f"push {{r0-r3,r12,lr}}; mov r0,sl; bl {syms['tm5_on_init']}; pop {{r0-r3,r12,lr}}; mov r2,#0; b 0x02154164")
    emit(ov5_buf, cur_ov5, "ov5_teardown", f"push {{r3,r4,r5,r6,r7,lr}}; push {{r0-r3,r12}}; bl {syms['tm5_on_teardown']}; pop {{r0-r3,r12}}; b 0x0215419c")
    emit(ov5_buf, cur_ov5, "ov5_tick", f"push {{r3,r4,r5,lr}}; push {{r0-r3,r12}}; bl {syms['tm5_on_tick']}; pop {{r0-r3,r12}}; b 0x02154dec")
    emit(ov5_buf, cur_ov5, "ov5_grid", f"push {{r3,r4,r5,r6,r7,r8,sb,lr}}; mov r6,r0; bl {syms['tm5_fill_grid']}; cmp r0,#0; popne {{r3,r4,r5,r6,r7,r8,sb,pc}}; mov r0,r6; b 0x021555c4")
    emit(ov5_buf, cur_ov5, "ov5_empty_str", f"mov r2,sb; b {syms['tm5_empty_slot_str']}")
    emit(ov5_buf, cur_ov5, "ov5_qty_skip", f"ldr r1,={syms['g_tm']}; ldrb r1,[r1,#2]; cmp r1,#0; bxne lr; push {{r4,r5,r6,r7,r8,sb,sl,fp,lr}}; b 0x0215acc4; .ltorg")
    emit(ov5_buf, cur_ov5, "ov5_no_sort", f"ldr r2,={syms['g_tm']}; ldrb r2,[r2,#2]; cmp r2,#0; movne r0,#0; bxne lr; b 0x02012454; .ltorg")
    emit(ov5_buf, cur_ov5, "ov5_allow_s5", f"push {{r1-r3,r12,lr}}; mov r2,r0; mov r0,r1; mov r1,r2; bl {syms['tm5_allow_state5']}; pop {{r1-r3,r12,lr}}; cmp r0,#0; bx lr")
    emit(ov5_buf, cur_ov5, "ov5_pop_open", f"push {{r0-r3,r12,lr}}; mov r0,r5; bl {syms['tm5_popup_rows']}; mov r6,r0; pop {{r0-r3,r12,lr}}; b 0x0215993c")
    emit(ov5_buf, cur_ov5, "ov5_pop_lcnt", f"push {{r0-r3,r12,lr}}; mov r0,sl; bl {syms['tm5_popup_rows']}; mov r5,r0; add r1,sl,#0x3d00; ldrsb r1,[r1,#0xbb]; cmp r1,#0; movlt r6,#0; blt done_lcnt; cmp r1,#8; movlt r6,#1; movge r6,#0; done_lcnt: pop {{r0-r3,r12,lr}}; b 0x02159aa0")
    emit(ov5_buf, cur_ov5, "ov5_pop_lbl", f"mov r2,sl; mov r3,r8; b {syms['tm5_popup_label']}")
    emit(ov5_buf, cur_ov5, "ov5_pop_conf", f"push {{r0-r3,r12,lr}}; mov r0,r4; bl {syms['tm5_popup_confirm']}; cmp r0,#0; pop {{r0-r3,r12,lr}}; bne 0x0215910c; add r0,r4,#0x3d00; b 0x02159044")
    emit(ov5_buf, cur_ov5, "ov5_cursor", f"push {{r3,lr}}; push {{r0-r3,r12}}; bl {syms['tm5_on_cursor']}; pop {{r0-r3,r12}}; b 0x02155200")
    emit(ov5_buf, cur_ov5, "ov5_charsw", f"push {{r4,lr}}; mov r4,r0; bl {syms['tm5_on_char_switch']}; mov r0,r4; b 0x021551dc")
    assert OV5_BASE140 + len(ov5_buf) <= OV5_LIMIT140

    _patch_mem(ov5_buf, OV5_BASE140, 0x02154160, asm("mov r2,#0", 0x02154160), asm(f"b {tramps['ov5_init']}", 0x02154160), "ov5")
    _patch_mem(ov5_buf, OV5_BASE140, 0x02154198, asm("push {r3,r4,r5,r6,r7,lr}", 0x02154198), asm(f"b {tramps['ov5_teardown']}", 0x02154198), "ov5")
    _patch_mem(ov5_buf, OV5_BASE140, 0x02154DE8, asm("push {r3,r4,r5,lr}", 0x02154DE8), asm(f"b {tramps['ov5_tick']}", 0x02154DE8), "ov5")
    _patch_mem(ov5_buf, OV5_BASE140, 0x021555C0, asm("push {r3,r4,r5,r6,r7,r8,sb,lr}", 0x021555C0), asm(f"b {tramps['ov5_grid']}", 0x021555C0), "ov5")
    for va in (0x02155570, 0x0215A448, 0x0215AEBC, 0x0215B0E0, 0x0215B580, 0x0215BBB0):
        _patch_mem(ov5_buf, OV5_BASE140, va, asm("bl 0x02052e24", va), asm(f"bl {syms['tm5_get_eq_save_arr']}", va), "ov5")
    _patch_mem(ov5_buf, OV5_BASE140, 0x0215AFD8, asm("bl 0x020e0444", 0x0215AFD8), asm(f"bl {tramps['ov5_empty_str']}", 0x0215AFD8), "ov5")
    _patch_mem(ov5_buf, OV5_BASE140, 0x0215ACC0, asm("push {r4,r5,r6,r7,r8,sb,sl,fp,lr}", 0x0215ACC0), asm(f"b {tramps['ov5_qty_skip']}", 0x0215ACC0), "ov5")
    _patch_mem(ov5_buf, OV5_BASE140, 0x02157370, asm("bl 0x02012454", 0x02157370), asm(f"bl {tramps['ov5_no_sort']}", 0x02157370), "ov5")
    for va in (0x0215A020, 0x0215AD84, 0x0215BFF8):
        _patch_mem(ov5_buf, OV5_BASE140, va, asm("bl 0x020dd4d4", va), asm(f"bl {syms['tm5_can_equip_ui']}", va), "ov5")
    for va in (0x02156468, 0x021575EC, 0x021578E0):
        _patch_mem(ov5_buf, OV5_BASE140, va, asm("cmp r0,#0", va), asm(f"bl {tramps['ov5_allow_s5']}", va), "ov5")
    _patch_mem(ov5_buf, OV5_BASE140, 0x02159928, asm("mov r6,#4", 0x02159928), asm(f"b {tramps['ov5_pop_open']}", 0x02159928), "ov5")
    _patch_mem(ov5_buf, OV5_BASE140, 0x02159A84, asm("mov r5,#4", 0x02159A84), asm(f"b {tramps['ov5_pop_lcnt']}", 0x02159A84), "ov5")
    _patch_mem(ov5_buf, OV5_BASE140, 0x02159AEC, asm("bl 0x020e0444", 0x02159AEC), asm(f"bl {tramps['ov5_pop_lbl']}", 0x02159AEC), "ov5")
    _patch_mem(ov5_buf, OV5_BASE140, 0x02159040, asm("add r0,r4,#0x3d00", 0x02159040), asm(f"b {tramps['ov5_pop_conf']}", 0x02159040), "ov5")
    _patch_mem(ov5_buf, OV5_BASE140, 0x021551FC, asm("push {r3,lr}", 0x021551FC), asm(f"b {tramps['ov5_cursor']}", 0x021551FC), "ov5")
    _patch_mem(ov5_buf, OV5_BASE140, 0x021551D4, asm("push {r4,lr}", 0x021551D4), asm(f"b {tramps['ov5_charsw']}", 0x021551D4), "ov5")
    ov5.data = bytes(ov5_buf)
    ov5.ramSize = len(ov5_buf)
    ov5.bssSize = 0
    rom.files[ov5.fileID] = ov5.save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))


def _compile_unit141(zig, work, name, src_path, entry, base, limit, magic):
    wdir = work / f"u141_{name}"
    wdir.mkdir(parents=True, exist_ok=True)
    ld = wdir / f"{name}.ld"
    obj = wdir / f"{name}.o"
    elf = wdir / f"{name}.elf"
    raw = wdir / f"{name}.bin"
    ld.write_text(
        f"SECTIONS {{ . = 0x{base:08x}; .text : {{ KEEP(*(.start)) *(.text*) *(.rodata*) *(.data*) . = ALIGN(4); }} "
        f".bss (NOLOAD) : {{ __bss_start = .; *(.bss*) *(COMMON) . = ALIGN(4); __bss_end = .; }} "
        f"/DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }} }}\n",
        encoding="utf8",
    )
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))
    subprocess.run(
        [
            str(zig), "cc", "-target", "arm-freestanding-eabi", "-mcpu=arm946e_s", "-Os",
            "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-sanitize=all",
            "-marm", "-fno-builtin", "-c", str(src_path), "-o", str(obj),
        ],
        env=env, check=True,
    )
    subprocess.run([str(zig), "ld.lld", "-T", str(ld), "-e", entry, "-o", str(elf), str(obj)], env=env, check=True)
    subprocess.run([str(zig), "objcopy", "-O", "binary", str(elf), str(raw)], env=env, check=True)
    payload = raw.read_bytes()
    assert len(payload) >= 16 and base + len(payload) <= limit
    got_magic, sym_addr, bss_s, bss_e = struct.unpack_from("<4I", payload, 0)
    assert got_magic == magic and bss_s == bss_e
    return payload, sym_addr


def edits141(source, zig, work):
    """Build 141 in-place edits: Issue #12 Armamentalist 0-dmg hit fix + PR #13 Whole Party Layout 3."""
    arm_payload, impact_addr = _compile_unit141(zig, work, "arm141", NATIVE / "arm141.c", "impact141", ARM141_BASE, ARM141_LIMIT, ARM141_MAGIC)
    ov_payload, overview_addr = _compile_unit141(zig, work, "overview141", NATIVE / "overview141.c", "overview", OVERVIEW141_BASE, OVERVIEW141_LIMIT, OVERVIEW141_MAGIC)
    changes = []
    with source.open("rb") as f:
        reader = Reader(f)
        # 1. arm141 in autoload[7] + impact bridge redirect at 0x027C8264
        pos = reader.locate(ARM141_BASE, len(arm_payload))
        assert not any(fetch(f, pos, len(arm_payload)))
        changes.append((pos, len(arm_payload), arm_payload))
        hpos = reader.locate(0x027C8264, 4)
        assert fetch(f, hpos, 4) == asm("bl 0x027B1AEC", 0x027C8264)
        changes.append((hpos, 4, asm(f"bl {impact_addr}", 0x027C8264)))

        # 2. overview141 in ov002 (PR #13 Layout 3)
        start, end = reader.spans[2]
        assert end - start == 198496

        def put(at, old, new):
            assert len(old) == len(new) and fetch(f, start + at - 0x021536E0, len(old)) == old, hex(at)
            changes.append((start + at - 0x021536E0, len(new), new))

        def code(at, before, after):
            put(at, asm(before, at), asm(after, at))

        table = fetch(f, start + COLUMN_DEFS - 0x021536E0, 0x200)
        rows = [at for at in range(0, 0x200, 7) if 44 <= table[at] <= 49]
        assert [table[at] for at in rows] == [*range(44, 50)]
        widths = [COLUMN_DEFS + at + 3 for at in rows]
        for at in widths:
            put(at + 1, b"\x13", b"\x16")
        first = widths[0]
        place = OVERVIEW141_BASE + ((len(ov_payload) + 3) & ~3)
        block = ov_payload.ljust(place - OVERVIEW141_BASE, b"\0") + asm(
            f"""cmp r0,#5; movhi r1,#5; moveq r1,#6; movlo r1,#8; ldr r2,={first}
            {";".join(f"strb r1,[r2,#{at - first}]" for at in widths)}
            mul r8,r1,r0; rsb r8,r8,#32; asr r8,r8,#1; b 0x0215e4a0; .ltorg""",
            place,
        )
        write_hook = OVERVIEW141_BASE + len(block)
        block += asm(
            f"""pop {{r0,r2,r3,ip,lr}}; add r0,sp,#0x40; add r1,sl,#0x1c00; ldrb r1,[r1,#0x20]
            ldr r2,={first}; ldrb r2,[r2]; bl {overview_addr}; b 0x0215e8cc; .ltorg""",
            write_hook,
        )
        assert OVERVIEW141_BASE + len(block) <= OVERVIEW141_LIMIT
        size = max(len(block), 0x800)
        old = fetch(f, start + OVERVIEW141_BASE - 0x021536E0, size)
        for at in range(0, 0x800, 0x200):
            assert old[at:].startswith(b"<SDRC=14,2,2,")
        assert not any(old[0x800:])
        put(OVERVIEW141_BASE, old, block.ljust(size, b"\0"))
        layout = layout138(widths)[1]
        code(0x0217541C, f"b {layout['place']}", f"b {place}")
        code(0x02175494, f"b {layout['template']}", f"b {write_hook}")
        code(0x0215E4CC, "mov r3,#3", "mov r3,#1")
    return sorted(changes)


# Build 142.
# - PR #14 (@simplysanatori): Name bar redraw fix (`bar142` @ 0x027CCD00 + hook @ 0x02020AB0)
#   preventing scrambled top-screen name cards after closing Whole Party or subscreens.
# - Battle Buff HUD Timing Sync (`native/battle142.c` @ extended autoload[7] 0x027CD000..0x027D5000
#   + 4 in-place relocated BL redirects inside all 12 `water/btl{1..6}_{fr,en}.bin` bundles):
#   Eliminates premature buff/debuff/Tension/Fource spoilers before actors act by mirroring
#   pre-round status into `disp_snap[16][0x80]`, capturing sparse diffs per ResultNode
#   (`ov000@0x0215CCBC`) and ActionRecord end (`ov000@0x02157E10`), and committing each change
#   at visual impact (`ov025@0x021DAD9C`) and action advance (`ov025@0x021DEF38`).
# - Comprehensive 6-Ally Battle Parity Fixes (`ov024`, `ov000`, `ov025` — all +0 B overlay growth):
#   Forbearance/Whipping Boy, Co-op Coups de Grace, CdG charge/ready counter, Back Atcha/Deflect/
#   Mist Me/Counter OOB fix, Charm expiry guard, MP >= 255 & cost-reduction & Gold & consumable
#   fixes, weapon/equipment/scroll passives, Electro Light full-party level sum, multi-hit death
#   redirect, zero-overflow urgency-prioritized Tactics/Guest AI wrapper, and ov025 SFX/motions/
#   plural grammar for Allies 5 & 6.

AUTOLOAD7_BASE142 = 0x027B0000
AL7_OLD_SIZE142 = 0x0001D000
AL7_GROW142 = 0x00008000
AL7_NEW_SIZE142 = AL7_OLD_SIZE142 + AL7_GROW142

BAR142_BASE, BAR142_LIMIT = 0x027CCD00, 0x027CCF00
BAR_GUARD142, BAR_READY142 = 0x0216E3B0, 0x021703B0

B142_CODE_BASE, B142_CODE_LIMIT = 0x027CD000, 0x027D0000
B142_BSS_BASE, B142_BSS_LIMIT = 0x027D0000, 0x027D5000

NOMINAL_BTL142 = 0x023B0000
BTL_ACTOR_OFFS142 = (0x23D8, 0x247C, 0x2A2C)
BTL_GS_OFF142 = 0x2A04

CMP3_SITES142 = [
    (24, 0x021E9C18, "r0", True,  "ov24 Forbearance/Whipping Boy cover"),
    (24, 0x021EA264, "r0", True,  "ov24 Deflect target side"),
    (24, 0x021EA338, "r1", True,  "ov24 Mist Me redirect weights"),
    (24, 0x021EA420, "r1", True,  "ov24 Passive counterattack"),
    (24, 0x021E3F88, "r8", True,  "ov24 Charm skip enemy 0x020488DC 1"),
    (24, 0x021E0834, "sb", True,  "ov24 Charm skip enemy 0x020488DC 2"),
    (24, 0x021ECF7C, "r1", False, "ov24 CdG proc on taking damage"),
    (24, 0x021ED2A0, "r8", False, "ov24 CdG proc after acting"),
    (24, 0x021EBB9C, "r8", True,  "ov24 MP consume >= 255 boss guard"),
    (24, 0x021EBC50, "r8", False, "ov24 MP cost reduction deduct"),
    (24, 0x021EAC08, "r7", False, "ov24 MP cost reduction pre-check"),
    (24, 0x021ECB30, "r1", True,  "ov24 MP drain immunity guard 1"),
    (24, 0x021DE398, "sb", True,  "ov24 MP drain immunity guard 2"),
    (24, 0x021ECDC8, "r8", True,  "ov24 MP restore msg >= 255 1"),
    (24, 0x021DDFE4, "r7", True,  "ov24 MP restore msg >= 255 2"),
    (24, 0x021EAD28, "r7", False, "ov24 Gold cost pre-check"),
    (24, 0x021ED710, "r0", False, "ov24 Battle consumable item decrement"),
    (24, 0x021E8E64, "r7", False, "ov24 Falcon Blade 2x hits 1"),
    (24, 0x021E9AC8, "r4", False, "ov24 Falcon Blade 2x hits 2"),
    (24, 0x021EA5F4, "r6", False, "ov24 Falcon Blade 2x hits 3"),
    (24, 0x021E6144, "sb", False, "ov24 Miracle Sword HP drain"),
    (24, 0x021E4C80, "r0", False, "ov24 Weapon special on-hit effects"),
    (24, 0x021EC5C0, "r1", False, "ov24 Shield Scroll crit immunity"),
    (24, 0x021E64FC, "r1", False, "ov24 Spiked Armour/Pincushion reflect"),
    (24, 0x021E55C8, "r6", False, "ov24 Spell MP-absorb passive 1"),
    (24, 0x021E55E8, "r7", False, "ov24 Spell MP-absorb passive 2"),
    (24, 0x021EC680, "r1", False, "ov24 Weapon AoE damage falloff 1"),
    (24, 0x021EA52C, "r4", False, "ov24 Weapon AoE damage falloff 2"),
    (24, 0x021E5CF8, "r6", False, "ov24 Gold-on-hit passive 1"),
    (24, 0x021E5D1C, "sb", False, "ov24 Gold-on-hit passive 2"),
    (24, 0x021E2C74, "sl", True,  "ov24 Rider status accuracy 1"),
    (24, 0x021E3104, "sl", True,  "ov24 Rider status accuracy 2"),
    (24, 0x021E3448, "sb", True,  "ov24 Rider status accuracy 3"),
    (24, 0x021E3910, "sb", True,  "ov24 Rider status accuracy 4"),
    (24, 0x021E3B54, "sb", True,  "ov24 Rider status accuracy 5"),
    (24, 0x021E4440, "sb", True,  "ov24 Rider status accuracy 6"),
    (24, 0x021EB0D0, "r8", True,  "ov24 Enemy anger/counter trigger"),
    (24, 0x021ED084, "r8", True,  "ov24 Last attacker tracking 1"),
    (24, 0x021ED0AC, "r1", True,  "ov24 Last attacker tracking 2"),
    (24, 0x021DE8E8, "r6", True,  "ov24 Kerplunk post-flag"),
    (24, 0x021DB908, "sb", True,  "ov24 Kabuff tracking flag"),
    (24, 0x021DB734, "sb", True,  "ov24 Gritty Ditty tracking flag"),
    (24, 0x021DA64C, "r0", True,  "ov24 msg_select player vs enemy"),
    (24, 0x021E8234, "r6", True,  "ov24 Group summary 1"),
    (24, 0x021E828C, "r6", True,  "ov24 Group summary 2"),
    (24, 0x021E82D4, "r6", True,  "ov24 Group summary 3"),
    (24, 0x021E8314, "r6", True,  "ov24 Group summary 4"),
    (24, 0x021E836C, "r6", True,  "ov24 Group summary 5"),
    (24, 0x021E840C, "r6", True,  "ov24 Group summary 6"),
    (24, 0x021E8660, "r0", True,  "ov24 Group summary 7"),
    (24, 0x021E8704, "r0", True,  "ov24 Group summary 8"),
    (24, 0x021E8730, "r0", True,  "ov24 Group summary 9"),
    (24, 0x021E8800, "r0", True,  "ov24 Group summary 10"),
    (0,  0x02159E6C, "r1", False, "ov0 get_actor_level"),
    (0,  0x02158718, "r5", True,  "ov0 Charm expiry skip 0x020488DC"),
    (0,  0x021573F0, "r8", False, "ov0 Wand MP-absorb on attack"),
    (0,  0x0215F218, "r1", False, "ov0 First-strike equipment priority"),
    (0,  0x021572C8, "r7", True,  "ov0 Sleep/Confusion wakeup chance"),
    (0,  0x02154D34, "r7", True,  "ov0 Multi-hit redirect on death 1"),
    (0,  0x02154D9C, "r7", True,  "ov0 Multi-hit redirect on death 2"),
    (0,  0x02154DF8, "r7", True,  "ov0 Multi-hit redirect on death 3"),
    (0,  0x02154E58, "r7", True,  "ov0 Multi-hit redirect on death 4"),
    (0,  0x02154EB4, "r7", True,  "ov0 Multi-hit redirect on death 5"),
    (0,  0x0215F6CC, "r6", True,  "ov0 Confused ally action ID"),
    (0,  0x0215B078, "sb", True,  "ov0 Synthetic Tension/CdG ID 1"),
    (0,  0x0215BA6C, "r0", True,  "ov0 Synthetic Tension/CdG ID 2"),
    (0,  0x0215BE34, "r0", True,  "ov0 Synthetic Tension/CdG ID 3"),
    (25, 0x021DD858, "r2", True,  "ov25 Cover SFX"),
    (25, 0x021DDBD4, "r0", True,  "ov25 Cover skip enemy call"),
    (25, 0x021DE000, "r4", True,  "ov25 Cover death side 1"),
    (25, 0x021DE038, "r4", True,  "ov25 Cover death side 2"),
    (25, 0x021EA65C, "r0", True,  "ov25 Same-side check 1"),
    (25, 0x021EA694, "r0", True,  "ov25 Same-side check 2"),
    (25, 0x021EA7C4, "r6", True,  "ov25 Side summary routing 1"),
    (25, 0x021EA80C, "r6", True,  "ov25 Side summary routing 2"),
    (25, 0x021EA890, "r6", True,  "ov25 Side summary routing 3"),
    (25, 0x021EA91C, "r6", True,  "ov25 Side summary routing 4"),
    (25, 0x021EAABC, "r0", True,  "ov25 Side summary routing 5"),
    (25, 0x021EAAE4, "r0", True,  "ov25 Side summary routing 6"),
    (25, 0x021EAB18, "r7", True,  "ov25 Side summary routing 7"),
    (25, 0x021E9C8C, "r0", True,  "ov25 Side summary routing 8"),
    (25, 0x021E9CE4, "r1", True,  "ov25 Side summary routing 9"),
    (25, 0x021ED6F8, "r6", True,  "ov25 Multi-target name fmt 1"),
    (25, 0x021ED92C, "r8", True,  "ov25 Multi-target name fmt 2"),
    (25, 0x021D931C, "fp", True,  "ov25 Hit/evade SFX/motion 1"),
    (25, 0x021D94E4, "fp", True,  "ov25 Hit/evade SFX/motion 2"),
    (25, 0x021D950C, "fp", True,  "ov25 Hit/evade SFX/motion 3"),
    (25, 0x021D9598, "r1", True,  "ov25 Hit/evade SFX/motion 4"),
    (25, 0x021D9678, "r2", True,  "ov25 Hit/evade SFX/motion 5"),
    (25, 0x021D97A8, "fp", True,  "ov25 Hit/evade SFX/motion 6"),
    (25, 0x021D9A08, "r1", True,  "ov25 Hit/evade SFX/motion 7"),
    (25, 0x021D9A48, "r0", True,  "ov25 Hit/evade SFX/motion 8"),
    (25, 0x021DA610, "r0", True,  "ov25 Hit/evade SFX/motion 9"),
    (25, 0x021DAA80, "r1", True,  "ov25 Hit/evade SFX/motion 10"),
    (25, 0x021EA2D0, "r0", True,  "ov25 Hit/evade SFX 11"),
    (25, 0x021EA36C, "r0", True,  "ov25 Hit/evade SFX 12"),
    (25, 0x021EB7B0, "r0", True,  "ov25 Action end side check"),
    (25, 0x021DCBA4, "r4", False, "ov25 Card highlight reset"),
    (25, 0x021EBF80, "r1", False, "ov25 Weapon-specific swing VFX"),
    (25, 0x021DFA54, "r0", True,  "ov25 Player motion-wait flag 1"),
    (25, 0x021E1FB8, "r0", True,  "ov25 Player motion-wait flag 2"),
]


def _patch_buf142(buf, base, va, old_bytes, new_bytes, label):
    off = va - base
    actual = bytes(buf[off : off + len(old_bytes)])
    assert actual == old_bytes, f"{label} @ {hex(va)}: expected {old_bytes.hex()}, got {actual.hex()}"
    buf[off : off + len(new_bytes)] = new_bytes


def _compile_battle142(zig, work):
    wdir = work / "b142"
    wdir.mkdir(parents=True, exist_ok=True)
    ld_path = wdir / "battle142.ld"
    obj_path = wdir / "battle142.o"
    elf_path = wdir / "battle142.elf"
    bin_path = wdir / "battle142.bin"
    ld_path.write_text(
        f"""
SECTIONS {{
  . = 0x{B142_CODE_BASE:08X};
  .text : {{
    KEEP(*(.start))
    *(.text .text.*)
    *(.rodata .rodata.*)
    . = ALIGN(4);
  }}
  . = 0x{B142_BSS_BASE:08X};
  .bss.b142 (NOLOAD) : {{
    __b142_bss_start = .;
    *(.bss.b142 .bss .bss.* COMMON)
    . = ALIGN(4);
    __b142_bss_end = .;
  }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""",
        encoding="utf-8",
    )
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))
    subprocess.run(
        [
            str(zig), "cc",
            "-target", "arm-freestanding-eabi",
            "-mcpu=arm946e_s", "-marm", "-Oz",
            "-fno-builtin", "-ffreestanding",
            "-fno-stack-protector", "-fno-unwind-tables",
            "-fno-asynchronous-unwind-tables", "-fno-jump-tables",
            "-Wall", "-Wextra", "-Werror",
            "-c", str(NATIVE / "battle142.c"), "-o", str(obj_path),
        ],
        check=True,
        env=env,
    )
    subprocess.run(
        [str(zig), "ld.lld", "-T", str(ld_path), str(obj_path), "-o", str(elf_path)],
        check=True,
        env=env,
    )
    subprocess.run(
        [str(zig), "objcopy", "-O", "binary", "--only-section=.text", str(elf_path), str(bin_path)],
        check=True,
        env=env,
    )
    payload = bin_path.read_bytes()
    assert len(payload) > 256 and B142_CODE_BASE + len(payload) <= B142_CODE_LIMIT
    api = struct.unpack_from("<20I", payload, 0)
    assert api[0] == 0x32343142, hex(api[0])
    names = [
        "on_set_state", "round_start", "on_result_node", "on_action_end",
        "on_impact_commit", "on_action_advance", "on_round_end",
        "get_actor_for_buffs", "get_gs_for_popup",
        "coop_collect", "count_cdg_ready", "sum_party_levels",
        "ov25_count_party", "ai_ally_list4",
        "g_b142", "ext_sl_b", "ext_sl_h", "bss_start", "bss_end",
    ]
    syms = {k: api[i + 1] for i, k in enumerate(names)}
    assert B142_BSS_BASE <= syms["bss_start"] < syms["bss_end"] <= B142_BSS_LIMIT
    return payload, syms


def _extend_autoload7_142(arm9):
    idx = bytes(arm9).find(struct.pack("<I", 0xDEC00621))
    assert idx > 0x1C
    mp_off = idx - 0x1C
    al_start, al_end = struct.unpack_from("<II", arm9, mp_off)
    assert al_start == 0x02120600 and al_end == 0x02120660 and len(arm9) == 0x120660
    tbl_off = al_start - 0x02000000
    e7_old = tbl_off + 7 * 12
    addr7, sz7, bss7 = struct.unpack_from("<3I", arm9, e7_old)
    assert addr7 == AUTOLOAD7_BASE142 and sz7 == AL7_OLD_SIZE142 and bss7 == 0
    al7_off = tbl_off - AL7_OLD_SIZE142
    arm9[tbl_off:tbl_off] = bytes(AL7_GROW142)
    new_al_start = al_start + AL7_GROW142
    new_al_end = al_end + AL7_GROW142
    struct.pack_into("<II", arm9, mp_off, new_al_start, new_al_end)
    e7_new = (new_al_start - 0x02000000) + 7 * 12
    struct.pack_into("<3I", arm9, e7_new, AUTOLOAD7_BASE142, AL7_NEW_SIZE142, 0)
    return al7_off


def apply142(source, zig, work):
    """Apply Build 142 (PR #14 Name Bar + Battle Buff HUD Sync + 6-Ally Battle Parity) in-place onto Build 141."""
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    payload_c, syms = _compile_battle142(zig, work)
    blob = bytearray(payload_c)
    while len(blob) & 3:
        blob.append(0)
    cur = [B142_CODE_BASE + len(blob)]
    tramps = {}

    def emit(name, code):
        va = cur[0]
        mc = asm(code, va)
        blob.extend(mc)
        while len(blob) & 3:
            blob.append(0)
        cur[0] = (va + len(mc) + 3) & ~3
        tramps[name] = va
        return va

    emit("ov0_set_state", f"""
        push {{r0-r3, r12, lr}}
        mov r0, r1
        bl {syms['on_set_state']}
        pop {{r0-r3, r12, lr}}
        str r1, [r0, #0xea8]
        b 0x02160d84
    """)
    emit("ov0_round_start", f"""
        push {{r0-r3, r12, lr}}
        bl {syms['round_start']}
        pop {{r0-r3, r12, lr}}
        b 0x0215d63c
    """)
    emit("ov0_result_node", f"""
        push {{r3, lr}}
        cmp r1, #0
        popeq {{r3, pc}}
        push {{r0-r3, r4, r12}}
        bl {syms['on_result_node']}
        pop {{r0-r3, r4, r12}}
        b 0x0215ccc8
    """)
    emit("ov0_action_end", f"""
        push {{r0-r3, r12, lr}}
        bl {syms['on_action_end']}
        pop {{r0-r3, r12, lr}}
        add sp, sp, #0x10
        b 0x02157e14
    """)
    emit("ov25_impact_commit", f"""
        push {{r0-r3, r12, lr}}
        mov r0, sl
        mov r1, r5
        bl {syms['on_impact_commit']}
        pop {{r0-r3, r12, lr}}
        cmp r4, #0
        b 0x021dada0
    """)
    emit("ov25_action_adv", f"""
        cmp r1, #0
        bne 0x021def4c
        push {{r0-r3, r12, lr}}
        bl {syms['on_action_advance']}
        pop {{r0-r3, r12, lr}}
        cmp r1, #0
        b 0x021def3c
    """)
    emit("ov25_round_end", f"""
        push {{r3, r4, r5, r6, r7, r8, sb, lr}}
        push {{r0-r3, r12}}
        bl {syms['on_round_end']}
        pop {{r0-r3, r12}}
        b 0x021db7fc
    """)
    emit("ov0_coop_collect", f"""
        ldrsh r2, [sp, #0x50]
        b {syms['coop_collect']}
    """)
    emit("ov24_ext_sl", f"""
        cmp r1, #233
        moveq r2, #0
        beq ext_hit
        cmp r1, #234
        moveq r2, #1
        beq ext_hit
        cmp r1, #206
        moveq r2, #2
        beq ext_hit
        cmp r1, #3
        b 0x021ea188
      ext_hit:
        ldr r5, ={syms['ext_sl_b']}
        add r5, r5, r2
        ldr r6, ={syms['ext_sl_h']}
        add r6, r6, r2, lsl #1
        b 0x021ea1b0
        .ltorg
    """)
    emit("ov24_electro_sum", f"""
        sub sp, sp, #8
        ldr r0, [sl, #0x10]
        mov r1, sp
        bl {syms['sum_party_levels']}
        mov r8, r0
        ldr r6, [sp]
        add sp, sp, #8
        cmp r6, #0
        movle r0, #0
        ble 0x021e2284
        b 0x021e2178
    """)
    emit("ov25_plural_cnt", f"""
        push {{r0-r3, r12, lr}}
        mov r0, r4
        bl {syms['ov25_count_party']}
        pop {{r0-r3, r12, lr}}
        b 0x021ee1dc
    """)
    emit("ov0_ai_ally_wrap", f"""
        cmp r2, #4
        bne 0x023d9840
        ldr ip, =0x021edb00
        cmp lr, ip
        blo 0x023d9840
        ldr ip, =0x021ff000
        cmp lr, ip
        bhs 0x023d9840
        mov r2, r3
        b {syms['ai_ally_list4']}
        .ltorg
    """)

    cmp3_tramps = {}
    for ov_id, va, reg, inc_guest, _ in CMP3_SITES142:
        guest_line = "cmpne ip, #206\n" if inc_guest else ""
        tva = emit(
            f"cmp3_ov{ov_id}_{va:08x}",
            f"""
                push {{ip}}
                mov ip, {reg}
                cmp ip, #233
                cmpne ip, #234
                {guest_line}
                moveq ip, #0
                cmp ip, #3
                pop {{ip}}
                b {va + 4}
            """,
        )
        cmp3_tramps[(ov_id, va)] = tva

    assert B142_CODE_BASE + len(blob) <= B142_CODE_LIMIT

    arm9 = bytearray(rom.arm9)
    al7_off = _extend_autoload7_142(arm9)

    bar142_code = asm(
        f"""
            push {{r3, r4, r5, lr}}
            ldr r1, ={BAR_GUARD142}
            ldr r1, [r1]
            ldr r2, ={int.from_bytes(b'P6-F', 'little')}
            cmp r1, r2
            ldreq r1, ={BAR_READY142}
            moveq r2, #0
            streq r2, [r1]
            b 0x02020ab4
            .ltorg
        """,
        BAR142_BASE,
    )
    assert BAR142_BASE + len(bar142_code) <= BAR142_LIMIT
    bar_rel = BAR142_BASE - AUTOLOAD7_BASE142
    assert all(b == 0 for b in arm9[al7_off + bar_rel : al7_off + bar_rel + len(bar142_code)])
    arm9[al7_off + bar_rel : al7_off + bar_rel + len(bar142_code)] = bar142_code
    _patch_buf142(arm9, 0x02000000, 0x02020AB0, asm("push {r3, r4, r5, lr}", 0x02020AB0), asm(f"b {BAR142_BASE}", 0x02020AB0), "arm9 PR14 bar142")

    code_rel = B142_CODE_BASE - AUTOLOAD7_BASE142
    bss_rel = B142_BSS_BASE - AUTOLOAD7_BASE142
    assert all(b == 0 for b in arm9[al7_off + code_rel : al7_off + code_rel + len(blob)])
    assert all(b == 0 for b in arm9[al7_off + bss_rel : al7_off + bss_rel + (B142_BSS_LIMIT - B142_BSS_BASE)])
    arm9[al7_off + code_rel : al7_off + code_rel + len(blob)] = blob
    rom.arm9 = bytes(arm9)

    ovs = rom.loadArm9Overlays()
    ov2 = ovs[2]
    assert bytes(ov2.data[BAR_GUARD142 - ov2.ramAddress : BAR_GUARD142 - ov2.ramAddress + 16]) == b"P6-FIELD-SELECT!"
    assert bytes(ov2.data[BAR_READY142 - ov2.ramAddress : BAR_READY142 - ov2.ramAddress + 4]) == b"\x00\x00\x00\x00"

    ov0 = ovs[0]
    ov0_buf = bytearray(ov0.data)
    ov0_orig_len = len(ov0_buf)
    _patch_buf142(ov0_buf, ov0.ramAddress, 0x02160D80, asm("str r1, [r0, #0xea8]", 0x02160D80), asm(f"b {tramps['ov0_set_state']}", 0x02160D80), "ov0 set_state")
    _patch_buf142(ov0_buf, ov0.ramAddress, 0x021697CC, asm("bl 0x0215d63c", 0x021697CC), asm(f"bl {tramps['ov0_round_start']}", 0x021697CC), "ov0 round_start")
    _patch_buf142(ov0_buf, ov0.ramAddress, 0x0215CCBC, asm("push {r3, lr}", 0x0215CCBC), asm(f"b {tramps['ov0_result_node']}", 0x0215CCBC), "ov0 result_node")
    _patch_buf142(ov0_buf, ov0.ramAddress, 0x02157E10, asm("add sp, sp, #0x10", 0x02157E10), asm(f"b {tramps['ov0_action_end']}", 0x02157E10), "ov0 action_end")
    _patch_buf142(ov0_buf, ov0.ramAddress, 0x02157760, asm("bl 0x0215e9fc", 0x02157760), asm(f"bl {tramps['ov0_coop_collect']}", 0x02157760), "ov0 coop_collect")
    _patch_buf142(ov0_buf, ov0.ramAddress, 0x0215E9FC, asm("b 0x023d9840", 0x0215E9FC), asm(f"b {tramps['ov0_ai_ally_wrap']}", 0x0215E9FC), "ov0 ai_ally_wrap")
    for ov_id, va, reg, _, label in CMP3_SITES142:
        if ov_id == 0:
            _patch_buf142(ov0_buf, ov0.ramAddress, va, asm(f"cmp {reg}, #3", va), asm(f"b {cmp3_tramps[(0, va)]}", va), label)
    assert len(ov0_buf) == ov0_orig_len
    ov0.data = bytes(ov0_buf)
    rom.files[ov0.fileID] = ov0.save(compress=ov0.compressed)

    ov24 = ovs[24]
    ov24_buf = bytearray(ov24.data)
    ov24_orig_len = len(ov24_buf)
    _patch_buf142(ov24_buf, ov24.ramAddress, 0x021EABA8, asm("beq 0x021eabd0", 0x021EABA8), asm("bge 0x021eabd0", 0x021EABA8), "ov24 Co-op CdG >= 4")
    _patch_buf142(ov24_buf, ov24.ramAddress, 0x021EA184, asm("cmp r1, #3", 0x021EA184), asm(f"b {tramps['ov24_ext_sl']}", 0x021EA184), "ov24 Back Atcha/Deflect OOB")
    _patch_buf142(ov24_buf, ov24.ramAddress, 0x021EB2B4, asm("push {r4, r5, r6, r7, r8, lr}", 0x021EB2B4), asm(f"b {syms['count_cdg_ready']}", 0x021EB2B4), "ov24 CdG ready counter")
    _patch_buf142(ov24_buf, ov24.ramAddress, 0x021E2108, asm("ldr r0, [sl, #0x10]", 0x021E2108), asm(f"b {tramps['ov24_electro_sum']}", 0x021E2108), "ov24 Electro Light level sum")
    for ov_id, va, reg, _, label in CMP3_SITES142:
        if ov_id == 24:
            _patch_buf142(ov24_buf, ov24.ramAddress, va, asm(f"cmp {reg}, #3", va), asm(f"b {cmp3_tramps[(24, va)]}", va), label)
    assert len(ov24_buf) == ov24_orig_len
    ov24.data = bytes(ov24_buf)
    rom.files[ov24.fileID] = ov24.save(compress=ov24.compressed)

    ov25 = ovs[25]
    ov25_buf = bytearray(ov25.data)
    ov25_orig_len = len(ov25_buf)
    _patch_buf142(ov25_buf, ov25.ramAddress, 0x021DAD9C, asm("cmp r4, #0", 0x021DAD9C), asm(f"b {tramps['ov25_impact_commit']}", 0x021DAD9C), "ov25 impact commit")
    _patch_buf142(ov25_buf, ov25.ramAddress, 0x021DEF38, asm("cmp r1, #0", 0x021DEF38), asm(f"b {tramps['ov25_action_adv']}", 0x021DEF38), "ov25 action advance")
    _patch_buf142(ov25_buf, ov25.ramAddress, 0x021DB7F8, asm("push {r3, r4, r5, r6, r7, r8, sb, lr}", 0x021DB7F8), asm(f"b {tramps['ov25_round_end']}", 0x021DB7F8), "ov25 round end")
    _patch_buf142(ov25_buf, ov25.ramAddress, 0x021EE140, asm("ldr r0, [sp, #0x58]", 0x021EE140), asm(f"b {tramps['ov25_plural_cnt']}", 0x021EE140), "ov25 6-ally plural count")
    for ov_id, va, reg, _, label in CMP3_SITES142:
        if ov_id == 25:
            _patch_buf142(ov25_buf, ov25.ramAddress, va, asm(f"cmp {reg}, #3", va), asm(f"b {cmp3_tramps[(25, va)]}", va), label)
    assert len(ov25_buf) == ov25_orig_len
    ov25.data = bytes(ov25_buf)
    rom.files[ov25.fileID] = ov25.save(compress=ov25.compressed)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)

    for lang in ("fr", "en"):
        for n in range(1, 7):
            bname = f"water/btl{n}_{lang}.bin"
            bdata = bytearray(rom.getFileByName(bname))
            magic, _, base = struct.unpack_from("<8sII", bdata, 0)
            roff, rcnt, tot = struct.unpack_from("<III", bdata, 40)
            assert magic == b"P6BT0001" and base == NOMINAL_BTL142 and tot == len(bdata), bname
            rels = {e & 0x3FFFFFFF: e >> 30 for e in struct.unpack_from(f"<{rcnt}I", bdata, roff)}
            for off in BTL_ACTOR_OFFS142:
                assert rels.get(off) == 1, (bname, hex(off))
                va = NOMINAL_BTL142 + off
                _patch_buf142(bdata, NOMINAL_BTL142, va, asm("bl 0x0200ff2c", va), asm(f"bl {syms['get_actor_for_buffs']}", va), f"{bname}@{hex(off)}")
            assert rels.get(BTL_GS_OFF142) == 1, (bname, hex(BTL_GS_OFF142))
            va = NOMINAL_BTL142 + BTL_GS_OFF142
            _patch_buf142(bdata, NOMINAL_BTL142, va, asm("bl 0x0200f398", va), asm(f"bl {syms['get_gs_for_popup']}", va), f"{bname}@{hex(BTL_GS_OFF142)}")
            rom.setFileByName(bname, bytes(bdata))

    rom.saveToFile(str(source))


# Build 143.
# - PR #15 (@simplysanatori): Fix battle items for characters 5 & 6 (actor IDs 233 & 234):
#   * ARM9 @ 0x020DDB70 (inside 0x020DDB48, 36 bytes in-place): accept IDs 233 and 234
#     alongside 0..3 when removing used consumables from the character's pocket after a
#     battle action and rolling the 25% break chance on an equipped Prayer ring. Key items
#     and non-consumables (such as Sage's stone) remain untouched.
#   * ov000 @ 0x02171C14 (inside 0x02171C04, 36 bytes in-place): read the actor ID as an
#     unsigned byte (`and r4, r0, #255`) instead of signed (`233 -> -23`) and accept IDs
#     233 and 234 alongside 0..3 so equipped usable gear (such as Prayer ring) appears in
#     characters 5 & 6's battle Items menu.

ITEM_USED143 = 0x020DDB70
ITEM_LIST143 = 0x02171C14


def apply143(source):
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    old_used = asm(
        """cmp r8,#0; blt 0x020ddb84; cmp r8,#3; movle r0,#1; ble 0x020ddb88
           mov r0,#0; cmp r0,#0; moveq r0,#0; beq 0x020ddcc0""",
        ITEM_USED143,
    )
    new_used = asm(
        """cmp r8,#3; bls 0x020ddb94; cmp r8,#233; cmpne r8,#234
           beq 0x020ddb94; mov r0,#0; b 0x020ddcc0; mov r0,r0; mov r0,r0""",
        ITEM_USED143,
    )
    arm9 = bytearray(rom.arm9)
    _patch_buf142(arm9, 0x02000000, ITEM_USED143, old_used, new_used, "arm9 item used")
    rom.arm9 = bytes(arm9)

    ovs = rom.loadArm9Overlays()
    ov0 = ovs[0]
    old_list = asm(
        """lsl r0,r0,#24; asrs r4,r0,#24; bmi 0x02171c2c; cmp r4,#3; movle r0,#1
           ble 0x02171c30; mov r0,#0; cmp r0,#0; beq 0x02171d84""",
        ITEM_LIST143,
    )
    new_list = asm(
        """and r4,r0,#255; cmp r4,#3; bls 0x02171c38; cmp r4,#233; cmpne r4,#234
           bne 0x02171d84; mov r0,r0; mov r0,r0; mov r0,r0""",
        ITEM_LIST143,
    )
    data = bytearray(ov0.data)
    _patch_buf142(data, ov0.ramAddress, ITEM_LIST143, old_list, new_list, "ov0 worn gear in Items")
    ov0.data = bytes(data)
    rom.files[ov0.fileID] = ov0.save(compress=ov0.compressed)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))


# Build 144. PR #16 (@simplysanatori): Five more battle checks that only knew IDs 0 to 3,
# so characters 5 and 6 (IDs 233 and 234) were left out (140 bytes in-place, +0 B growth):
# - 0x021ed110 (ov024): whether a character's action can aggro enemies (gate before 0x021eb08c).
# - 0x021facb8 (ov024): AI tactics rate a spell by the enemy's elemental weakness.
# - 0x021f88a4 (ov024): AI tactics compare MP against real spell cost (free cast / -25% passive).
# - 0x021558fc (ov000): kill record stores weapon type & worn gear for weapon/gear quests.
# - 0x021df87c (ov025): action arrow uses ally blue instead of enemy red.
AGGRO_GATE = 0x021ED110    # In overlay 24
SPELL_SCORE = 0x021FACB8   # In overlay 24
SPELL_MP = 0x021F88A4      # In overlay 24
KILL_RECORD = 0x021558FC   # In overlay 0
ARROW_COLOR = 0x021DF87C   # In overlay 25


def apply144(source):
    edits = (
        (24, AGGRO_GATE, "enemy aggro",
            """cmp r8,#0; blt 0x021ed124; cmp r8,#3; movle r0,#1; ble 0x021ed128
            mov r0,#0; cmp r0,#0; beq 0x021ed22c""",
            """cmp r8,#3; bls 0x021ed130; cmp r8,#233; cmpne r8,#234; bne 0x021ed22c
            mov r0,r0; mov r0,r0; mov r0,r0"""),
        (24, SPELL_SCORE, "spell weakness",
            """cmp r0,#0; blt 0x021facc8; cmp r0,#3; movle r1,#1
            cmp r1,#0; cmpne r2,#0; beq 0x021fad0c""",
            """cmp r2,#0; beq 0x021fad0c; cmp r0,#3; bls 0x021facd4
            cmp r0,#233; cmpne r0,#234; bne 0x021fad0c"""),
        (24, SPELL_MP, "spell MP cost",
            """mov r1,#0; cmp r0,#0; blt 0x021f88b8; cmp r0,#3; movle r1,#1; cmp r1,#0""",
            """cmp r0,#3; bls 0x021f88cc; cmp r0,#233; cmpne r0,#234; beq 0x021f88cc
            cmp r0,r0"""),
        (0, KILL_RECORD, "kill record",
            """cmp r9,#0; blt 0x02155910; cmp r9,#3; movle r0,#1; ble 0x02155914
            mov r0,#0; cmp r0,#0; beq 0x02155978""",
            """cmp r9,#3; bls 0x0215591c; cmp r9,#233; cmpne r9,#234; bne 0x02155978
            mov r0,r0; mov r0,r0; mov r0,r0"""),
        (25, ARROW_COLOR, "action arrow",
            """cmp r0,#3; movls r0,#1; movhi r0,#0; cmp r0,#0; add r0,r10,#0x76
            beq 0x021df920""",
            """sub r1,r0,#233; cmp r1,#1; cmphi r0,#3; add r0,r10,#0x76
            bhi 0x021df920; mov r0,r0"""),
    )
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    ovs = rom.loadArm9Overlays()
    for number in (0, 24, 25):
        ov = ovs[number]
        data = bytearray(ov.data)
        for n, at, label, old, new in edits:
            if n != number:
                continue
            before, after = asm(old, at), asm(new, at)
            assert len(before) == len(after), label
            _patch_buf142(data, ov.ramAddress, at, before, after, f"ov{n} {label}")
        ov.data = bytes(data)
        rom.files[ov.fileID] = ov.save(compress=ov.compressed)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))


# Build 145. PR #17 + PR #18 (@simplysanatori):
# - Battle menu after weapon change: moves normal battle buff icons + blank tile copy to
#   0x0620B4C0..0x0620B800 (away from BG2 windows), delays SELECT while the 7th window
#   ("takes off" message) is open, and fixes magenta corner dots on the SELECT popup.
# - Original-style party battle frames (battle_cards.py): 40/72 px for 1-4 members, 32/63 for 5,
#   28/51 for 6; clean HP/MP bar top row via cropped small-card digits at 0x0660C500; proper
#   vocation icon spacing & level placement for 1 vs 2 vocations.
# - Leader-down post-victory crash fix (ARM9 @ 0x02010848), 6-member field list & walking
#   recovery timers (FIELD145 @ 0x027CCE00..0x027CCE8C: walking recovery, 4 event conditions,
#   Divination EXP), 3 ov023 end-of-battle message/chest loops, and ARMv5 mov r0,r0 NOPs
#   (fixing 64-bit ARM melonDS JIT).
# - PR #18 (icons145): restores original shading, shapes (Armamentalist/Paladin/Sage/Luminary/
#   Ranger from windata3.bncg) and centring across all 12 coloured vocation icons.
BTL_TILES145 = (
    (0x2050, "font rows", "mov r7,#0", "mov r7,#8"),
    (0x2068, "font loop",
        """mov r0,#0; mov r2,#0; rsb r3,r2,#7; mov r12,#1; lsl r3,r12,r3; tst r8,r3
        movne r12,#2; bne 0x023b2094; tst r9,r3; movne r12,#3; moveq r12,#1
        lsl r3,r2,#2; orr r0,r0,r12,lsl r3; add r2,r2,#1; cmp r2,#8; blo 0x023b2070
        str r0,[r1],#4; mov r6,r8; add r7,r7,#1; cmp r7,#8; blo 0x023b2054
        subs r5,r5,#1; bne 0x023b204c; ldr r1,[pc,#0x6c]""",
        """mov r6,r8; mov r2,#8; tst r9,#1; mov r12,#1; movne r12,#3; tst r8,#1
        movne r12,#2; orr r0,r12,r0,lsl #4; lsr r8,r8,#1; lsr r9,r9,#1; subs r2,r2,#1
        bne 0x023b2070; str r0,[r1],#4; subs r7,r7,#1; bne 0x023b2054
        subs r5,r5,#1; bne 0x023b204c
        add r1,r1,#0x260; sub r0,r1,#0x14c0; mov r2,#208
        ldr r3,[r0],#4; str r3,[r1],#4; subs r2,r2,#1; bne 0x023b20b8"""),
    (0x21F0, "popup tiles",
        """mov r0,#1; str r0,[r6]; mov r0,#0; str r0,[r6,#4]; ldr r1,[pc,#0xd8]
        ldr r0,[r1]; str r0,[r6,#8]; bic r0,r0,#0x1600; orr r0,r0,#0x800; str r0,[r1]""",
        """ldrb r0,[r4,#0x23c]; cmp r0,#7; bhs 0x023b22c4; mov r0,r4; bl 0x023b1fc8
        mov r2,#1; str r2,[r6]; str r0,[r6,#8]; bic r0,r0,#0x1600; str r0,[r1]"""),
)
BTL_BLANK145 = (0x213C, 0x25E8)
BTL_ICONS145 = (0x2600, 0x2604, 0x2608, 0x260C, *range(0x28E4, 0x291C, 4), 0x2920, 0x2924,
                *range(0x2930, 0x2948, 4))
ICON_SHIFT145 = (0x0620B4C0 - 0x0620A000) // 32
BTL_CORNERS145 = (0x3520, 0x3560, 0x35E0, 0x3620)
ICON_X145 = 0x027B3560

LEADER_LIST145 = 0x02010848
FIELD_BASE145, FIELD_LIMIT145 = 0x027CCE00, BAR142_LIMIT
FIELD145 = (
    ("list", """push {{r4,lr}}; bl 0x023d53e8; str r1,[r3]
        next: subs r1,r1,#1; ldrbpl r4,[r0,r1]; strpl r4,[r2,r1,lsl #2]; bpl next; pop {{r4,pc}}"""),
    ("bytes", """push {{r4,lr}}; mov r4,r1; bl 0x023d53e8; mov r2,r1
        next: subs r2,r2,#1; ldrbpl r3,[r0,r2]; strbpl r3,[r4,r2]; bpl next; mov r0,r1; pop {{r4,pc}}"""),
    ("window", "cmp r1,#3; bxhi lr; b 0x02026f18"),
    ("timers", "ldr r5,[pc,#0x20]; add r4,r5,#6; bx lr"),
    ("reset", """ldr r0,[pc,#0x14]; mov r1,#40; mov r2,#12
        next: subs r2,r2,#1; strbpl r1,[r0,r2]; bpl next; bx lr"""),
)
DIVINATION145 = 0x02158708
FIELD_EDITS145 = (
    (0x0208B05C, "mov r1,#0x28; b 0x0208b074", "bl {reset}; b 0x0208b07c"),
    (0x0208B10C, "sub sp,sp,#0x68", "sub sp,sp,#0x78"),
    (0x0208B190, "bl 0x02010844", "bl {list}"),
    (0x0208B204, "add r5,sl,#0x94; add r4,sl,#0x98", "bl {timers}; mov r0,r0"),
    (0x0208B310, "bl 0x02026f18", "bl {window}"),
    (0x0208B3E0, "bl 0x02026f18", "bl {window}"),
    (0x0208B49C, "add sp,sp,#0x68", "add sp,sp,#0x78"),
    (0x02060510, "bl 0x02010844", "bl {list}"),
    (0x0206097C, "bl 0x02010844", "bl {list}"),
    (0x020614F8, "bl 0x02010844", "bl {list}"),
    (0x02061A24, "bl 0x02010844", "bl {list}"),
)
COUNT145 = """mov r7,#0; mov r8,#0; mov sb,#0; b cond
    loop: ldrb r6,[r0,sb]; mov r1,r6; {state}; bl 0x0200fe78
    str r0,[sp,#4]; cmp r0,#0; beq next
    mov r1,r6; ldr r0,[sl,#0x2a0]; bl 0x020a35f0; cmp r0,#0; beq next
    ldr r0,[sp,#4]; {fought}; ldr r0,[r0,#0x130]; ldr r0,[r0]; tst r0,#1; {standing}
    next: add sb,sb,#1
    cond: bl 0x023d53e8; cmp sb,r1; blt loop"""
LOOT145 = """mov sb,#0
    next: bl 0x023d53e8; cmp sb,r1; movge r8,#0; bge 0x021f2b5c
    ldrb r8,[r0,sb]; add sb,sb,#1; mov r1,r8; mov r0,r4; bl 0x0200fe78
    str r0,[sp,#0xc]; cmp r0,#0; beq next
    mov r1,r8; ldr r0,[sl,#0x2a0]; bl 0x020a35f0; cmp r0,#0; beq next
    ldr r0,[sp,#0xc]; ldr r0,[r0,#0x130]; ldr r0,[r0]; tst r0,#1; bne next
    mov r1,r8; mov r0,r4; bl 0x0200fe00; mov r8,r0"""
MESSAGES145 = (
    (0x021F2688, 0x021F2708, 0xB9ECB557, COUNT145.format(
        state="ldr r0,[sp]", fought="add r8,r8,#1", standing="addeq r7,r7,#1")),
    (0x021F2AE0, 0x021F2B5C, 0x9EFA605B, LOOT145),
    (0x021F4E3C, 0x021F4EB4, 0x3D5FA395, COUNT145.format(
        state="mov r0,r4", fought="add r7,r7,#1", standing="addeq r8,r8,#1")),
)

ICONS145, ICON145 = 0x027B3900, 128
GREY_ICONS145 = 0x510
GOLD145 = {11: 7, 1: 9, 12: 10, 9: 11}
BLUE145 = {11: 3, 1: 12, 12: 13, 9: 5}
GREY145 = {12: 4, 9: 5}


def _plain_nops145(data):
    data = bytearray(data)
    for at in range(0, len(data) - 3, 4):
        if data[at:at + 4] == b"\x00\xf0\x20\xe3":
            data[at:at + 4] = b"\x00\x00\xa0\xe1"
    return bytes(data)


def _field_code145():
    code, names = b"", {}
    for name, text in FIELD145:
        names[name] = FIELD_BASE145 + len(code)
        code += asm(text.format(), names[name])
    timers = FIELD_BASE145 + len(code) + 4
    assert timers + 12 <= FIELD_LIMIT145
    return names, code + struct.pack("<I", timers) + bytes([40] * 12)


def apply145(source):
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    names, code = _field_code145()
    ovs = rom.loadArm9Overlays()
    divination = bytearray(ovs[2].data)
    _patch_buf142(divination, ovs[2].ramAddress, DIVINATION145, asm("bl 0x020114fc", DIVINATION145),
                  asm(f"bl {names['bytes']}", DIVINATION145), "ov2 Divination")
    ovs[2].data = bytes(divination)
    messages = bytearray(ovs[23].data)
    for start, end, crc, new in MESSAGES145:
        size, loop = end - start, asm(new, start)
        old = bytes(messages[start - ovs[23].ramAddress:end - ovs[23].ramAddress])
        assert zlib.crc32(old) == crc and len(loop) <= size, hex(start)
        loop += asm("mov r0,r0", start) * ((size - len(loop)) // 4)
        _patch_buf142(messages, ovs[23].ramAddress, start, old, loop, "ov23 battle messages")
    ovs[23].data = bytes(messages)
    for number, ov in ovs.items():
        data = _plain_nops145(ov.data)
        if number in (2, 23) or data != ov.data:
            ov.data = data
            rom.files[ov.fileID] = ov.save(compress=ov.compressed)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)
    arm9 = bytearray(rom.arm9)
    before = asm("""cmp r1,#0; blt 0x0201085c; cmp r1,#3; movle r1,#1; ble 0x02010860
        mov r1,#0; cmp r1,#0; popeq {r3,pc}""", LEADER_LIST145)
    after = asm("""cmp r1,#3; bls 0x02010868; cmp r1,#233; cmpne r1,#234; popne {r3,pc}
        mov r0,r0; mov r0,r0; mov r0,r0""", LEADER_LIST145)
    assert len(before) == len(after) == 32
    _patch_buf142(arm9, 0x02000000, LEADER_LIST145, before, after, "arm9 leader list")
    al7, _ = _al7_file_off(arm9)
    _patch_buf142(arm9, AUTOLOAD7_BASE142 - al7, FIELD_BASE145, bytes(len(code)), code, "field list")
    _patch_buf142(arm9, AUTOLOAD7_BASE142 - al7, ICON_X145,
                  asm("mov r3,#0xF000; movlo r3,#0xB000", ICON_X145),
                  asm("mov r3,#0x10000; movlo r3,#0x8000", ICON_X145), "card icons")
    for at, old, new in FIELD_EDITS145:
        before, after = asm(old, at), asm(new.format(**names), at)
        assert len(before) == len(after), hex(at)
        _patch_buf142(arm9, 0x02000000, at, before, after, "arm9 field list")
    rom.arm9 = _plain_nops145(arm9)
    pac = rom.getFileByName("data/ani/bg_btl3.pac")
    for lang in ("fr", "en"):
        for n in range(1, 7):
            name = f"water/btl{n}_{lang}.bin"
            data = bytearray(rom.getFileByName(name))
            magic, _, base = struct.unpack_from("<8sII", data, 0)
            assert magic == b"P6BT0001" and base == NOMINAL_BTL142, name
            for off, label, old, new in BTL_TILES145:
                at = base + off
                before, after = asm(old, at), asm(new, at)
                assert len(before) == len(after), label
                _patch_buf142(data, base, at, before, after, f"{name} {label}")
            for off in BTL_BLANK145:
                assert struct.unpack_from("<I", data, off)[0] == 0x01000100, (name, hex(off))
                struct.pack_into("<I", data, off, (256 + ICON_SHIFT145) * 0x10001)
            for off in BTL_ICONS145:
                word = struct.unpack_from("<I", data, off)[0]
                assert word >> 12 in (2, 3, 4, 5) and 257 <= word & 0x3FF < 282, (name, hex(off))
                struct.pack_into("<I", data, off, word + ICON_SHIFT145)
            for off in BTL_CORNERS145:
                tile = data[off:off + 32].hex()
                assert tile.count("0") == 3 and tile.count("3") >= 13, (name, hex(off))
                data[off:off + 32] = bytes.fromhex(tile.replace("0", "3"))
            rom.setFileByName(name, battle_cards.redraw(_plain_nops145(data), n, pac, asm))
    rom.saveToFile(str(source))


def _colour145(job, x, y, grey):
    if grey in (0, 14):
        return grey and 1
    if job == 8:
        return (GOLD145 if y < 6 else BLUE145)[grey]
    if job == 9:
        return 13 if grey == 12 and x < 6 else 12 if grey == 1 else 4
    if job == 10:
        return 7 if y == 6 and 3 <= x <= 5 else GREY145.get(grey, 14)
    if job == 12:
        return GREY145[grey] if grey in GREY145 and x + y < 13 else {11: 9, 1: 10, 12: 11}[grey]
    return GOLD145[grey]


def _icons145(battle, field, grey):
    minstrel = field[6 * ICON145:7 * ICON145]
    assert battle.count(minstrel) == 1
    at = battle.index(minstrel) - 6 * ICON145
    icons = bytearray(battle[at:at + len(field)])

    def pixel(job, x, y, value=None):
        i = job * ICON145 + (y // 8 * 2 + x // 8) * 32 + y % 8 * 4 + x % 8 // 2
        old = icons[i] >> x % 2 * 4 & 15
        if value is not None:
            icons[i] ^= (old ^ value) << x % 2 * 4
        return old

    for job in range(8, 13):
        for y in range(12):
            for x in range(12):
                i = job * ICON145 + (y // 8 * 2 + x // 8) * 32 + y % 8 * 4 + x % 8 // 2
                pixel(job, x, y, _colour145(job, x, y, grey[i] >> x % 2 * 4 & 15))
    for job in (2, 3, 11):
        for y in range(12):
            assert pixel(job, 11, y, 0) == (0 if y in (0, 11) else 1)
        assert pixel(job, 10, 0, 0) == pixel(job, 10, 11, 0) == 1
    for x in range(1, 11):
        assert pixel(4, x, 2) == pixel(4, x, 11) == 1 and pixel(9, x, 5) == pixel(9, x, 6)
        for job, first in ((4, 2), (9, 6)):
            for y in range(first, 11):
                pixel(job, x, y, pixel(job, x, y + 1))
            pixel(job, x, 11, 1)
    return at, bytes(icons)


def icons145(source):
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9 = bytearray(rom.arm9)
    al7, _ = _al7_file_off(arm9)
    old = bytes(arm9[ICONS145 - AUTOLOAD7_BASE142 + al7:][:13 * ICON145])
    grey = rom.getFileByName("data/ani/windata3.bncg")[GREY_ICONS145:][:13 * ICON145]
    for lang in ("fr", "en"):
        for n in range(1, 7):
            name = f"water/btl{n}_{lang}.bin"
            data = bytearray(rom.getFileByName(name))
            at, icons = _icons145(bytes(data), old, grey)
            data[at:at + len(icons)] = icons
            rom.setFileByName(name, bytes(data))
    _patch_buf142(arm9, AUTOLOAD7_BASE142 - al7, ICONS145, old, icons, "field icons")
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))


# Build 146: the SELECT page in battle, see battle_popup.py.
def _effects146(zig, work, build=146, flags=()):
    return _compile_zig137(
        zig, work, f"effects{build}", NATIVE / f"effects{build}.c", "effects146_api", battle_popup.CODE,
        battle_popup.CODE + battle_popup.GROW, 0x36343145, battle_popup.API, flags)


def apply146(source, zig, work):
    code, syms = _effects146(zig, work)
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    rom.arm9 = battle_popup.resident(rom.arm9, code, asm)
    for lang in ("fr", "en"):
        for n in range(1, 7):
            name = f"water/btl{n}_{lang}.bin"
            rom.setFileByName(name, battle_popup.hook(rom.getFileByName(name), n, lang == "fr", syms, asm))
    rom.saveToFile(str(source))


# Build 148: display fixes (PR #24).
# - The SELECT page showed the battle menu's tiles for one picture when a value changed or the page
#   was switched. Its code is compiled again with the fix (native/effects148.c) and takes the place
#   of the old code at 0x027D5000. The battle files call it, so both functions have to start where
#   they did.
# - At the end of a round, the next command menu's tiles covered the page for up to 16 pictures. The
#   game calls render in the page's code before it writes them, where it cleared that menu's text.
# - With five members, the last name in the battle's Equipment list was cut off at the bottom.
def apply148(source, zig, work):
    (old, before), (new, after) = _effects146(zig, work), _effects146(zig, work, 148)
    assert before == after and len(old) <= len(new)
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9 = bytearray(rom.arm9)
    al7, _ = _al7_file_off(arm9)
    _patch_buf142(arm9, AUTOLOAD7_BASE142 - al7, battle_popup.CODE, old.ljust(len(new), b"\0"), new, "SELECT page")
    rom.arm9 = bytes(arm9)
    ovs = rom.loadArm9Overlays()
    ov, at = ovs[0], 0x02176458
    data = bytearray(ov.data)
    _patch_buf142(data, ov.ramAddress, at, asm("bl 0x02001aac", at), asm(f"bl {after['render']}", at), "command menu")
    ov.data = bytes(data)
    rom.files[ov.fileID] = ov.save(compress=ov.compressed)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)
    for lang in ("fr", "en"):
        name = f"water/btl5_{lang}.bin"
        rom.setFileByName(name, battle_cards.equipment_list(rom.getFileByName(name), asm))
    rom.saveToFile(str(source))


# Build 149 (PR #26): unique 8x8 pixel-art icon for every battle effect on party cards, see battle_icons.py.
def _icons149(zig, work, build=149):
    return _compile_zig137(
        zig, work, f"battle_icons{build}", NATIVE / f"battle_icons{build}.c", "battle_icons149_api",
        battle_icons.BASE + battle_icons.CODE, battle_icons.BASE + battle_icons.PALETTES, 0x39343149,
        battle_icons.API)


def _battle_files(source, change):
    """Calls change(data, members) for each of the twelve battle files."""
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    for lang in ("fr", "en"):
        for n in range(1, 7):
            name = f"water/btl{n}_{lang}.bin"
            rom.setFileByName(name, change(rom.getFileByName(name), n))
    rom.saveToFile(str(source))


# Build 149 (PR #27): redrawn 9x9 small vocation icons for the Experience Earned window and skill point page,
# '(Max N)' / '(Max. N)' moved above allocated points, and vanilla blue L/R buttons flanking the vocation title.
INKS149 = dict(zip("_.kgldbtoyuvG", (0, 1, 2, 4, 5, 6, 7, 8, 9, 11, 12, 13, 14)), r=9, p=10)
SMALL149 = (
    "_......._ ......gg. .....g.g. ....g.g.. .d.g.g... "    # Warrior
    ".bdlg.... ..bd..... .d.bb.... _......._",
    "_...v..._ ...vuv... ..vuuuv.. ...vuv... ....u.... "    # Priest
    "..uvuvu.. .uvu.uvu. ..u...u.. _......._",
    "_......._ ....y.... ...yoy... .yoooooy. ..yoooy.. "    # Mage
    "..o.b.o.. ....b.... ....b.... _...b..._",
    "_......._ ..tt.tt.. .t.t.t.t. tbtbtbtbd tbtbtbtbd "    # Martial Artist
    "d.dbdttbd ...ddbbbd ....dddd. _......._",
    "_......._ .....tdb. ....tdb.. ....db... ...yyo... "    # Thief
    "..lgl.... .lgl..... .l....... _......._",
    "_......._ ....p.... ....rp... ....rrp.. ....r.rp. "    # Minstrel
    "..ppr..p. .prrp.p.. ..pp..... _......._",
    "_......._ .l..k..l. .ggkkkgg. .ggkdkgg. .l..d..l. "    # Gladiator
    "....d.... ....d.... ....d.... _......._",
    "_..yoyy._ .yobooyy. yobyyyyyo yoo...yyy lll...uvl "    # Armamentalist
    "vllll..uv .vuvl.uv. ..vvuuv.. _......._",
    "_......._ .ggggggg. .gvvuuug. .gvvuuug. .gvvuuug. "    # Paladin
    "..gvuug.. ...gug... ....g.... _......._",
    "_......._ ..GGGGg.. .ggggGGg. .GGGGGGg. .Gl.lGGg. "    # Sage
    ".G.b.GGg. .Gl.lGGg. .GGGGGg.. _......._",
    "_......._ ....y.... ...yby... .yobbboy. ..ybbby.. "    # Luminary
    "..obybo.. ..y...y.. ......... _......._",
    "_....ll._ ....g.gy. ...g.g.o. ..g.g..o. .g.g...o. "    # Ranger
    "lg.g..yo. .lg..yo.. .yoooy... _......._",
)


def small149(picture):
    tiles = bytearray(128)    # 16x16 in four tiles, two pixels a byte
    for y, row in enumerate(picture.split()):
        for x, letter in enumerate(row):
            at = (y >> 3) * 64 + (x >> 3) * 32 + (y & 7) * 4 + ((x & 7) >> 1)
            tiles[at] |= INKS149[letter] << 4 * (x & 1)
    return bytes(tiles)


TITLE149 = (
    (0x027BA56C, b"    Cap ", b"(Max \0\0\0"), (0x027BA5B2, b"    Max. ", b"(Max. \0\0\0"),
    (0x027B936C, "strb lr,[r0]", "strb lr,[r0],#1"),
    (0x027B93A4, """cmp r2,#100; mov r5,r2; movhs r5,#100; cmp r5,#100; bne 0x027B93D8
        mov r2,#0; strb r2,[r0,#3]; mov r2,#0x30; strb r2,[r0,#2]; strb r2,[r0,#1]
        mov r2,#0x31; strb r2,[r0]; b 0x027B942C; mov r3,#0x30""",
        """cmp r2,#100; movhs r2,#100; mov r3,#0x30
        cmp r2,#10; subhs r2,r2,#10; addhs r3,r3,#1; bhs 0x027B93B0
        cmp r3,#0x3A; moveq r3,#0x31; strbeq r3,[r0],#1; moveq r3,#0x30; strb r3,[r0],#1
        add r3,r2,#0x30; b 0x027B9418"""),
    (0x027B9424, "orr r2,r5,#0x30", "mov r2,#0x29"),
)
DRAW149 = 0x0218544C, """mov r1,#0; mov r4,r0; bl 0x020420F8; rsb r0,r0,#0xF0; asr r1,r0,#1
    add r0,sp,#0x14; bl 0x02041A38; mov r1,r4; add r0,sp,#0x14; bl 0x02042068"""
PLACE149 = 0x027C5E58, """push {r4-r6,lr}; mov r4,r0; mov r5,r1; ldr r6,=0x027BB410; str r5,[r6,#0x74]; cmp r5,r6
    mov r6,#0xF0; bne last
    ldrb r2,[r5,#1]; cmp r2,#0x2F; addeq r5,r5,#6
    ldr r1,=0x027AFF76; subeq r1,r1,#6; bl 0x02042068
    mov r6,#157; bl centre
    next: ldrb r0,[r5],#1; cmp r0,#0; bne next
    mov r6,#344
    last: bl centre; pop {r4-r6,pc}
    centre: push {r4,lr}; mov r1,#0; mov r0,r5; bl 0x020420F8; sub r1,r6,r0; asr r1,r1,#1
    mov r0,r4; bl 0x02041A38; mov r1,r5; mov r0,r4; pop {r4,lr}; b 0x02042068"""
BUTTONS149 = 0x027AFF86, (0xB20, 0xBA0), 0x2358
INKS149B = 0, 1, 4, 5, 7, 8, 9, 0, 11, 15, 1
COLOURS149 = 0x027AFF50
TAGS149 = 0x027AFF70, b"<X=B>\0<X=N>\0"
PAINT149 = 0x027AFDA0, """ldrb ip,[r1,#1]; cmp ip,#0x58; bne 0x027902A0
    ldrb ip,[r1,#3]; cmp ip,#0x41; blo 0x027902A0
    push {r0-r7,lr}; mov r7,ip; ldr r4,[r0,#8]; cmp r4,#0x02000000; blo out
    ldrh r5,[r0,#0xA8]; mov r1,#0; ldr r6,=0xEEEEEEEE; mov r2,#18
    column: add ip,r4,r2,lsl #5; str r6,[ip,#8]!; mov r3,#5
    upper: str r1,[ip,#4]!; subs r3,r3,#1; bne upper
    sub ip,ip,#32; add ip,ip,r5,lsl #5; mov r3,#8
    lower: str r1,[ip,#4]!; subs r3,r3,#1; bne lower
    sub r2,r2,#1; cmp r2,#15; moveq r2,#2; cmp r2,#0; bne column
    cmp r7,#0x42; bne out
    ldr r0,[sp]; ldr r6,[sp,#12]; add r2,r6,#2; mov r1,#12; mov r3,#59; bl 0x02790940
    ldr r0,[sp]; add r2,r6,#2; mov r1,#135; mov r3,#60; bl 0x02790940
    out: pop {r0-r7,lr}; mov r0,r2; bx lr"""
TILES149 = 0x027AFE80, """ldr r2,=0x027BB410; ldr r1,[r2,#0x74]; cmp r1,r2; bne 0x0205D238
    ldrb r1,[r4,#0xEC]; cmp r1,#0; ldrne r1,[r4,#0xD4]; cmpne r1,#0; beq 0x0205D238
    ldr r2,[r1,#0x9C]; cmp r2,#3; ldrheq r2,[r1,#0xC2]; cmpeq r2,#0; bne 0x0205D238
    mvn r2,#0; strh r2,[r1,#0xC2]; ldr r1,[r1,#0xD4]; mov r2,#36
    tile: ldrh ip,[r1,r2]; orr ip,ip,#0xE000; strh ip,[r1,r2]
    add r3,r2,#60; ldrh ip,[r1,r3]; orr ip,ip,#0xE000; strh ip,[r1,r3]
    sub r2,r2,#2; cmp r2,#30; moveq r2,#4; cmp r2,#0; bne tile
    ldr r2,=0x04000304; ldrh r2,[r2]; tst r2,#0x8000
    ldreq r1,=0x050001C0; ldrne r1,=0x050005C0
    mov r3,#0; strh r3,[r1,#2]; add r1,r1,#8
    ldr r2,=0x027AFF50; mov r3,#24
    colour: subs r3,r3,#2; ldrh ip,[r2,r3]; strh ip,[r1,r3]; bne colour
    b 0x0205D238"""


def apply149(source, zig, work):
    # PR #26: battle effect icons on cards
    code, syms = _icons149(zig, work)
    _battle_files(source, lambda data, n: battle_icons.hook(data, n, code, syms, asm))

    # PR #27: redrawn small vocation icons, EXP window, skill point title & blue L/R buttons
    (old, before), (new, after) = compile110(zig, work), compile110(zig, work, 149)
    assert before == after
    start, limit, place = 0x027C5400, 0x027C5F00, PLACE149[0]
    assert len(new) <= place - start
    new = new.ljust(place - start, b"\0") + asm(PLACE149[1], place)
    assert len(new) <= limit - start
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9 = bytearray(rom.arm9)
    al7, _ = _al7_file_off(arm9)
    _patch_buf142(arm9, AUTOLOAD7_BASE142 - al7, start, old.ljust(limit - start, b"\0"),
                  new.ljust(limit - start, b"\0"), "reward window")
    for at, old_s, new_s in TITLE149:
        if isinstance(old_s, str):
            old_s, new_s = asm(old_s, at), asm(new_s, at)
        assert len(old_s) == len(new_s)
        _patch_buf142(arm9, AUTOLOAD7_BASE142 - al7, at, old_s, new_s, "skill point title")
    rom.arm9 = bytes(arm9)
    ovs = rom.loadArm9Overlays()
    page, (at, old_s) = ovs[13], DRAW149
    old_s = asm(old_s, at)
    new_s = asm(f"mov r1,r0; add r0,sp,#0x14; bl {place}; b {at + len(old_s)}", at)
    data = bytearray(page.data)
    _patch_buf142(data, page.ramAddress, at, old_s, new_s, "ov13 skill point title")
    _patch_buf142(data, page.ramAddress, 0x02184A98, asm("bl 0x0205D238", 0x02184A98),
                  asm(f"bl {TILES149[0]}", 0x02184A98), "ov13 skill page frame")
    page.data = bytes(data)
    rom.files[page.fileID] = page.save(compress=page.compressed)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)
    data = bytearray(rom.getFileByName("water/qmark.bin"))
    for number, picture in enumerate(SMALL149, 1):
        at, icon = 0x2E800 + 128 * number, small149(picture)
        assert any(data[at:at + 128]) and data[at:at + 128] != icon, number
        data[at:at + 128] = icon
    qcode = asm(PAINT149[1], PAINT149[0]).ljust(TILES149[0] - PAINT149[0], b"\0") + asm(TILES149[1], TILES149[0])
    assert PAINT149[0] + len(qcode) <= COLOURS149
    at, places, palette = BUTTONS149
    cells = bytes(dict(archive(rom.getFileByName("data/ani/cell_cm.gp2"))[1])["cell_cm_en.pac"])
    blue = struct.unpack_from("<9H", cells, palette)
    colours = {15: 0x7FFF, 10: 0x7FFF, 6: 0x5294, 14: 0x2108, **{INKS149B[n]: blue[n] for n in (2, 3, 4, 5, 6, 8)}}
    art = bytearray(100)
    for button, place in enumerate(places):
        for y in range(9):
            for x in range(10):
                ink = cells[place + 32 * (x >> 3) + 64 * (y >> 3) + 4 * (y & 7) + ((x & 7) >> 1)] >> 4 * (x & 1) & 15
                art[50 * button + 5 * y + (x >> 1)] |= INKS149B[ink] << 4 * (x & 1)
    for at_w, new_w in ((PAINT149[0], qcode), TAGS149, (at, bytes(art)),
                        (COLOURS149, struct.pack("<12H", *(colours.get(n, 0) for n in range(4, 16))))):
        _patch_buf142(data, 0x02780000, at_w, bytes(len(new_w)), new_w, "L and R buttons")
    _patch_buf142(data, 0x02780000, 0x02790000, asm("b 0x027902A0", 0x02790000),
                  asm(f"b {PAINT149[0]}", 0x02790000), "menu icons")
    rom.setFileByName("water/qmark.bin", bytes(data))
    rom.saveToFile(str(source))


# Build 150 (PR #28 & PR #29): battle effect icons take turns on small cards when they don't all fit,
# and a rebuilt Thumb SELECT page in the same 0x027D5000..0x027D8000 block adds icons, Magical Mending,
# full scrolling names, and Enemies tab icons & full names.
def apply150(source, zig, work):
    old_bi, new_bi = _icons149(zig, work), _icons149(zig, work, 150)
    _battle_files(source, lambda data, n: battle_icons.replace(data, old_bi, new_bi, asm))

    (work / "page_icons.h").write_text(battle_icons.page_header(), encoding="ascii")
    (old, before), (new, after) = _effects146(zig, work, 148), _effects146(zig, work, 151, ["-I."])
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9 = bytearray(rom.arm9)
    al7, _ = _al7_file_off(arm9)
    _patch_buf142(arm9, AUTOLOAD7_BASE142 - al7, battle_popup.CODE, old.ljust(len(new), b"\0"), new, "SELECT page")
    rom.arm9 = battle_popup.more_room(arm9, asm)
    ovs = rom.loadArm9Overlays()
    ov, at = ovs[0], 0x02176458
    data = bytearray(ov.data)
    _patch_buf142(data, ov.ramAddress, at, asm(f"bl {before['render']}", at), asm(f"blx {after['render'] & ~1}", at),
                  "command menu")
    ov.data = bytes(data)
    rom.files[ov.fileID] = ov.save(compress=ov.compressed)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))
    _battle_files(source, lambda data, n: battle_icons.add_plain(battle_popup.connect(data, before, after)))


# Build 152: a status ailment on a battle card, like in the original game: its icon is centred and
# the level goes away. Build 77 kept the level, because the label is part of the card's picture,
# and moved the icon next to it. Its two pieces of code only take care of the palette now, and take
# the label out of the game's copy of the map (at the battle menu + 0x8D8), which is new in every
# frame. Column 7 of the same row has nothing but the box.
AILMENT152 = 0x168
AILMENT_CRC152 = 0x0A6F0A4A
AILMENT_CODE152 = """
    push {r0-r3,r12,lr}; bl card; str r1,[sp,#4]; pop {r0-r3,r12,lr}; b first
card:    // The actor in r6 to the palette in r1. The menu is in r7 and the level's row in r4
    and r1,r6,#255
    cmp r1,#206; moveq r1,#6
    cmp r1,#233; subhs r1,r1,#229
    add r1,r1,#68
    ldr r0,[r7,#0x8D8]
    mov r2,#8
    b row
    mov r0,r0; mov r0,r0
first:
    b 0x0217438C
    push {r0-r3,r12,lr}; bl card; str r1,[sp]; cmp r1,#0; pop {r0-r3,r12,lr}; b second
row:    // The label is in rows 3 to 8, so in one or two rows of tiles
    add r3,r4,r2; bic r3,r3,#7; add r3,r0,r3,lsl #3
    ldrh r12,[r3,#14]
    strh r12,[r3,#8]; strh r12,[r3,#10]; strh r12,[r3,#12]
    subs r2,r2,#5; bpl row
    bx lr
second:
    b 0x021743D0
"""


def apply152(source):
    rom = ndspy.rom.NintendoDSRom.fromFile(str(source))
    for lang in ("fr", "en"):
        for n in range(1, 7):
            name = f"water/btl{n}_{lang}.bin"
            data = bytearray(rom.getFileByName(name))
            at = NOMINAL_BTL142 + AILMENT152
            code = asm(AILMENT_CODE152, at)
            old = bytes(data[AILMENT152:AILMENT152 + len(code)])
            assert zlib.crc32(old) == AILMENT_CRC152, name
            for jump in (64, 132):    # These two are in the file's relocation list
                assert code[jump:jump + 4] == old[jump:jump + 4], name
            _patch_buf142(data, NOMINAL_BTL142, at, old, code, f"{name} ailment")
            rom.setFileByName(name, bytes(data))
    rom.saveToFile(str(source))
