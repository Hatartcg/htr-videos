from PIL import Image, ImageDraw, ImageFont
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB,s)
WH=(255,255,255); RED=(248,113,113); TEAL=(94,234,212); SKY=(125,211,252); GR=(148,163,184); GOLDL=(253,186,116)
def bars(name,title,rows,src):
    W,H=1200,517; im=Image.new('RGB',(W,H),(14,18,40)); d=ImageDraw.Draw(im)
    d.text((40,24),title,font=F(36),fill=SKY)
    mx=max(v for _,_,v,_ in rows)
    for i,(n,lab,v,c) in enumerate(rows):
        y=80+i*185; d.text((40,y),n,font=F(44),fill=WH)
        L=int(1100*v/mx); d.rounded_rectangle((40,y+60,40+L,y+150),18,fill=c)
        f=F(60); w=d.textlength(lab,font=f); x=40+L-w-20 if L>w+60 else 40+L+20
        d.text((x,y+72),lab,font=f,fill=(14,18,40) if L>w+60 else c)
    d.text((40,H-40),src,font=F(26),fill=GR); im.save('img/'+name)
bars('record.png','SEALED POKEMON BOX · AUCTION RECORD',
     [('OLD RECORD · Heritage · Sep 2026','$750,000',750000,GR),('NEW RECORD · Goldin · Nov 2026','$1,171,200',1171200,RED)],
     'Sources: ICv2 (Nov 30, 2026), PokeZentrum (Dec 2), Polkastarter')
bars('march.png','1999 BASE SET 1st EDITION BOX · GOLDIN',
     [('MARCH 2026','$427,000',427000,GR),('NOVEMBER 2026','$1,171,200',1171200,RED)],
     'Sources: Goldin results via PokeZentrum (Dec 2, 2026) + Polkastarter')
