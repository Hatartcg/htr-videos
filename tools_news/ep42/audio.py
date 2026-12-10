import numpy as np, soundfile as sf, json
SR=44100
v,_=sf.read('v.wav'); intro,_=sf.read('intro.wav'); h2,_=sf.read('h2.wav')
def cut(a,b,src):
    s=src[int(a*SR):int(b*SR)].copy(); f=int(.02*SR); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); return s
HE=4.9; A=5.1  # hook = retake h2 0-HE (انباعت clearer) | intro | main take A-end
hook=cut(0,HE,h2); a=cut(A,len(v)/SR,v); it=cut(0,3.0,intro)
z=lambda s:np.zeros(int(s*SR))
out=np.concatenate([hook,z(.15),it,z(.3),a,z(.2)])
sf.write('voice_full.wav',out,SR)
H=len(hook)/SR; A0=H+.15+3.0+.3
res={'H':round(H,2),'A0':round(A0,2),'off':round(A0-A,2),'total':round(len(out)/SR,2)}
json.dump(res,open('map.json','w')); print(res)
