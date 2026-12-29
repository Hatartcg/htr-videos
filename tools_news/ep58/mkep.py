import json
C='fetch/ep58_gengar_alt.jpg'   # Alt photo of the exact PSA 10 Legendary Collection reverse foil Gengar #11 (cert 139599770)
SH='tools_news/ep56/img/show.jpg'; SH2='tools_news/ep56/img/show2.jpg'
V0,V1,V3,V4='fetch/drive/s2254_00.mp4','fetch/drive/s2254_01.mp4','fetch/drive/s2254_03.mp4','fetch/drive/s2254_04.mp4'
ART=[306,823,1302,1647]; FACE=[480,880,1020,1400]; LABEL=[115,77,1494,498]; GEM=[1100,160,1520,420]; CARD=[153,708,1455,2547]
def slab(t,**k):
    k.setdefault('zoom',0.10); return dict(t0=t,kind='img',src=C,box=[900,1480],cy=840,**k)
def cov(t,crop,**k):
    k['zoom']=max(k.get('zoom',0.1),0.08); return dict(t0=t,kind='cover',src=C,crop=crop,**k)
def face(t,ss,src=V0,**k): return dict(t0=t,kind='face',src=src,ss=ss,zoom=0.05,**k)
def hands(t,ss,src=V1,**k): return dict(t0=t,kind='hands',src=src,ss=ss,x=140,zoom=0.05,**k)
shots=[
 cov(0.0,ART,zoom=0.09),
 face(0.9,6.0),
 slab(3.0,zoom=0.08),
 cov(3.8,LABEL,zoom=0.08),
 face(5.0,20.0),
 cov(6.0,ART,tint=0.15),
 hands(7.1,4.0),
 hands(8.6,30.0,src=V3),
 slab(10.6,zoom=0.07),
 cov(11.5,LABEL,zoom=0.10),
 cov(12.5,ART,zoom=0.10),
 face(14.0,12.0,src=V1),
 hands(15.2,16.0,src=V1),
 cov(16.26,GEM,zoom=0.09),
 cov(17.06,LABEL,zoom=0.10),
 cov(17.96,FACE,zoom=0.10),
 hands(19.36,40.0),
 slab(21.06,zoom=0.10),
 cov(21.96,ART,zoom=0.10),
 face(22.96,26.0,src=V3),
 hands(23.96,20.0,src=V3),
 cov(25.36,ART,zoom=0.08),
 slab(27.36,zoom=0.10),
 cov(28.66,GEM,zoom=0.10),
 face(30.16,40.0,src=V3),
 hands(31.36,10.0,src=V4),
 cov(32.96,FACE,zoom=0.10),
 slab(33.96,zoom=0.10),
 cov(35.26,LABEL,zoom=0.10),
 cov(36.26,ART,zoom=0.10),
 face(37.46,30.0,src=V4),
 hands(38.96,44.0,src=V4),
 slab(40.36,zoom=0.06),
 dict(t0=41.66,kind='img',src=SH,box=[1000,1400],cy=860,zoom=0.16),
 dict(t0=42.3,kind='cover',src=C,crop=[153,708,1455,2547],zoom=0.12),
 dict(t0=42.96,kind='img',src=SH2,box=[1000,1400],cy=860,zoom=0.16),
 hands(44.06,50.0,src=V4),
]
tags=[
 dict(t0=40.0,t1=41.66,text='أرسله لخويك اللي عنده كروت قديمة',size=84,y=1330,box='bg',font='lalezar',color='white'),
 dict(t0=0.0,t1=3.8,text='$1,410,000',size=170,y=1100),
 dict(t0=3.8,t1=7.1,text='6 MONTHS AGO: $408,000',size=100,y=1330,box='bg'),
 dict(t0=7.1,t1=10.6,text='TCG NEWS',size=130,y=1330,box='bg'),
 dict(t0=10.6,t1=12.5,text='GENGAR • REVERSE HOLO',size=96,y=1060),
 dict(t0=12.5,t1=16.26,text='LEGENDARY COLLECTION • 2002',size=90,y=1330,box='bg'),
 dict(t0=16.26,t1=17.96,text='PSA 10',size=160,y=1060),
 dict(t0=17.96,t1=21.06,text='ONLY 12 IN THE WORLD',size=110,y=1330,box='bg'),
 dict(t0=21.06,t1=25.36,text='JUNE 2026: $408,000',size=110,y=1330,box='bg'),
 dict(t0=25.36,t1=30.16,text='DEC 2026: $1,410,000',size=110,y=1330,box='bg'),
 dict(t0=30.16,t1=32.96,text='3X+ IN 6 MONTHS',size=120,y=1060),
 dict(t0=32.96,t1=35.26,text='MOST EXPENSIVE GENGAR EVER',size=96,y=1330,box='bg'),
 dict(t0=35.26,t1=37.46,text='#1 LEGENDARY COLLECTION CARD',size=90,y=1330,box='bg'),
 dict(t0=37.46,t1=40.0,text='NEXT $1M POKÉMON?',size=110,y=1060),
 dict(t0=44.06,t1=45.1,text='HTR SHOWROOM • JEDDAH',size=96,y=1060,box='bg'),
]
ep=dict(title='PSA 10 2002 Legendary Collection reverse holo Gengar #11 — $1,410,000 at Alt (Dec 2026), $408,000 at Fanatics (Jun 2026); pop 12',
 words='tools_news/ep58/words_el.json',mix='tools_news/ep58/mix.wav',
 pal=dict(bg='#140b24',acc='#ef4444',acc2='#b91c1c'),brand='HTR  NEWS',cap_y=1580,cap_size=90,
 merge=[['بي إس إيه عشرة','PSA 10'],['بي إس إيه','PSA']],tags=tags,
 breaks=['PSA 10','دولار…','ألف!','TCG','هولو،','كولكشن','واثنين.','عشرة…','كله،','بهالتقييم.','يونيو،','دولار.','ديسمبر،','آلاف…','شهور!','التاريخ،','كولكشن.','بعده؟','بالتعليقات.','زورونا','معرضنا','الجنوبية'],
 shots=shots)
json.dump(ep,open('episode.json','w'),ensure_ascii=False,indent=1)
print(len(shots))
