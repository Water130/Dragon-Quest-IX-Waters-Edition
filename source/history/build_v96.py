# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v96. Interleave the two learned lines without moving their saved IDs."""
from build_v95 import *
from build_v61 import parts
from build_v79 import LEARN
from inspect_rom import tagged
import extract_skill_text as est
import party6_endgame_balance as eb

V95='d4842ca158dbf2248a2edc630fcaa6dbadf1ada82b8fa4651a71834e1a7766a3'
OUT=safe_dir(STAGE/'v96')
QA=safe_dir(STAGE/'qa'/'v96')
CANDIDATE=OUT/TARGET.name
MANIFEST=OUT/'candidate.json'
REPORT=ROOT/'build/party6/v96_release'
PREV=ROOT/'build/rollback/Dragon Quest IX - Water Mod v95.nds'
PRIOR=ROOT/'build/party6/v95_release/manifest.json'
SOURCES=['build_v96.py','build_v95.py','build_v79.py','party6_endgame_balance.py']
# Vocation, learned bit, old level, new level, action.
PROGRESSION=[[10,8,2,2,13],[2,61,8,8,946],[10,9,8,15,14],[2,62,30,30,947],
             [10,10,43,43,15],[2,65,56,55,948],[10,11,61,70,781]]
CHANGES={(job,bit):(old,new)for job,bit,old,new,aid in PROGRESSION}
# Per-target central values before weapon/element modifiers. Keep the RNG widths.
# MP, lower threshold, 999 cap, base damage, peak damage.
PROFILES={13:[3,62,999,24,139],946:[5,40,999,42,180],14:[7,95,999,70,245],
          947:[14,110,999,95,340],15:[20,160,999,150,580],
          948:[32,205,999,195,640],781:[34,205,999,285,880]}
GROUPS96={k:v[:]for k,v in GROUPS95.items()}
assert GROUPS96['attack'][11:18]==[8,9,10,11,61,62,65]
GROUPS96['attack'][11:18]=[row[1] for row in PROGRESSION]
ORDER96=bytes(sum(GROUPS96.values(),[]))
assert sorted(ORDER96)==list(range(72))
def edits(source):
    assert sha(source)==V95 and sha(original())==ORIGINAL_SHA
    assert read(PRIOR)['installed'] and read(PRIOR)['sha256']==V95
    off,arm,img,_=parts(source)
    result=[]
    with source.open('rb') as f:
        r=Reader(f)
        def put(pos,prev,new):
            assert fetch(f,pos,len(prev))==prev and len(prev)==len(new)>0,(hex(pos),prev.hex())
            if prev!=new:result.append((pos,len(new),new))
        def address(a):
            section,=[s for s in img.sections if s.ramAddress<=a<s.ramAddress+len(s.data)]
            assert arm.count(section.data)==1
            return off+arm.index(section.data)+a-section.ramAddress
        def file(key):
            pos,end=r.spans[r.fs.idOf(key)]
            return pos,fetch(f,pos,end-pos)
        put(address(ORDER_PTR),ORDER95,ORDER96)
        # Native level-up logic and resident secondary refresh use different tables.
        start,raw=file('data/prm/spelltable.bin')
        pos,block=resident(f,r)
        j=0;found=set()
        for row in tagged(raw)['records']:
            if row['tag']!=103:continue
            v,bit,lv=row['values']
            if not 1<=v<=12:continue
            old=bytes((v,bit,lv))
            assert block[LEARN-BASE+j:LEARN-BASE+j+3]==old
            if (v,bit) in CHANGES:
                before,after=CHANGES[v,bit]
                assert lv==before and (v,bit) not in found
                found.add((v,bit))
                put(start+row['offset']+12,pack32(lv),pack32(after))
                put(pos+LEARN-BASE+j+2,bytes([lv]),bytes([after]))
            j+=3
        assert found==set(CHANGES) and block[LEARN-BASE+j]==0
        # The existing Zap actions have the standard spell/might flag 0x7411.
        # Send just these three to the built-in magic formula. The extra selector
        # still handles Emerald Gale, the meteors and wind with the old inputs.
        pc=0x23d5c94
        put(address(pc),asm('bls 0x23d5ca8',pc),asm('bls 0x23d4904',pc))
        # The endgame override applies only to player Kazam and Kazammle.
        for aid in (15,781):
            index,=[i for i,row in enumerate(eb.ROWS) if row[0]==aid]
            a=address(eb.TABLE+20*index)
            ident,*data=struct.unpack('<H6B6H',fetch(f,a,20))
            assert ident==aid and data[:6]==[0,0,0,1,0,0]
            assert data[6:10]==list(eb.BY_ID[aid][2:6])
            put(a+8,struct.pack('<4H',*data[6:10]),struct.pack('<4H',*PROFILES[aid][1:]))
        # In-place NAT data. Do not edit the native monster curves for 15/781.
        start,gp=file('data/prm/actdt_b.gp2')
        members=dict(est.archive(gp)[1])
        ids={13:5,14:6,15:7,781:116,946:132,947:133,948:134}
        for lang in ('fr','en','de','es','it'):
            raw=members['actdt_b_'+lang+'.nat'];assert gp.count(raw)==1
            origin=start+gp.index(raw);seen=set()
            for i in range(U(raw,0)&4095):
                o=4+60*i
                w=struct.unpack_from('<15I',raw,o)
                aid=w[1]&4095
                if aid not in ids:continue
                assert w[2]>>14&255==ids[aid] and aid not in seen
                seen.add(aid)
                if aid in (15,781):continue
                assert w[4]==0x7411
                mp,lo,hi,base,peak=PROFILES[aid]
                put(origin+o+4,raw[o+4:o+9],pack32(aid|(lo<<12)|(hi<<22))+bytes([mp]))
            assert seen==set(ids)
        raw=members['actdamage_b.nat'];assert gp.count(raw)==1
        for aid in (14,946,947,948):
            slot,=[i for i in range(U(raw,0)&4095) if raw[4+i*8]==ids[aid]]
            o=8+slot*8
            base,peak=PROFILES[aid][3:]
            # Preserve the non-player base for the stock Zam family.
            lower=(U(raw,o)&1023) if aid==14 else base
            put(start+gp.index(raw)+o,raw[o:o+4],pack32(lower|(base<<10)|(peak<<20)))
        start,gp=file('data/prm/actexp.gp2')
        members=dict(est.archive(gp)[1])
        for lang,magic in [('fr','PMag'),('en','MMig')]:
            raw=members['actexp_'+lang+'.nat'];assert gp.count(raw)==1
            helptext=est.nat(raw)
            for aid in PROFILES:
                old=helptext[str(aid)]
                assert old.count('<PLTT=7>')==1 and old.endswith('<PLTT=15>')
                lo,hi=PROFILES[aid][3:]
                new=old.split('<PLTT=7>')[0]+f'<PLTT=7>{magic} {lo}-{hi}<PLTT=15>'
                # In the English battle help these two ranges otherwise wrap at the hyphen.
                if lang=='en' and aid in (946,781):
                    assert new.count(' <PLTT=7>')==1
                    new=new.replace(' <PLTT=7>','\n<PLTT=7>')
                if old==new:continue
                s=old.encode()+bytes(1)
                assert raw.count(s)==1 and len(new.encode())<len(s)
                put(start+gp.index(raw)+raw.index(s),s,new.encode().ljust(len(s),b'\0'))
    return sorted(result)
