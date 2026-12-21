# Historical Water’s Edition patch source. See README.md in this directory.
"""Original EXP and level cues. Offline synthesis only, no game data or audio output."""
from v57_stage import STAGE,worker
from pathlib import Path
import math, io, wave, json, base64, hashlib
import numpy as np

OUT=STAGE/'audio-exp'
RATE=32000
K=3
SR=K*RATE
TAU=math.tau
FILL=28/60
LONG=52/60
rng=np.random.default_rng(411)
def time(n):
    return np.arange(round(n*SR))/SR
def hz(m):
    return 440*2**((m-69)/12)
def rise(t,d):
    return np.sin(np.clip(t/d,0,1)*math.pi/2)**2
def ends(t,a=.002,r=.016):
    return rise(t,a)*rise(t[-1]-t,r)
def strike(t,f,tau=.004,amount=.04):
    return TAU*f*(t+amount*tau*(1-np.exp(-t/tau)))
def place(dst,when,src,gain=1):
    p=round(when*SR)
    n=min(len(src),len(dst)-p)
    if n>0:dst[p:p+n]+=src[:n]*gain

def glass(m,length,soft=False):
    # A thin struck glass rim. Upper modes fade much faster than the body.
    f=hz(m)
    t=time(length)
    p=strike(t,f,.006,.026)
    y=0
    for ratio,amp,decay in [(1,.81,.30),(2.003,.17,.145),(2.701,.14,.055),(4.084,.062,.047),(5.37,.042,.022)]:
        y+=amp*np.sin(p*ratio)*np.exp(-t/(decay*length/.52))
    y+=(.012 if soft else .033)*rng.normal(size=t.size)*np.exp(-t/.003)
    return y*ends(t,.0022,.045 if length>.14 else .02)
def string(m,length):
    f=hz(m)
    t=time(length)
    p=strike(t,f,.009,.038)
    y=0
    for j in range(1,11):
        y+=np.sin(p*j*(1+.00017*j*j))*math.sin(.22*math.pi*j)*np.exp(-t*(3.3+1.6*j)*.49/length)/j**.89
    y+=.047*np.sin(TAU*850*t)*np.exp(-t/.016)
    return y*ends(t,.0013,min(.042,length/3))
def marimba(m,length):
    f=hz(m)
    t=time(length)
    p=strike(t,f,.003,.106)
    y=.92*np.sin(p)*np.exp(-t/(length*.31))
    y+=.20*np.sin(p*3.96)*np.exp(-t/.014)+.095*np.sin(p*7.26)*np.exp(-t/.007)
    return ends(t,.0018,.018)*y
def horn(m,length):
    # Three staggered, breath-shaped oscillators with a short brassy attack.
    f=hz(m)
    t=time(length)
    v=rise(t,.021)*np.exp(-t*.95)
    y=0
    for det,delay in [(.999,.002),(1.003,.006),(1.,0)]:
        x=np.maximum(0,t-delay)
        p=strike(x,f*det,.011,-.065)+rise(x,.080)*.105*np.sin(TAU*5.2*x)
        for k,a in enumerate((.76,.46,.25,.19,.107,.068,.035,.015),1):
            y+=a*np.sin(p*k)*np.exp(-t*k*1.35)
    return y/3*v*ends(t,.005,min(.100,length*.41))
def pulse(m,length,shape=.32,up=0):
    t=time(length)
    f=hz(m)
    p=strike(t,f,.009,up)
    y=.75*np.sin(p)
    for k in range(2,10):
        y+=math.sin(k*math.pi*shape)/k**1.25*np.sin(p*k)*np.exp(-t*k*1.8)*.70
    return y*ends(t,.0018,min(.027,length*.32))*np.exp(-t/(.68*length))

def crystal():
    bar=np.zeros_like(time(LONG))
    chime=np.zeros_like(time(.86))
    for j,m in enumerate([69,74,76,78,81,83,86,88,86,83,81,83,86,88,90]):
        pos=[0,.072,.135,.191,.243,.291,.335,.377,.421,.470,.536,.597,.653,.704,.753][j]
        place(bar,pos,glass(m,.149,True),[.76,.61,.53,.58,.49,.43,.38,.31,.32,.38,.52,.45,.38,.31,.28][j])
        place(bar,pos,string(m-12,.12),.36)
    # A short answering figure, landing on a wide D major chord.
    for t,m,a in [(0,78,.75),(.056,83,.54),(.118,81,.57),(.186,86,.52)]:
        place(chime,t,glass(m,.59 if t>.18 else .21),a)
    for t,m,a in [(0,62,.42),(.008,69,.32),(.18,62,.55),(.19,74,.64),(.198,78,.30),(.21,81,.29)]:
        place(chime,t,string(m,.52),a)
    place(chime,.2,glass(93,.33),.095)
    return bar,chime

