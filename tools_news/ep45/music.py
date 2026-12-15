import numpy as np, soundfile as sf
SR=44100
v,_=sf.read('voice_full.wav'); N=len(v); T=N/SR; t=np.arange(N)/SR
# style ep45: "customs investigation" — muted pulse bass (E minor, 104 bpm) + clock tick + soft pad Em - C - Am - B7sus
bpm=104; beat=60/bpm; rng=np.random.default_rng(45)
def pluck(f,dur):
    n=int(dur*SR); x=np.arange(n)/SR
    return (np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*2*f*x))*np.exp(-x*9)*np.minimum(1,x/.004)
def pad(fs,dur):
    n=int(dur*SR); x=np.arange(n)/SR; s=sum(np.sin(2*np.pi*f*x+np.sin(2*np.pi*.3*x)) for f in fs)/len(fs)
    return s*np.minimum(1,x/.4)*np.minimum(1,(dur-x)/.4)
def tick(hi):
    n=int(.025*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*(2600 if hi else 1900)*x)*np.exp(-x*260)
m=np.zeros(N+SR*8)
def add(x,at,g):
    i=int(at*SR); m[i:i+len(x)]+=g*x[:len(m)-i]
roots=[82.41,65.41,110.0,123.47]; pads=[[164.81,196.0,246.94],[130.81,164.81,196.0],[110.0,130.81,164.81],[123.47,164.81,185.0]]
s=0
while s*beat<T+1:
    at=s*beat; c=(s//8)%4
    if s%8==0: add(pad(pads[c],beat*8),at,.03)
    add(pluck(roots[c],beat*.5),at,.10); add(pluck(roots[c]*2,beat*.3),at+beat/2,.05)
    add(tick(s%4==0),at,.05); add(tick(False),at+beat/2,.025)
    s+=1
m=m[:N]+.0015*rng.standard_normal(N)
env=np.convolve(np.abs(v),np.ones(int(.08*SR))/int(.08*SR),'same'); env=env/env.max()
duck=1-.72*np.clip(env*6,0,1); sm=np.convolve(duck,np.ones(int(.15*SR))/int(.15*SR),'same')
m=m*sm*np.minimum(1,t/.05)
mix=v+m*1.8; mix/=max(1,np.abs(mix).max()/0.97)
sf.write('mix.wav',mix,SR); print(T)
