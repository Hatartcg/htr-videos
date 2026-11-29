import numpy as np, soundfile as sf, json
W='/tmp/claude-0/-home-claude-htr-videos/a79c7454-cf6a-53d3-b9cc-da95e23d1c86/scratchpad/ep35/'; SR=44100
v,_=sf.read(W+'v.wav'); intro,_=sf.read(W+'intro.wav')
def cut(a,b,src):
    s=src[int(a*SR):int(b*SR)].copy(); f=int(.02*SR); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); return s
# hook 0-5.9 | intro | 6.25-13.98 | (drop 13.98-20.08: unverified "Pokémon cards >$40k / trailers" line) | 20.08-44.66
parts=[(0,5.9),(6.25,13.98),(20.08,44.66)]
hook=cut(0,5.9,v); a=cut(6.25,13.98,v); b=cut(20.08,44.66,v); it=cut(0,3.0,intro)
z=lambda s:np.zeros(int(s*SR))
out=np.concatenate([hook,z(.15),it,z(.3),a,z(.12),b,z(.2)])
sf.write(W+'voice_full.wav',out,SR)
H=len(hook)/SR; A0=H+.15+3.0+.3; B0=A0+len(a)/SR+.12
words=json.load(open('../../fetch/asr/ep35_voice.mp3.json')); vw=[]
for w in words:
    if w['s']<5.9: off=0
    elif 6.0<=w['s']<13.98: off=A0-6.25
    elif w['s']>=20.08: off=B0-20.08
    else: continue
    vw.append({'w':w['w'],'s':round(w['s']+off,2),'e':round(w['e']+off,2)})
iw=[('وهذه',.05,.45),('أخبار',.45,.95),('وأسعار',.95,1.5),('TCG',1.5,2.2),('مع',2.2,2.45),('هتر',2.45,2.95)]
vw+=[{'w':x,'s':round(H+.15+s,2),'e':round(H+.15+e,2)} for x,s,e in iw]
vw.sort(key=lambda x:x['s']); json.dump(vw,open('words_video.json','w'),ensure_ascii=False)
res={'H':round(H,2),'A0':round(A0,2),'B0':round(B0,2),'total':round(len(out)/SR,2)}
json.dump(res,open('map.json','w')); print(res)
