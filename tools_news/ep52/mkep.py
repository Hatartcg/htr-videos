import json
R='#ef4444'
def S(s,e,title,sub='',img='box_side.jpg',chip='Pokémon',acc=R,**k): return dict(s=s,e=e,accent=acc,chip=chip,title=title,sub=sub,img=img,**k)
segs=[
 S(0,0.95,'$1,375,000','بوكس بوكيمون مقفول','box_side.jpg','Pokémon · Base Set 1st Edition',hook=True,tsize=120),
 S(0.95,1.75,'$1,375,000','بوكس بوكيمون مقفول','venusaur.jpg','Pokémon · Base Set 1st Edition',hook=True,tsize=120),
 S(1.75,2.6,'$1,375,000','لبوكس واحد ما انفتح!','gotta.jpg','Pokémon · 1999',hook=True,tsize=120),
 S(2.6,3.4,'$1,375,000','لبوكس واحد ما انفتح!','box_side.jpg','Pokémon · 1999',hook=True,tsize=120),
 S(3.4,5.0,'$1,375,000','مقفول من 1999','venusaur.jpg','Heritage · 11 ديسمبر',hook=True,tsize=120),
 S(5.0,6.96,'رقم قياسي!','أغلى بوكس بوكيمون مقفول','record.png','رقم قياسي',hook=True,tsize=110),
 dict(s=6.96,e=10.1,accent=R,title='أخبار وأسعار',sub='',img='title'),
 S(10.1,12.8,'البيس سِت','الإصدار الأول · 1999','box.jpg','Pokémon · Base Set'),
 S(12.8,15.4,'$1,375,000','مزاد Heritage · 11 ديسمبر','box_side.jpg','Heritage Auctions'),
 S(15.4,17.25,'1999','بالتغليف الأصلي','gotta.jpg','Pokémon · 1st Edition'),
 S(17.25,19.8,'والغريب؟','قبله بأقل من أسبوعين...','box_back.jpg','Goldin · 29 نوفمبر'),
 S(19.8,23.55,'$1,171,200','كان هو الرقم القياسي','record.png','Goldin · 29 نوفمبر'),
 S(23.55,25.45,'$1,375,000','أعلى بـ $203,800','box_side.jpg','Heritage · 11 ديسمبر'),
 S(25.45,28.4,'ما عاش أسبوعين!','29 نوفمبر ← 11 ديسمبر','record.png','الرقم القياسي',alt='box_side.jpg'),
 S(28.4,30.6,'36 باكت','في البوكس الواحد','packs.png','Base Set 1st Edition'),
 S(30.6,32.6,'≈ $38,194','للباكت الواحد!','box_side.jpg','سعر الباكت'),
 S(32.6,34.6,'≈ $38,194','للباكت الواحد!','packs.png','سعر الباكت'),
 S(34.6,36.6,'لو معك $1,300,000','تشتري هالبوكس؟','venusaur.jpg','سؤال اليوم'),
 dict(s=36.6,e=40.1,accent=R,title='تشتري هالبوكس؟',sub='اكتب: أشتري أو لا',img='cta'),
 S(40.1,43.68,'زورونا','أبحر الجنوبية · العليا سكوير','show.jpg','معرض HTR · جدة',acc='#22c55e'),
]
ALT={'box.jpg':'gotta.jpg','box_side.jpg':'venusaur.jpg','gotta.jpg':'box_side.jpg','venusaur.jpg':'box_side.jpg','record.png':'box.jpg','packs.png':'venusaur.jpg','box_back.jpg':'box.jpg','show.jpg':'show2.jpg','box_wide.jpg':'box_side.jpg'}
out=[]
for g in segs:
    if g['img'] not in ('title',) and not g.get('hook') and g['e']-g['s']>2.05:
        m=round((g['s']+g['e'])/2,2); a=dict(g,e=m); b=dict(g,s=m)
        if g['img']=='cta': b=dict(g,s=m,img='venusaur.jpg',chip='سؤال اليوم',title='أشتري ✋ أو لا ❌'.replace(' ✋','').replace(' ❌',''),sub='اكتبها في التعليقات')
        else: b['img']=g.pop('alt',None) or ALT.get(g['img'],g['img']); a.pop('alt',None); b.pop('alt',None)
        out+= [a,b]
    else: out.append(g)
segs=out
def sh(t):
    return round(t+ (0.143 if t>=34.5 else 0.076 if t>=14.0 else 0),2)
for g in segs: g['s']=sh(g['s']); g['e']=sh(g['e'])
segs[-1]['e']=43.83
last=segs[-1]; segs[-1]=dict(last,e=42.9); segs.append(dict(last,s=42.9,e=43.83,img='box_side.jpg',title='زورونا',sub='أبحر الجنوبية · العليا سكوير'))
json.dump(dict(total=43.83,date_label='23 ديسمبر 2026',imgdir='img',cta_end='اكتب جوابك في التعليقات',hard_cuts=True,smooth_zoom=0.05,segs=segs),open('episode.json','w'),ensure_ascii=False,indent=1)
