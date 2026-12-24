import numpy as np, soundfile as sf, json, sys
SR=44100
# usage: python3 audio.py K hook_end body_start body_end  (times on the ORIGINAL take, seconds)
K=float(sys.argv[1]); HE,BS,BE=map(float,sys.argv[2:5])
v,_=sf.read('vk.wav'); intro,_=sf.read('intro.wav'); ref,_=sf.read('ref.wav')
if v.ndim>1: v=v.mean(1)
if intro.ndim>1: intro=intro.mean(1)
if ref.ndim>1: ref=ref.mean(1)
def quiet(t,w=.12):
    # lowest-RMS point within +-w of t (on the sped-up take)
    a=int((t-w)*SR); b=int((t+w)*SR); seg=v[a:b]; n=int(.02*SR)
    r=[np.sqrt(np.mean(seg[i:i+n]**2)) for i in range(0,len(seg)-n,int(.005*SR))]
    return (a+int(np.argmin(r))*int(.005*SR)+n//2)/SR
def cut(a,b,src,g=1.0):
    s=src[int(a*SR):int(b*SR)].copy()*g; f=int(.012*SR); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); return s
z=lambda s:np.zeros(int(s*SR))
hs=0.05/K if K else 0; he=quiet(HE/K); bs=quiet(BS/K); be=quiet(BE/K,.06)
out=[cut(hs,he,v),z(.15),cut(0,3.0,intro),z(.3)]
pos=sum(len(x) for x in out)/SR
mp=[[round(bs,3),round(be,3),round(pos-bs,3)]]; out.append(cut(bs,be,v)); pos+=be-bs
out+=[z(.06),cut(0.185,3.03,ref,.73),z(.2)]
o=np.concatenate(out); sf.write('voice_full.wav',o,SR)
json.dump({'K':K,'hook':[round(hs,3),round(he,3),round(-hs,3)],'hook_end_orig':HE,'intro_at':round(he-hs+.15,3),'pieces':mp,'ref_at':round(pos+.06,3),'total':round(len(o)/SR,2)},open('map.json','w'))
print(open('map.json').read())
