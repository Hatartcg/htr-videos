# ep54 graphics: 2015 Art Academy "Pikamania" Pikachu PSA 10 — $2,040,000, Fanatics Collect Premier, Dec 18, 2026, 54 bids
from PIL import Image, ImageDraw, ImageFont
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB,s)
WH=(255,255,255); RED=(239,68,68); SKY=(125,211,252); GR=(148,163,184); BG=(14,18,40); YEL_NO=None
slab=Image.open('../../fetch/ep54_si2.png').convert('RGB'); slab.save('img/slab.png')
card=slab.crop((62,341,604,1089)); card.save('img/card.png')
art=Image.open('../../fetch/ep54_cr_og.jpg').convert('RGB'); art.save('img/art.png')
label=slab.crop((0,0,662,300)); 
def rounded(im,r):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),r,fill=255); im=im.convert('RGBA'); im.putalpha(m); return im
def ch(im,h): return rounded(im.resize((int(im.width*h/im.height),h),Image.LANCZOS),12)
def ctext(d,cx,y,s,f,fill):
    w=d.textlength(s,font=f); d.text((cx-w/2,y),s,font=f,fill=fill)
W,H=1200,510
# hundred: 100 mini cards per winner
im=Image.new('RGBA',(W,H),BG+(255,)); d=ImageDraw.Draw(im); m=ch(card,62)
for r in range(5):
    for c in range(20):
        im.alpha_composite(m,(40+c*56,20+r*70))
d.text((40,380),'100',font=F(110),fill=RED); d.text((300,392),'COPIES PER WINNER',font=F(44),fill=WH); d.text((300,450),'Art Academy 2015 · never in packs',font=F(30),fill=SKY)
im.convert('RGB').save('img/hundred.png')
# price board
im=Image.new('RGBA',(W,H),BG+(255,)); d=ImageDraw.Draw(im); c=ch(slab,480); im.alpha_composite(c,(40,15))
d.text((380,40),'PSA 10',font=F(72),fill=RED); d.text((380,140),'$2,040,000',font=F(110),fill=WH)
d.text((380,290),'Fanatics Collect · Dec 18, 2026',font=F(36),fill=SKY); d.text((380,345),'54 bids · TOP LOT',font=F(44),fill=WH)
d.text((380,440),'Sources: SI/Card Ladder · PreGradeCards · CardsRealm',font=F(22),fill=GR)
im.convert('RGB').save('img/board.png')
# bids
im=Image.new('RGBA',(W,H),BG+(255,)); d=ImageDraw.Draw(im); c=ch(card,470); im.alpha_composite(c,(W-c.width-50,20))
d.text((50,40),'54',font=F(220),fill=RED); d.text((50,300),'BIDS',font=F(90),fill=WH); d.text((50,420),'Fanatics Collect · Dec 18',font=F(36),fill=SKY)
im.convert('RGB').save('img/bids.png')
# top lot
im=Image.new('RGBA',(W,H),BG+(255,)); d=ImageDraw.Draw(im); c=ch(slab,480); im.alpha_composite(c,(W-c.width-50,15))
d.text((50,50),'#1',font=F(200),fill=RED); d.text((50,290),'TOP LOT',font=F(84),fill=WH); d.text((50,400),'Fanatics Collect',font=F(40),fill=SKY); d.text((50,450),'December Premier 2026',font=F(32),fill=GR)
im.convert('RGB').save('img/top.png')
# fan art: art + "2015 fan art contest"
im=Image.new('RGBA',(W,H),BG+(255,)); d=ImageDraw.Draw(im); a=rounded(art.resize((int(art.width*430/art.height),430)),16); im.alpha_composite(a,(30,40))
x=60+a.width; d.text((x,60),'FAN',font=F(80),fill=RED); d.text((x,150),'ART',font=F(80),fill=WH); d.text((x,260),'2015',font=F(70),fill=SKY); d.text((x,350),'Art Academy',font=F(34),fill=GR); d.text((x,395),'contest',font=F(34),fill=GR)
im.convert('RGB').save('img/fanart.png')
