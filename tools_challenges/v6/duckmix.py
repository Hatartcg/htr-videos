"""duckmix.py vo.wav bed.wav out.wav [bed_gain=.30 duck=.40]  — music ducked under the voice, -14 LUFS-ish peak-safe."""
import sys, numpy as np, subprocess
from scipy.io import wavfile
SR=48000
def load(p): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64)
vo=load(sys.argv[1]); bed=load(sys.argv[2]); g=float(sys.argv[4]) if len(sys.argv)>4 else .30; dk=float(sys.argv[5]) if len(sys.argv)>5 else .40
N=max(len(vo),len(bed)); vo=np.pad(vo,(0,N-len(vo))); bed=np.pad(bed,(0,N-len(bed)))
e=np.convolve(np.abs(vo),np.ones(2400)/2400,'same'); act=(e>.01).astype(float); act=np.convolve(act,np.ones(9600)/9600,'same')
env=1-(1-dk)*np.clip(act*1.5,0,1)
bed=bed/ (np.percentile(np.abs(bed),99.5)+1e-9)*g*env
vo=vo/(np.percentile(np.abs(vo),99.9)+1e-9)*.85
out=vo+bed; out=out/max(1,np.abs(out).max()/.97)
wavfile.write(sys.argv[3],SR,(out*32767).astype(np.int16)); print('mix ok',N/SR)
