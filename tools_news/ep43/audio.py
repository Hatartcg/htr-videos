import numpy as np, soundfile as sf, json
SR=44100
v,_=sf.read('v.wav'); intro,_=sf.read('intro.wav'); h,_=sf.read('h.wav')
def cut(a,b,src):
    s=src[int(a*SR):int(b*SR)].copy(); f=int(.02*SR); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); return s
z=lambda s:np.zeros(int(s*SR))
# h = new take (hook + price line, 13 Dec, 64 cr) | v = take of 12 Dec (282 cr): line2-4 (5.75-19.85), line6-8 (23.95-end); line1 replaced by h, line5 (x4) dropped (said in the hook)
hook=cut(0,4.55,h); price=cut(5.2,8.6,h); it=cut(0,3.0,intro)
A=cut(5.75,19.85,v); B=cut(23.95,len(v)/SR,v)
out=np.concatenate([hook,z(.15),it,z(.3),price,z(.35),A,z(.35),B,z(.2)])
sf.write('voice_full.wav',out,SR)
P0=4.55+.15+3.0+.3; A0=P0+3.4+.35; B0=A0+14.1+.35
res={'price_off':round(P0-5.2,2),'A_off':round(A0-5.75,2),'B_off':round(B0-23.95,2),'total':round(len(out)/SR,2)}
json.dump(res,open('map.json','w')); print(res)
