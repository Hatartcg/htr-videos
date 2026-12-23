# ep53 graphics: 3 Pikachu Illustrator copies > $1M each (Nov 30 - Dec 11, 2026)
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB,s)
WH=(255,255,255); RED=(239,68,68); SKY=(125,211,252); GR=(148,163,184); BG=(14,18,40)
card=Image.open('img/card.png').convert('RGB')
def rounded(im,r):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),r,fill=255); im=im.convert('RGBA'); im.putalpha(m); return im
def cardh(h): return rounded(card.resize((int(card.width*h/card.height),h),Image.LANCZOS),12)
def ctext(d,cx,y,s,f,fill):
    w=d.textlength(s,font=f); d.text((cx-w/2,y),s,font=f,fill=fill)
W,H=1200,510
# trio: three copies, grade + price under each
def trio(name,hi=None,prices=True):
    im=Image.new('RGBA',(W,H),BG+(255,)); d=ImageDraw.Draw(im)
    rows=[('TAG 8','$1,830,012','Goldin · Nov 30'),('PSA 6','$1,159,000','Goldin · Dec 6'),('PSA 8','$1,687,500','Heritage · Dec 11')]
    for i,(g,p,w) in enumerate(rows):
        cx=200+i*400; c=cardh(330 if prices else 400)
        if hi is not None and i!=hi: c.putalpha(c.getchannel('A').point(lambda v:int(v*.35)))
        im.alpha_composite(c,(cx-c.width//2,14))
        col=RED if (hi is None or i==hi) else GR
        y=356 if prices else 424
        d.rounded_rectangle((cx-110,y,cx+110,y+56),16,fill=col); ctext(d,cx,y+6,g,F(40),WH)
        if prices: ctext(d,cx,y+68,p,F(44),WH if (hi is None or i==hi) else GR)
    im.convert('RGB').save('img/'+name)
trio('trio.png',prices=False); trio('trio_p.png'); trio('t1.png',0); trio('t2.png',1); trio('t3.png',2)
# board: bars + total
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
d.text((40,18),'PIKACHU ILLUSTRATOR · 3 SALES IN 12 DAYS',font=F(36),fill=SKY)
rows=[('TAG 8 · Goldin · Nov 30',1830012),('PSA 6 · Goldin · Dec 6',1159000),('PSA 8 · Heritage · Dec 11',1687500)]
for i,(n,v) in enumerate(rows):
    y=72+i*118; d.text((40,y),n,font=F(34),fill=WH); L=int(820*v/1830012)
    d.rounded_rectangle((40,y+44,40+L,y+104),14,fill=RED if i!=1 else (248,113,113)); d.text((60+L,y+52),f'${v:,}',font=F(42),fill=WH)
d.text((40,H-86),'TOTAL ≈ $4,676,512',font=F(56),fill=WH)
d.text((40,H-26),'Sources: Sports Illustrated / Card Ladder (Dec 15) · PreGradeCards (Dec 18)',font=F(20),fill=GR)
im.save('img/board.png')
# grade 6 still over $1M
im=Image.new('RGBA',(W,H),BG+(255,)); d=ImageDraw.Draw(im); c=cardh(470); im.alpha_composite(c,(60,20))
d.text((470,40),'PSA 6',font=F(120),fill=RED); d.text((470,190),'$1,159,000',font=F(96),fill=WH); d.text((470,320),'> $1,000,000',font=F(64),fill=SKY)
d.text((470,420),'Goldin · Dec 6, 2026',font=F(36),fill=GR); im.convert('RGB').save('img/six.png')
