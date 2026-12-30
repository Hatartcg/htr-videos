# final VO: take (atempo 1.06) to «بالمحل» + «واحفظ الفيديو وتابعنا» (fetch/tr13_vo.mp3 23.00-24.84, earlier Hadi take, 0 credits)
# + «زورونا» + audio/ref_htr_word.mp3 0.185-3.03 (gain 0.73). Writes timing.json (video seconds) too.
import subprocess, json, numpy as np
from scipy.io import wavfile
SR=48000; R='/home/claude/htr-videos/'; K=1.06
def rd(f,af=None):
    c=['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-ac','1','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).copy()
def fade(x,a=.01,b=.03):
    x=x.copy(); fa=int(a*SR); fb=int(b*SR); x[:fa]*=np.linspace(0,1,fa); x[-fb:]*=np.linspace(1,0,fb); return x
rms=lambda x: float(np.sqrt((x[np.abs(x)>.02]**2).mean()))
v=rd(R+'fetch/cm0105_heist.mp3',f'atempo={K}')
A=fade(v[:int(34.20/K*SR)]); B=fade(v[int(34.20/K*SR):int(34.80/K*SR)])
s=rd(R+'fetch/tr13_vo.mp3')[int(23.00*SR):int(24.84*SR)]; s=fade(s*(rms(A)/rms(s)))
r=rd(R+'audio/ref_htr_word.mp3')[int(.185*SR):int(3.03*SR)]*0.73
G1,G2,G3=.14,.12,.06
parts=[A,np.zeros(int(G1*SR)),s,np.zeros(int(G2*SR)),B,np.zeros(int(G3*SR)),r,np.zeros(int(.2*SR))]
o=np.concatenate(parts).astype(np.float32)
wavfile.write('vo.wav',SR,o)
subprocess.run(['ffmpeg','-y','-v','error','-i','vo.wav','-b:a','192k',R+'fetch/cm0105_heist_vo2.mp3'],check=True)
src=dict(l2=7.04,l3=12.133,l4=16.853,l5=22.933,l6=29.027,power=1.88,ask=5.04,door=8.8,fail=10.92,bay=14.2,police=19.68,ob=25.04,oc=27.16,share=31.48)
tm={k:round(v_/K-0.05,3) for k,v_ in src.items()}
tm['hook_cut']=3.1
la=len(A)/SR; tm['save']=round(la+G1,3); tm['room']=round(la+G1+len(s)/SR+G2-0.03,3)
tm['ref0']=round(tm['room']+0.03+len(B)/SR+G3,3); tm['dur']=round(len(o)/SR,2)
json.dump(tm,open('timing.json','w'),indent=1); print(tm)
