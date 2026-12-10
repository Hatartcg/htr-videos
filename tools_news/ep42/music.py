import numpy as np, soundfile as sf
SR=44100
v,_=sf.read('voice_full.wav'); N=len(v); T=N/SR; t=np.arange(N)/SR
# style ep42: bright marimba arpeggios + soft clap, 104 bpm, Emaj - C#m - Amaj7 - B (art-gallery playful)
bpm=104; beat=60/bpm; rng=np.random.default_rng(42)
def marimba(f,dur=.5):
    n=int(dur*SR); x=np.arange(n)/SR
    return (np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*4*f*x)*np.exp(-x*40))*np.exp(-x*9)*np.minimum(1,x/.002)
def clap():
    n=int(.12*SR); x=np.arange(n)/SR; h=rng.standard_normal(n); return h*np.exp(-x*35)*(1+.6*np.sin(2*np.pi*40*x))
def kick():
    n=int(.22*SR); x=np.arange(n)/SR; f=48+80*np.exp(-x*32); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-x*13)
def bass(f,dur):
    n=int(dur*SR); x=np.arange(n)/SR; return np.sin(2*np.pi*f*x)*np.exp(-x*3)*np.minimum(1,x/.01)
m=np.zeros(N+SR*4)
def add(x,at,g):
    i=int(at*SR); m[i:i+len(x)]+=g*x[:len(m)-i]
ch=[[329.63,415.30,493.88,659.25],[277.18,329.63,415.30,554.37],[220.0,277.18,329.63,415.30],[246.94,311.13,369.99,493.88]]
pat=[0,2,1,3,2,1,3,2]
s=0
while s*beat/2<T+1:
    at=s*beat/2; bar=s//8; c=ch[bar%4]
    add(marimba(c[pat[s%8]]),at,.03)
    if s%8==0: add(bass(c[0]/4,beat*3.5),at,.06)
    if s%4==0: add(kick(),at,.07)
    if s%4==2: add(clap(),at,.02)
    s+=1
m=m[:N]
env=np.convolve(np.abs(v),np.ones(int(.08*SR))/int(.08*SR),'same'); env=env/env.max()
duck=1-.72*np.clip(env*6,0,1); sm=np.convolve(duck,np.ones(int(.15*SR))/int(.15*SR),'same')
m=m*sm*np.minimum(1,t/.05)
mix=v+m*1.9; mix/=max(1,np.abs(mix).max()/0.97)
sf.write('mix.wav',mix,SR); print(T)
