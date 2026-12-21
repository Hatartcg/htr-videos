"""beds.py — three NEW procedural beds (zero credits), 21 Dec 2026 content-maker: electropop (sidechained saw chords 118) ·
reggae (one-drop, off-beat organ skank, round bass 78) · surfrock (tremolo-picked twang guitar, spring reverb 160).
python3 beds.py kind out.wav dur seed [hits=t,..] [stop=t0:t1,..]"""
import sys,numpy as np
from scipy.io import wavfile
from scipy.signal import butter,lfilter,fftconvolve
kind,out,dur,seed=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); o=dict(a.split('=') for a in sys.argv[5:])
SR=48000; N=int(dur*SR); R=np.random.default_rng(seed); X=np.zeros(N+SR*3)
def add(t,s,g=1.):
    i=int(t*SR)
    if 0<=i<N: X[i:i+len(s)]+=g*s[:len(X)-i]
hz=lambda m:440*2**((m-69)/12)
def bf(x,f,k='low',n=2): b,a=butter(n,np.array(f)/(SR/2),k); return lfilter(b,a,x)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(t/a,1)*np.exp(-t/d)
def kick(f0=130,d=.16): n=int(.35*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(48*t+(f0-48)*.03*(1-np.exp(-t/.03))))*np.exp(-t/d)
def snare(d=.11,tone=190): n=int(.3*SR); t=np.arange(n)/SR; return bf(R.normal(size=n),1500,'high')*np.exp(-t/d)*.5+np.sin(2*np.pi*tone*t)*np.exp(-t/.06)*.5
def hat(d=.03): n=int(.12*SR); return bf(R.normal(size=n),7500,'high')*np.exp(-np.arange(n)/SR/d)*.5
def ks(m,L,bright=.5,dec=.996):
    p=int(SR/hz(m)); n=int(L*SR); b=R.uniform(-1,1,p); b=bright*b+(1-bright)*np.convolve(b,np.ones(8)/8,'same'); y=np.zeros(n); y[:p]=b[:n][:p]
    a=np.zeros(p+2); a[0]=1; a[p]=-dec/2; a[p+1]=-dec/2; e=np.zeros(n); e[:p]=b[:min(p,n)]; return lfilter([1.],a,e)
def saw(f,n): t=np.arange(n)/SR; return sum(((t*f*d)%1)*2-1 for d in(1,1.006,.994))/3
if kind=='electropop':
    b=60/118; ch=[(57,60,64,67),(53,57,60,64),(48,55,60,64),(55,59,62,66)]; bar=0;t=0
    mel=[76,79,81,79,76,74,72,74]
    while t<dur:
        c=ch[bar%4]
        for k in range(4):
            add(t+k*b,kick(),.9); add(t+k*b+b/2,hat(.05),.5)
            if k%2: add(t+k*b,snare(.13,220),.55)
            n=int(b*SR); p=np.arange(n)/n; pad=bf(sum(saw(hz(m+12),n) for m in c)/4,2600)*np.clip(p*1.5-.12,0,1); add(t+k*b,pad,.55)
            for q in(0,.5,.75): n2=int(.2*SR); add(t+(k+q)*b,bf(saw(hz(c[0]-12),n2),500)*env(n2,.004,.12),.6)
        for j in range(8):
            if R.random()<.72: n=int(.35*SR); tt=np.arange(n)/SR; f=hz(mel[(j+bar*3)%8]+(12 if R.random()<.15 else 0)); add(t+j*b/2,(np.sin(2*np.pi*f*tt+1.8*np.sin(2*np.pi*f*2*tt)*np.exp(-tt/.08)))*env(n,.003,.13),.26)
        t+=4*b;bar+=1
