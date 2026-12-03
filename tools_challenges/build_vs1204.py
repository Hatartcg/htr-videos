import sys, json, subprocess, numpy as np, os
from scipy.io import wavfile
SR=48000; G='/home/claude/gp'; R='/home/claude/htr-videos'
spec=f'{R}/tools_challenges/spec_vs_2026-12-04.json'
ld=lambda f: np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32).astype(np.float64)
o=ld(f'{R}/fetch/ch_vs1205.mp3'); n=ld(f'{R}/fetch/vs1204_new.mp3')
l1=ld('/tmp/v4/L1s.wav')
src=[(o,0,4.12),(l1,0,len(l1)/SR),(o,7.94,14.5),(o,14.5,18.24),(n,3.6,len(n)/SR)]
def trim(x,a):
    e=np.abs(x)>.008; i=np.argmax(e); j=len(x)-np.argmax(e[::-1]); s0=max(0,i-240)
    y=x[s0:j+1200].copy(); f=200; y[:f]*=np.linspace(0,1,f); y[-f:]*=np.linspace(1,0,f); return y,a+s0/SR
segs,starts=zip(*[trim(x[int(a*SR):int(b*SR)],a) for x,a,b in src]); L=[len(s)/SR for s in segs]
print([round(l,2) for l in L])
n_=3; fr=lambda x: round(x*30)/30
sp=json.load(open(spec)); sp['no_reveal']=True; sp['static_intro']=True
INTRO=fr(max(3.3,L[0]+.45)); ask=[fr(L[1+i]+.45) for i in range(n_)]
sp['timing']=dict(intro=INTRO,ask=ask,rev=[.9]*n_,outro=fr(max(4.4,L[-1]+1.4)))
rl=[ask[i]+2.6+.9 for i in range(n_)]
offs=[0.1]+[INTRO+sum(rl[:i])+.2 for i in range(n_)]+[INTRO+sum(rl)+.2]
json.dump(sp,open(spec,'w'),ensure_ascii=False,indent=1)
args=['python3',f'{G}/vs.py',spec]
st=subprocess.run(args+['stills','0.0','1.5','2.7'],capture_output=True,text=True,check=True).stdout.strip().split()
tot=float(st[-1]); vo=np.zeros(int((tot+.5)*SR))
for of,s in zip(offs,segs):
    i=int(of*SR); vo[i:i+len(s)]+=s[:len(vo)-i]
wavfile.write('vo.wav',SR,(np.clip(vo,-1,1)*32767).astype(np.int16))
print('total',tot,'offs',[round(x,2) for x in offs])
subprocess.run(['python3',f'{G}/music.py'],env=dict(os.environ,STYLE=sys.argv[1],BPM=sys.argv[2],KEY=sys.argv[3]),check=True)
cs=[round(c*30)/30 for c in (0,tot/3,2*tot/3,tot)]
for k in range(3): subprocess.run(args+[str(cs[k]),str(cs[k+1]),f'_p{k}.mp4'],check=True)
open('_l.txt','w').write(''.join(f'file _p{k}.mp4\n' for k in range(3)))
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-i','_l.txt','-i','mix.wav','-c:v','copy','-c:a','aac','-b:a','192k','-shortest',f'{R}/videos/challenges/vs_2026-12-04.mp4'],check=True)
print('done')
