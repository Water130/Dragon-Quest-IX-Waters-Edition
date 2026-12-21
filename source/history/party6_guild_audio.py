# Historical Water’s Edition patch source. See README.md in this directory.
"""Two original Guild cues in the existing battle UI slots. Mono Nintendo DS ADPCM."""
from v57_stage import STAGE
import hashlib,struct
import numpy as np
from build_mod import ROOT
import ndspy.soundArchive as sa
from ndspy.soundWave import WaveType
from ndspy.soundSequence import readSequenceEvents
import exp_orchestral_audition as mu

STEP=(7,8,9,10,11,12,13,14,16,17,19,21,23,25,28,31,34,37,41,45,50,55,60,66,73,80,
      88,97,107,118,130,143,157,173,190,209,230,253,279,307,337,371,408,449,494,544,
      598,658,724,796,876,963,1060,1166,1282,1411,1552,1707,1878,2066,2272,2499,2749,
      3024,3327,3660,4026,4428,4871,5358,5894,6484,7132,7845,8630,9493,10442,11487,
      12635,13899,15289,16818,18500,20350,22385,24623,27086,29794,32767)
INC=(-1,-1,-1,-1,2,4,6,8)
RATE=16000
def encode(samples):
    # Low-pass before 2:1 decimation. First word stores the initial predictor/index.
    t=np.arange(-40,41)
    taps=np.sinc(.45*t)*np.hamming(81)
    x=np.convolve(samples,taps/taps.sum(),mode='same')[::2]
    x=x.copy()
    x[-96:]*=np.linspace(1.,0.,96)
    y=index=0
    out=bytearray(4)
    for i,goal in enumerate(np.rint(np.pad(x,(0,(-len(x))%8))*32767).astype(int).tolist()):
        step=STEP[index]
        err=abs(goal-y)
        delta=step>>3
        code=8 if goal<y else 0
        for bit,weight in [(4,step),(2,step>>1),(1,step>>2)]:
            if err>=weight:
                code|=bit
                delta+=weight
                err-=weight
        y=max(-32767,min(32767,y+(-delta if code&8 else delta)))
        index=max(0,min(88,index+INC[code&7]))
        if i%2:out[-1]|=code<<4
        else:out.append(code)
    return bytes(out),x

def decode(data):
    pred,index=struct.unpack_from('<hH',data)
    result=[]
    for byte in data[4:]:
        for c in (byte&15,byte>>4):
            step=STEP[index]
            delta=(step>>3)+sum(step>>i for i in range(3) if c&(4>>i))
            pred=min(32767,max(-32767,pred+(delta if c<8 else -delta)))
            index=min(88,max(0,index+INC[c&7]))
            result.append(pred/32767)
    return np.array(result)

def sound(src,out):
    mu.prepare()
    bar,up=mu.guild()
    ref=mu.wav(np.concatenate([mu.cut(bar,mu.FILL),up]))
    assert ref==(mu.OUT/'03-guilde.wav').read_bytes()
    s=sa.SDAT(src)
    arc=s.sequenceArchives[101][1]
    bank=s.banks[101][1]
    waves=s.waveArchives[100][1].waves
    assert len(arc.sequences)==105 and len(waves)==42
    assert [n for n,_ in arc.sequences[-2:]]==['SE_PKMN_EXP','SE_PKMN_EXPMAX']
    start=arc.sequences[103][1].firstEventOffset
    keep=arc.eventsData[:start]
    arc.eventsData=keep
    report={}
    for seq,name,slot,samples,volume in [(103,'SE_GUILD_EXP',2,bar,112),(104,'SE_GUILD_MAX',4,up,118)]:
        inst=bank.instruments[slot].noteDefinition
        wave=waves[inst.waveID]
        data,x=encode(samples)
        assert inst.waveArchiveIDID==0 and inst.waveID==slot+36
        wave.waveType=WaveType.ADPCM
        wave.sampleRate=RATE
        wave.time=16756991//RATE
        wave.isLooped=False
        wave.loopOffset=0
        wave.data=data
        wave.totalLength=len(data)//4
        inst.attack=inst.decay=inst.sustain=127
        inst.release=116
        inst.pitch=60
        inst.pan=64
        conf=arc.sequences[seq][1]
        assert conf.playerID==11 and conf.bankID==101
        conf.firstEventOffset=len(arc.eventsData)
        conf.volume=volume
        arc.sequences[seq]=(name,conf)
        # One centered one-shot per cue. The sample contains the orchestration.
        ticks=int(np.ceil(len(x)*96/RATE))+1
        arc.eventsData+=bytes([0xe1,120,0,0x81,slot,0xc1,127,0xc0,64,0xc7,1,60,127,ticks,255])
        report[name]=dict(seconds=len(x)/RATE,bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    # No remaining references to the two retired secondary voices in this archive.
    for slot in (3,6):
        w=waves[bank.instruments[slot].noteDefinition.waveID]
        w.data=bytes(8)
        w.waveType=WaveType.PCM8
        w.isLooped=False
        w.loopOffset=0
        w.totalLength=2
    new=s.save()
    test=sa.SDAT(new)
    check=test.sequenceArchives[101][1]
    assert check.eventsData[:start]==keep
    assert test.save()==new
    render=[]
    for seq,slot,samples in [(103,2,bar),(104,4,up)]:
        name,entry=check.sequences[seq]
        ev,starts=readSequenceEvents(check.eventsData,[entry.firstEventOffset])
        assert len(starts)==1 and {e.instrumentID for e in ev if hasattr(e,'instrumentID')}=={slot}
        nd=test.banks[101][1].instruments[slot].noteDefinition
        w=test.waveArchives[100][1].waves[nd.waveID]
        assert w.sampleRate==RATE and w.waveType==WaveType.ADPCM and not w.isLooped
        assert w.totalLength*4==len(w.data) and hashlib.sha256(w.data).hexdigest()==report[name]['sha256']
        _,x=encode(samples)
        decoded=decode(w.data)[:len(x)]
        snr=10*np.log10(np.mean(x*x)/np.mean((x-decoded)**2))
        assert snr>16 and np.max(np.abs(decoded))<1
        report[name]['snr_db']=round(float(snr),2)
        render.append(np.interp(np.arange(len(samples))*.5,np.arange(len(x)),decoded))
    for label,chain in [('guild-ds',[mu.cut(render[0],mu.FILL),render[1]]),
                        ('guild-chain',[mu.cut(render[0],.22),mu.cut(render[1],.167),mu.cut(render[1],.27),render[1]])]:
        (out/(label+'.wav')).write_bytes(mu.wav(np.concatenate(chain)))
    report.update(rate=RATE,delta=len(new)-len(src),reference_sha256=hashlib.sha256(ref).hexdigest())
    return new,report
