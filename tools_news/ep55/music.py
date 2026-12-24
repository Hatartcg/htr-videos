import numpy as np, soundfile as sf
SR=44100
v,_=sf.read('voice_full.wav'); N=len(v); T=N/SR; t=np.arange(N)/SR
# ep55 style: "vault" — D minor warm pad chords + clock tick 8ths + low tom on 1 & 3, 92 bpm (new; ep54 marimba, ep53 pluck, ep52 bells)
bpm=92; beat=60/bpm; rng=np.random.default_rng(55)
def pad(fs,dur):
    n=int(dur*SR); x=np.arange(n)/SR; s=np.zeros(n)
    for f in fs:
        for dt in (-.6,.6): s+=np.sin(2*np.pi*(f*(1+dt/1200))*x)+.3*np.sin(2*np.pi*2*f*x)
    env=np.minimum(1,x/.35)*np.minimum(1,(dur-x)/.4); return s*env/len(fs)*.35
def tick():
    n=int(.025*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*2400*x)*np.exp(-x*260)
def tom():
    n=int(.3*SR); x=np.arange(n)/SR; f=70+60*np.exp(-x*25); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*10)
m=np.zeros(N+SR*10)
def add(x,at,g):
    i=int(at*SR); m[i:i+len(x)]+=g*x[:len(m)-i]
prog=[[146.83,174.61,220.0],[116.54,146.83,174.61],[130.81,164.81,196.0],[110.0,138.59,164.81]]
s=0
while s*beat<T+1:
    at=s*beat
    if s%4==0: add(pad(prog[(s//4)%4],beat*4.1),at,.25)
    if s%2==0: add(tom(),at,.2)
    for k in range(2): add(tick(),at+k*beat/2,.05 if k==0 else .03)
    s+=1
m=m[:N]+.0008*rng.standard_normal(N)
env=np.convolve(np.abs(v),np.ones(int(.08*SR))/int(.08*SR),'same'); env=env/env.max()
duck=1-.72*np.clip(env*6,0,1); sm=np.convolve(duck,np.ones(int(.15*SR))/int(.15*SR),'same')
m=m*sm*np.minimum(1,t/.05)*np.minimum(1,(T-t)/.6)
mix=v+m*1.8; mix/=max(1,np.abs(mix).max()/0.97)
sf.write('mix.wav',mix,SR); print(T)
