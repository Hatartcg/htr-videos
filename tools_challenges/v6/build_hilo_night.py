# builds vo.wav + spec timing for hilo_night.py from ONE take (word times from ElevenLabs)
import json, subprocess, numpy as np, scipy.io.wavfile as wf, sys
SR=48000; TEMPO=float(sys.argv[2]) if len(sys.argv)>2 else 1.1
take=sys.argv[1]; W=json.load(open('hilo_el_words.json'))
# segments of the take: (start,end, b_word_time)
S=[(0.0,5.35,None),(5.86,15.2,11.2),(15.46,23.8,20.16),(24.02,30.7,28.64),(31.06,38.95,None)]
def load(a,b):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',take,'-af',f'atempo={TEMPO}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(r,np.float32).copy(); n=int(.01*SR); x[:n]*=np.linspace(0,1,n); x[-n*3:]*=np.linspace(1,0,n*3); return x
segs=[load(a,b) for a,b,_ in S]; L=[len(s)/SR for s in segs]
fr=lambda x: round(x*30)/30
at=[0.12]; q=[]
t=at[0]+L[0]+0.35
for i in (1,2,3):
    qin=fr(t); at.append(qin+0.1); a,b,bw=S[i]
    bt=fr(qin+0.1+(bw-a)/TEMPO); cd=fr(qin+0.1+L[i]+0.15)
    q.append(dict(**{'in':qin,'b':bt,'cd':cd})); t=cd+3.35
END=fr(t); at.append(END+0.1); dur=fr(END+0.1+L[4]+2.2)
vo=np.zeros(int((dur+.5)*SR))
for o,s in zip(at,segs): i=int(o*SR); vo[i:i+len(s)]+=s
vo/=max(1e-6,np.abs(vo).max())/0.9
wf.write('vo.wav',SR,(vo*32767).astype(np.int16))
words=[]
for (a,b,_),o in zip(S,at):
    for w in W:
        m=(w['start']+w['end'])/2
        if a<=m<b: words.append(dict(w=w['text'],s=round(o+(w['start']-a)/TEMPO+.05,2),e=round(o+(w['end']-a)/TEMPO+.05,2)))
json.dump(words,open('words_hilo.json','w'),ensure_ascii=False)
sp=json.load(open('spec_hilo.json')); sp['timing']={'q':q,'end':END}; sp['dur']=dur
json.dump(sp,open('spec_hilo.json','w'),ensure_ascii=False,indent=1)
print('L',[round(x,2) for x in L],'q',q,'END',END,'dur',dur)
