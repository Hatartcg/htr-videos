# boom-bap 92 bpm lo-fi bed + vinyl crackle, drops out on the countdown (ticks only), impact on the showroom
import numpy as np, json
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR=48000; C=json.load(open('cues.json')); T=C['total']; N=int(T*SR); rng=np.random.default_rng(7)
B=60/92; out=np.zeros(N)
def tt(d): return np.arange(int(d*SR))/SR
def lp(x,f): b,a=butter(2,f/(SR/2)); return lfilter(b,a,x)
def hp(x,f): b,a=butter(2,f/(SR/2),'high'); return lfilter(b,a,x)
def add(t,s,g=1):
    i=int(t*SR)
    if 0<=i<N: s=s[:N-i]; out[i:i+len(s)]+=s*g
def kick(): t=tt(.4); return np.tanh(3*np.sin(2*np.pi*np.cumsum(45+120*np.exp(-t/.03))/SR)*np.exp(-t/.22))
def snare(): t=tt(.3); return (hp(rng.standard_normal(len(t)),1500)*np.exp(-t/.07)*.6+np.sin(2*np.pi*190*t)*np.exp(-t/.05)*.5)
def hat(): t=tt(.05); return hp(rng.standard_normal(len(t)),8000)*np.exp(-t/.012)*.35
def keys(ms,d):
    t=tt(d); s=sum(np.sin(2*np.pi*440*2**((m-69)/12)*t)*(1+.3*np.sin(2*np.pi*5*t)) for m in ms)/len(ms); return lp(s*np.exp(-t/1.6),2500)*.5
def bass(m,d): t=tt(d); return lp(np.sin(2*np.pi*440*2**((m-69)/12)*t)*np.exp(-t/.8),400)*.8
ca,cb=C['cue']['count']; sa=C['cue']['show'][0]
prog=[[57,60,64,67],[53,57,60,64],[55,59,62,65],[52,55,59,62]]; roots=[45,41,43,40]
t=0; bar=0
while t<T:
    mute = ca-.05 <= t < cb
    if not mute:
        ch=prog[bar%4]; add(t,keys(ch,4*B),.55); add(t,bass(roots[bar%4],2*B),.6); add(t+2*B+B/2,bass(roots[bar%4],1.4*B),.5)
        for k in range(4):
            bt=t+k*B
            if k in (0,): add(bt,kick(),.9)
            if k==2: add(bt+B/2,kick(),.7)
            if k in (1,3): add(bt,snare(),.55)
            add(bt,hat()); add(bt+B/2,hat(),.7)
    t+=4*B; bar+=1
for k in range(3): t0=ca+.04+k; tk=tt(.06); add(t0,np.sin(2*np.pi*1800*tk)*np.exp(-tk/.015),.6)
ti=tt(1.2); add(sa,lp(rng.standard_normal(len(ti)),300)*np.exp(-ti/.3)*.8+np.sin(2*np.pi*50*ti)*np.exp(-ti/.4)*.8)
cr=(rng.random(N)<0.0006)*rng.standard_normal(N)*.3; out+=hp(cr,2000)*.25+hp(rng.standard_normal(N),4000)*.004
out/=np.max(np.abs(out))+1e-9
wavfile.write('music.wav',SR,(out*.9*32767).astype(np.int16))
