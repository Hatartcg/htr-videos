import sys,subprocess,numpy as np
from scipy.io import wavfile
from specs22 import S
k=sys.argv[1]; mus=sys.argv[2]; g=float(sys.argv[3]); sp=S[k]; SR=48000; N=int(sp['dur']*SR)
extra=sys.argv[4] if len(sys.argv)>4 else None
def ld(p,a,b): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',p,'-ac','1','-ar',str(SR),'-af','highpass=f=75','-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
m=wavfile.read(mus)[1]; m=m.astype(np.float32)/(32768 if m.dtype==np.int16 else 1)
if m.ndim>1: m=m.mean(1)
m=np.pad(m,(0,max(0,N-len(m))))[:N]*g; e=np.ones(N); v=np.zeros(N)
for at,p,a,b,lv,fd in sp['clips']:
    x=ld(p,a,b); f=int(fd*SR); x[:f]*=np.linspace(0,1,f); x[-f:]*=np.linspace(1,0,f); act=np.abs(x)>.02*np.abs(x).max(); r=np.sqrt((x[act]**2).mean()); x=np.tanh(x/r*.13*lv)
    i=int(at*SR); x=x[:N-i]; v[i:i+len(x)]+=x; e[max(0,i-3000):i+len(x)+3000]=.24
if extra:
    s=wavfile.read(extra)[1].astype(np.float32); s=s/32768 if s.dtype!=np.float32 else s
    v[:len(s)]+=s[:N]
e=np.convolve(e,np.ones(6000)/6000,'same'); wavfile.write('t.wav',SR,np.tanh(m*e+v).astype(np.float32))
subprocess.run(['ffmpeg','-y','-v','error','-i','t.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar','48000',sp['audio']],check=True)
