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
# Douane (Dutch customs) press photos, 4 Nov 2026 — left = counterfeit, right = genuine
cmp=Image.open('../../fetch/ep45_cmp.png').convert('RGB'); cmp.save('img/cmp.png')
cmp.crop((0,55,462,672)).save('img/fake.png'); cmp.crop((478,62,940,680)).save('img/real.png')
sz=Image.open('../../fetch/ep45_seized.png').convert('RGB'); sz.save('img/seized.png')
sz.crop((30,0,663,405)).save('img/box.png'); sz.crop((400,410,663,752)).save('img/pack.png'); sz.crop((70,420,390,680)).save('img/cards.png')
card('customs.png',[('DUTCH CUSTOMS',92,WH),('PORT OF ROTTERDAM',50,SKY),('DOUANE · NETHERLANDS',32,GR)],rule=RED)
card('count.png',[('1,719,000',140,WH),('FAKE CARDS',56,RED),('9,300 BOXES · 142,800 PACKS',36,SKY)],rule=RED)
card('stack.png',[('515+ m',160,WH),('IF STACKED',56,SKY),('≈ 3× THE EUROMAST TOWER',36,GR)])
card('destroyed.png',[('DESTROYED',120,WH),('ALL 1.7M CARDS',52,RED),('AFTER THE BRAND OWNER CONFIRMED',30,GR)],top=(48,16,20),bot=(22,8,10),rule=RED)
card('tip.png',[('COMPARE',120,WH),('WITH A REAL CARD',52,TEAL),('PAPER · COLORS · PRINT',38,SKY)],top=(14,48,44),bot=(8,24,26),rule=TEAL)
