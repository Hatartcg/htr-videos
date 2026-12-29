import numpy as np, soundfile as sf, json, sys
SR=44100
# ep58 v2: line 3 replaced by retake (gen IGh0eO93SRu4hXKHz92O, 41 cr; ASR v1 heard «اثنعش» as «صف معش»)
# pieces on ORIGINAL times: hook 0-7.75 | take 8.5-14.44 | retake 0.18-5.68 | take 19.87-38.1 | take 43.2-48.3
K=1.12
v,_=sf.read('vk.wav'); r,_=sf.read('vk_l3.wav'); intro,_=sf.read('intro.wav'); ref,_=sf.read('ref.wav')
def quiet(src,t,w=.12):
    a=max(0,int((t-w)*SR)); b=int((t+w)*SR); seg=src[a:b]; n=int(.02*SR)
    rr=[np.sqrt(np.mean(seg[i:i+n]**2)) for i in range(0,len(seg)-n,int(.005*SR))]
    return (a+int(np.argmin(rr))*int(.005*SR)+n//2)/SR
def cut(a,b,src,g=1.0):
    s=src[int(a*SR):int(b*SR)].copy()*g; f=int(.012*SR); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); return s
z=lambda s:np.zeros(int(s*SR))
hs=0.05/K; he=quiet(v,7.75/K)
out=[cut(hs,he,v),z(.15),cut(0,3.0,intro),z(.3)]
pos=sum(len(x) for x in out)/SR; mp=[]
for src,name,a,b,gap in [(v,'take',8.5,14.44,0),(r,'retake',0.18,5.5,.18),(v,'take',19.87,38.1,.18),(v,'take',43.2,48.3,.12)]:
    bs=quiet(src,a/K); be=quiet(src,b/K,.06)
    if gap: out.append(z(gap)); pos+=gap
    mp.append([name,round(bs,3),round(be,3),round(pos-bs,3)]); out.append(cut(bs,be,src)); pos+=be-bs
out+=[z(.06),cut(0.185,3.03,ref,.73),z(.2)]
o=np.concatenate(out); sf.write('voice_full.wav',o,SR)
json.dump({'K':K,'hook':[round(hs,3),round(he,3),round(-hs,3)],'intro_at':round(he-hs+.15,3),'pieces':mp,'ref_at':round(pos+.06,3),'total':round(len(o)/SR,2)},open('map.json','w'))
print(open('map.json').read())
