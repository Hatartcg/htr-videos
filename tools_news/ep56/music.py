import numpy as np, soundfile as sf
SR=44100
v,_=sf.read('voice_full.wav'); N=len(v); T=N/SR; t=np.arange(N)/SR
# ep56 style: "press" — A minor 16th-note synth arpeggio + mechanical shaker + soft kick on beats, 112 bpm (new; ep55 vault pad, ep54 marimba, ep53 pluck, ep52 bells)
bpm=112; beat=60/bpm; rng=np.random.default_rng(56)
def pluck(f,dur=.16):
    n=int(dur*SR); x=np.arange(n)/SR
    s=np.sign(np.sin(2*np.pi*f*x))*.35+np.sin(2*np.pi*f*x)
    return s*np.exp(-x*22)*np.minimum(1,x/.004)
def shaker():
    n=int(.05*SR); x=np.arange(n)/SR; s=rng.standard_normal(n)
    s=np.diff(np.concatenate([[0],s])); return s*np.exp(-x*90)
def kick():
    n=int(.25*SR); x=np.arange(n)/SR; f=55+90*np.exp(-x*30); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*14)
def bass(f,dur):
    n=int(dur*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*f*x)*np.minimum(1,x/.02)*np.minimum(1,(dur-x)/.05)
m=np.zeros(N+SR*10)
def add(x,at,g):
    i=int(at*SR); m[i:i+len(x)]+=g*x[:len(m)-i]
chords=[[220.0,261.63,329.63,440.0],[174.61,220.0,261.63,349.23],[196.0,246.94,293.66,392.0],[164.81,207.65,246.94,329.63]]
s=0
while s*beat<T+1:
    at=s*beat; ch=chords[(s//4)%4]
    for k in range(4): add(pluck(ch[(k+s)%4]),at+k*beat/4,.10)
    add(shaker(),at+beat/2,.06); add(shaker(),at+beat/4*3,.03)
    if s%2==0: add(kick(),at,.30)
    if s%4==0: add(bass(ch[0]/2,beat*4),at,.12)
    s+=1
m=m[:N]+.0006*rng.standard_normal(N)
env=np.convolve(np.abs(v),np.ones(int(.08*SR))/int(.08*SR),'same'); env=env/env.max()
duck=1-.72*np.clip(env*6,0,1); sm=np.convolve(duck,np.ones(int(.15*SR))/int(.15*SR),'same')
m=m*sm*np.minimum(1,t/.05)*np.minimum(1,(T-t)/.6)
mix=v+m*1.6; mix/=max(1,np.abs(mix).max()/0.97)
sf.write('mix.wav',mix,SR); print(T)
