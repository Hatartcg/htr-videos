import json,os
from specs22 import S
A='/home/claude/htr-videos/fetch/asr/'; SW='/home/claude/htr-videos/fetch/sw/'
def src_words(p):
    n=os.path.basename(p)[:-4]
    if n.startswith('cm1222'):
        return [dict(w=w[0],s=w[1],e=w[2],p=w[3]) for s in json.load(open(SW+n+'.asr.json')) for w in s['w']]
    if n=='cm1226_vo_raw': return [dict(w=a,s=b,e=c,p=.9) for a,b,c in [('البوكسات',3.75,4.3),('المسكرة',4.35,4.95),('قبل',5.2,5.45),('سنة',5.5,5.9),('واليوم',6.2,6.6)]]
    if n=='ref_htr_word': return [dict(w=x,s=0.2+i*.45,e=0.6+i*.45,p=1) for i,x in enumerate('في معرضنا في أبحر الجنوبية في العليا سكوير'.split())]
    return json.load(open(A+n+'.mp3.json'))
for k,sp in S.items():
    o=[]
    for at,p,a,b,g,f in sp['clips']:
        for w in src_words(p):
            if a-.2<=w['s'] and w['e']<=b+.2: o.append(dict(w=w['w'],s=round(at+w['s']-a,2),e=round(at+w['e']-a,2),p=w['p']))
    json.dump(o,open(f'words_{k}.json','w'),ensure_ascii=False); print(k,' '.join(w['w'] for w in o))
