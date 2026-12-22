import numpy as np, soundfile as sf, json
SR=44100
# v = ep52 take (flow m8nBYk6xrFZonGHbBuJ3, gen awusoBgZ4leVpUYkqMgk, 305 cr); intro = fetch/ep10_htr.mp3 0-3.0; ref = audio/ref_htr_word.mp3 0.185-3.03 (approved showroom line)
K=1.05  # atempo applied to the take (v105.wav); source times below are on the original take
v,_=sf.read('v105.wav'); intro,_=sf.read('intro.wav'); ref,_=sf.read('ref.wav')
def cut(a,b,src,g=1.0):
    s=src[int(a*SR):int(b*SR)].copy()*g; f=int(.015*SR); s[:f]*=np.linspace(0,1,f); s[-f:]*=np.linspace(1,0,f); return s
z=lambda s:np.zeros(int(s*SR))
# voice pieces (source times) and the gap before each
# tip line (33.05-38.91) dropped for length
pieces=[(a/K,b/K) for a,b in [(7.55,14.76),(14.80,23.31),(23.40,26.44),(26.57,32.93),(38.93,44.59),(44.6,45.08)]]
gaps=[0,.14,.12,.12,.16,.10]
out=[cut(0,7.15/K,v),z(.15),cut(0,3.0,intro),z(.3)]; mp=[]
pos=sum(len(x) for x in out)/SR
for (a,b),g in zip(pieces,gaps):
    out.append(z(g)); pos+=g; mp.append([a,b,round(pos-a,3)]); out.append(cut(a,b,v)); pos+=b-a
out+= [z(.06), cut(0.185,3.03,ref,.73), z(.25)]
o=np.concatenate(out); sf.write('voice_full.wav',o,SR)
json.dump({'K':K,'hook':[0,round(7.15/K,3)],'intro':[round(7.15/K+.15,3),round(7.15/K+3.15,3)],'pieces':mp,'ref_at':round(pos+.06,2),'total':round(len(o)/SR,2)},open('map.json','w'),indent=0); print(open('map.json').read())
