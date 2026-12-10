from PIL import Image, ImageDraw, ImageFont
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB,s)
WH=(255,255,255); RED=(248,113,113); TEAL=(94,234,212); SKY=(125,211,252); GR=(148,163,184); BL=(96,165,250); GRN=(74,222,128)
def card(name, lines, top=(18,30,64), bot=(10,14,36), rule=BL):
    W,H=900,520; im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
    for y in range(H):
        k=y/H; d.line([(0,y),(W,y)],fill=tuple(int(top[i]*(1-k)+bot[i]*k) for i in range(3)))
    tot=sum(s+18 for _,s,_ in lines)+20; y=(H-tot)//2
    for i,(t,s,c) in enumerate(lines):
        f=F(s); w=d.textlength(t,font=f)
        while w>860: s-=4; f=F(s); w=d.textlength(t,font=f)
        d.text(((W-w)/2,y),t,font=f,fill=c); y+=s+18
        if i==1: d.line([(W/2-160,y+2),(W/2+160,y+2)],fill=rule,width=5); y+=20
    im.save('img/'+name)
src=Image.open('gn_raw.jpg').convert('RGB')   # Goldin lot photo (PSA 10 slab, top half) via GeekNative article
src.save('img/hook.png')
src.crop((150,40,1110,777)).save('img/card.png')
a=src.crop((400,170,1035,700)); a.resize((a.width*2,a.height*2),Image.LANCZOS).save('img/art.png')
card('contest.png',[('ART ACADEMY',100,WH),('2015 · FAN ART CONTEST',48,SKY),('WINNING DRAWINGS PRINTED AS CARDS',30,GR)])
card('hundred.png',[('ONLY 100',140,WH),('COPIES PER DRAWING',52,RED),('THE ONLY COPIES EVER MADE',36,SKY)],rule=RED)
card('pop4.png',[('PSA 10',140,WH),('POP 4',96,BL),('ONLY 4 COPIES GRADED GEM MINT 10',30,SKY)])
card('goldin.png',[('GOLDIN 100',110,WH),('DEC 6, 2026',56,GRN),('PIKACHU SOLD: $4,026,000',36,SKY)],top=(14,48,30),bot=(8,24,16),rule=GRN)
card('total.png',[('~$30M',150,WH),('WHOLE AUCTION',52,GRN),('GOLDIN 100 · DEC 2026',36,SKY)],top=(14,48,30),bot=(8,24,16),rule=GRN)
card('tip.png',[('CHECK THE POP',90,WH),('BEFORE YOU BUY A SLAB',48,TEAL),('FEWER COPIES = HIGHER PRICE',34,SKY)],top=(14,48,44),bot=(8,24,26),rule=TEAL)
