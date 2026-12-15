import numpy as np, soundfile as sf, json
SR=44100
# v = ep45 take (flow MFbAdJre3vcPrD06uT5V, gen Zxw5pUVdK2qP3SPswrNG, 252 cr); intro = fetch/ep10_htr.mp3 0-3.0
v,_=sf.read('v.wav'); intro,_=sf.read('intro.wav')
def cut(a,b,src):
    s=src[int(a*SR):int(b*SR)].copy(); f=int(.02*SR); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); return s
z=lambda s:np.zeros(int(s*SR))
hook=cut(0,4.85,v); it=cut(0,3.0,intro); rest=cut(5.30,38.30,v)
out=np.concatenate([hook,z(.15),it,z(.3),rest,z(.0)])
sf.write('voice_full.wav',out,SR)
json.dump({'rest_off':round(4.85+.15+3.0+.3-5.30,2),'total':round(len(out)/SR,2)},open('map.json','w')); print(open('map.json').read())
