from PIL import Image, ImageDraw, ImageFont
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB,s)
WH=(255,255,255); GOLD=(250,204,21); RED=(248,113,113); TEAL=(94,234,212); SKY=(125,211,252); GR=(148,163,184); BL=(96,165,250)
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
card('snap.png',[('POKÉMON SNAP',96,WH),('1999 · JAPAN',52,BL),('A PLAYER\'S PHOTO',40,SKY),('64 MARIO STADIUM BEST PHOTO CONTEST',28,GR)])
card('fifteen.png',[('ONLY 15',140,WH),('CARDS PER PHOTO',52,RED),('GIVEN TO THE WINNERS',38,SKY)],rule=RED)
card('tip.png',[('CHECK THE PRICE',78,WH),('BEFORE YOU SELL',52,TEAL),('OLD JAPANESE PROMOS',36,SKY)],top=(14,48,44),bot=(8,24,26),rule=TEAL)
src=Image.open('slab_raw.png')  # Goldin slab photos via Polkastarter (watermark area x>1030 not used)
src.crop((250,8,618,622)).save('img/hook.png')
src.crop((250,8,1012,622)).save('img/slab.png')
a=src.crop((318,234,554,404)); a.resize((a.width*3,a.height*3),Image.LANCZOS).save('img/photo.png')
card('contest.png',[('BEST PHOTO',96,WH),('CONTEST · JAPAN',52,GOLD),('TOP 5 PHOTOS PRINTED AS CARDS',34,SKY)],rule=GOLD)
