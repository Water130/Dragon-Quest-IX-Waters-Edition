# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v68. Exact-size edits in the existing ROM and resident image."""
from v57_stage import worker, STAGE, safe_dir, stats
from build_v62 import fetch,locations,U,stream,SOURCE,ROOT,MARK
from install_party6 import sha,read,write
import ndspy.code,ndspy.fnt,ndspy.codeCompression,os,struct,hashlib
V67='f431adbf4c3794f21af11f11bc5253dcb840d718768754068c395d4d16f283d7'
OUT=STAGE/'v68'
Q=STAGE/'qa/v68'
CANDIDATE=OUT/'Dragon Quest IX - Water Mod v68.nds'
SRC=['build_v68.py','actions67.py','glyphs67.py','build_v64.py','party6_weapon_skill_icons.py']
from actions67 import labels as native_labels, ART, HASH
from glyphs67 import SPELLS, pack
from build_v64 import skill_pixel, ICONS_8X8, hkey, asm
from extract_skill_text import archive
FAMILIES=dict(enumerate('bolt bolt bolt meteor wind flame meteor wind flame flame'.split(),946))
CHAIN=0x21ea658
PALM=['.....F....','...F.F.F..','...F.F.F.F','...F.F.F.F','.F.FFFFFF7','.7FFFFFF77','..7FFFFF77','...777777.','...7FFFF7.','...777777.']
COMET=['........D.','.....B.DF.','....BDDF..','..9BDFD.B.','.9BDDDBB..','.BDFFDB...','9DFDFB9...','9BDFDB....','.9BB9.....','..........']
def symbol(rows):
    assert len(rows)==10 and all(len(r)==10 for r in rows)
    return pack([int(v,16) if v!='.' else 0 for row in rows for v in row])
def labels():
    names=native_labels()
    with SOURCE.open('rb') as f:
        head,_,_,spans,_=locations(f)
        fs=ndspy.fnt.load(fetch(f,U(head,64),U(head,68)))
        found=set()
        for half in 'ab':
            tag='actdt_'+half
            lo,hi=spans[fs.idOf('data/prm/'+tag+'.gp2')]
            files=dict(archive(fetch(f,lo,hi-lo))[1])
            for lang in ['fr','en']:
                raw=files[tag+'_'+lang+'.nat']
                n=U(raw,0)&4095
                for j in range(n):
                    aid=U(raw,8+60*j)&4095
                    if aid not in FAMILIES:continue
                    pos=4+60*n+U(raw,4+60*j)
                    name=raw[pos:pos+80].split(b'\0')[0].lower()
                    idx=12+(list(SPELLS)+['meteor']).index(FAMILIES[aid])
                    assert 0<len(name)<80 and (lang,aid) not in found
                    # The stock and added English Kaswooshle share a wind symbol.
                    assert names.setdefault(hkey(name),(name,idx))==(name,idx)
                    found.add((lang,aid))
        assert len(found)==20
    return names
def table(names):
    order=sorted(names)
    return b''.join(struct.pack('<I',z) for z in order)+bytes(names[z][1] for z in order)
def update(put,blob):
    def hook(a,old,new,ov=None):put(a,asm(old,a),asm(new,a),ov)
    # Both the building indicator and the field NPC need the persistent
    # completion bit. The old nibble flag also occurs after abandoning.
    assert U(blob,0x680)==0x2109418
    for addr,reg,qid in [(0x27802dc,4,10),(0x27804a4,6,7)]:
        assert blob[addr-0x2780000+4:addr-0x2780000+8]==asm(f'mov r1,r{qid}',addr+4)
        hook(addr,f'mov r0,r{reg}',f'ldr r0,[pc,#{0x2780680-addr-8}]')
        hook(addr+8,'bl 0x206e270','bl 0x2096098')
    # Match the sparse ally set of party6_battle_turns. The non-S SUB
    # preserves EQ for a story guest. No changes to damage or turn order.
    hook(CHAIN,'cmp r6,#0; blt 0x21ea66c; cmp r6,#3; movle r0,#1; ble 0x21ea670; mov r0,#0',
         'cmp r6,#206; sub r0,r6,#233; cmpne r0,#1; cmphi r6,#3; movls r0,#1; movhi r0,#0',24)
    old,new=native_labels(),labels()
    payload=table(new)
    assert HASH+len(payload)<=0x2791800
    put(HASH,table(old).ljust(len(payload),b'\0'),payload)
    put(0x279042c,struct.pack('<I',len(old)),struct.pack('<I',len(new)))
    hook(0x2790410,f'ldrb r0,[r3,#{4*len(old)}]',f'ldrb r0,[r3,#{4*len(new)}]')
    put(ART+50*(12+len(SPELLS)),bytes(50),symbol(COMET))
    prev=[0]*100
    for y,row in enumerate(ICONS_8X8[13]):
        for x,ch in enumerate(row):
            if ch=='#':prev[(y+1)*10+x+1]=skill_pixel(14,x,y)
    put(0x279d112,pack(prev),symbol(PALM))
    mask=bytes(sum((ch!='.')<<j for j,ch in enumerate(row)) for row in
               ['....#...','..#.#.#.','..#.#.##','..######','#.######','.#######','..#####.','..#####.'])
    put(0x23d5f08,bytes.fromhex('0054fefffbfe7c38'),mask)

def plan():
    edits=[]
    with SOURCE.open('rb') as f:
        head,t,fat,spans,ids=locations(f)
        a9=fetch(f,U(head,32),U(head,44))
        img=ndspy.code.MainCodeFile(a9,U(head,40))
        fs=ndspy.fnt.load(fetch(f,U(head,0x40),U(head,0x44)))
        start,end=spans[ids[MARK]]
        assert end-start==0x30000 and fetch(f,end-4,4)==bytes.fromhex('00000064')
        def ov(n):
            info=struct.unpack('<8I',fetch(f,U(head,0x50)+32*n,32))
            low,high=spans[info[6]]
            return info,low,high
        def put(a,old,new,overlay=None):
            if overlay is not None:
                info,lo,hi=ov(overlay)
                assert hi-lo==info[7]==info[2]
                pos=lo+a-info[1]
                assert lo<=pos and pos+len(new)<=hi
            elif 0x2780000<=a<0x27afffc:
                pos=start+a-0x2780000
                assert pos+len(new)<=end-4
            else:
                sec=next(s for s in img.sections if s.ramAddress<=a and a+len(new)<=s.ramAddress+len(s.data))
                assert a9.count(sec.data)==1
                pos=U(head,32)+a9.index(sec.data)+a-sec.ramAddress
            check=fetch(f,pos,len(old))
            assert len(new)==len(old) and check==old,(hex(a),old[:16].hex(),check[:16].hex())
            edits.append((pos,pos+len(old),bytes(new)))
        update(put,fetch(f,start,0x700))
    patches=sorted(edits)
    assert all(x[1]<=y[0] for x,y in zip(patches,patches[1:]))
    return patches
