from PIL import Image, ImageDraw, ImageFont
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def F(s): return ImageFont.truetype(FB,s)
WH=(255,255,255); GOLD=(250,204,21); RED=(248,113,113); TEAL=(94,234,212); SKY=(125,211,252); GR=(148,163,184)
def card(name, lines, top=(18,30,64), bot=(10,14,36), rule=(248,113,113)):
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
def bars(name):
    W,H=900,520; im=Image.new('RGB',(W,H),(14,18,40)); d=ImageDraw.Draw(im)
    d.text((40,24),'PSA BULK GRADING · PRICE PER CARD',font=F(32),fill=SKY)
    rows=[('BEFORE','$24.99',24.99,GR),('NOW · from Dec 1, 2026','$31.99',31.99,RED)]
    for i,(n,lab,v,c) in enumerate(rows):
        y=90+i*180; d.text((40,y),n,font=F(36),fill=WH)
        L=int(820*v/31.99); d.rounded_rectangle((40,y+52,40+L,y+142),18,fill=c)
        f=F(58); w=d.textlength(lab,font=f); d.text((40+L-w-24,y+66),lab,font=f,fill=(14,18,40))
    d.text((40,H-44),'Sources: Heavy (Dec 2, 2026), PreGradeCards (Dec 1, 2026)',font=F(22),fill=GR)
    im.save('img/'+name)
card('hook.png',[('$31.99',150,WH),('PER CARD',56,RED),('PSA BULK · CHEAPEST TIER',36,SKY),('FROM DEC 1, 2026',32,GR)])
bars('price.png')
card('cap.png',[('50 CARDS',120,WH),('PER MONTH',56,RED),('PER MEMBER · MINIMUM 15 PER ORDER',32,SKY)])
card('wait.png',[('90–110',130,WH),('BUSINESS DAYS',56,RED),('≈ 4–5 MONTHS',40,SKY)])
card('club.png',[('MEMBERS ONLY',84,WH),('COLLECTORS CLUB',52,GOLD),('MAX VALUE $500 PER CARD',38,SKY)],rule=GOLD)
card('tip.png',[('GRADE SMART',84,WH),('COST + WAIT',56,TEAL),('vs VALUE AFTER GRADING',36,SKY)],top=(14,48,44),bot=(8,24,26),rule=TEAL)
