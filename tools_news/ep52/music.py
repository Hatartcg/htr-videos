import numpy as np, soundfile as sf
SR=44100
v,_=sf.read('voice_full.wav'); N=len(v); T=N/SR; t=np.arange(N)/SR
# ep52 style: "record board" — bell/glock arpeggio D major 96 bpm + brushed shaker + soft sub on 1 (new; ep45 pulse bass, ep39 lo-fi keys)
bpm=96; beat=60/bpm; rng=np.random.default_rng(52)
def bell(f,dur):
    n=int(dur*SR); x=np.arange(n)/SR
    return (np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*2.76*f*x)*np.exp(-x*6))*np.exp(-x*4.5)*np.minimum(1,x/.003)
def sub(f,dur):
    n=int(dur*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*f*x)*np.exp(-x*3)*np.minimum(1,x/.01)
def shaker():
    n=int(.06*SR); x=np.arange(n)/SR; return rng.standard_normal(n)*np.exp(-x*70)
m=np.zeros(N+SR*8)
def add(x,at,g):
    i=int(at*SR); m[i:i+len(x)]+=g*x[:len(m)-i]
chords=[[293.66,369.99,440.0,587.33],[246.94,293.66,369.99,493.88],[196.0,246.94,293.66,392.0],[220.0,277.18,329.63,440.0]]
roots=[73.42,61.74,49.0,55.0]
s=0
while s*beat<T+1:
    at=s*beat; c=(s//4)%4
    if s%4==0: add(sub(roots[c],beat*2),at,.12)
    for k in range(2): add(bell(chords[c][(s*2+k)%4],beat*1.5),at+k*beat/2,.045)
    add(shaker(),at+beat/2,.03); add(shaker(),at+beat*.75,.015)
    s+=1
m=m[:N]+.001*rng.standard_normal(N)
env=np.convolve(np.abs(v),np.ones(int(.08*SR))/int(.08*SR),'same'); env=env/env.max()
duck=1-.72*np.clip(env*6,0,1); sm=np.convolve(duck,np.ones(int(.15*SR))/int(.15*SR),'same')
m=m*sm*np.minimum(1,t/.05)*np.minimum(1,(T-t)/.6+.0)
mix=v+m*1.8; mix/=max(1,np.abs(mix).max()/0.97)
sf.write('mix.wav',mix,SR); print(T)
