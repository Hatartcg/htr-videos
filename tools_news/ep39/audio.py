import numpy as np, soundfile as sf, json
W='/tmp/claude-0/-home-claude-htr-videos/d7cb5caf-cd3f-5fc1-abec-2ffa39dad542/scratchpad/ep39/'; SR=44100
v,_=sf.read(W+'v.wav'); intro,_=sf.read(W+'intro.wav')
def cut(a,b,src):
    s=src[int(a*SR):int(b*SR)].copy(); f=int(.02*SR); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); return s
HE=5.62; A=6.02  # hook 0-HE | intro | A-end
hook=cut(0,HE,v); a=cut(A,len(v)/SR,v); it=cut(0,3.0,intro)
z=lambda s:np.zeros(int(s*SR))
out=np.concatenate([hook,z(.15),it,z(.3),a,z(.2)])
sf.write(W+'voice_full.wav',out,SR)
H=len(hook)/SR; A0=H+.15+3.0+.3
res={'H':round(H,2),'A0':round(A0,2),'off':round(A0-A,2),'total':round(len(out)/SR,2)}
try:
    words=json.load(open('../../fetch/asr/ep39_voice.mp3.json')); vw=[]
    for w in words:
        if w['s']<HE: off=0
        elif w['s']>=A-0.05: off=A0-A
        else: continue
        vw.append({'w':w['w'],'s':round(w['s']+off,2),'e':round(w['e']+off,2)})
    iw=[('وهذه',.05,.45),('أخبار',.45,.95),('وأسعار',.95,1.5),('TCG',1.5,2.2),('مع',2.2,2.45),('هتر',2.45,2.95)]
    vw+=[{'w':x,'s':round(H+.15+s,2),'e':round(H+.15+e,2)} for x,s,e in iw]
    vw.sort(key=lambda x:x['s']); json.dump(vw,open('words_video.json','w'),ensure_ascii=False)
except FileNotFoundError: print('no asr words yet')
json.dump(res,open('map.json','w')); print(res)
