"""galop.py — procedural circus/racing galop bed (zero credits), content-maker 22 Dec 2026 for the sealed «box race» reel:
fast 2/4 oom-pah (tuba bass + brass stabs), piccolo melody with vibrato, snare roll before the finish, start bell + finish whistle.
python3 galop.py out.wav dur bpm seed [bell=t] [roll=t0:t1] [whistle=t] [stop=t0:t1,..] [hits=t,..]"""
import sys,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,lfilter
out,dur,bpm,seed=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]); o=dict(a.split('=') for a in sys.argv[5:])
SR=48000; N=int(dur*SR); X=np.zeros(N+SR*3); R=np.random.default_rng(seed); b=60/bpm
def add(t,s,g=1.):
    i=int(t*SR)
    if 0<=i<N: X[i:i+len(s)]+=g*s[:len(X)-i]
hz=lambda m:440*2**((m-69)/12)
def bf(x,f,k='low',n=2): bb,a=butter(n,np.array(f)/(SR/2),k); return lfilter(bb,a,x)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def saw(f,n): t=np.arange(n)/SR; return ((t*f)%1)*2-1
def brass(ms,L,g=1.):
    n=int(L*SR); s=sum(bf(saw(hz(m),n)+.6*saw(hz(m)*1.003,n),2400) for m in ms)/len(ms); return s*env(n,.012,L*.55)*g
def snare(d=.09): n=int(.25*SR); t=np.arange(n)/SR; return bf(R.normal(size=n),1800,'high')*np.exp(-t/d)*.5+np.sin(2*np.pi*200*t)*np.exp(-t/.04)*.4
def kick(): n=int(.3*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(50*t+60*.03*(1-np.exp(-t/.03))))*np.exp(-t/.12)
prog=[(43,(59,62,67)),(38,(57,60,66)),(43,(59,62,67)),(38,(57,62,66)),(36,(55,60,64)),(38,(54,57,62)),(43,(55,59,62)),(38,(57,62,66))]
mel=[74,76,78,79,81,79,78,76,74,71,74,79,78,76,74,72]
t=0;bar=0
while t<dur:
    root,ch=prog[bar%8]
    for k in range(2):
        tt=t+k*b
        n=int(b*.45*SR); add(tt,bf(saw(hz(root-12),n),500)*env(n,.008,.14),.75); add(tt,kick(),.7)
        add(tt+b/2,brass(ch,b*.35),.45); add(tt+b/2,snare(.05),.35)
    for j in range(4):
        m=mel[(bar*4+j)%16]; n=int(b/2*.9*SR); x=np.arange(n)/SR; add(t+j*b/2,np.sin(2*np.pi*hz(m+12)*x+.25*np.sin(2*np.pi*6*x))*env(n,.01,.18),.22)
    t+=2*b;bar+=1
if 'roll' in o:
    a,c=[float(v) for v in o['roll'].split(':')]; tt=a
    while tt<c: add(tt,snare(.03),.25+.35*(tt-a)/(c-a)); tt+=.05
if 'bell' in o:
    n=int(1.5*SR); x=np.arange(n)/SR; add(float(o['bell']),sum(np.sin(2*np.pi*f*x)*np.exp(-x/d) for f,d in((880,.8),(2214,.4),(3300,.25)))*.5,1.)
if 'whistle' in o:
    n=int(.9*SR); x=np.arange(n)/SR; f=2600+250*np.sign(np.sin(2*np.pi*22*x)); add(float(o['whistle']),np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,.02,.6)*.5,1.)
for h in [float(x) for x in o.get('hits','').split(',') if x]:
    n=int(1.0*SR); x=np.arange(n)/SR; add(h,np.sin(2*np.pi*(40*x+60*.08*(1-np.exp(-x/.08))))*np.exp(-x/.35)+bf(R.normal(size=n),3000,'high')*np.exp(-x/.2)*.3,1.)
for s in [x for x in o.get('stop','').split(',') if x]:
    a,c=[int(float(v)*SR) for v in s.split(':')]; X[a:c]*=.05
X=X[:N]; X/=np.abs(X).max()+1e-9; X=np.tanh(1.5*X)/1.1; f=int(.4*SR); X[-f:]*=np.linspace(1,.3,f)
wavfile.write(out,SR,(X*.8*32767).astype(np.int16))
