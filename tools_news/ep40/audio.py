import numpy as np, soundfile as sf, json, os
W='/tmp/claude-0/-home-claude-htr-videos/9dee0a13-a2ef-5b4d-8ce3-0eb452c006a3/scratchpad/htr-videos/tools_news/ep40/'; SR=44100
v,_=sf.read(W+'v.wav'); intro,_=sf.read(W+'intro.wav')
def cut(a,b,src):
    s=src[int(a*SR):int(b*SR)].copy(); f=int(.02*SR); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); return s
HE=6.0; A=6.85; END=39.3
hook=cut(0,HE,v); a=cut(A,min(END,len(v)/SR),v); it=cut(0,3.0,intro)
z=lambda s:np.zeros(int(s*SR))
out=np.concatenate([hook,z(.15),it,z(.3),a,z(.2)])
sf.write(W+'voice_full.wav',out,SR)
H=len(hook)/SR; A0=H+.15+3.0+.3
res={'H':round(H,2),'A0':round(A0,2),'off':round(A0-A,2),'total':round(len(out)/SR,2)}
json.dump(res,open(W+'map.json','w')); print(res)
