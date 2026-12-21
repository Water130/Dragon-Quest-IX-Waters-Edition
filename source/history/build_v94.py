# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v94. Gold Luminary and separate Zam/Zap symbols, no palette writes."""
from build_v93 import *
from build_v77 import MAP
from build_v91 import badges
from actions67 import ART,HASH,labels as vanilla_names
from glyphs67 import icons,pack,SPELLS
from build_v68 import labels,table
from party6_field_hud import small_icons
from party6_vocation_icon_colours import offset
from pathlib import Path
V93='d952f025325646219768aa933be078c81df079a367a91ac2a796298135d78fd4'
OUT=safe_dir(STAGE/'v94')
QA=safe_dir(STAGE/'qa'/'v94')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v94_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v93.nds'
PRIOR=ROOT/'build/party6/v93_release/manifest.json'
SOURCES=['build_v94.py','build_v93.py','build_v92.py','build_v91.py','build_v68.py','glyphs67.py','actions67.py','party6_field_hud.py','party6_vocation_icon_colours.py']
LUMINARY=11  # 10 Sage, 11 Luminary, 12 Ranger in the live vocation table.
ZAP=12+list(SPELLS).index('bolt')
ZAM=12+len(SPELLS)+1 # reserve 37 for the v68 meteor
def family():
    names=labels()
    zam={k for k,(_,i) in vanilla_names().items() if i==ZAP}
    assert len(zam)==8 and len([1 for _,i in names.values() if i==ZAP])==14
    assert len(names)==273 and all(i<ZAM for _,i in names.values())
    return names,{k:(name,ZAM if k in zam else i) for k,(name,i) in names.items()}

def star(tile,width=12):
    # Keep the original silhouette and transparent corners. 9/A/B are
    # shaded gold, bright gold and pale yellow in both native job banks.
    buf=bytearray(tile)
    for y in range(width):
        for x in range(width):
            if pixel(tile,x,y)<=1:continue
            if width==12:
                c=11 if 4<=x<=6 and 5<=y<=7 else 10 if (
                    (x==5 and y in (3,4,8)) or (y==5 and 2<=x<=8) or
                    (y==4 and 4<=x<=6) or (x in (3,7) and 6<=y<=9)) else 9
            else:
                c=11 if 3<=x<=4 and y in (4,5) else 10 if (y==4 and 1<x<6 or x in (3,4) and y in (3,6)) else 9
            a=offset(x,y);s=4*(x%2)
            buf[a]=buf[a]&~(15<<s)|c<<s
    return bytes(buf)
def dialogue(tile):
    return bytes(pixel(tile,x,y)|pixel(tile,x+1,y)<<4 for y in range(16) for x in range(0,16,2))
def mini(tile):
    return bytes(v if v<=1 else 11 if j//8 in (3,4) and j%8 in (2,3,4) else 10 if j%8==3 or j//8==3 else 9 for j,v in enumerate(tile))
def glyph(tile,profile):
    return pack([profile[(b>>s)&15] for b in tile for s in (0,4)])
def violet():
    return glyph(icons()[50*ZAP:50*(ZAP+1)],{0:0,13:12,15:15})
def skill():
    # Text banks have orange/gold/white rather than the three OBJ gold shades.
    return glyph(icons()[500:550],{0:0,4:11,7:13,12:11,15:11,11:13})
def plan(source):
    assert sha(source)==V93 and sha(original())==ORIGINAL_SHA
    assert read(PRIOR)['sha256']==V93 and read(PRIOR)['installed']
    rows=[]
    with source.open('rb') as f:
        r=Reader(f);m=spans(r);pos=resident(f,r)[0]
        def edit(at,old,new,name):
            assert fetch(f,at,len(old))==old and old!=new and len(new)==len(old),name
            rows.append((at,len(old),new,name))
        def text(a,old,new,name):
            assert MAP<=a and a+len(new)<=0x27afffc
            edit(m[MAP]+a-MAP,old,new,name)
        def local(a,old,new,name):
            edit(pos+a-BASE,old,new,name)
        old=resources()[1][1408:1536];new=star(old)
        tile=field_art()[1408:1536]
        assert star(tile)==new
        local(ART93+1408,tile,new,'cards, combat and journal')
        local(TILES92+1280,tiles()[1280:1408],dialogue(new),'vocation menu')
        tiny=small_icons()[1408:1536]
        for base in (FIELD,RAISED):
            edit(m[base]+0x5400+1408,tiny,star(tiny,9),'small '+hex(base))
        badge=badges()[640:704]
        local(BADGES+640,badge,mini(badge),'compact badge')
        for n in range(1,7):
            for lang in ('fr','en'):
                path=f'water/btl{n}_{lang}.bin'
                data=r.getFileByName(path)
                assert data.count(resources()[1])==1
                edit(r.spans[r.fs.idOf(path)][0]+data.index(resources()[1])+1408,old,new,path)
        text(ART+500,icons()[500:550],skill(),'abilities')
        before,after=family()
        assert fetch(f,m[MAP]+HASH-MAP,len(before)*5)==table(before)
        for i,k in enumerate(sorted(before)):
            if before[k]!=after[k]:
                assert before[k][1]==ZAP and after[k][1]==ZAM
                text(HASH+len(before)*4+i,bytes([ZAP]),bytes([ZAM]),before[k][0].decode())
        assert fetch(f,m[MAP]+ART-MAP,1850)==icons()
        text(ART+ZAM*50,bytes(50),violet(),'Zam')
    assert len(rows)==27 and sum(size==1 for _,size,_,_ in rows)==8
    return sorted(rows)
def edits(source):
    return [(at,n,new) for at,n,new,_ in plan(source)]
