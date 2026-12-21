# Historical Water’s Edition patch source. See README.md in this directory.
"""v85. Rebuild only the vocation and regional combat hooks in the verified v84."""
from build_v84 import *
import build_v84 as previous
V84='e43c9a430bca857133aeeca97c570f4f66c6ee03b5ae779f5a48acf7b924d1ec'
OUT=safe_dir(STAGE/'v85')
QA=safe_dir(STAGE/'qa'/'v85')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v85_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v84.nds'
PRIOR=ROOT/'build/party6/v84_release/manifest.json'
SOURCES=previous.SOURCES+['build_v85.py','field85.inc']
MONSTERS=('monster_init','monster_copy','monster_form','monster_factor')
def once(src,x,y):
    assert src.count(x)==1,x
    return src.replace(x,y)
def compile85(r,before):
    # Recreate the prior block and verify it before reusing its exact paid
    # panels, labels and native equipment masks. Do not edit historical sources.
    tools=ROOT/'tools'
    for name,digest in before['inputs'].items():assert sha(tools/name)==digest
    prior=previous.OUT
    try:
        previous.OUT=OUT
        orig,prior_symbols=previous.compile84(r,before)
    finally:previous.OUT=prior
    assert prior_symbols==before['refund']
    dual=(tools/'dual79.c').read_text(encoding='utf-8')
    dual=once(dual,'KEEP u32 request(','''static int available85(u32 svc){
    /* Field mode can only be opened by the existing Jack's Knack service.
       The actual Abbey still uses its own event. Never set story flags. */
    return (W(svc,0x1fc)&1)||abbey();
}
KEEP u32 request(''')
    dual=once(dual,'(W(svc,0x1fc)&1)||!(held&256)||!abbey()', '!(held&256)||!available85(svc)')
    dual=once(dual,'!abbey()||(W(svc,0x1fc)&1)||PEND.p','!available85(svc)||PEND.p')
    # There is now a single raised tier. Keep the native last-outdoor-map
    # gate for combat setup, base clones, new forms and offensive magic.
    dual=once(dual,'base_stats(dst+4,src,abbey());','base_stats(dst+4,src,1);')
    dual=once(dual,'base_stats(dst+0x30,src,abbey());','if(zone())base_stats(dst+0x30,src,1);')
    dual=once(dual,'abbey()?(boss(rec+0x2c)?185:175):150','boss(rec+0x2c)?185:175')
    dual=once(dual,'if(!abbey())return 0x3f99999a;', 'if(!zone())return 0x3f800000;')
    menu=(tools/'refund84.c').read_text(encoding='utf-8')
    menu=once(menu,'#include "dual79.c"',dual)
    menu=once(menu,'if((W(svc,0x1fc)&1)||!abbey())return 0;', 'if(!available85(svc))return 0;')
    menu=once(menu,'if(!(held&512)||(W(svc,0x1fc)&1))','if(!(held&512))')
    menu=once(menu,'||(W(svc,0x1fc)&1))\n        return FN(0x20e0444',')\n        return FN(0x20e0444')
    menu=once(menu,'KEEP u32 text84(', 'static char *speaker85(char *,u32,u32);\nKEEP u32 text84(')
    menu=once(menu,'d=append(d,fr?"//P<`e>re Blaise// ":"//Jack of Alltrades// ");',
              'd=append(speaker85(d,table,W(svc,0x1fc)&1)," ");')
    (OUT/'field.c').write_text(menu+'\n#include "field85.inc"\n',encoding='utf-8')
    linker=(OUT/'refund.ld').read_text()
    linker=once(linker,'KEEP(*(.text.*84))','KEEP(*(.text.*84)) KEEP(*(.text.*85)) KEEP(*(.text.monster_*))')
    (OUT/'field.ld').write_text(linker)
    zig=ROOT.parent/'tools/zig-x86_64-windows-0.15.2/zig.exe'
    cache=STAGE/'v58'
    env=dict(os.environ,ZIG_GLOBAL_CACHE_DIR=str(cache/'global'),ZIG_LOCAL_CACHE_DIR=str(cache/'local'),HOME=str(OUT))
    subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-g','-fno-sanitize=all',
        '-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin',
        '-ffunction-sections','-fdata-sections','-I',tools,'-I',OUT,'-Tfield.ld','-Wl,--gc-sections,-e,start84','-o','field.elf','field.c'],
        cwd=OUT,env=env,check=True)
    elf=(OUT/'field.elf').read_bytes()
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
    return orig,code,{k:symbols[k] for k in (*prior_symbols,'label85','voice85',*MONSTERS)}
def plan(source):
    assert sha(source)==V84 and sha(original())==ORIGINAL_SHA
    before=read(PRIOR)
    assert before['installed'] and before['sha256']==V84
    edits=[]
    with source.open('rb') as f:
        r=Reader(f)
        pos,block=resident(f,r)
        def change(at,b,c):
            assert len(b)==len(c) and fetch(f,at,len(b))==b,(hex(at),b[:6])
            if b!=c:edits.append((at,len(b),c))
        old,new,syms=compile85(r,before)
        change(pos+ENTRY-BASE,old.ljust(LIMIT-ENTRY,b'\0'),new.ljust(LIMIT-ENTRY,b'\0'))
        info=struct.unpack('<8I',fetch(f,U(r.head,0x50)+3*32,32))
        assert info[:3]==(3,0x21536e0,199520) and info[6:]==(3,199520)
        off,_,ram,size=struct.unpack_from('<4I',r.head,32)
        from build_v81 import ndspy
        arm=fetch(f,off,size)
        enemy,=[s.data for s in ndspy.code.MainCodeFile(arm,ram).sections if s.ramAddress==0x23d2000]
        assert arm.count(enemy)==1
        combat=off+arm.index(enemy)
        def hook(a,old,new,op='bl'):
            if a>=BASE:loc=pos+a-BASE
            elif 0x23d2000<=a<0x23d3000:loc=combat+a-0x23d2000
            else:
                assert info[1]<=a<info[1]+info[2]
                loc=r.spans[3][0]+a-info[1]
            change(loc,asm(f'{op} {old}',a),asm(f'{op} {syms[new]}',a))
        for a,k in [(0x27c80bc,'start84'),(0x27c80d4,'accept84'),(0x2157260,'input84'),(0x2155494,'text84')]:
            hook(a,before['refund'][k],'voice85' if k=='text84' else k)
        hook(0x27c8108,before['symbols']['secondary_label'],'label85')
        for a,k in zip([0x23d28e4,0x23d280c,0x23d2958,0x27c8134],MONSTERS):
            hook(a,before['symbols'][k],k,'blne' if k=='monster_factor' else 'b')
    return sorted(edits),syms
