import json
K=1.08; M=json.load(open('map.json'))
W=[w for w in json.load(open('el_words.json')) if not w['text'].startswith('[')]
out=[]
def add(w,s,e): out.append({'w':w,'s':round(s,2),'e':round(e,2),'p':0.99})
for w in W:
    s,e=w['start'],w['end']
    if e<=7.12: add(w['text'],s/K-.2/K,e/K-.2/K); continue
    for a,b,off in M['pieces']:
        if a-.01<=s/K<=b: add(w['text'],s/K+off,e/K+off); break
def even(txt,a,b):
    ws=txt.split(); d=(b-a)/len(ws)
    for i,x in enumerate(ws): add(x,a+i*d,a+(i+.9)*d)
even('وهذه أخبار وأسعار TCG مع هتر',M['intro_at']+.1,M['intro_at']+2.9)
even('في معرضنا في أبحر الجنوبية في العليا سكوير',M['ref_at']+.05,M['ref_at']+2.8)
out.sort(key=lambda x:x['s']); json.dump(out,open('words_mapped.json','w'),ensure_ascii=False)
print(len(out), out[:3], out[-3:])
