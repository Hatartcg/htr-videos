from PIL import Image, ImageDraw, ImageFont
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB,s)
WH=(255,255,255); RED=(248,113,113); TEAL=(94,234,212); SKY=(125,211,252); GR=(148,163,184); BL=(96,165,250); GRN=(74,222,128); AM=(251,191,36)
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
card('sg.png',[('SINGAPORE',110,WH),('AGE 34',64,AM),('POKÉMON CARD SCAM CASE',32,SKY)])
card('safra.png',[('SAFRA',130,WH),('"WORKS AT SAFRA"',48,RED),('TOLD THE SUPPLIER',34,SKY)],rule=RED)
card('prizes.png',[('PRIZES',130,WH),('FOR A WORK EVENT',48,AM),('POKÉMON CARDS · BULK ORDER',32,SKY)])
card('deposit.png',[('S$6,280',120,WH),('DEPOSIT ONLY',52,RED),('TOOK ALL THE CARDS',36,SKY)],rule=RED)
card('cards.png',[('S$277,474',110,WH),('CARDS TAKEN',52,RED),('NEVER PAID THE REST',34,SKY)],top=(60,18,24),bot=(30,10,14),rule=RED)
card('carousell.png',[('CAROUSELL',100,WH),('PAID UP FRONT',50,AM),('NOTHING DELIVERED',40,RED)])
card('court.png',[('3 DEC 2026',110,WH),('PLEADED GUILTY',52,GRN),('8 CHARGES OF CHEATING',36,SKY)],top=(14,48,30),bot=(8,24,16),rule=GRN)
card('tip.png',[('DONT PAY IT ALL',84,WH),('TO A SELLER YOU DONT KNOW',40,TEAL),('EVEN IF IT LOOKS OFFICIAL',34,SKY)],top=(14,48,44),bot=(8,24,26),rule=TEAL)
card('hook.png',[('S$277K',150,WH),('FOR ONLY S$6K DEPOSIT',46,RED),('POKÉMON CARDS',40,SKY)],top=(60,18,24),bot=(30,10,14),rule=RED)
