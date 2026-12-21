# Historical Water’s Edition patch source. See README.md in this directory.
"""Reproducible Water 58 build. Disk-intensive work stays in the shared E: staging area."""
from v57_stage import STAGE,stats
import json,re,struct,shutil,hashlib
from build_loot_rates import ROOT,SOURCE
from build_v57_release import patch,asm,ndspy,qm
from party6_solo import listings
from install_party6 import sha,read,write
import os,subprocess
zig=ROOT.parent/'tools/zig-x86_64-windows-0.15.2/zig.exe'
out=STAGE/'v58';out.mkdir(exist_ok=True)
os.environ.update(ZIG_GLOBAL_CACHE_DIR=str(out/'global'),ZIG_LOCAL_CACHE_DIR=str(out/'local'),HOME=str(out))
def cc(src):
 (out/'mod.ld').write_text('ENTRY(api) SECTIONS { . = 0x02784810; .mod : { KEEP(*(.start)) *(.text*) *(.rodata*) *(.data*) } /DISCARD/ : { *(.ARM.exidx*) *(.eh_frame*) *(.comment*) } }')
 subprocess.run([zig,'cc','-target','arm-freestanding-eabi','-mcpu=arm946e_s','-Os','-fno-sanitize=all','-ffreestanding','-fno-stack-protector','-fno-unwind-tables','-marm','-nostdlib','-fno-builtin','-Tmod.ld','-I.', '-Wl,-e,api','-o','mod.elf',str(src)],cwd=out,check=True)
 subprocess.run([zig,'objcopy','-O','binary','mod.elf','code.bin'],cwd=out,check=True)
 return (out/'code.bin').read_bytes()
BASE=0x02784800
SIZE=0x10000
V57='5de9a7b00a51a816bc4ba94c3adf01aa9de5b0fafc526c95a6cc87f6ef2dd278'
CANDIDATE=out/'Dragon Quest IX - Water Mod v58.nds'
BREAKS=[0,100,200,300,450,700,1000]
GOALS=[105,195,285,375,450,500,750,1000,1500,2000,3000]
RULES=[
 (0,0,1,50),(1,0,10,180),(2,4,20,220),(2,2,20,240),(2,3,20,260),
 (2,10,25,400),(2,6,25,320),(3,0,30,380),(2,1,25,280),
 (1,0,20,440),(4,0,35,480),(2,5,30,520),(2,9,30,560),
 (2,7,30,610),(3,0,60,650),(5,0,100,700),(2,8,35,730),
 (5,4,100,770),(5,11,100,800),(5,8,100,830),(7,0,1,950),
 (6,0,150,900),(8,0,5,1000)]
def init(x):
    if isinstance(x,str):return json.dumps(x)
    if isinstance(x,int):return str(x)
    return '{'+','.join(map(init,x))+'}'
def tables(mask):
    s=(ROOT/'references/editor/src/game/data.js').read_text(encoding='utf-8')
    vip=re.findall(r'"([^"]+)"',s.split('const specialGuests = [')[1].split(']')[0])
    monsters=re.findall(r'"([^"]+)"',s.split('const monsters = [')[1].split(']')[0])
    assert len(vip)==len(RULES)==23 and monsters[282]=='Equinox' and len(monsters)==307
    types={int(i):t for i,t in re.findall(r'id: *(\d+), [^\n]*?item_type: ITEM_TYPE_(\w+)',s)}
    data=listings()[1][:512]
    groups=[[] for _ in range(5)]
    for g in sorted(data,key=lambda x:(x['price'],x['id'])):
        i=g['id'];t=types[i]
        if t=='COMMON':j=0 if 22070<=i<=22144 else 1 if i<=22025 else 4
        elif t=='WEAPON':j=2
        elif t in ('SHIELD','ACCESSORY'):j=4
        else:j=3
        groups[j].append(g)
    goods=[];start=[]
    for group in groups:
        start.append(len(goods))
        goods.extend((g['id'],g['qty'],g['price']) for g in group)
    assert len(goods)==len(set(i for i,_,_ in goods))==512
    counts=[]
    for tier,maxprice in enumerate([500,1200,3000,6000,12000,24000,999999]):
        row=[]
        for j,group in enumerate(groups):
            cap=(10,18,30,45,65,85,100)[tier]*len(group)//100
            row.append(max(2,min(cap,sum(g['price']<=maxprice for g in group))))
        counts.append(row)
    assert counts[-1]==list(map(len,groups))
    # All catalogue entries occur, with no repeats in the six native rows.
    for row in counts:
        seen=set()
        for k in range(max(row)):
            ids={goods[start[j]+((k if j else 2*k+(i==1))%row[j])][0]
                 for i,j in enumerate([0,0,1,2,3,4])}
            assert len(ids)==6
            seen.update(ids)
        assert len(seen)==sum(row)
    roots='Al Nel Is Or Ven Il An Ar Lis Mi Na Ren Lo Yu Es Ta Ki El Cor Sol'.split()
    tails='ia is eo an iel os ian en in or ine us a yn iah o eth es'.split()
    names=[a+b for a in roots for b in tails]
    # Adjacent visitors always have different initials and endings.
    names=[names[i*137%len(names)] for i in range(len(names))]
    assert len(set(names))==len(names) and max(map(len,names))<=8
    gear=[]
    for typ in 'SWORD SPEAR WAND CLAWS DAGGER FAN HAMMER SWORD SPEAR WAND FAN BOW'.split():
        ids=list(map(int,re.findall(r'id: (\d+), [^\n]*?WEAPON_TYPE_'+typ,s)))
        gear.append([ids[i] for i in [0,2,5,8,11]])
    fr=['Je viens de loin !','Une halte avant de repartir !','Je cherche des cartes !','Quel beau voyage !','Un jour je toucherai les nuages !',
        'Ici on dort bien !','Je repars demain matin !','La fortune attend sous terre !','Ma route passe par les sommets !','Les dragons me connaissent !']
    en=['I came a long way!','Time for a break!','I seek treasure maps!','What a journey!','One day I will touch the clouds!',
        'I sleep well here!','I leave at dawn!','Riches lie underground!','My path leads over the peaks!','The dragons know my name!']
    header=['typedef struct {u16 item,qty; u32 price;} Good;',
            'typedef struct {u16 type,index,need,pity;} Rule;',f'#define NAME_COUNT {len(names)}']
    for typ,key,x in [('u32','questBits[]',struct.unpack('<26I',mask)),('Rule','rules[]',RULES),
            ('Good','goods[]',goods),('u16','shopStart[]',start),('u16','shopCount[][5]',counts),
            ('u16','breaks[]',BREAKS),('u16','goals[]',GOALS),('char','names[][9]',names),
            ('char','messagesFR[][42]',fr),('char','messagesEN[][42]',en),('u16','gear[][5]',gear),
            ('u16','clothes[]',[13095,13102,13197,13184,13187])]:
        header.append('static const '+typ+' '+key+'='+init(x)+';')
    (out/'tables.h').write_text('\n'.join(header)+'\n',encoding='ascii')
    return dict(names=len(names),guests=dict(zip(vip,RULES)),shop=groups,thresholds=BREAKS,counts=counts,goals=GOALS)
