import numpy as np, soundfile as sf
SR=44100
v,_=sf.read('voice_full.wav'); N=len(v); T=N/SR; t=np.arange(N)/SR
# ep54 style: "sketchbook" — marimba F major 100 bpm, brush snare on 2&4, soft sub on 1 (new; ep53 pluck, ep52 bells)
bpm=100; beat=60/bpm; rng=np.random.default_rng(54)
def marimba(f,dur):
    n=int(dur*SR); x=np.arange(n)/SR
    s=np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*f*4*x)*np.exp(-x*30)
    return s*np.exp(-x*9)*np.minimum(1,x/.003)*.6
def brush():
    n=int(.18*SR); x=np.arange(n)/SR; w=rng.standard_normal(n); return w*np.exp(-x*22)*.5
def sub(f,dur):
    n=int(dur*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*f*x)*np.exp(-x*3)*np.minimum(1,x/.01)
m=np.zeros(N+SR*8)
def add(x,at,g):
    i=int(at*SR); m[i:i+len(x)]+=g*x[:len(m)-i]
prog=[[349.23,440.0,523.25,659.25],[293.66,349.23,440.0,523.25],[233.08,293.66,349.23,440.0],[261.63,329.63,392.0,523.25]]
bass=[87.31,73.42,58.27,65.41]
s=0
while s*beat<T+1:
    at=s*beat; c=(s//4)%4
    if s%4==0: add(sub(bass[c],beat*3.5),at,.22)
    if s%2==1: add(brush(),at,.05)
    for k in range(2):
        add(marimba(prog[c][(s*2+k)%4],beat*.8),at+k*beat/2,.06)
    s+=1
m=m[:N]+.0008*rng.standard_normal(N)
env=np.convolve(np.abs(v),np.ones(int(.08*SR))/int(.08*SR),'same'); env=env/env.max()
duck=1-.72*np.clip(env*6,0,1); sm=np.convolve(duck,np.ones(int(.15*SR))/int(.15*SR),'same')
m=m*sm*np.minimum(1,t/.05)*np.minimum(1,(T-t)/.6)
mix=v+m*1.8; mix/=max(1,np.abs(mix).max()/0.97)
sf.write('mix.wav',mix,SR); print(T)
