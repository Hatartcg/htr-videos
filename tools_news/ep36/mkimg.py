from PIL import Image, ImageDraw, ImageFont
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB,s)
def card(name, lines, top=(18,52,46), bot=(10,30,40), rule=(250,204,21)):
    W,H=900,520; im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        k=y/H; d.line([(0,y),(W,y)],fill=tuple(int(top[i]*(1-k)+bot[i]*k) for i in range(3)))
    tot=sum(s+18 for _,s,_ in lines)+20; y=(H-tot)//2
    for i,(t,s,c) in enumerate(lines):
        f=F(s); w=d.textlength(t,font=f); d.text(((W-w)/2,y),t,font=f,fill=c); y+=s+18
        if i==1: d.line([(W/2-160,y+2),(W/2+160,y+2)],fill=rule,width=5); y+=20
    im.save('img/'+name)
WH=(255,255,255); GOLD=(250,204,21); RED=(248,113,113); TEAL=(94,234,212); SKY=(125,211,252)
DK=((44,34,10),(20,16,8))
card('halt.png',[('PSA',96,WH),('GRADING STOPPED',52,RED),('ENGLISH MEGA HYPER RARES',32,GOLD),('SINCE NOV 25, 2026',32,SKY)],*DK)
card('foil.png',[('GOLD FOIL',84,GOLD),('MAY DETERIORATE',52,RED),('MANUFACTURING ISSUE · PER PSA',30,SKY)],*DK)
card('nine.png',[('9 CARDS',100,WH),('MEGA CHARIZARD X ex',44,GOLD),('MEGA GRENINJA ex · MEGA RAYQUAZA ex',30,SKY),('+ 6 MORE',30,SKY)],*DK)
card('jp.png',[('JAPANESE',84,WH),('NOT AFFECTED',56,TEAL),('ENGLISH ONLY',34,SKY)])
def compare(name):
    W,H=900,520; im=Image.new('RGB',(W,H),(14,18,40)); d=ImageDraw.Draw(im)
    d.text((40,24),'MEGA RAYQUAZA ex 141/103 · SOLD',font=F(30),fill=SKY)
    rows=[('PSA 10 · BEFORE','~$2,000',(148,163,184)),('PSA 10 · AFTER','$13,000+',GOLD),('UNGRADED','~$200',TEAL)]
    for i,(n,v,c) in enumerate(rows):
        y=90+i*130; d.rounded_rectangle((30,y,870,y+112),24,fill=(34,42,80),outline=c,width=5)
        d.text((60,y+32),n,font=F(42),fill=WH); f=F(60); w=d.textlength(v,font=f); d.text((840-w,y+22),v,font=f,fill=c)
    d.text((40,H-40),'Source: PriceCharting sold listings, Nov 18-29, 2026',font=F(22),fill=(148,163,184))
    im.save('img/'+name)
compare('cmp.png')
card('tip.png',[("DON'T BUY THE HYPE",56,WH),('CHECK RECENT SALES',48,TEAL),('SAME GRADE · SAME COMPANY',32,SKY)])