def build():
    source=SOURCE if sha(SOURCE)==V57 else ROOT/'build/rollback/Dragon Quest IX - Water Mod v57.nds'
    assert sha(source)==V57
    if CANDIDATE.exists():
        m=read(out/'manifest.json')
        assert sha(CANDIDATE)==m['candidate_sha256'] and not m.get('installed')
    m=read(ROOT/'build/party6/v57_release/manifest.json')
    assert m['candidate_sha256']==V57
    rom=ndspy.rom.NintendoDSRom.fromFile(str(source))
    old=rom.getFileByName('water/qmark.bin')
    assert len(old)==32768 and old[-4:]==b'P6MQ'
    info=tables(old[0x5000:0x5068])
    code=cc(ROOT/'tools/reputation58.c')
    field,helpfn=struct.unpack_from('<II',code)
    assert all(BASE+24<=a<BASE+16+len(code) and not a%4 for a in (field,helpfn))
    print(len(code),hex(field),hex(helpfn),list(map(sum,info['counts'])),flush=True)
    assert len(code)+0x4810<=0xf000
    blob=(old[:0x4800]+asm(f'b {field}',BASE).ljust(16,b'\0')+code).ljust(SIZE-4,b'\0')+b'P6MQ'
    assert len(blob)==SIZE
    rom.setFileByName('water/qmark.bin',blob)
    arm=ndspy.code.MainCodeFile(rom.arm9,rom.arm9RamAddress,rom.arm9CodeSettingsPointerAddress)
    sec=next(s for s in arm.sections if s.ramAddress==0x23d5000)
    entries=m['qmark_entries']
    before,oldaddr=qm.build_sec4_relays(entries)
    entries['_size']=SIZE
    after,addr=qm.build_sec4_relays(entries)
    assert addr==oldaddr
    for a,data in after:patch(sec,a,dict(before)[a],data)
    rom.arm9=arm.save(compress=False)
    ovs=rom.loadArm9Overlays()
    ov=ovs[2]
    at=ov.ramAddress+len(ov.data)
    assert at<0x21842a0 and ov.bssSize==0
    # Hook only refresh of the Miscellaneous window. A native text-table
    # lookup still performs all wrapping, selection and display.
    stub=asm(f'''push {{r0-r3,ip,lr}}
        ldr r1,=0x0278fffc
        ldr r1,[r1]
        ldr r2,=0x514d3650
        cmp r1,r2
        bne native
        bl {helpfn}
      native:
        pop {{r0-r3,ip,lr}}
        b 0x215b9a4
        .ltorg''',at)
    assert at+len(stub)<0x21842a0
    ov.data+=stub
    patch(ov,0x21662b8,'bl 0x215b9a4',f'bl {at}')
    rom.files[ov.fileID]=ov.save(compress=False)
    rom.arm9OverlayTable=ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(CANDIDATE))
    check=ndspy.rom.NintendoDSRom.fromFile(str(CANDIDATE))
    assert check.arm9==rom.arm9 and check.files==rom.files and check.getFileByName('water/qmark.bin')==blob
    assert check.loadArm9Overlays()[2].data==ov.data
    write(out/'catalogue.json',info)
    manifest=dict(version=58,base_sha256=V57,installed=False,candidate_sha256=sha(CANDIDATE),
        candidate_rom=str(CANDIDATE),bytes=CANDIDATE.stat().st_size,qmark_entries=entries,field=field,help=helpfn,
        source_files={f:sha(ROOT/'tools'/f) for f in ('reputation58.c','build_v58.py')},resources=stats())
    write(out/'manifest.json',manifest)
    print(manifest['candidate_sha256'])
