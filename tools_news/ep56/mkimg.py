# ep56 graphics: Pokémon TCG production (Pokémon in Figures, as of end of March 2026)
from PIL import Image, ImageDraw, ImageFont
import numpy as np
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB,s)
WH=(255,255,255); RED=(239,68,68); SKY=(125,211,252); GR=(148,163,184); BG=(14,18,40)
W,H=1200,510
def trim(p):
    im=Image.open(p).convert('RGB'); a=np.asarray(im).astype(int); m=a.sum(2)<735; ys,xs=np.where(m)
    return im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
def rounded(im,r=12):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),r,fill=255); im=im.convert('RGBA'); im.putalpha(m); return im
def fit(im,h): return im.resize((int(im.width*h/im.height),h),Image.LANCZOS)
def ctext(d,cx,y,s,f,fill):
    w=d.textlength(s,font=f); d.text((cx-w/2,y),s,font=f,fill=fill)
F_='../../fetch/'
pack=trim(F_+'ep56_pack.jpg'); art4=trim(F_+'ep56_art4.jpg'); case=trim(F_+'ep56_case.jpg'); box=trim(F_+'ep56_box.jpg')
a=np.asarray(art4).copy(); a[a.astype(int).sum(2)>735]=BG; art4=Image.fromarray(a)
zard=Image.open(F_+'ep56_zard.png').convert('RGBA'); pika=Image.open(F_+'ep56_pika.png').convert('RGBA')
def canvas(): im=Image.new('RGBA',(W,H),BG+(255,)); return im,ImageDraw.Draw(im)
def save(im,n): im.convert('RGB').save('img/'+n)
# single product shots on dark bg
for n,src,h in [('art4.png',art4,480),('case.png',case,480),('box.png',box,480),('pack.png',pack,480)]:
    im,d=canvas(); c=rounded(fit(src,h)); im.alpha_composite(c,((W-c.width)//2,(H-c.height)//2)); save(im,n)
# fan of packs (hook)
im,d=canvas(); p=fit(pack,440)
for i,(dx,ang) in enumerate([(-330,14),(-110,5),(110,-5),(330,-14)]):
    r=rounded(p).rotate(ang,expand=True,resample=Image.BICUBIC); im.alpha_composite(r,(W//2+dx-r.width//2,(H-r.height)//2+abs(dx)//12))
save(im,'fan.png')
# 1996 classics
im,d=canvas()
for i,c in enumerate([zard,pika]):
    c=rounded(fit(c,420),14); im.alpha_composite(c,(W//2-c.width-30+i*(c.width+60),20))
ctext(d,W//2,452,'Pokémon TCG · since 1996',F(36),SKY); save(im,'classic.png')
# bars 75B -> 85B
im,d=canvas(); d.text((40,20),'POKÉMON TCG · TOTAL CARDS PRODUCED',font=F(34),fill=SKY)
for i,(lab,v,col) in enumerate([('Mar 2025',75,GR),('Mar 2026',85,RED)]):
    y=110+i*150; L=int(860*v/85); d.text((40,y),lab,font=F(36),fill=WH)
    d.rounded_rectangle((40,y+48,40+L,y+118),16,fill=col); d.text((40+L-340,y+56),f'{v} BILLION+',font=F(44),fill=WH)
d.text((40,H-62),'+10 BILLION IN ONE YEAR',font=F(46),fill=RED)
d.text((40,H-14-20),'',font=F(20),fill=GR); save(im,'bars.png')
im2,d2=canvas(); d2.text((40,20),'POKÉMON TCG · TOTAL CARDS PRODUCED',font=F(34),fill=SKY)
y=110; d2.text((40,y),'Mar 2025',font=F(36),fill=WH); d2.rounded_rectangle((40,y+48,40+int(860*75/85),y+118),16,fill=GR); d2.text((40+int(860*75/85)-340,y+56),'75 BILLION+',font=F(44),fill=WH)
save(im2,'bars1.png')
# total
im,d=canvas(); ctext(d,W//2,40,'CARDS PRINTED SINCE 1996',F(50),SKY); ctext(d,W//2,140,'85,000,000,000+',F(118),WH)
ctext(d,W//2,320,'Pokémon TCG',F(56),RED); ctext(d,W//2,420,'Pokémon in Figures · as of March 2026',F(32),GR); save(im,'total.png')
# ten billion
im,d=canvas(); ctext(d,W//2,40,'PRINTED IN ONE YEAR',F(56),SKY); ctext(d,W//2,140,'≈10,000,000,000',F(112),WH)
ctext(d,W//2,330,'Apr 2025 – Mar 2026',F(50),RED); ctext(d,W//2,420,'Pokémon in Figures',F(32),GR); save(im,'ten.png')
# 1 in 9
im,d=canvas(); c=rounded(fit(Image.open(F_+'ep56_zard.png').convert('RGB'),165),10)
gray=rounded(fit(Image.open(F_+'ep56_zard.png').convert('L').convert('RGB'),165),10); gray.putalpha(gray.getchannel('A').point(lambda v:int(v*.35)))
x0=(W-8*128-c.width)//2
for i in range(9):
    im.alpha_composite(c if i==8 else gray,(x0+i*128,40))
d.rounded_rectangle((x0+8*128-8,32,x0+8*128+c.width+8,40+c.height+8),14,outline=RED,width=6)
ctext(d,W//2,320,'MORE THAN 1 IN 9',F(76),WH); ctext(d,W//2,420,'of all Pokémon cards ever → printed in 1 year',F(36),RED); save(im,'ninth.png')
# 90 countries
im,d=canvas(); ctext(d,W//2,50,'SOLD IN',F(60),SKY); ctext(d,W//2,140,'90+',F(170),WH); ctext(d,W//2,350,'countries & regions',F(64),RED); save(im,'world.png')
print('ok')
