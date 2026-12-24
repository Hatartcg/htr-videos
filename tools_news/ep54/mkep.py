import json
R='#ef4444'; G='#22c55e'; CH='Pokémon · Art Academy'
def S(s,e,title,sub,img,chip=CH,acc=R,**k): return dict(s=s,e=e,accent=acc,chip=chip,title=title,sub=sub,img=img,**k)
segs=[
 S(0,0.75,'$2,040,000','رسمة معجب!','card.png',hook=True,tsize=130),
 S(0.75,1.9,'$2,040,000','رسمة معجب!','art.png',hook=True,tsize=130),
 S(1.9,3.35,'$2,040,000','لبيكاتشو','slab.png',hook=True,tsize=130),
 S(3.35,4.6,'$2,040,000','بيكاتشو Pikamania','board.png',hook=True,tsize=130),
 S(4.6,5.94,'$2,040,000','PSA 10','card.png',hook=True,tsize=130),
 dict(s=5.94,e=9.25,accent=R,title='أخبار وأسعار',sub='',img='title'),
 S(9.25,10.6,'Pikachu Pikamania','بيكاتشو بيكامينيا','card.png'),
 S(10.6,11.8,'Pikachu Pikamania','بيكاتشو بيكامينيا','art.png'),
 S(11.8,13.3,'مسابقة رسم','Pokémon Art Academy','fanart.png'),
 S(13.3,14.95,'سنة 2015','مسابقة رسم من بوكيمون','art.png'),
 S(14.95,16.5,'الرسمات الفايزة','صارت كروت حقيقية','card.png'),
 S(16.5,17.6,'كروت حقيقية','XY Promo','slab.png'),
 S(17.6,19.0,'100 نسخة','لكل فايز','hundred.png'),
 S(19.0,20.3,'100 نسخة','لكل فايز','card.png'),
 S(20.3,22.4,'ما نزلت في الباكات','أبداً','hundred.png'),
 S(22.4,23.6,'PSA 10','تقييم كامل','slab.png','Fanatics Collect · 18 ديسمبر'),
 S(23.6,24.75,'PSA 10','تقييم كامل','card.png','Fanatics Collect · 18 ديسمبر'),
 S(24.75,26.2,'Fanatics Collect','مزاد','board.png','Fanatics Collect · 18 ديسمبر'),
 S(26.2,27.6,'18 ديسمبر','$2,040,000','slab.png','Fanatics Collect · 18 ديسمبر'),
 S(27.6,29.6,'54 مزايدة','$2,040,000','bids.png','Fanatics Collect · 18 ديسمبر'),
 S(29.6,30.9,'أغلى قطعة','في المزاد كله!','top.png','Fanatics Collect · 18 ديسمبر'),
 S(30.9,32.4,'$2,040,000','الأغلى في المزاد','board.png','Fanatics Collect · 18 ديسمبر'),
 S(32.4,34.0,'لو تقدر ترسم كرت…','أي بوكيمون بترسم؟','art.png','سؤال اليوم'),
 dict(s=34.0,e=35.3,accent=R,title='أي بوكيمون بترسم؟',sub='اكتب اسمه',img='cta'),
 S(35.3,36.3,'أي بوكيمون بترسم؟','اكتب اسمه في التعليقات','card.png','سؤال اليوم'),
 S(36.3,38.0,'زورونا','أبحر الجنوبية · العليا سكوير','show.jpg','معرض HTR · جدة',acc=G),
 S(38.0,39.94,'زورونا','أبحر الجنوبية · العليا سكوير','show2.jpg','معرض HTR · جدة',acc=G),
]
json.dump(dict(total=39.94,date_label='25 ديسمبر 2026',imgdir='img',cta_end='اكتب جوابك في التعليقات',hard_cuts=True,smooth_zoom=0.05,segs=segs),open('episode.json','w'),ensure_ascii=False,indent=1)
# v2: extra motivated cuts in the low-motion seconds (pacing + ending)
D=json.load(open('episode.json')); segs=D['segs']
for t,im in [(2.6,'art.png'),(12.5,'card.png'),(25.5,'slab.png'),(28.6,'card.png'),(31.6,'slab.png'),(37.1,'show2.jpg'),(38.9,'show.jpg'),(35.8,'art.png'),(21.3,'card.png'),(18.3,'card.png')]:
    for i,g in enumerate(segs):
        if g['s']<t<g['e'] and g['img'] not in ('title','cta'):
            a=dict(g,e=t); b=dict(g,s=t,img=im); segs[i:i+1]=[a,b]; break
json.dump(D,open('episode.json','w'),ensure_ascii=False,indent=1)