elif kind=='reggae':
    b=60/78; ch=[(57,60,64),(62,65,69),(57,60,64),(55,59,62)]; bs=[(33,0),(33,.75),(36,1.5),(40,2.5),(38,3.25)]; bar=0;t=0
    while t<dur:
        c=ch[bar%4]; r=c[0]-57
        add(t+2*b,kick(110,.2),1.); add(t+2*b,snare(.05,420),.45)
        for j in range(8): add(t+j*b/2+(b*.06 if j%2 else 0),hat(.025 if j%4 else .07),.42)
        for k in range(4):
            n=int(.13*SR); tt=np.arange(n)/SR; o_=sum(np.sin(2*np.pi*hz(m+12)*tt)+.5*np.sin(4*np.pi*hz(m+12)*tt)+.3*np.sin(6*np.pi*hz(m+12)*tt) for m in c); add(t+(k+.5)*b,o_*env(n,.004,.09),.16)
            for m in c: add(t+(k+.5)*b,ks(m+12,.12,.8,.97),.16)
        for m,q in bs: n=int(.5*SR); tt=np.arange(n)/SR; f=hz(m+(r if r>-3 else -2)); add(t+q*b,(np.sin(2*np.pi*f*tt)+.35*np.sin(4*np.pi*f*tt))*env(n,.008,.3),.62)
        if bar%2: 
            for j,m in enumerate((76,74,72,69)): n=int(.5*SR); tt=np.arange(n)/SR; add(t+(2.5+j*.37)*b,np.sin(2*np.pi*hz(m)*tt+.4*np.sin(2*np.pi*5.5*tt))*env(n,.02,.22),.2)
        t+=4*b;bar+=1
else:
    b=60/160; prog=[40,40,45,40,47,45,40,47]; bar=0;t=0; G=np.zeros_like(X)
    sc=[52,55,57,58,59,62,64,67]
    while t<dur:
        r=prog[bar%8]
        for k in range(4):
            add(t+k*b,kick(120,.09),.75 if k%2==0 else .3)
            if k%2: add(t+k*b,snare(.09,200),.55); add(t+(k+.5)*b,snare(.06,200),.3) if k==1 else None
            for q in(0,.5): add(t+(k+q)*b,hat(.05),.4)
            for q in(0,.5): add(t+(k+q)*b,bf(ks(r+(0 if k<2 else 7),.3,.6,.993),900),.75)
        ph=[sc[(bar*2+j*[1,2,1,3][bar%4])%8]+12*(bar%4==3) for j in range(4)]
        for j,m in enumerate(ph):
            for q in range(2 if bar%4!=2 else 4): # tremolo picking
                L=b/(2 if bar%4!=2 else 4); s=ks(m,.32,.95,.995); i=int((t+j*b+q*L)*SR)
                if i<N: G[i:i+len(s)]+=.55*s[:len(G)-i]
        t+=4*b;bar+=1
    G=bf(G,(180,5200),'band'); tt=np.arange(len(G))/SR; G*=1+.35*np.sin(2*np.pi*6*tt)
    ir=R.normal(size=int(1.1*SR))*np.exp(-np.arange(int(1.1*SR))/SR/.32); ir=bf(ir,(500,4200),'band'); ir/=np.sqrt((ir**2).sum()); X+=G+.55*fftconvolve(G,ir)[:len(G)]
for h in [float(x) for x in o.get('hits','').split(',') if x]:
    n=int(1.2*SR); tt=np.arange(n)/SR; add(h,np.sin(2*np.pi*(40*tt+60*.08*(1-np.exp(-tt/.08))))*np.exp(-tt/.35)+bf(R.normal(size=n),3000,'high')*np.exp(-tt/.25)*.3,1.1)
    n=int(1.0*SR); p=np.linspace(0,1,n); add(max(0,h-1.0),bf(R.normal(size=n),2500,'high')*p**3,.35)
for s in [x for x in o.get('stop','').split(',') if x]:
    a,c=[int(float(v)*SR) for v in s.split(':')]; X[a:c]*=.06
X=X[:N]; X/=np.abs(X).max()+1e-9; X=np.tanh(1.6*X)/1.1; f=int(.4*SR); X[-f:]*=np.linspace(1,.35,f)
wavfile.write(out,SR,(X*.8*32767).astype(np.int16))
