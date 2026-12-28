import json
C='fetch/ep57_cards_big.jpg'; V='fetch/drive/s0036_00.mp4'; V2='fetch/drive/s0036_01.mp4'
SH='tools_news/ep56/img/show.jpg'; SH2='tools_news/ep56/img/show2.jpg'
PK=[160,360,1120,700]   # the 52 recovered packs
BADGE=[420,0,860,330]
def img(t,**k):
    k.setdefault('zoom',0.12); k['zoom']=max(k['zoom'],0.12); return dict(t0=t,kind='img',src=C,box=[1000,700],cy=820,**k)
def cov(t,crop,**k):
    k['zoom']=max(k.get('zoom',0.1),0.11); return dict(t0=t,kind='cover',src=C,crop=crop,**k)
def face(t,ss,src=V,**k): return dict(t0=t,kind='face',src=src,ss=ss,zoom=0.05,**k)
def hands(t,ss,src=V,**k): return dict(t0=t,kind='hands',src=src,ss=ss,x=140,zoom=0.05,**k)
shots=[
 cov(0.0,[380,300,900,720],zoom=0.08),
 face(0.9,12.0),
 cov(2.2,PK,zoom=0.07),
 cov(3.6,[300,380,800,700],zoom=0.06),
 face(4.9,22.0),
 hands(6.0,30.0),
 img(7.6,zoom=0.06,focus=[0.5,0.4]),
 cov(8.4,[160,380,660,700]),
 cov(9.3,BADGE,zoom=0.06),
 cov(10.9,[620,380,1120,700],zoom=0.07),
 cov(11.6,PK,tint=0.1),
 hands(12.6,40.0),
 face(14.1,34.0),
 cov(15.7,[160,380,660,700],zoom=0.06),
 cov(16.5,[620,380,1120,700]),
 hands(17.3,50.0),
 face(18.9,44.0),
 face(19.5,48.0),
 cov(20.3,PK,zoom=0.06,tint=0.12),
 hands(21.8,8.0,src=V2),
 face(23.2,52.0),
 img(24.6,zoom=0.05),
 cov(25.9,BADGE,zoom=0.07),
 cov(27.5,[400,380,900,700],zoom=0.06),
 cov(28.4,PK),
 img(29.4,zoom=0.06,focus=[0.5,0.6]),
 cov(30.3,[300,380,800,700]),
 hands(31.2,20.0,src=V2),
 face(32.8,6.0,src=V2),
 hands(34.1,32.0,src=V2),
 face(35.9,16.0,src=V2),
 cov(36.9,PK,zoom=0.05),
 hands(38.2,44.0,src=V2),
 face(39.5,26.0,src=V2),
 dict(t0=40.5,kind='img',src=SH,box=[1000,1400],cy=860,zoom=0.10),
 dict(t0=41.8,kind='img',src=SH2,box=[1000,1400],cy=860,zoom=0.10),
 hands(42.8,10.0),
]
tags=[
 dict(t0=0.0,t1=2.2,text='$46,000',size=170,y=1100),
 dict(t0=2.2,t1=4.9,text='STOLEN… OFFERED TO THE OWNER?!',size=96,y=1330,box='bg'),
 dict(t0=4.9,t1=5.95,text='$46,000',size=140,y=1100),
 dict(t0=6.0,t1=9.3,text='TCG NEWS',size=130,y=1330,box='bg'),
 dict(t0=9.3,t1=10.9,text='FLORIDA • USA',size=120,y=1060),
 dict(t0=10.9,t1=14.1,text='52 PACKS',size=150,y=1330,box='bg'),
 dict(t0=14.1,t1=15.7,text='UPS CENTER',size=120,y=1060),
 dict(t0=15.7,t1=19.6,text='UPS WORKER',size=120,y=1330,box='bg'),
 dict(t0=19.6,t1=23.2,text='LOCAL CARD SHOP',size=110,y=1330,box='bg'),
 dict(t0=23.2,t1=25.9,text='THE OWNER HIMSELF!',size=110,y=1060),
 dict(t0=25.9,t1=29.4,text='ARRESTED',size=150,y=1330,box='bg'),
 dict(t0=29.4,t1=31.2,text='CARDS RETURNED',size=110,y=1330,box='bg'),
 dict(t0=31.2,t1=34.1,text='TRACK YOUR SHIPMENT',size=100,y=1330,box='bg'),
 dict(t0=34.1,t1=36.9,text='KNOW THE SOURCE',size=110,y=1330,box='bg'),
 dict(t0=36.9,t1=40.5,text='YOUR PRICIEST PACK?',size=100,y=1060),
]
tags.append(dict(t0=42.8,t1=44.0,text='HTR SHOWROOM • JEDDAH',size=96,y=1060,box='bg'))
ep=dict(title='UPS worker stole 52 Pokémon packs ($46,000) — dealer offered them to the owner (Martin County, FL, Nov 2026)',
 words='tools_news/ep57/words_el.json',mix='tools_news/ep57/mix.wav',
 pal=dict(bg='#0b1220',acc='#ef4444',acc2='#b91c1c'),brand='HTR  NEWS',cap_y=1580,cap_size=90,
 merge=[['يو بي إس','UPS'],['يو بي إس…','UPS']],tags=tags,
 breaks=['منك…','للبيع!','TCG','فلوريدا،','بوكيمون','إس…','لصاحبها.','أخذها،','قريب.','الباكات…','نفسه!','الموظف','مسروقات،','لصاحبها.','يدك،','غالية','مصدرها.','شريته؟','بالتعليقات.','زورونا','معرضنا','الجنوبية'],
 shots=shots)
json.dump(ep,open('episode.json','w'),ensure_ascii=False,indent=1)
print(len(shots))
