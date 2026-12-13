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
src=Image.open('tag_apr_raw.jpg').convert('RGB')   # SI/CardLadder photo of the April 2026 TAG 8 copy (cert E4450045, $488,000)
src.save('img/slab_apr.png')                          # full slab: only used on the April $488K line
cd=src.crop((78,330,692,1182)); cd.save('img/card.png')   # card only (no label/cert): same card design as the Nov copy
a=src.crop((132,522,640,808)); a.resize((a.width*2,a.height*2),Image.LANCZOS).save('img/art.png')
card('x4.png',[('$488K → $1.83M',96,WH),('SAME CARD · SAME GRADE',46,RED),('APRIL → NOVEMBER 2026',36,SKY)],rule=RED)
card('contest.png',[('PRIZE ONLY',110,WH),('COROCORO COMICS · 1998',46,SKY),('GIVEN TO ILLUSTRATION CONTEST WINNERS',28,GR)])
card('tag8.png',[('TAG 8',150,WH),('NM-MT',64,BL),('NOT THE TOP GRADE (10)',36,SKY)])
card('goldin.png',[('GOLDIN',120,WH),('END OF NOV 2026',52,GRN),('45 BIDS · $1,830,012',40,SKY)],top=(14,48,30),bot=(8,24,16),rule=GRN)
card('tip.png',[('CHECK LAST SALE',84,WH),('SAME CARD · SAME GRADE',46,TEAL),('BEFORE YOU BUY A RARE CARD',34,SKY)],top=(14,48,44),bot=(8,24,26),rule=TEAL)