def brass():
    bar=np.zeros_like(time(LONG))
    chime=np.zeros_like(time(.78))
    # Paired pizzicato and rounded wooden mallet, grouped in threes.
    for j,m in enumerate([58,65,70,62,69,72,65,70,74,67,72,75,69,74,77]):
        t=j*.056
        a=(1.,.61,.71)[j%3]
        place(bar,t,marimba(m+12,.108),a*.57)
        place(bar,t,string(m,.148),a*.78)
    for t,m,d,a in [(0,65,.095,.85),(.085,70,.113,.84),(.182,69,.078,.64),(.253,74,.313,.90)]:
        place(chime,t,horn(m,d),a)
        place(chime,t,marimba(m+12,.098),.25)
    for t,m,d,a in [(0,46,.183,.48),(.087,62,.117,.38),(.25,58,.335,.52),(.255,65,.319,.4),(.259,70,.28,.21)]:
        place(chime,t,horn(m,d),a)
        place(chime,t,string(m,.28),a*.9)
    place(chime,.262,glass(82,.386),.28)
    return bar,chime

def retro():
    bar=np.zeros_like(time(LONG))
    chime=np.zeros_like(time(.67))
    # A continuous rising ribbon with a soft step at each pulse.
    t=time(LONG)
    notes=np.array([60,64,67,69,72,76,79,81,84,86,84,81,79,81,84,86,88,91],float)
    ix=t/.05
    freq=hz(np.interp(ix,np.arange(len(notes)),notes)*.54+notes[ix.astype(int)]*.46)
    p=TAU*np.cumsum(freq)/SR
    tone=np.sin(p)+.17*np.sin(2*p)+.14*np.sin(3*p)
    bar+=tone*(.56+.31*np.sin(TAU*20*t))*(.92-.43*t)*ends(t,.003,.03)
    for i,m in enumerate([72,76,79,84,79,84,88,84,88,91]):
        place(bar,.085*i,pulse(m,.058,.24,.055),.20)
    for i,(t,m) in enumerate([(0,72),(.035,79),(.070,84),(.105,88),(.166,83),(.248,88)]):
        place(chime,t,pulse(m,.064 if i<5 else .22,.25,.10),.87 if i<3 else .61)
    for t,m,d,a in [(0,60,.107,.66),(.105,67,.105,.55),(.247,72,.257,.79),(.25,79,.192,.45),(.27,84,.18,.21)]:
        place(chime,t,pulse(m,d,.48,-.10),a)
    return bar,chime

def room(y,level):
    # Short mono reflections only. No stereo phase dependencies.
    out=y.copy()
    for pos,a in [(0.029,.13),(.044,.094),(.076,.097),(.113,.065),(.156,.042)]:
        place(out,pos,y,level*a)
    return out
def render(x,target):
    # Anti-alias before reducing to 32 kHz, with gentle peak control.
    k=np.arange(-108,109)
    lp=.28*np.sinc(.28*k)*np.kaiser(len(k),9)
    x=np.convolve(x,lp/lp.sum(),'same')[::K]
    x=x-x.mean()
    # Balance the three options by active A-weighted energy.
    f=np.fft.rfftfreq(len(x),1/RATE)**2
    w=(1.2589*12194**2*f*f/((f+20.6**2)*np.sqrt((f+107.7**2)*(f+737.9**2))*(f+12194**2)))
    def active(v):
        weighted=np.fft.irfft(w*np.fft.rfft(v),n=len(v))
        return np.sqrt(np.mean(weighted[:round(.375*RATE)]**2))
    x*=target/active(x)
    x=.74*np.tanh(x/.74)
    x*=min(target/active(x),.76/max(abs(x)))
    x[:40]*=np.linspace(0,1,40)
    x[-480:]*=np.linspace(1,0,480)
    return x
def blank(seconds):
    return np.zeros(round(RATE*seconds))
def cut(y,length):
    x=y[:round(length*RATE)].copy()
    x[-256:]*=np.linspace(1,0,256)
    return x
def wav(x):
    assert np.isfinite(x).all() and max(abs(x))<.96
    f=io.BytesIO()
    with wave.open(f,'wb') as wf:
        wf.setparams((1,2,RATE,0,'NONE','not compressed'))
        wf.writeframes(np.rint(x*32767).astype('<i2').tobytes())
    return f.getvalue()
