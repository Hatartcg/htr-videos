from PIL import Image, ImageDraw, ImageFont
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB,s)
def card(name, lines, top=(18,52,46), bot=(10,30,40), rule=(239,68,68)):
    W,H=900,520; im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        k=y/H; d.line([(0,y),(W,y)],fill=tuple(int(top[i]*(1-k)+bot[i]*k) for i in range(3)))
    tot=sum(s+18 for _,s,_ in lines)+20; y=(H-tot)//2
    for i,(t,s,c) in enumerate(lines):
        f=F(s); w=d.textlength(t,font=f); d.text(((W-w)/2,y),t,font=f,fill=c); y+=s+18
        if i==1: d.line([(W/2-160,y+2),(W/2+160,y+2)],fill=rule,width=5); y+=20
    im.save('img/'+name)
WH=(255,255,255); RED=(248,113,113); TEAL=(94,234,212); SKY=(125,211,252); GRN=(74,222,128)
card('charged.png',[('INDICTED',84,WH),('2 CHARGED',50,RED),('COLORADO · OCT 29, 2026',34,SKY)],(40,20,30),(20,12,24))
card('total.png',[('$180,000+',96,WH),('STOLEN',46,RED),('TRADING CARDS + TRAILERS',36,SKY)],(40,20,30),(20,12,24))
card('tip1.png',[('BUY FROM A STORE',60,WH),('YOU TRUST',54,TEAL),('SEALED · NOT TAMPERED',32,SKY)])
card('tip2.png',[('RESEALED?',80,WH),('CHECK THE PACK',50,TEAL),('BEFORE YOU OPEN IT',34,SKY)])
def idx(name, hi):
    W,H=900,520; im=Image.new('RGB',(W,H),(14,18,40)); d=ImageDraw.Draw(im)
    d.text((40,24),'CARD MARKET INDEX · 30 DAYS',font=F(30),fill=SKY)
    rows=[('POKEMON','+2.2%',GRN),('ONE PIECE','-4.9%',RED),('LORCANA','-6.0%',RED)]
    for i,(n,v,c) in enumerate(rows):
        y=100+i*135; on=i==hi
        d.rounded_rectangle((30,y,870,y+115),24,fill=(34,42,80) if on else (22,26,52),outline=c if on else None,width=6)
        a=255 if on else 120; col=lambda cc:tuple(int(x*a/255) for x in cc)
        d.text((65,y+28),n,font=F(52),fill=col(WH)); f=F(64); w=d.textlength(v,font=f); d.text((835-w,y+22),v,font=f,fill=col(c))
    d.text((40,H-42),'Source: HobbyCardIndex, Nov 27, 2026',font=F(22),fill=(148,163,184))
    im.save('img/'+name)
idx('idx_pk.png',0); idx('idx_op.png',1); idx('idx_lor.png',2)
card('swap.png',[('FAKE UNIFORM',80,WH),('PACK SWAP',58,RED),('WALMART · COLORADO, USA',34,SKY)],(40,20,30),(20,12,24))
