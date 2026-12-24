import json
R='#ef4444'; G='#22c55e'; CH='Pokémon · Neo 1st Edition'; HC='Heritage · ديسمبر 2026'
def S(s,e,title,sub,img,chip=CH,acc=R,**k): return dict(s=s,e=e,accent=acc,chip=chip,title=title,sub=sub,img=img,**k)
segs=[
 S(0,0.85,'$1,450,000','3 بوكسات مقفولة','trio.png',hook=True,tsize=130),
 S(0.85,1.9,'$1,450,000','بوكس Neo Destiny','destiny.png',hook=True,tsize=130),
 S(1.9,2.85,'$1,450,000','بوكس Neo Revelation','revelation.png',hook=True,tsize=130),
 S(2.85,3.95,'$1,450,000','بوكس Neo Discovery','discovery.png',hook=True,tsize=130),
 S(3.95,5.0,'3 بوكسات','مقفولة!','trio_p.png',hook=True,tsize=120),
 S(5.0,6.0,'سلسلة Neo','فيرست إديشن','trio.png',hook=True,tsize=110),
 dict(s=6.0,e=9.35,accent=R,title='أخبار وأسعار',sub='',img='title'),
 S(9.35,11.1,'مزاد Heritage','ديسمبر 2026','board.png',HC),
 S(11.1,12.6,'3 بوكسات','1st Edition','trio.png',HC),
 S(12.6,13.6,'فيرست إديشن','1st Edition','destiny.png',HC),
 S(13.6,15.15,'ولا وحدة انفتحت','مقفولة من المصنع','trio_p.png',HC),
 S(15.15,16.5,'Neo Destiny','بوكس فيرست إديشن','destiny.png',HC),
 S(16.5,17.8,'$575,000','Neo Destiny','t1.png',HC),
 S(17.8,19.45,'$575,000','الأغلى بين الثلاثة','destiny.png',HC),
 S(19.45,20.8,'Neo Revelation','بوكس فيرست إديشن','revelation.png',HC),
 S(20.8,22.95,'$525,000','Neo Revelation','t2.png',HC),
 S(22.95,24.3,'Neo Discovery','بوكس فيرست إديشن','discovery.png',HC),
 S(24.3,26.1,'$350,000','Neo Discovery','t3.png',HC),
 S(26.1,27.4,'المزاد كله','Heritage TCG','board.png',HC),
 S(27.4,29.0,'$15,320,000','المزاد كله','total.png',HC),
 S(29.0,30.4,'$15,320,000','رقم قياسي','board.png',HC),
 S(30.4,32.95,'أكبر مزاد TCG','عند Heritage','total.png',HC),
 S(32.95,34.4,'لو تختار بوكس واحد…','أي واحد تاخذ؟','trio_p.png','سؤال اليوم'),
 S(34.4,36.1,'أي واحد تاخذ؟','Destiny · Revelation · Discovery','trio.png','سؤال اليوم'),
 dict(s=36.1,e=37.8,accent=R,title='أي بوكس تاخذ؟',sub='دستني · ريفيليشن · ديسكفري',img='cta'),
 S(37.8,39.75,'أي بوكس تاخذ؟','اكتبه في التعليقات','trio_p.png','سؤال اليوم'),
 S(39.75,41.6,'زورونا','أبحر الجنوبية · العليا سكوير','show.jpg','معرض HTR · جدة',acc=G),
 S(41.6,43.48,'زورونا','أبحر الجنوبية · العليا سكوير','show2.jpg','معرض HTR · جدة',acc=G),
]
json.dump(dict(total=43.48,date_label='26 ديسمبر 2026',imgdir='img',cta_end='اكتب جوابك في التعليقات',hard_cuts=True,smooth_zoom=0.05,segs=segs),open('episode.json','w'),ensure_ascii=False,indent=1)
D=json.load(open('episode.json')); segs=D['segs']
for t,im in [(10.2,'trio_p.png'),(16.0,'t1.png'),(18.6,'board.png'),(20.1,'t2.png'),(22.0,'revelation.png'),(23.6,'t3.png'),(25.2,'discovery.png'),(28.2,'board.png'),(31.6,'board.png'),(33.6,'destiny.png'),(35.2,'revelation.png'),(38.7,'discovery.png'),(40.6,'show2.jpg'),(42.6,'show.jpg'),(5.5,'destiny.png'),(14.4,'destiny.png')]:
    for i,g in enumerate(segs):
        if g['s']<t<g['e'] and g['img'] not in ('title','cta'):
            segs[i:i+1]=[dict(g,e=t),dict(g,s=t,img=im)]; break
json.dump(D,open('episode.json','w'),ensure_ascii=False,indent=1)
