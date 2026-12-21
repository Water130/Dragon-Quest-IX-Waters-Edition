# Historical Water’s Edition patch source. See README.md in this directory.
"""Orchestral auditions, using original scores and the CC0 VSCO 2 CE library.
Generate offline only. No ROM access, playback or changes to the game.
"""
from v57_stage import STAGE,worker
from pathlib import Path
import numpy as np
import json, hashlib, wave, base64, math
from exp_sound_audition import wav, RATE, FILL, LONG, blank, cut
OUT=STAGE/'audio-exp-orchestre'
LIB=OUT/'vsco'
REV='440300901dfe9275fd84e0b7763af1f8443ae62e'
SOURCES={"tr1":"SHTrumpet_stac_A#3_v3_rr1","tr2":"SHTrumpet_stac_D4_v3_rr1","tr3":"SHTrumpet_stac_F4_v2_rr2","trlong":"SHTrumpet_sus_D4_v3_rr1","horn":"MOHorn_stac_C3_v2_rr1","low":"tenortbn_stac_F2_v3_rr1","harp1":"KSHarp_G3_mf","harp2":"KSHarp_D4_mf","harp3":"KSHarp_A4_mf","harp4":"KSHarp_E5_mf","fl1":"LDFlute_stac_E4_v2_rr1","fl2":"LDFlute_stac_C5_v2_rr1","ob":"Oboe_Stacc_A#3_v2_rr1_Main","clar":"DCClar_stac_F3_v2_rr1_sum","glock":"glock_medium_C5","pizz":"VlnEns_Pizz_C4_v2_rr1","cello":"pizzT_D2_v2_RR1","strings":"VlnEns_Spic_G4_v2_rr1","cym":"cymbal-crash1_mp_rr1","tim":"Timpani3_Hit_v3_rr1","triangle":"Percussion/Triangle3-HitFM_v2_rr1_Sum.wav","snare":"drum3_marching/snare3_mp_1.wav","trhigh":"SHTrumpet_sus_F4_v3_rr1","horn2":"MOHorn_stac_D4_v2_rr1","vln":"VlnEns_Spic_C4_v2_rr1","fl3":"LDFlute_stac_A4_v3_rr1"}
def load_sample(path):
    with wave.open(str(path),'rb') as w:
        assert w.getframerate()==44100 and w.getnchannels()==2
        n=w.getsampwidth()
        data=w.readframes(44100*2)
    if n==3:
        b=np.frombuffer(data,dtype=np.uint8).reshape(-1,3).astype(np.int32)
        x=(b[:,0]+(b[:,1]<<8)+(b[:,2]<<16)); x=((x^8388608)-8388608)/8388608
    elif n==2:x=np.frombuffer(data,dtype='<i2')/32768.
    else:raise ValueError(n)
    return x.reshape(-1,2).mean(axis=1)

keys={'harp1':55.,'harp2':61.91,'harp3':68.91,'harp4':75.92,
      'tr1':69.96,'tr2':73.94,'tr3':77.,'trlong':74.045,'trhigh':76.92,
      'horn':60.,'horn2':74.,'low':53.,'ob':70.,'fl1':75.99,'fl2':84.04,'fl3':81.03,
      'clar':64.91,'cello':50.,'pizz':72.04,'strings':79.03,'vln':72.,'glock':84.12,
      'snare':60.,'triangle':60.,'cym':60.,'tim':49.4}
family={'h':['harp1','harp2','harp3','harp4'],'fl':['fl1','fl2','fl3'],
        't':['tr1','tr2','tr3'],'s':['vln','strings'],'br':['horn','horn2'],
        'T':['trlong','trhigh']}
