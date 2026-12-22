from PIL import Image, ImageDraw, ImageFont
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB,s)
WH=(255,255,255); RED=(248,113,113); SKY=(125,211,252); GR=(148,163,184); BG=(14,18,40)
def bars(name,title,rows,src):
    W,H=1200,517; im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    d.text((40,24),title,font=F(36),fill=SKY)
    mx=max(v for _,_,v,_ in rows)
    for i,(n,lab,v,c) in enumerate(rows):
        y=80+i*185; d.text((40,y),n,font=F(44),fill=WH)
        L=int(1100*v/mx); d.rounded_rectangle((40,y+60,40+L,y+150),18,fill=c)
        f=F(60); w=d.textlength(lab,font=f); x=40+L-w-20 if L>w+60 else 40+L+20
        d.text((x,y+72),lab,font=f,fill=BG if L>w+60 else c)
    d.text((40,H-40),src,font=F(26),fill=GR); im.save('img/'+name)
bars('record.png','SEALED BASE SET 1st EDITION BOX · RECORD',
     [('Goldin · Nov 29, 2026','$1,171,200',1171200,GR),('Heritage · Dec 11, 2026','$1,375,000',1375000,RED)],
     'Sources: Heritage press release (Dec 15), PreGradeCards (Dec 18), ICv2 (Nov 30)')
# pack math
W,H=1200,517; im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
d.text((40,24),'1 BOX = 36 PACKS',font=F(40),fill=SKY)
for i in range(36):
    r,c=divmod(i,12); x=40+c*93; y=90+r*100
    d.rounded_rectangle((x,y,x+78,y+88),10,fill=(239,68,68) if i==0 else (60,70,110))
d.text((40,400),'$1,375,000 ÷ 36 ≈ $38,194 / pack',font=F(52),fill=WH)
d.text((40,H-40),'Price: Heritage (Dec 11, 2026) · 36 packs: PreGradeCards',font=F(26),fill=GR)
im.save('img/packs.png')
