import numpy as np, soundfile as sf
SR=44100
v,_=sf.read('voice_full.wav'); N=len(v); T=N/SR; t=np.arange(N)/SR
# ep53 style: "auction pluck" — A minor plucked saw (Karplus-ish) 108 bpm + soft kick on 1&3 + closed hat 8ths (new; ep52 bells, ep43 lo-fi keys)
bpm=108; beat=60/bpm; rng=np.random.default_rng(53)
def pluck(f,dur):
    n=int(dur*SR); x=np.arange(n)/SR
    s=sum(np.sin(2*np.pi*f*k*x)/k for k in range(1,6))
    return s*np.exp(-x*7)*np.minimum(1,x/.002)*.5
def kick(dur=.25):
    n=int(dur*SR); x=np.arange(n)/SR; f=50+90*np.exp(-x*30)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*14)
def hat():
    n=int(.04*SR); x=np.arange(n)/SR; w=rng.standard_normal(n); w=np.diff(w,prepend=0)
    return w*np.exp(-x*110)
m=np.zeros(N+SR*8)
def add(x,at,g):
    i=int(at*SR); m[i:i+len(x)]+=g*x[:len(m)-i]
prog=[[220.0,261.63,329.63],[174.61,220.0,261.63],[261.63,329.63,392.0],[196.0,246.94,293.66]]
pat=[0,1,2,1,2,0,1,2]
s=0
while s*beat<T+1:
    at=s*beat; c=(s//4)%4
    if s%2==0: add(kick(),at,.22)
    for k in range(2):
        add(pluck(prog[c][pat[(s*2+k)%8]],beat*.9),at+k*beat/2,.05)
        add(hat(),at+k*beat/2,.025)
    s+=1
m=m[:N]+.001*rng.standard_normal(N)
env=np.convolve(np.abs(v),np.ones(int(.08*SR))/int(.08*SR),'same'); env=env/env.max()
duck=1-.72*np.clip(env*6,0,1); sm=np.convolve(duck,np.ones(int(.15*SR))/int(.15*SR),'same')
m=m*sm*np.minimum(1,t/.05)*np.minimum(1,(T-t)/.6)
mix=v+m*1.8; mix/=max(1,np.abs(mix).max()/0.97)
sf.write('mix.wav',mix,SR); print(T)