samples={}
def prepare():
    doc=json.loads((LIB/'index.json').read_text())
    assert doc['commit']==REV
    for name in keys:
        src,=[f for f in doc['samples'] if SOURCES[name] in f]
        p=LIB/(name+'.wav')
        data=p.read_bytes()
        assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==doc['samples'][src]
        x=load_sample(p)
        energy=np.sqrt(np.mean(x[:len(x)//88*88].reshape(-1,88)**2,axis=1))
        onset=np.flatnonzero(energy>=.13*max(energy))[0]*88
        x=x[max(0,onset-176):]
        rms=np.max(np.sqrt(np.mean(x[:len(x)//1102*1102].reshape(-1,1102)**2,axis=1)))
        samples[name]=(x-x.mean())/rms
    assert len(samples)==len(keys)

def ease(x):return np.sin(np.clip(x,0.,1.)*np.pi/2)**2
def note(part,pitch,dur):
    if part=='pulse':
        t=np.arange(round(RATE*dur))/RATE
        p=2*np.pi*440*2**((pitch-69)/12)*t
        x=sum(np.sin(j*p)*math.sin(.31*math.pi*j)/j for j in range(1,11))
        return 1.52*x*ease(t/.002)*ease((dur-t)/.018)*np.exp(-2.2*t)
    name=min(family.get(part,[part]),key=lambda k:abs(keys[k]-pitch))
    raw=samples[name]
    speed=2**((pitch-keys[name])/12)
    # Windowed sinc resampling for the short instrument attacks.
    sr=44100*speed
    taps=np.arange(-52,53)
    fc=min(.92,.9*RATE/sr)
    filt=fc*np.sinc(fc*taps)*np.kaiser(len(taps),7.6)
    x=np.convolve(raw[:round(dur*sr)+128],filt/filt.sum(),'same')
    t=np.arange(round(dur*RATE))/RATE
    y=np.interp(t*sr,np.arange(x.size),x,right=0)
    rel=.045 if dur<.2 else (.098 if dur<.36 else .155)
    y*=ease(t/.0018)*ease((dur-t)/min(rel,dur*.46))
    return y

class Score:
    def __init__(self,length):
        self.x=blank(length)
    def n(self,part,at,m,d,a):
        v=note(part,m,d)*a
        j=round(at*RATE)
        l=min(len(v),len(self.x)-j)
        if l>0:self.x[j:j+l]+=v[:l]
    def arpeggio(self,part,notes,at,dt,d,a):
        for j,m in enumerate(notes):
            self.n(part,at+j*dt,m,d,a*[1,.81,.74,.85][j%4])
    def chord(self,at,d,bass,mid,top,v=1,festive=True):
        self.n('cello',at,bass,.33,.36*v)
        self.n('low',at+.003,bass+12,d,.31*v)
        self.n('br',at+.009,mid,d,.53*v)
        self.n('s',at+.002,top,d,.36*v)
        if festive:
            self.n('cym',at,58.,.49,.16*v)
            self.n('tim',at,bass+12 if bass<41 else bass,.41,.42*v)
            self.n('glock',at+.006,top+12,.37,.155*v)
    def finish(self,db,wet):
        # Sparse early reflections and a band-limited room tail.
        x=self.x
        n=round(.44*RATE)
        t=np.arange(n)/RATE
        ir=np.random.default_rng(1163).normal(size=n)*ease((t-.026)/.022)*np.exp(-t*14)
        ir=np.convolve(ir,[.12,.23,.3,.23,.12],'same')
        ir*=.26/np.linalg.norm(ir)
        for t0,a in [(.021,.116),(.036,-.104),(.047,.083),(.058,.075),(.083,-.065)]:
            ir[round(t0*RATE)]+=a
        n=2**math.ceil(math.log2(len(ir)+len(x)))
        x=x+wet*np.fft.irfft(np.fft.rfft(x,n)*np.fft.rfft(ir,n),n)[:len(x)]
        f=np.fft.rfftfreq(len(x),1/RATE)
        # Control shrill overtones and preserve body on small speakers.
        filt=(1-np.exp(-(f/80)**4))*(.82+.18*np.exp(-(f/3700)**2))*np.exp(-(f/12000)**10)
        x=np.fft.irfft(np.fft.rfft(x)*filt,n=len(x))
        x[:80]*=ease(np.arange(80)/80)
        x[-int(.054*RATE):]*=ease(np.arange(int(.054*RATE))[::-1]/(.054*RATE))
        def loud(y):
            z=np.abs(np.fft.rfft(y[:int(RATE*.415)]))
            a=np.fft.rfftfreq(int(RATE*.415),1/RATE)
            return np.linalg.norm(z*(.45+.55*np.minimum(a/710,1)))*2**.5/int(RATE*.415)
        scale=10**(db/20)
        x*=scale/loud(x)
        x=.84*np.tanh(x/.84)
        return x*min(.80/np.max(abs(x)),scale/loud(x))

def herald():
    b=Score(LONG); u=Score(1.09)
    # D major. Small turn above the dominant, then the trumpets answer.
    run=[57,64,69,73,76,78,79,81,83,81,79,76,73,76,79,81,83,85]
    for j,m in enumerate(run):
        t=j*.048
        b.n('h',t,m,.186,.72 if j%3==0 else .60)
        b.n('fl',t+.003,m if m>=73 else m+12,.082,.28)
        if j%2==0:b.n('glock',t+.004,m+12 if m<74 else m,.102,.107)
    for t,m,d,a in [(0,74,.101,.88),(.103,69,.079,.74),(.186,78,.148,.9),(.348,76,.101,.78),(.456,74,.385,1)]:
        u.n('T' if d>.20 else 't',t,m,d,a)
        u.n('br',t+.004,m-12,d+.026,.31)
        u.n('s',t+.002,m,d+.029,.22)
    for t,m,d,a in [(0,66,.130,.36),(.182,74,.151,.41),(.343,73,.105,.36),(.457,69,.38,.50)]:
        u.n('t' if m>=69 else 'br',t,m,d,a)
    u.chord(0,.15,38,57,74,.71,False)
    u.chord(.184,.135,38,69,78,.6,False)
    u.chord(.34,.107,45,64,73,.7,False)
    u.chord(.456,.38,38,66,74,1.08)
    u.n('T',.461,78,.325,.34)
    for t,a in [(0,.18),(.283,.091),(.325,.125),(.401,.104),(.455,.255)]:
        u.n('snare',t,60,.134,a)
    return b.finish(-22,.64),u.finish(-18.9,1.04)

def sky():
    b=Score(LONG); u=Score(.985)
    # Woodwind and glockenspiel exchanging an ornamental figure in G.
    b.arpeggio('h',[55,62,69,71,74,79,81,83,86,83,81,79,74,71,74,79,81,83],0,.049,.210,.89)
    b.arpeggio('pizz',[67,71,74,79,78,74,71,74,79],.012,.098,.127,.27)
    for j,m in enumerate([79,81,83,86,88,86,83,81,83]):
        b.n('glock',j*.098,m,.182,.157)
    for t,m,d in [(0,71,.077),(.074,74,.115),(.197,79,.126),(.318,78,.08),(.40,79,.321)]:
        u.n('fl',t,m+12 if m<73 else m,d+.014,.42)
        u.n('ob',t+.006,m-12 if m>74 else m,d+.024,.37)
        u.n('glock',t,m+12 if m<80 else m,.294,.215)
    for t,m in [(0,55),(.198,50),(.40,43)]:
        u.n('cello',t,m,.279,.45)
    u.arpeggio('h',[59,62,67,71,74,78,81,86],0,.058,.285,.44)
    u.n('clar',.398,71,.32,.49)
    u.n('br',.399,62,.32,.41)
    u.n('s',.402,79,.36,.33)
    u.n('triangle',.394,59,.37,.070)
    u.n('h',.403,55,.483,.55)
    u.n('glock',.408,86,.49,.15)
    return b.finish(-22,.51),u.finish(-19.1,1.14)

def guild():
    b=Score(LONG);u=Score(.73)
    # Old handheld pulse doubled by quick string attacks and a trumpet.
    for j,m in enumerate([60,64,67,72,76,74,77,76,79,84,81,79,76,72,74,76,79,84]):
        t=j*.048
        b.n('pulse',t,m,.052,.27)
        b.n('pizz',t,m,.095,.64)
        if not j%2:b.n('h',t,m-12,.12,.43)
    for t,m,d in [(0,67,.074),(.073,72,.084),(.157,76,.089),(.27,79,.244)]:
        u.n('pulse',t,m,d,.36)
        u.n('t',t+.001,m,d,.59)
        u.n('br',t,m-12,d+.01,.47)
        u.n('pizz',t,m,.137,.42)
    u.chord(0,.115,43,59,71,.80,False)
    u.chord(.27,.224,48,64,76,.88)
    u.n('t',.271,72,.233,.42)
    u.n('snare',.262,61,.19,.16)
    return b.finish(-22.2,.26),u.finish(-18.9,.60)
