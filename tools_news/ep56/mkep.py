import json
R='#ef4444'; G='#22c55e'; CH='Pokémon TCG'; HC='Pokémon in Figures · مارس 2026'
def S(s,e,title,sub,img,chip=CH,acc=R,**k): return dict(s=s,e=e,accent=acc,chip=chip,title=title,sub=sub,img=img,**k)
segs=[
 S(0,0.9,'10 مليار','كرت بوكيمون','fan.png',hook=True,tsize=130),
 S(0.9,2.0,'10 مليار','كرت بوكيمون','ten.png',hook=True,tsize=130),
 S(2.0,3.0,'10 مليار','في سنة وحدة!','art4.png',hook=True,tsize=130),
 S(3.0,4.0,'في سنة وحدة!','أبريل 2025 – مارس 2026','case.png',hook=True,tsize=110),
 dict(s=4.0,e=7.1,accent=R,title='أخبار وأسعار',sub='',img='title'),
 S(7.1,8.5,'أرقام رسمية','Pokémon in Figures','fan.png',HC),
 S(8.5,9.7,'شركة بوكيمون','The Pokémon Company','box.png',HC),
 S(9.7,11.0,'لين آخر مارس','2026','pack.png',HC),
 S(11.0,12.3,'مارس 2026','آخر الأرقام الرسمية','case.png',HC),
 S(12.3,14.7,'من سنة 1996','من أول ما بدت اللعبة','classic.png',HC),
 S(14.7,16.5,'أكثر من 85 مليار','كرت انطبع من 1996','total.png',HC),
 S(16.5,18.0,'85,000,000,000+','كرت بوكيمون','fan.png',HC),
 S(18.0,20.8,'قبلها بسنة','75 مليار كرت','bars1.png',HC),
 S(20.8,22.1,'+10 مليار','زيادة في سنة وحدة','bars.png',HC),
 S(22.1,23.4,'+10 مليار','في سنة وحدة','ten.png',HC),
 S(23.4,26.1,'أكثر من 1 من 9','من كل كروت بوكيمون','ninth.png',HC),
 S(26.1,27.3,'انطبع في سنة','من كل تسعة كروت… واحد','ninth.png',HC),
 S(27.3,28.6,'في هالسنة بس','أبريل 2025 – مارس 2026','ten.png',HC),
 S(28.6,30.3,'أكثر من 90','دولة ومنطقة','world.png',HC),
 S(30.3,31.9,'90+ دولة ومنطقة','تنباع فيها الكروت','box.png',HC),
 S(31.9,34.2,'أول كرت طلع لك؟','تذكر وش كان؟','classic.png','سؤال اليوم'),
 dict(s=34.2,e=35.5,accent=R,title='وش أول كرت طلع لك؟',sub='اكتبه في التعليقات',img='cta'),
 S(35.5,36.5,'اكتبه في التعليقات','أول كرت بوكيمون طلع لك','fan.png','سؤال اليوم'),
 S(36.5,38.3,'زورونا','أبحر الجنوبية · العليا سكوير','show.jpg','معرض HTR · جدة',acc=G),
 S(38.3,40.13,'زورونا','أبحر الجنوبية · العليا سكوير','show2.jpg','معرض HTR · جدة',acc=G),
]
json.dump(dict(total=40.13,date_label='28 ديسمبر 2026',imgdir='img',cta_end='اكتب جوابك في التعليقات',hard_cuts=True,smooth_zoom=0.05,segs=segs),open('episode.json','w'),ensure_ascii=False,indent=1)
D=json.load(open('episode.json')); segs=D['segs']
for t,im in [(13.5,'pack.png'),(19.4,'art4.png'),(24.8,'case.png'),(33.0,'art4.png'),(15.6,'case.png'),(37.4,'case.png'),(39.2,'fan.png'),(34.85,'classic.png')]:
    for i,g in enumerate(segs):
        if g['s']<t<g['e'] and g['img'] not in ('title','cta'):
            segs[i:i+1]=[dict(g,e=t),dict(g,s=t,img=im)]; break
json.dump(D,open('episode.json','w'),ensure_ascii=False,indent=1)
print(len(segs))
