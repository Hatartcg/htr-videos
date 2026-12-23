import json
R='#ef4444'; G='#22c55e'
def S(s,e,title,sub,img,chip='Pokémon · Pikachu Illustrator',acc=R,**k): return dict(s=s,e=e,accent=acc,chip=chip,title=title,sub=sub,img=img,**k)
segs=[
 S(0,1.0,'+$1,000,000','3 نسخ من نفس الكرت','trio.png',hook=True,tsize=120),
 S(1.0,2.45,'+$1,000,000','بيكاتشو إلستريتر','card.png',hook=True,tsize=120),
 S(2.45,4.0,'+$1,000,000','لكل نسخة!','trio_p.png',hook=True,tsize=120),
 S(4.0,5.5,'3 × $1M+','3 مزادات','board.png','Goldin · Heritage',hook=True,tsize=120),
 S(5.5,6.56,'أقل من أسبوعين!','30 نوفمبر ← 11 ديسمبر','art.png',hook=True,tsize=100),
 dict(s=6.56,e=9.86,accent=R,title='أخبار وأسعار',sub='',img='title'),
 S(9.86,11.9,'النسخة الأولى','تقييم TAG 8','t1.png','Goldin · 30 نوفمبر'),
 S(11.9,14.3,'TAG 8','مزاد Goldin · آخر نوفمبر','slab_apr.png','Goldin · 30 نوفمبر'),
 S(14.3,15.9,'$1,830,012','النسخة الأولى','t1.png','Goldin · 30 نوفمبر'),
 S(15.9,17.4,'$1,830,012','TAG 8','card.png','Goldin · 30 نوفمبر'),
 S(17.4,18.5,'النسخة الثانية','PSA 6 بس!','t2.png','Goldin · 6 ديسمبر'),
 S(18.5,20.0,'PSA 6 بس','تقييم متوسط','six.png','Goldin · 6 ديسمبر'),
 S(20.0,21.45,'Goldin','يوم 6 ديسمبر','t2.png','Goldin · 6 ديسمبر'),
 S(21.45,22.9,'$1,159,000','PSA 6','six.png','Goldin · 6 ديسمبر'),
 S(22.9,24.0,'$1,159,000','فوق المليون!','art.png','Goldin · 6 ديسمبر'),
 S(24.0,25.0,'النسخة الثالثة','PSA 8','t3.png','Heritage · 11 ديسمبر'),
 S(25.0,26.9,'PSA 8','مزاد Heritage','card.png','Heritage · 11 ديسمبر'),
 S(26.9,28.9,'Heritage','يوم 11 ديسمبر','t3.png','Heritage · 11 ديسمبر'),
 S(28.9,30.4,'$1,687,500','PSA 8','trio_p.png','Heritage · 11 ديسمبر'),
 S(30.4,31.75,'$1,687,500','النسخة الثالثة','card.png','Heritage · 11 ديسمبر'),
 S(31.75,33.5,'≈ $4,700,000','المجموع','board.png','3 مزادات'),
 S(33.5,35.0,'≈ $4,700,000','على نفس الكرت!','trio.png','3 مزادات'),
 S(35.0,36.3,'نفس الكرت!','3 نسخ · 3 مزادات','board.png','3 مزادات'),
 S(36.3,38.3,'لو عندك وحدة منها…','تبيعها ولا تخليها؟','card.png','سؤال اليوم'),
 dict(s=38.3,e=39.9,accent=R,title='تبيعها ولا تخليها؟',sub='اكتب: أبيع أو أخلي',img='cta'),
 S(39.9,41.5,'أبيع ولا أخلي؟','اكتبها في التعليقات','art.png','سؤال اليوم'),
 S(41.5,43.3,'زورونا','أبحر الجنوبية · العليا سكوير','show.jpg','معرض HTR · جدة',acc=G),
 S(43.3,45.18,'زورونا','أبحر الجنوبية · العليا سكوير','show2.jpg','معرض HTR · جدة',acc=G),
]
def sh(t): return round(t+(0.15 if t>=41.5 else 0.13 if t>=36.3 else 0.06 if t>=31.75 else 0.05 if t>=9.86 else 0),2)
for g in segs: g['s']=sh(g['s']); g['e']=sh(g['e'])
segs[-1]['e']=45.33
# v3: extra motivated cuts in the low-motion shots (pacing): (split time, image for the second half)
for t,im in [(15.4,'trio_p.png'),(26.4,'art.png'),(28.4,'card.png'),(32.6,'trio_p.png'),(40.6,'card.png'),(42.5,'show2.jpg'),(44.4,'show.jpg'),(1.75,'art.png'),(13.2,'art.png'),(19.3,'card.png'),(34.3,'trio_p.png'),(37.4,'trio.png'),(10.9,'card.png')]:
    for i,g in enumerate(segs):
        if g['s']<t<g['e'] and g['img'] not in ('title','cta'):
            a=dict(g,e=t); b=dict(g,s=t,img=im); segs[i:i+1]=[a,b]; break
json.dump(dict(total=45.33,date_label='24 ديسمبر 2026',imgdir='img',cta_end='اكتب جوابك في التعليقات',hard_cuts=True,smooth_zoom=0.05,segs=segs),open('episode.json','w'),ensure_ascii=False,indent=1)
