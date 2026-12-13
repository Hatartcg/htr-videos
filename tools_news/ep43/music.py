import numpy as np, soundfile as sf
SR=44100
v,_=sf.read('voice_full.wav'); N=len(v); T=N/SR; t=np.arange(N)/SR
# style ep43: lo-fi electric piano chords + brushed hat + soft kick, 86 bpm, Dm9 - Bbmaj7 - Gm7 - A7sus (museum/auction mood)
bpm=86; beat=60/bpm; rng=np.random.default_rng(43)
def epiano(f,dur):
    n=int(dur*SR); x=np.arange(n)/SR
    tone=np.sin(2*np.pi*f*x+.8*np.sin(2*np.pi*2*f*x)*np.exp(-x*6))
    return tone*np.exp(-x*1.6)*np.minimum(1,x/.01)
def hat():
    n=int(.06*SR); x=np.arange(n)/SR; h=rng.standard_normal(n); h=np.diff(h,prepend=0); return h*np.exp(-x*70)
def kick():
    n=int(.25*SR); x=np.arange(n)/SR; f=45+70*np.exp(-x*30); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*11)
m=np.zeros(N+SR*6)
def add(x,at,g):
    i=int(at*SR); m[i:i+len(x)]+=g*x[:len(m)-i]
ch=[[146.83,174.61,220.0,261.63,329.63],[116.54,146.83,174.61,220.0,293.66],[98.0,146.83,174.61,233.08,293.66],[110.0,146.83,196.0,246.94,329.63]]
s=0
while s*beat<T+1:
    at=s*beat; c=ch[(s//4)%4]
    if s%4==0:
        for k,f in enumerate(c): add(epiano(f,beat*4),at+k*.012,.018)
        add(epiano(c[0]/2,beat*4),at,.035)
    if s%2==0: add(kick(),at,.06)
    add(hat(),at+beat/2,.012); add(hat(),at+beat*.75,.006)
    s+=1
m=m[:N]+.002*rng.standard_normal(N)   # vinyl hiss
env=np.convolve(np.abs(v),np.ones(int(.08*SR))/int(.08*SR),'same'); env=env/env.max()
duck=1-.72*np.clip(env*6,0,1); sm=np.convolve(duck,np.ones(int(.15*SR))/int(.15*SR),'same')
m=m*sm*np.minimum(1,t/.05)
mix=v+m*1.9; mix/=max(1,np.abs(mix).max()/0.97)
sf.write('mix.wav',mix,SR); print(T)
