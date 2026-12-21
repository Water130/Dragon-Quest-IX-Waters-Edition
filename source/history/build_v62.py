# Historical Water’s Edition patch source. See README.md in this directory.
"""v62. Replace three NitroFS resources, streaming and checking every unchanged span."""
from v57_stage import STAGE,worker,stats
from build_loot_rates import ROOT,SOURCE
from install_party6 import sha,read,write
from party6_sparkle import markers,icon
from party6_guild_audio import sound
import struct,hashlib,os
import ndspy.fnt,ndspy._common
V61='e39b0200bfc178782eb9d2e90ea027884ceca1c84d862fd6dbd352ef3e983605'
out=STAGE/'v62'
CANDIDATE=out/'Dragon Quest IX - Water Mod v62.nds'
SOUND='data/sound/se_btl.sdat'
ICON='data/bin/icon.nsarc'
MARK='water/qmark.bin'
U=lambda b,i:struct.unpack_from('<I',b,i)[0]
def fetch(f,offset,n):
    f.seek(offset)
    data=f.read(n)
    assert len(data)==n
    return data
def locations(f):
    head=fetch(f,0,0x1004)
    s,l,t,n=struct.unpack_from('<4I',head,0x40)
    fs=ndspy.fnt.load(fetch(f,s,l))
    fat=fetch(f,t,n)
    spans=list(struct.iter_unpack('<II',fat))
    return head,t,fat,spans,{k:fs.idOf(k) for k in [SOUND,ICON,MARK]}
def resource(f,loc,key):
    s,e=loc[3][loc[4][key]]
    return fetch(f,s,e-s)
def prepare():
    with SOURCE.open('rb') as f:
        loc=locations(f)
        head,t,fat,spans,ids=loc
        start,finish=spans[ids[SOUND]]
        tail=min(s for s,e in spans if s>=finish)
        assert tail%512==0 and tail>=finish and fetch(f,finish,tail-finish)==b'\xff'*(tail-finish)
        assert ndspy._common.crc16(head[:0x15e])==struct.unpack_from('<H',head,0x15e)[0]
        snd,report=sound(resource(f,loc,SOUND),out)
        ico=icon(resource(f,loc,ICON))
        mark=markers(resource(f,loc,MARK))
        delta=((start+len(snd)+511)&~511)-tail
        assert 0<delta<16384
        a,b=spans[ids[ICON]]
        assert b-a<len(ico)<=min(s for s,e in spans if s>=b)-a
        assert fetch(f,b,a+len(ico)-b)==b'\xff'*(a+len(ico)-b)
        c,d=spans[ids[MARK]]
        assert d-c==len(mark)
        table=bytearray(fat)
        for i,(lo,hi) in enumerate(spans):
            assert lo>=tail or hi<=tail
            if i==ids[SOUND]:hi=lo+len(snd)
            if i==ids[ICON]:hi=lo+len(ico)
            if lo>=tail:lo+=delta;hi+=delta
            struct.pack_into('<II',table,i*8,lo,hi)
        newhead=bytearray(head)
        assert U(head,0x80)==U(head,0x1000)==d
        for offset in (0x80,0x1000):struct.pack_into('<I',newhead,offset,d+delta)
        struct.pack_into('<H',newhead,0x15e,ndspy._common.crc16(newhead[:0x15e]))
        assert d+delta<2**(17+head[0x14])
        return [(0,len(head),newhead),(t,t+len(fat),table),(start,tail,snd.ljust(tail-start+delta,b'\xff')),
                (a,a+len(ico),ico),(c,d,mark)],{SOUND:snd,ICON:ico,MARK:mark},report,delta
def stream(patches,dest=None):
    h=hashlib.sha256()
    def emit(b):
        h.update(b)
        if dest:dest.write(b)
    with SOURCE.open('rb') as f:
        for start,end,buf in patches:
            assert f.tell()<=start
            while f.tell()<start:
                b=f.read(min(1<<20,start-f.tell()))
                assert b
                emit(b)
            f.seek(end)
            emit(buf)
        while b:=f.read(1<<20):emit(b)
    return h.hexdigest()
def main():
    before=stats()
    assert sha(SOURCE)==V61 and min(before[:2])>5*1024**3+SOURCE.stat().st_size*2+(32<<20)
    worker.check()
    out.mkdir(exist_ok=True)
    if CANDIDATE.exists():
        prev=read(out/'manifest.json')
        assert not prev['installed'] and prev['base_sha256']==V61 and sha(CANDIDATE)==prev['candidate_sha256']
    patches,resources,report,delta=prepare()
    tmp=out/'candidate.partial'
    assert not tmp.exists()
    try:
        with tmp.open('xb') as f:h=stream(patches,f)
        assert sha(tmp)==h==stream(patches) and sha(SOURCE)==V61
        assert tmp.stat().st_size==SOURCE.stat().st_size+delta
        with tmp.open('rb') as f:
            loc=locations(f)
            for name,data in resources.items():assert resource(f,loc,name)==data
        os.replace(tmp,CANDIDATE)
    finally:
        if tmp.exists():tmp.unlink()
    m=dict(version=62,installed=False,base_sha256=V61,candidate_sha256=h,delta=delta,
           bytes=CANDIDATE.stat().st_size,audio=report,resources=[before,stats()],
           assets={name:hashlib.sha256(data).hexdigest() for name,data in resources.items()},
           source_files={x+'.py':sha(ROOT/'tools'/(x+'.py')) for x in
             ('build_v62','party6_sparkle','party6_guild_audio','exp_orchestral_audition','exp_sound_audition')})
    write(out/'manifest.json',m)
    print(h,delta,report)
