import numpy as np, soundfile as sf, json
SR=44100
# take: flow RCxRIlz1pDEBbw5Ksro9 gen fzVc2gz3tyU7HkYt3J1i (318 cr); intro fetch/ep10_htr.mp3 0-3.0; ref audio/ref_htr_word.mp3 0.185-3.03 (approved showroom line)
K=1.08
v,_=sf.read('vk.wav'); intro,_=sf.read('intro.wav'); ref,_=sf.read('ref.wav')
def cut(a,b,src,g=1.0):
    s=src[int(a*SR):int(b*SR)].copy()*g; f=int(.012*SR); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); return s
z=lambda s:np.zeros(int(s*SR))
# source times on the original take; line 6 «والغريب...» (35.9-40.2) dropped for length
pieces=[(7.5,15.45),(15.45,22.81),(22.81,30.85),(30.85,35.75),(40.1,45.6),(45.6,46.36)]  # cut points at RMS minima (v1 cut the onset of «لو» and kept the «و» of the dropped line)
gaps=[0,.08,.08,.08,.12,.06]
out=[cut(0.2/K,7.12/K,v),z(.15),cut(0,3.0,intro),z(.3)]; mp=[]
pos=sum(len(x) for x in out)/SR
for (a,b),g in zip(pieces,gaps):
    a/=K;b/=K; out.append(z(g)); pos+=g; mp.append([round(a,3),round(b,3),round(pos-a,3)]); out.append(cut(a,b,v)); pos+=b-a
out+=[z(.05),cut(0.185,3.03,ref,.73),z(.2)]
o=np.concatenate(out); sf.write('voice_full.wav',o,SR)
json.dump({'K':K,'hook':[0,round((7.12-.2)/K,3),-0.2/K],'intro_at':round((7.12-.2)/K+.15,3),'pieces':mp,'ref_at':round(pos+.05,3),'total':round(len(o)/SR,2)},open('map.json','w'))
print(open('map.json').read())
