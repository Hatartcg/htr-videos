# ep55 graphics: Heritage TCG Signature Auction (Dec 11-12, 2026, sale 7460): 1st Ed sealed Neo boxes
from PIL import Image, ImageDraw, ImageFont
import sys
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB,s)
WH=(255,255,255); RED=(239,68,68); SKY=(125,211,252); GR=(148,163,184); BG=(14,18,40)
src={'destiny':'../../fetch/ep55_tcg563754.jpg','revelation':'../../fetch/ep55_rev.jpg','discovery':sys.argv[1]}
B={}
for k,p in src.items():
    im=Image.open(p).convert('RGB')
    # trim white margins
    import numpy as np
    a=np.asarray(im).astype(int); m=a.sum(2)<735; ys,xs=np.where(m); im=im.crop((xs.min(),ys.min(),xs.max()+1,ys.max()+1))
    im.save(f'img/{k}.png'); B[k]=im
def rounded(im,r):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,im.width-1,im.height-1),r,fill=255); im=im.convert('RGBA'); im.putalpha(m); return im
def bw(im,w): return rounded(im.resize((w,int(im.height*w/im.width)),Image.LANCZOS),12)
def ctext(d,cx,y,s,f,fill):
    w=d.textlength(s,font=f); d.text((cx-w/2,y),s,font=f,fill=fill)
W,H=1200,510
rows=[('destiny','Neo Destiny','$575,000'),('revelation','Neo Revelation','$525,000'),('discovery','Neo Discovery','$350,000')]
def trio(name,hi=None,prices=True):
    im=Image.new('RGBA',(W,H),BG+(255,)); d=ImageDraw.Draw(im)
    for i,(k,n,p) in enumerate(rows):
        cx=200+i*400; c=bw(B[k],360)
        if c.height>300: c=rounded(B[k].resize((int(B[k].width*300/B[k].height),300),Image.LANCZOS),12)
        if hi is not None and i!=hi: c.putalpha(c.getchannel('A').point(lambda v:int(v*.35)))
        im.alpha_composite(c,(cx-c.width//2,20+(300-c.height)//2))
        on=(hi is None or i==hi)
        ctext(d,cx,335,n,F(36),WH if on else GR)
        if prices: ctext(d,cx,395,p,F(56),RED if on else GR)
        else: ctext(d,cx,395,'1st Edition',F(40),SKY if on else GR)
    im.convert('RGB').save('img/'+name)
trio('trio.png',prices=False); trio('trio_p.png'); trio('t1.png',0); trio('t2.png',1); trio('t3.png',2)
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
d.text((40,18),'HERITAGE TCG SIGNATURE AUCTION · DEC 11-12, 2026',font=F(32),fill=SKY)
for i,(k,n,p) in enumerate(rows):
    v=int(p.strip('$').replace(',','')); y=72+i*112; d.text((40,y),n+' · 1st Edition box',font=F(32),fill=WH); L=int(760*v/575000)
    d.rounded_rectangle((40,y+42,40+L,y+98),14,fill=RED); d.text((60+L,y+48),p,font=F(42),fill=WH)
d.text((40,H-92),'3 BOXES = $1,450,000',font=F(58),fill=WH)
d.text((40,H-28),'Sources: Heritage press release (Dec 15) · PreGradeCards (Dec 18)',font=F(20),fill=GR)
im.save('img/board.png')
im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
ctext(d,W//2,40,'WHOLE AUCTION',F(56),SKY); ctext(d,W//2,140,'$15,320,000',F(150),WH); ctext(d,W//2,340,"Heritage's biggest TCG auction",F(48),RED); ctext(d,W//2,430,'Heritage · Dec 11-12, 2026',F(34),GR)
im.save('img/total.png')
