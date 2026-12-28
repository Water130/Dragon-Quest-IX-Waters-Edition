from pathlib import Path
import re,struct,json
from formats import Reader,archive
def nat(b):
    h,=struct.unpack_from('<I',b)
    a=4+8*(h&4095)
    assert a+(h>>12)==len(b),(a,h>>12,len(b))
    return {i:b[a+k:b.index(0,a+k)].decode('ascii') for i,k in struct.iter_unpack('<II',b[4:a])}
def grp(path,n):
    with path.open('rb') as f:return dict(archive(Reader(f).getFileByName('data/'+n+'.gp2'))[1])
def res(path,n):
    return {k[-6:-4]:nat(d) for k,d in grp(path,n).items() if k.endswith('.nat')}
from formats import tagged,u32 as U
def tag_names(b):
 a=tagged(b)
 z=a['header'][1]
 return {k:b[z+v:b.index(0,z+v)].decode('ascii') for row in a['records'] if row['tag']==103 for k,v in [row['values']] if v!=0xffffffff}

import ndspy.lz10
from descriptions import lines,width,space
from spell_icons import checksum
from locale152 import *
def enc(s):
    for ch,tag in zip("äöüÄÖÜßàèìòùéáíóúñ¿¡"," <:a> <:o> <:u> <:A> <:O> <:U> <ss> <`a> <`e> <`i> <`o> <`u> <'e> <'a> <'i> <'o> <'u> <~n> <^?> <^!>".split()):
        s=s.replace(ch,tag)
    return s
def pad(b):return b+bytes(-len(b)%4)
def pack(t):
    idx=bytearray();txt=bytearray();seen={}
    for i,st in sorted(t.items(),key=lambda row:row[0]&65535):
        s=st.encode('ascii')+b'\0'
        if s not in seen:seen[s]=len(txt);txt+=s
        idx+=struct.pack('<II',i,seen[s])
    assert len(txt)<65536
    return struct.pack('<I',len(t)|(len(pad(txt))<<12))+idx+pad(txt)
