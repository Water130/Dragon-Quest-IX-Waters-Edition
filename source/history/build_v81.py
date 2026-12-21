# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v81. Patch a verified v80, leaving its save format and UI hooks in place."""
from build_v80 import (ROOT,TARGET,Reader,pack32,stream,STAGE,worker,safe_dir,stats,sha,read,write,
    U,fetch,est,original,ORIGINAL_SHA,TREE,EQUIP,DAJ)
from build_v79 import BASE,END,GROW,asm,ndspy,tagged
from choices81 import CHOICES,TEXT
import build_v80 as old
import os,struct,subprocess
from pathlib import Path
V80='a32543af78158071f60c74583a73eba811ad4cd9d156ce95520100beb07bf0c6'
OUT=safe_dir(STAGE/'v81')
QA=safe_dir(STAGE/'qa'/'v81')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v81_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v80.nds'
ENTRY=0x27b4000
IMPACT=0x27b1aec
LEVEL='data/prm/level8.bin'
SOURCES=['build_v81.py','choices81.py','affinity81.inc','dual79.c','combat79.inc','gauges79.inc','build_v80.py']
def profiles():
    before=read(old.REPORT/'manifest.json')
    assert before['installed'] and before['sha256']==V80
    trees={};masks={}
    for v,(t,e,bonus) in CHOICES.items():
        assert len(t)==len(set(t))==3 and set(bonus)<=set(t) and not set(t)&set(e)
        assert all(1<=x<=12 for x in t+e)
        trees[v]=list(t)+before['trees'][str(v)][3:]
        masks[v]=sum(1<<x for x in t+e+(trees[v][3],))
    assert all(sum(x in t[:3] for t in trees.values())==3 for x in range(1,13))
    assert sum((m&0x1ffe).bit_count() for m in masks.values())==sum(len(t+e) for t,e,_ in CHOICES.values())
    return before,trees,masks
def compile_impact():
    # Keep the 79 input files immutable. Replace only the old weapon bonus at
    # its original point in the calculation. The Ranger dodge path stays original.
    tools=ROOT/'tools'
    oldcode=(tools/'combat79.inc').read_text(encoding='utf-8')
    match="""            u32 type=weapon(p,a);
            if((type==1&&has(p,5))||(type==2&&has(p,12)))n=percent(n,105,32767);"""
    assert oldcode.count(match)==1
    code=oldcode.replace('KEEP void impact(', '#include "affinity81.inc"\nKEEP void impact(')
    code=code.replace(match,'            n=percent(n,100+affinity_bonus(p,a),32767);')
    main=(tools/'dual79.c').read_text(encoding='utf-8')
    unit=main.replace('#include "combat79.inc"',code)
    assert '100+affinity_bonus(' in unit
    (OUT/'impact.c').write_text(unit,encoding='utf-8')
    (OUT/'impact.ld').write_text('ENTRY(impact) SECTIONS { . = 0x027b4000; .mod : { *(.text.impact) *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')
    zig=ROOT.parent/'tools/zig-x86_64-windows-0.15.2/zig.exe'
    cache=STAGE/'v58'
    env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(cache/'global'),ZIG_LOCAL_CACHE_DIR=str(cache/'local'),HOME=str(OUT))
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-fno-sanitize=all',
        '-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin',
        '-ffunction-sections','-fdata-sections','-I',tools,'-Timpact.ld','-Wl,--gc-sections,-e,impact','-o','impact.elf','impact.c'],
        cwd=OUT,env=env,check=True)
    elf=(OUT/'impact.elf').read_bytes()
    assert elf[:6]==b'\x7fELF\x01\x01' and U(elf,24)==ENTRY
    stride,count=struct.unpack_from('<HH',elf,46)
    sections=[struct.unpack_from('<10I',elf,U(elf,32)+i*stride) for i in range(count)]
    sec,=[s for s in sections if s[2]&2 and s[5]]
    assert sec[1]==1 and sec[3]==ENTRY and 0<sec[5]<GROW-ENTRY
    return elf[sec[4]:sec[4]+sec[5]]
def panel(gp):
    previous=old.TEXT
    try:
        old.TEXT=TEXT
        return old.panel(gp)
    finally:old.TEXT=previous
def strength(x):
    return 21+((x-21)*364+165)//330
def plan(source):
    assert sha(source)==V80 and sha(original())==ORIGINAL_SHA
    before,trees,masks=profiles()
    code=compile_impact()
    edits=[]
    with source.open('rb') as f:
        r=Reader(f)
        off,_,ram,size=struct.unpack_from('<4I',r.head,32)
        arm=fetch(f,off,size)
        img=ndspy.code.MainCodeFile(arm,ram)
        resident,=[s.data for s in img.sections if s.ramAddress==BASE]
        assert len(resident)==END-BASE and arm.count(resident)==1
        pos=off+arm.index(resident)
        def change(at,b,c):
            assert len(b)==len(c) and fetch(f,at,len(b))==b,(hex(at),b[:6])
            if b!=c:edits.append((at,len(b),c))
        assert not any(resident[ENTRY-BASE:GROW-BASE])
        change(pos+ENTRY-BASE,bytes(len(code)),code)
        change(pos+IMPACT-BASE,pack32(0xe3520000),asm(f'b {ENTRY}',IMPACT))
        for v in range(1,13):
            change(off+TREE+v*5-ram,bytes(before['trees'][str(v)]),bytes(trees[v]))
            change(off+EQUIP+(v-1)*2-ram,struct.pack('<H',before['masks'][str(v)]),struct.pack('<H',masks[v]))
        start=r.spans[r.fs.idOf(LEVEL)][0]
        rows=[x for x in tagged(r.getFileByName(LEVEL))['records'] if x['tag']==102]
        assert len(rows)==99 and [rows[k]['values'][1] for k in (0,-1)]==[21,351]
        for k,row in enumerate(rows):
            oldstr=row['values'][1];new=strength(oldstr)
            change(start+((row['offset']+9)&~3)+4,pack32(oldstr),pack32(new))
            change(pos+GROW-BASE+(7*99+k)*16+6,bytes([oldstr//4]),bytes([new//4]))
        ident=r.fs.idOf(DAJ);a,b=r.spans[ident]
        out=panel(r.getFileByName(DAJ))
        stop=max(b,a+len(out))
        assert stop<=min(x for x,y in r.spans if x>=b)
        assert all(x in [0,255] for x in fetch(f,b,stop-b))
        edits.extend([(r.t+8*ident+4,4,pack32(a+len(out))),(a,stop-a,out.ljust(stop-a,b'\xff'))])
    return sorted(edits)
