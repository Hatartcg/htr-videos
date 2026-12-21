import json,os
from specs import S
A='/home/claude/w/htr-videos/fetch/asr/'
mp={'s0317x':'cm1221_s0317x','s0317y':'cm1221_s0317y','s0316b':'cm1221_s0316b'}
for k,sp in S.items():
    o=[]
    for at,p,a,b,g,f in sp['clips']:
        n=os.path.basename(p)[:-4]; n=mp.get(n,n)
        for w in json.load(open(A+n+'.mp3.json')):
            if a-.25<=w['s'] and w['e']<=b+.25 and len(w['w'])<20: o.append(dict(w=w['w'].replace('الاولية','العليا'),s=round(max(at,at+w['s']-a),2),e=round(at+w['e']-a,2),p=w['p']))
    json.dump(o,open(f'words_{k}.json','w'),ensure_ascii=False); print(k,[(w['w'],w['s']) for w in o])
