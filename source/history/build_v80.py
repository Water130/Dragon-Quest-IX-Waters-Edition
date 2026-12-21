# Historical Water’s Edition patch source. See README.md in this directory.
"""v80. Vocation-specific skill trees and permissions. No changes to the save format."""
from build_v79 import ROOT,TARGET,Reader,pack32,stream,STAGE,worker,safe_dir,stats,sha,read,write,U,fetch,est,lz,pad
from install_party6 import original,ORIGINAL_SHA
from vocation_profiles import load_profile
import os,struct
V79='3c9d63101528a81adf95caaf35c75e3357d34eb633f6f5209f5fa4238760e52d'
OUT=safe_dir(STAGE/'v80')
QA=safe_dir(STAGE/'qa'/'v80')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v80_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v79.nds'
TREE=0x20ee758
EQUIP=0x20dd1ac+60
DAJ='data/bin/menu/str_daj.gp2'
# Keep the old permissions unless specifically removed. Every new weapon
# tree also lets its owner use the corresponding family immediately.
TRIOS={4:(7,6,8),7:(9,10,7),8:(12,1,4)}
ADD={1:{10},9:{1,9},4:{10},6:{1},8:{12}}
REMOVE={1:{4},8:{9}}
def profiles():
    _,old,base=load_profile()
    trees={};masks={}
    for v,row in old.items():
        trees[v]=list(TRIOS.get(v,row[:3]))+row[3:]
        rights={i for i in range(1,15) if base[v]&(1<<i)}
        rights=(rights|set(trees[v][:4])|ADD.get(v,set()))-REMOVE.get(v,set())
        assert len(set(trees[v]))==5 and set(trees[v][:4])<=rights
        masks[v]=sum(1<<i for i in rights)
    return old,base,trees,masks
# The Abbey panel has exactly three independently positioned lines.
# Keep the role and distinguish equipment without a corresponding tree.
TEXT={
'fr':{
1:("Protège les alliés en première ligne.","Maîtrise l'épée, la lance et la hache.","Peut aussi équiper une masse."),
2:("Spécialiste des soins, le prêtre","combat à la lance, à la masse","ou à la baguette."),
4:("Mise sur la force et l'agilité.","Maîtrise griffes, bâton et éventail.","Peut aussi équiper une masse."),
5:("Doué pour flairer les trésors, le","voleur combat au poignard, à l'arc","ou au boomerang."),
6:("Encourage et soutient ses alliés.","Maîtrise éventail, fouet et boomerang.","Peut aussi équiper une épée."),
7:("Enchaîne les coups puissants.","Maîtrise hache, masse et griffes.","Peut aussi équiper un bâton."),
8:("Manie les forces élémentaires.","Maîtrise arc, épée et baguette.","Peut aussi équiper une lance."),
9:("Défend les plus faibles.","Maîtrise lance, masse et baguette.","Peut aussi équiper épée et hache."),
10:("Adepte des arts sacrés, le sage","manie la baguette, le poignard","et le fouet."),
12:("Proche de la nature, le ranger","manie le poignard, l'arc et","le boomerang.")},
'en':{
1:("Protects allies on the front line.","Trains with swords, spears and axes.","Can also equip hammers."),
2:("A master of healing magic, the priest","can fight with spears, hammers","and wands."),
4:("Relies on strength and agility.","Trains with claws, staves and fans.","Can also equip hammers."),
5:("With a keen nose for treasure, thieves","can fight with knives, bows and","boomerangs."),
6:("Inspires and supports the party.","Trains with fans, whips and boomerangs.","Can also equip swords."),
7:("Unleashes a flurry of powerful blows.","Trains with axes, hammers and claws.","Can also equip staves."),
8:("Harnesses the power of the Fource.","Trains with bows, swords and wands.","Can also equip spears."),
9:("Shields the weak from harm.","Trains with spears, hammers and wands.","Can also equip swords and axes."),
10:("A master of the sacred arts, the sage","can fight with wands, knives","and whips."),
12:("At one with nature, rangers wield","knives, bows and boomerangs","in battle.")}}
def encode(s):
    chars={"'":"<1>",",":"<,>","é":"<'e>","è":"<\x60e>","à":"<\x60a>","î":"<^i>","â":"<^a>","ê":"<^e>"}
    return ''.join(chars.get(c,c)for c in s).encode('ascii')
def labels(raw,lang):
    fields=est.nat(raw);assert len(fields)==36
    for v,lines in TEXT[lang].items():
        assert len(lines)==3
        for line,value in enumerate(lines):
            fields[str(3*(v-1)+line)]=encode(value).decode('ascii')
    keys=bytearray();strings=bytearray()
    for i in range(36):
        key=U(raw,4+8*i)
        keys+=pack32(key,len(strings))
        strings+=fields[str(key)].encode('ascii')+b'\0'
    out=pack32(len(strings)<<12|36)+keys+strings
    assert est.nat(out)==fields
    return out
def panel(gp):
    codec,content=est.archive(gp);assert codec==0 and len(content)==5
    start=struct.unpack_from('<H',gp,10)[0]*4
    prefix=bytearray(gp[:start]);body=bytearray();expected=[]
    for i,(name,raw) in enumerate(content):
        lang=name[-6:-4]
        a,b=struct.unpack_from('<II',prefix,28+12*i)
        if lang in TEXT:
            raw=labels(raw,lang)
            chunk=lz(raw)
        else:
            at=start+4*(a&0xffffff);chunk=gp[at:at+(b&0xffffff)]
        expected.append((name,raw))
        struct.pack_into('<II',prefix,28+12*i,(a&0xff000000)|len(body)//4,(b&0xff000000)|len(chunk))
        body.extend(pad(chunk))
    struct.pack_into('<I',prefix,16,len(body)//4)
    result=bytes(prefix+body)
    assert est.archive(result)==(0,expected)
    return result
def plan(source):
    assert sha(source)==V79 and sha(original())==ORIGINAL_SHA
    old,base,trees,masks=profiles()
    edits=[]
    with source.open('rb') as f:
        r=Reader(f)
        off,_,ram,size=struct.unpack_from('<4I',r.head,32)
        def change(a,b,c):
            assert 0<=a-ram<=size-len(c) and len(b)==len(c)
            pos=off+a-ram
            assert fetch(f,pos,len(b))==b
            if b!=c:edits.append((pos,len(b),c))
        for v in range(1,13):
            change(TREE+v*5,bytes(old[v]),bytes(trees[v]))
            change(EQUIP+(v-1)*2,struct.pack('<H',base[v]),struct.pack('<H',masks[v]))
        assert len(edits)==9
        ident=r.fs.idOf(DAJ);a,b=r.spans[ident]
        out=panel(r.getFileByName(DAJ))
        assert len(out)<=b-a,(len(out),b-a)
        edits.extend([(r.t+8*ident+4,4,pack32(a+len(out))),(a,b-a,out.ljust(b-a,b'\xff'))])
    return sorted(edits)