def repack(g,updates):
    codec,c=archive(g)
    assert not codec
    start=4*struct.unpack_from('<H',g,10)[0]
    h=bytearray(g[:start]);data=bytearray()
    for i,(name,old) in enumerate(c):
        a,b=struct.unpack_from('<II',h,28+12*i);p=start+(a&0xffffff)*4
        part=g[p:p+(b&0xffffff)]
        if name in updates:
            s=updates[name]
            if U(g,16)&(1<<28):part=s
            elif part[0]&7:
                part=struct.pack('<I',8*len(s)+1)+ndspy.lz10.compress(s)[4:]
            else:part=struct.pack('<I',8*len(s))+s
        struct.pack_into('<II',h,28+12*i,a&0xff000000|len(data)//4,b&0xff000000|len(part))
        data+=pad(part)
    struct.pack_into('<I',h,16,U(g,16)&0xf0000000|len(data)//4)
    out=bytes(h+data)
    assert dict(archive(out)[1])==dict(c)|updates
    return out

def statline(i,term,l):
    j=LANG.index(l)
    atk,magic,mend,strg,agi,dex,cha,lv,hp,mp,dmg,hit,ch=WORDS[j].split('|')
    if i in LABEL:return enc(LABEL[i].split('|')[j])
    term=term.replace('M. Might',magic).replace('M. Mend',mend)
    for x,y in [('Strength',strg),('Str',strg),('Charm',cha),('Deftness',dex),('Deft',dex),('Agi',agi),('Lv',lv),('Atk',atk),('hits',hit),('chance',ch),('dmg',dmg),('Gives ','+'),('Heals about ','+'),('Heals ','+'),('HP',hp),('MP',mp)]:
        term=term.replace(x,y)
    return enc(term)
def sized(s):return max(map(width,s.split('\n')))
def helptext(t,e,l):
    j=LANG.index(l)
    for i,st in e.items():
        if i==165:
            t[i]=enc(THEFT[j])
            continue
        if '<PLTT=7>' not in st:continue
        hi=statline(i,st.split('<PLTT=7>')[1].split('<PLTT=15>')[0],l)
        if width(hi)>114:hi=hi.replace(' '+WORDS[j].split('|')[10]+' (',' (')
        assert width(hi)<=114,(i,hi,width(hi))
        old=t[i].split('<PLTT=7>')[0].strip().replace('[-]','').replace('\n',' ')
        if i==145 and l=='es':old='Golpea a todos los enemigos y recupera PV.'
        if i in OVERRIDE:old=enc(OVERRIDE[i].split('|')[j])
        if i>=946:old=enc(EXTRA[j][i-946])
        parsed=lines(old)
        if len(parsed)>3 or max(map(width,parsed))>115:raise ValueError((l,i,old,parsed))
        text='\n'.join(parsed)+'\n'*(4-len(parsed))
        t[i]=text+space(round((56-(width(hi)-1)/2)))+'<PLTT=7>'+hi+'<PLTT=15>'
    assert sum('<PLTT=7>' in s for s in t.values())==144
def tables(r,l):
    j=LANG.index(l)
    def group(n):return r.getFileByName('data/'+n+'.gp2')
    def mem(n,k):return dict(archive(group(n))[1])[n.split('/')[-1]+'_'+k+'.nat']
    for n in ('prm/actexp','prm/actmsg','bin/menu/str_tm','bin/menu/str_dam','bin/menu/str_daj'):
        t=nat(mem(n,l));e=nat(mem(n,'en'))
        if n=='prm/actexp':
            helptext(t,e,l)
        elif n=='prm/actmsg':
            def titles(lang):
                d=mem('prm/itemdt',lang);p=len(d)-U(d,8)
                return {U(d,36+32*k)&65535:d[p+U(d,16+32*k):d.index(0,p+U(d,16+32*k))].decode('ascii') for k in range(U(d)&4095) if U(d,16+32*k)!=0xffffffff}
            en=titles('en');dst=titles(l)
            ids=[next(k for k,v in en.items() if v==e[num][len('Double steal! '):].split(' + <SGL_I_NAME>')[0]) for num in range(624,745)]
            steal,counter,heal=COMBAT[j].split('|')
            if l=='de':steal='Doppelraub!'
            # Spanish LOOT adds 123 records to an almost full 64 KiB bank.
            # Name the recipient directly after "de", preserving the combat variables.
            if l=='es':
                phrase=' de<IF_TARGET_PR> <TARGET><ELSE_TARGET_NOT_PR><IF_TARGET_M>l <TARGET><IF_TARGET_F> <DEF_ART_TARGET><IF_TARGET_N>l <TARGET><ENDIF_TARGET_MFN><ENDIF_TARGET_PR>'
                t={i:s.replace(phrase,' de <Cap><TARGET>') for i,s in t.items()}
            assert len(ids)==121
            for k,idx in enumerate(ids):t[624+k]=enc(steal)+' '+dst[idx]+' + <SGL_I_NAME>.'
            t[623]=enc(steal+' '+COMMON[j])+' + <SGL_I_NAME>.'
            t[900]=enc(counter);t[904]=enc(heal)
        elif n.endswith('str_tm'):
            if l=='it':t[4004]='Imposta gesti'
            t.update(zip([4007,4008,4026,4027,4700,4701,4702,4703],map(enc,FIELD[j].split('|'))))
        elif n.endswith('str_dam'):
            head=t[67].split('//')[1]
            for i,txt in zip((9,11,68,69,70,71,72),JOBS[j].split('|')):
                t[i]=('' if i==72 else '//'+head+'// ')+enc(txt)
        else:
            for n0,row in enumerate(VOC[j]):
                a,b,c=row.split('|')
                t[n0*3]=enc(a);t[n0*3+1]=enc(b)
                t[n0*3+2]='\n'+enc(FAV[j]+c)+'\n'+enc(BONUS[j][n0 in [2,9]])
                assert max(width(t[n0*3]),width(t[n0*3+1]),sized(t[n0*3+2]))<=224
        out=pack(t)
        assert nat(out)==t and len(out)<65536,(n,len(out))
        yield 'data/'+n+'.gp2',repack(group(n),{n.split('/')[-1]+'_'+l+'.nat':out})
    n='prm/actdt_b'
    d=bytearray(mem(n,l))
    num=U(d)&4095;start=4+60*num
    for x in range(4,start,60):
        ident=U(d,x+4)&4095
        if 946<=ident<=955:
            s=enc(SPELL[j][ident-946]).encode()
            struct.pack_into('<I',d,x,len(d)-start)
            d.extend(s+b'\0')
    d=pad(d);struct.pack_into('<I',d,0,num|((len(d)-start)<<12))
    yield 'data/'+n+'.gp2',repack(group(n),{'actdt_b_'+l+'.nat':bytes(d)})


LABEL_AT={53:0x27b74ed,54:0x27b752c,57:0x27b7622,59:0x27b7660,60:0x27b76b9,64:0x27b77f8,66:0x27b7865,67:0x27b87f0,68:0x27b8801,70:0x27b8832,72:0x27b8856,77:0x27b88b8,79:0x27b88ef,143:0x27ba4c3,154:0x27ba596,157:0x27ba5de,196:0x27c1bcc,200:0x27c1c54,202:0x27c1cf5,204:0x27c1d45,228:0x27c2f87,229:0x27c2f8f,230:0x27c2f98,231:0x27c2fa0,234:0x27c2fb5,238:0x27c2ffd,239:0x27c3010,251:0x27c6953,252:0x27c6960,253:0x27c6989,254:0x27c6990,255:0x27c699e,256:0x27c69ac,257:0x27c69bb,259:0x27c69d2,263:0x27c6a2a,266:0x27c6a51}
def put(buf,i,size,data):
    if isinstance(data,str):data=enc(data).encode('ascii')+b'\0'
    assert 0<=i<=i+size<=len(buf) and len(data)<=size,(hex(i),size,data)
    buf[i:i+size]=data.ljust(size,b'\0')
def block(b,base,lo,hi,old,new):
    p=b.index(old.encode()+b'\0',lo-base,hi-base)
    put(b,p,len(old)+1,new)
def cstr(d,p):return d[p:d.index(0,p)].decode('ascii')
def col(lines):return b''.join(enc(s).encode('ascii')+b'\0' for s in lines)
def engine(r,s,l):
    j=LANG.index(l)
    def sta(lang):return tag_names(dict(archive(r.getFileByName('data/bin/menu/str_sta.gp2'))[1])['str_sta_'+lang+'.bin'])
    names=sta(l)
    base=0x27b0000
    # Extra names use the tail between the Q32 loader and the next module.
    used={}
    ptr=0x2e80
    assert not any(s[ptr:0x3000])
    def at(a,t):
        nonlocal ptr
        i=a-base;src=cstr(s,i)
        v=enc(t).encode('ascii')+b'\0'
        if len(v)<=len(src)+1:
            put(s,i,len(src)+1,v)
            return
        loc=struct.pack('<I',a)
        refs=[m.start() for m in re.finditer(re.escape(loc),s) if m.start()%4==0]
        assert refs and used.get(v,ptr)+len(v)<=0x3000,(hex(a),src,t,refs,hex(ptr))
        if v not in used:
            used[v]=ptr
            put(s,ptr,len(v),v)
            ptr+=len(v)
        for k in refs:struct.pack_into('<I',s,k,base+used[v])
    for k,a in LABEL_AT.items():
        t=NATIVE[k].split('|')[j];at(a,t)
        if k in (77,79):at([0x27ba508,0x27ba541][k==79],t)
        if k==143:at(0x27c2f69,t)
    trees=TREES[j].split('|')[:14]+[names[k] for k in range(32,44)]
    for name,val in zip('Sword|Spear|Knife|Wand|Whip|Staff|Claw|Fan|Axe|Hammer|Boomerang|Bow|Shield|Fisticuffs|Courage|Faith|Spellcraft|Focus|Acquisitiveness|Litheness|Guts|Force|Virtue|Enlightenment|Je Ne Sais Quoi|Ruggedness'.split('|'),trees):
        addr=s.index(name.encode()+b'\0',0x7328,0x74d9)
        at(base+addr,val)
    jobs=SHORT[j].split('|')
    for k,v in enumerate(['Warrior','Priest','Mage','Martial Artist','Thief','Minstrel','Gladiator','Armamentalist','Paladin','Sage','Luminary','Ranger'],5):
        for start in [0xa414,0x12eb0]:
            p=s.index(v.encode()+b'\0',start,start+0xe0)
            at(base+p,names[k] if start==0xa414 or width(names[k])<=42 else jobs[k-4])
    block(s,base,0x27bab00,0x27bab60,'You cannot raise this skill any further\nat this vocation<1>s current level.',CAP[j])
    at(0x27c301b,LEVEL[j])
    at(0x27c303d,['St. ','Lv. ','Nv. '][j])
    p=M_TIPS[j].split('|')
    tips=[]
    for n,opt in enumerate(['0 0.5x 1x 2x 3x','0 0.5x 1x 2x 3x','0 0.5x 1x 2x 100<%>','0 1 2 4 8','1x 1.5x 2x 2.5x 3x','1x 1.5x 2x 2.5x 3x']):
        tips.extend(p[n]+'<:> '+x for x in opt.split())
    tips+=p[6:16]+[p[16]+' '+str(n)+' s.'for n in (1,2,3)]+p[17:]
    assert len(tips)==49
    pos=0x1f754
    for _ in tips:pos=s.index(0,pos)+1
    assert pos==0x1fd5a or 0x1fd50<pos<0x1fd70
    put(s,0x1f754,pos-0x1f754,col(tips))
    for srcs,targets in [(FX_KEYS,FX[j]),(FX_SHORT,ABBR[j])]:
        for old,new in zip(srcs.split('|'),targets.split('|'),strict=True):
            i=s.find(old.encode()+b'\0',0x27902,0x27e70)
            assert i!=-1,old
            at(base+i,new)
    # The compiler shared these three short labels with the suffix of
    # a longer one. Each needs its own terminator after translation.
    for ref,old,translations in [(0x166ec,0x169b2,('Aussehen','Aspetto','Aspecto')),
                                 (0x276d8,0x27a6d,('Regen.','Rig.','Regen.')),
                                 (0x27728,0x279e9,('Mut','Furia','Furia'))]:
        assert U(s,ref)==base+old
        val=translations[j].encode('ascii')+b'\0'
        assert ptr+len(val)<=0x3000
        put(s,ptr,len(val),val)
        struct.pack_into('<I',s,ref,base+ptr)
        ptr+=len(val)
    return ptr

def icon_map(r,q,l):
    at=0x11200
    keys=list(struct.unpack_from('<275I',q,at))
    assert keys==sorted(set(keys))
    lookup=dict(zip(keys,q[at+4*275:at+5*275]))
    localized={}
    def add(src,dst):
        h=checksum(src)
        if h in lookup and dst:
            t=checksum(dst)
            assert t not in localized or localized[t]==lookup[h],(src,dst)
            localized[t]=lookup[h]
    def group(n):return dict(archive(r.getFileByName('data/'+n+'.gp2'))[1])
    for n in ('str_sta','sta_skl'):
        tables=group('bin/menu/'+n)
        en,loc=[tag_names(tables[n+'_'+x+'.bin']) for x in ('en',l)]
        for k,t in en.items():
            if n=='sta_skl' or 63<=k<128:add(t,loc.get(k))
    for n in ('actdt_a','actdt_b'):
        files=group('prm/'+n)
        def values(d):
            count=U(d)&4095
            return {U(d,i+4)&4095:cstr(d,4+60*count+U(d,i)) for i in range(4,4+60*count,60) if U(d,i)!=0xffffffff}
        en,loc=[values(files[n+'_'+x+'.nat']) for x in ('en',l)]
        for k,t in en.items():
            if k in loc:add(t,enc(SPELL[LANG.index(l)][k-946]) if 946<=k<=955 else loc[k])
    assert set(lookup.values())==set(localized.values())
    assert len(localized)<=275
    for key in keys:
        if len(localized)<275:localized.setdefault(key,lookup[key])
    order=sorted(localized)
    q[at:at+1375]=struct.pack('<275I',*order)+bytes(localized[h] for h in order)

def ovdata(r,f,i):
 f.seek(struct.unpack_from('<I',r.head,0x50)[0]+i*32)
 _,base,sz,_,_,_,fid,attr=struct.unpack('<8I',f.read(32));start,stop=r.spans[fid]
 assert not attr & 0x1000000
 f.seek(start)
 return base,f.read(stop-start),start


def report(b,base,l):
    j=LANG.index(l)
    rep,vis,inn=REPORT[j].split('|')
    lo,hi=(0x278855a,0x2788600) if base==0x2780000 else (0x218373c,0x21837e1)
    for head,x,y in [('<PLTT=13>','Reputation',rep),(r'/6\n','Visits ',(vis if len(vis)<=6 else vis[:3]+'.')+' '),((']' if base==0x2780000 else '')+r'\n<PLTT=15>','Inn rank ',inn+' ')]:
        block(b,base,lo,hi,head+x,head+y)
def overlay(b,base,l,i):
    j=LANG.index(l)
    if i==6:
        cont,unique,stock,ing,on=[
            ('Weiter?','Neu','Lager','Zutat ',' getragen von '),
            ('Continuare?','Unico','Disp.','Ingred. ',' in uso da '),
            ('¿Continuar?','Nuevo','Bolsa','Ingred. ',' en uso por ')][j]
        for x,y in [(r'.\nDo you wish to continue?',r'.\n'+cont),('<PLTT=13>Unique<PLTT=15>','<PLTT=13>'+unique+'<PLTT=15>'),('Ingredient ',ing),(' is currently equipped on ',on)]+[(s+'Stock:',s+stock+':') for s in ('  <PLTT=5>','  <PLTT=3>','  ')]:
            block(b,base,0x2162984,0x2162ae0,x,y)
        return
    report(b,base,l)
    start,stop=0x2183fd4-base,0x218417e-base
    labels=b[start:stop].rstrip(b'\0').decode().split('\0')
    keys='Modifiers|Confirm|Rewards|Speed|Battle|EXP|None|Gold|Item Drops (%)|Always|Item Drops (#)|Battle Speed|Walking Speed|Message Speed|Normal|Fast|Instant|Difficulty|Auto|Original|Hard|Encounters|Normal|No Chase|Off|Effect Icons|Static|Icon Turns|Each Card|Together|Effect Scrolling|Off|Slow|Normal|Fast'
    translate=dict(zip(keys.split('|'),M_LABELS[j].split('|'),strict=True))
    assert set(translate)=={s for s in labels if not s[0].isdigit()}
    put(b,start,stop-start,col([translate.get(s,s.replace(' sec.',' s')) for s in labels]))
    block(b,base,0x21841bc,0x2184200,'Allows you to change settings such as EXP, speed and difficulty.',M_HELP[j])
    assert cstr(b,0x2176bf5-base)=='Guardian'
    for k,s in enumerate(SHORT[j].replace('Schwertm.','Schwert.').split('|')):
        a=0x2176bf5+16*k
        assert width(enc(s))<=39 and len(enc(s))<15
        put(b,a-base,16,s)
        for t in (0,26):
            for start,addr in [(0x21773c0,a),(0x21774c0,a+15)]:
                p=start-base+4*(t+k)
                assert 0x2177400<U(b,p)<0x2178000
                struct.pack_into('<I',b,p,addr)
    for addr,old,choices in ((0x2176a9f,'HP',('LP','PV','PV')),(0x2176aab,'MP',('MP','PM','PM')),(0x2176b55,'Lv.',('St.','Lv.','Nv.'))):
        p=addr-base
        assert b[p:p+len(old)]==old.encode()
        put(b,p,len(old),choices[j].encode())
    for old,new in zip('Atk. Def. Agi.'.split(),['Ang. Abw. Ges.','Att. Dif. Agi.','Atq. Def. Agi.'][j].split()):
        pos=b.index(old.encode(),0x2176b27-base,0x2176b70-base)
        put(b,pos,len(old),new.encode())


def battle(r,l):
    import battle_cards as bc
    import copy
    labels,wide=copy.deepcopy(bc.LABELS[1]),bc.LEVEL_WIDE[1]
    try:
        if l in ('it','es'):
            for k in ('HP','MP'):bc.LABELS[1][k]=bc.LABELS[2][k]
        else:
            bc.LABELS[1]['HP']=tuple(('#....' if k<5 else '####.')+s[5:] for k,s in enumerate(labels['HP']))
        # Fit Nv or St on one tile. A one-column sliver deduplicated
        # against a tile overwritten by battle digits on the second card.
        level={'de':('.###..#.','#....###','.##...#.','...#..#.','...#..#.','###....#'),
               'it':tuple(s[3:] for s in labels['level']),
               'es':('#..#','#..#','##.#.#.#','#.##.#.#','#..#.#.#','#..#..#')}[l]
        bc.LABELS[1]['level']=bc.LEVEL_WIDE[1]=level
        pap=bc._parchment(r.getFileByName('data/ani/bg_btl3.pac'))
        for party in range(1,7):
            name='water/btl%d_en.bin'%party
            b=bytearray(r.getFileByName(name))
            numbers,rows,pal,tile,tab=[a-bc.BASE for a in bc._art(b)]
            colours=list(struct.unpack_from('<128H',b,pal));sz=max(0,party-4)
            maps,art=bc._encode(bc._pictures(party,sz,1),colours,pap)
            if not sz:art+=bc._line_tiles(colours)+bc._level_tiles(colours,1)
            n,m,t=bc._pack(maps,art,colours)
            end=pal+260+36*U(b,pal+256)
            assert len(n)==rows-numbers and len(m)<=pal-rows and len(t)<=end-pal,(l,party,len(m),pal-rows,len(t),end-pal)
            put(b,numbers,rows-numbers,n);put(b,rows,pal-rows,m);put(b,pal,end-pal,t)
            yield name,b
    finally:
        bc.LABELS[1]=labels;bc.LEVEL_WIDE[1]=wide

def battle_journal(f,r):
    """The victory sequence has its own quest vector access and scratch list.
    Use the same live rows as the journal. Keep the 64 KiB save format.
    """
    base,body,start=ovdata(r,f,23)
    ov=bytearray(body)
    def replace(at,old,new):
        i=at-base
        assert U(ov,i)==old,hex(at)
        struct.pack_into('<I',ov,i,new)
    def arm(at,old,new):
        p=U(r.head,32)+at-0x2000000
        f.seek(p);assert f.read(len(old))==old,hex(at)
        f.seek(p);f.write(new)
    # Space inside the old insertion/removal block cleared by journal151.
    # Each leaf returns the vector in exactly the requested register.
    # The caller already preserves lr and makes other calls in these states.
    code=bytearray()
    dest={}
    for reg in (1,3,4,7):
        dest[reg]=0x02096500+len(code)
        code+=struct.pack('<2I',0xe59f0000|(reg<<12)|(24-len(code)),0xe12fff1e)
    code+=struct.pack('<I',0x027b2500)
    arm(0x02096500,bytes(len(code)),code)
    for at,reg in [(0x21f30cc,3),(0x21f3234,1),(0x21f3380,4),(0x21f34d4,4),(0x21f360c,7)]:
        replace(at,0xe2870004|(reg<<12),0xeb000000|(((dest[reg]-at-8)//4)&0xffffff))
    # Scratch object = list head, 32 halfword IDs, count, padding.
    replace(0x21f3120,0xe3a01018,0xe3a01048)
    replace(0x21f326c,0xe1d871f4,0xe1d874f4)
    replace(0x21f3278,0xe1c841b4,0xe1c844b4)
    for at,old,new in [(0x20d7864,0xe1c011b4,0xe1c014b4),
                       (0x20d7874,0xe3a02010,0xe3a02040),
                       (0x20d78a8,0x01d001f4,0x01d004f4)]:
        arm(at,struct.pack('<I',old),struct.pack('<I',new))
    f.seek(start);f.write(ov)

def apply(path,l):
    """Apply to a fresh, verified build 151 image. The original language selector
    still controls the base game, so set firmware to match the chosen profile."""
    import ndspy._common
    if l not in (*LANG,'en','fr'):raise ValueError(l)
    with Path(path).open('r+b') as f:
        r=Reader(f)
        battle_journal(f,r)
        if l in ('en','fr'):return
        head=bytearray(r.head)
        assert f.seek(0,2)==U(head,128)+136
        f.seek(U(head,128));suffix=f.read(136)
        f.seek(0x107600);s=bytearray(f.read(0x28000))
        assert cstr(s,0x74ed).startswith('You would exceed')
        engine(r,s,l)
        edits={0x107600:s}
        for i in [2,6]:
            base,c,start=ovdata(r,f,i)
            b=bytearray(c);overlay(b,base,l,i)
            assert len(c)==len(b)
            edits[start]=b
        q=bytearray(r.getFileByName('water/qmark.bin'))
        icon_map(r,q,l)
        report(q,0x2780000,l)
        for k,t in enumerate(GUEST[LANG.index(l)].split('|')):
            a=0x645c+k*42
            assert not any(q[q.index(0,a):a+42])
            put(q,a,42,t)
        next_at=U(head,128)
        for name,data in [('water/qmark.bin',q),*battle(r,l),*tables(r,l)]:
            fid=r.fs.idOf(name)
            a,b=r.spans[fid]
            if name.startswith('water/'):assert b-a==len(data)
            if b-a<len(data):
                a=next_at;next_at=(a+len(data)+511)&~511
            edits[a]=data
            edits[U(head,72)+8*fid]=struct.pack('<II',a,a+len(data))
        struct.pack_into('<I',head,128,next_at)
        struct.pack_into('<H',head,0x15e,ndspy._common.crc16(head[:0x15e]))
        edits[0]=head
        edits[next_at]=suffix
        end=0
        for a,data in sorted(edits.items()):
            assert a>=end
            f.seek(a);f.write(data);end=a+len(data)
        f.flush()
        for a,data in edits.items():
            f.seek(a);assert f.read(len(data))==data
