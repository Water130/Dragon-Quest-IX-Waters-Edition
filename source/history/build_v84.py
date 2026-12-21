# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v84. Hash-locked incremental EU image. No changes to the battery layout."""
from build_v83 import *
from build_v81 import asm,tagged
from build_v80 import encode
import json,subprocess
V83='59a55468c6f708c1db0674cc587120e629c62d18de80e600694f6696476f494f'
OUT=safe_dir(STAGE/'v84')
QA=safe_dir(STAGE/'qa'/'v84')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v84_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v83.nds'
PRIOR=ROOT/'build/party6/v83_release/manifest.json'


ENTRY=0x27b6000
LIMIT=0x27bb000
GOALS={2:(201,285),3:(96,176),10:(202,243)}
SOURCES=['build_v84.py','refund84.c','dual79.c','combat79.inc','gauges79.inc','build_v80.py']
LABELS=[
    ['<Cap><TARGET> - Secondary: <str_4>.\nA: primary. R + A: secondary.\nL + A: reset a skill tree.',
     '<Cap><TARGET> - @\nReset this tree and recover # SP<?>\nLeft / Right: switch trees. B: cancel.',
     '<Cap><TARGET> - @\nSkill tree reset. SP returned: #.',
     'No skill points to recover.',
     'Unequip the weapon or shield that requires this skill first.',
     'You would exceed 2600 unspent points. Spend some points first.',
     'No changes made. Please try again.'],
    ['<Cap><TARGET> - Secondaire<:> <str_4>.\nA<:> principale. R + A<:> secondaire.\nL + A<:> réinitialiser un arbre.',
     '<Cap><TARGET> - @\nEffacer cet arbre et récupérer # PC<?>\nGauche / Droite<:> arbre. B<:> retour.',
     '<Cap><TARGET> - @\nArbre réinitialisé. Points rendus<:> #.',
     'Aucun point à récupérer.',
     "Retire d'abord l'arme ou le bouclier qui exige cette maîtrise.",
     "Tu dépasserais 2600 points en réserve. Dépense d'abord quelques points.",
     'Aucun changement. Réessaie.']]
def panels(r):
    rows=[x['values'] for x in tagged(r.getFileByName('data/prm/skilltable.bin'))['records'] if x['tag']==102]
    ids=[[row[0] for row in rows if row[1]==t and 1<=row[2]<=100] for t in range(1,27)]
    assert all(len(x)==10 for x in ids) and len({i for x in ids for i in x})==260
    assert {row[0] for row in rows if not row[2]}.isdisjoint(i for a in ids for i in a)
    assert 254 in ids[23] and max(map(max,ids))<286
    return ids
def compile84(r,before):
    tools=ROOT/'tools'
    data=read(ROOT/'analysis/skill_text/localized.json')
    names=[]
    for lang in ('en','fr'):
        s=data['str_sklc_'+lang+'.bin']
        if lang=='en':names.append([s[str(i)].removesuffix(' Skill') for i in range(1,27)])
        else:names.append(["<'E>p<'e>e","Lance","Poignard","Baguette","Fouet","B<^a>ton","Griffes","<'E>ventail","Hache","Masse","Boomerang","Arc","Bouclier","Mains nues"]+[s[str(i)] for i in range(15,27)])
    def array(a):return json.dumps(a,ensure_ascii=False).replace('[','{').replace(']','}')
    text=[[encode(t).decode('ascii') for t in lines] for lines in LABELS]
    assert all(len(x)<180 for y in text for x in y)
    (OUT/'trees84.h').write_text('static const u16 paid[26][10]='+array(panels(r))+';\n'+
        'static const u16 natural[12]='+array([before['masks'][str(i)]for i in range(1,13)])+';\n'+
        'static const char *const trees[2][26]='+array(names)+';\n'+
        'static const char *const labels[2][7]='+array(text)+';\n',encoding='ascii')
    (OUT/'refund.ld').write_text('ENTRY(start84) SECTIONS { . = 0x027b6000; .mod : { KEEP(*(.text.start84)) KEEP(*(.text.*84)) *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')
    zig=ROOT.parent/'tools/zig-x86_64-windows-0.15.2/zig.exe'
    cache=STAGE/'v58'
    env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(cache/'global'),ZIG_LOCAL_CACHE_DIR=str(cache/'local'),HOME=str(OUT))
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-g','-fno-sanitize=all',
        '-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin',
        '-ffunction-sections','-fdata-sections','-I',tools,'-I',OUT,'-Trefund.ld','-Wl,--gc-sections,-e,start84','-o','refund.elf',str(tools/'refund84.c')],
        cwd=OUT,env=env,check=True)
    elf=(OUT/'refund.elf').read_bytes()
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
    return code,{k:symbols[k] for k in ('start84','accept84','input84','text84','refund84')}

def scale(v,x,low):
    old,new=GOALS[v]
    return low+((x-low)*(new-low)+(old-low)//2)//(old-low)
def plan(source):
    assert sha(source)==V83 and sha(original())==ORIGINAL_SHA
    before=read(PRIOR)
    assert before['installed'] and before['sha256']==V83
    edits=[]
    with source.open('rb') as f:
        r=Reader(f)
        pos,block=resident(f,r)
        def change(at,b,c):
            assert len(b)==len(c) and fetch(f,at,len(b))==b,(hex(at),b[:6])
            if b!=c:edits.append((at,len(b),c))
        assert not any(block[ENTRY-BASE:GROW-BASE])
        code,syms=compile84(r,before)
        change(pos+ENTRY-BASE,bytes(len(code)),code)
        info=struct.unpack('<8I',fetch(f,U(r.head,0x50)+3*32,32))
        assert info[:3]==(3,0x21536e0,199520) and info[6:]==(3,199520)
        def hook(a,old,new):
            loc=pos+a-BASE if a>=BASE else r.spans[3][0]+a-info[1]
            change(loc,asm(old,a),asm(new,a))
        hook(0x27c80bc,'bl 0x27b04e4',f"bl {syms['start84']}")
        hook(0x27c80d4,'bl 0x27b0638',f"bl {syms['accept84']}")
        hook(0x2155494,'bl 0x20e0444',f"bl {syms['text84']}")
        hook(0x2157260,'bl 0x2155618',f"bl {syms['input84']}")
        # Nothing invested: use the result path without ever presenting Yes/No.
        hook(0x27c80c8,'b 0x215718c',f'b {LIMIT}')
        gate=asm('cmp r1,#75;blo 0x215718c;push {r0,r1};mov r0,r5;bl 0x207fe54;pop {r0,r1};b 0x27c80e8',LIMIT)
        change(pos+LIMIT-BASE,bytes(len(gate)),gate)
        # A refund does not change vocation. Permit it even on the current job.
        hook(0x21571a8,'b 0x2183a84',f'b {LIMIT+64}')
        same=asm('ldrh r1,[r0,#0xec];cmp r1,#73;beq 0x21575a4;b 0x2183a84',LIMIT+64)
        change(pos+LIMIT+64-BASE,bytes(len(same)),same)
        for v,(last,goal) in GOALS.items():
            start,rows=table(r,v)
            low=rows[0]['values'][1]
            assert rows[-1]['values'][1]==last
            for j,row in enumerate(rows):
                old=row['values'][1];new=scale(v,old,low)
                assert low<=old<=new<=goal
                change(start+((row['offset']+9)&~3)+4,pack32(old),pack32(new))
                change(pos+GROW-BASE+16*((v-1)*99+j)+6,bytes([old//4]),bytes([new//4]))
    return sorted(edits),syms
