import json,re
M=json.load(open('map.json')); K=M['K']; hs,he,ho=M['hook']
src={'take':[w for w in json.load(open('el_words.json')) if not w['text'].startswith('[')],
     'retake':[w for w in json.load(open('el_words_l3.json')) if not w['text'].startswith('[')]}
out=[]
def add(w,s,e): out.append({'w':w,'s':round(s,2),'e':round(e,2),'p':0.99})
for w in src['take']:
    s,e=w['start']/K,w['end']/K
    if e<=he+.01: add(w['text'],s+ho,e+ho)
for name,a,b,off in M['pieces']:
    for w in src[name]:
        s,e=w['start']/K,w['end']/K
        if a-.02<=s<=b: add(w['text'],s+off,e+off)
def even(txt,a,b):
    ws=txt.split(); d=(b-a)/len(ws)
    for i,x in enumerate(ws): add(x,a+i*d,a+(i+.9)*d)
even('وهذه أخبار وأسعار TCG مع هتر',M['intro_at']+.1,M['intro_at']+2.9)
even('في معرضنا في أبحر الجنوبية في العليا سكوير',M['ref_at']+.05,M['ref_at']+2.8)
out.sort(key=lambda x:x['s']); json.dump(out,open('words_mapped.json','w'),ensure_ascii=False)
json.dump([{'word':re.sub(r'[\u064B-\u0652]','',x['w']),'start':x['s'],'end':x['e']} for x in out],open('words_el.json','w'),ensure_ascii=False)
print(' '.join(f"{x['w']}@{x['s']}" for x in out))
