# ------------------------------------------------------------------ RACE (sealed box race, one year of market price)
if TH=='race':
    INK=(16,24,48); ASP=(54,58,70); GRS=(36,150,96); WHT=(255,255,255); RED=(232,48,64); BLU=(40,110,240); PUR=(120,80,230)
    RC=sp['racers']
    for r in RC:
        r['pct']=(r['now']/r['then']-1)*100
        im=Image.open(r['img']).convert('RGB'); im.thumbnail((140,140),Image.LANCZOS); c=rr(164,164,22,WHT+(255,)); c.paste(im,((164-im.width)//2,(164-im.height)//2)); r['tok']=c
    MAXP=max(r['pct'] for r in RC); LCOL=[RED,BLU,PUR,(16,160,150)]
    BG=grad((150,214,255),(226,244,255)); q=ImageDraw.Draw(BG)
    q.rectangle((0,640,W,1480),fill=GRS)
    for i in range(4):
        y=660+i*200; q.rounded_rectangle((40,y,W-40,y+180),24,fill=ASP)
    for j in range(0,820,40):           # finish line (checkered) at x=160
        for k in range(2): q.rectangle((140+k*20,660+j,160+k*20,680+j),fill=WHT if (j//20+k)%2 else INK)
    q.line((930,650,930,1470),fill=WHT,width=8)   # start line
    XS,XF=860,240
    def ease(x): x=cl(x); return 1-(1-x)**2.2
    def frame(t,f,g,sg,u):
        b=BG.copy(); d=ImageDraw.Draw(b)
        sc=((t-sp['go'])*520 if sp['go']<t<sp['fin'] else (0 if t<=sp['go'] else (sp['fin']-sp['go'])*520+(t-sp['fin'])*90))%70
        for i in range(4):
            y=660+i*200
            for x in range(60,W-60,70):
                xx=x+sc-70
                if 180<xx<W-60: d.line((xx,y+90,xx+34,y+90),fill=(120,124,136),width=5)
        d.rounded_rectangle((50,196,1030,316),32,fill=INK); put(b,LP,180,256); put(b,T('سباق البوكسات ٢٠٢٦',76,WHT),610,252)
        d.rounded_rectangle((902,222,1010,290),20,fill=RED if (t>=sp['go'] or int(t*2)%2==0) else (60,14,20)); put(b,T('LIVE',40,WHT,'a'),956,256)
        if sg['v']=='hand': win(b,HAND(f)[60:620],60,340,430,280,30,border=WHT,bw=8,push=.06*ss(u)); put(b,pill(T('من ستريم هتر',36,WHT),INK+(235,),16,6,14),275,600)
        else: win(b,FACE(g)[20:450,90:630],60,340,430,280,30,border=WHT,bw=8); put(b,pill(T('المعلّق: هادي',36,WHT),INK+(235,),16,6,14),275,600)
        d.rounded_rectangle((520,340,1020,620),30,fill=WHT)
        put(b,T('مين كسب أكثر في سنة؟',54,INK),770,400); put(b,T('سعر السوق · TCGplayer',34,(90,100,120),'r'),770,470)
        put(b,T('١٦ ديسمبر ٢٠٢٥  ←  ٢١ ديسمبر ٢٠٢٦',36,(90,100,120),'r'),770,525)
        # lights
        if t<sp['go']+.6:
            n=3
            for i in range(3):
                on=i<n; c=((RED if int(t*2)%2==0 else (60,14,20)) if t<sp['go'] else (40,220,110)) if on else (70,74,86)
                d.ellipse((380+i*120,860,480+i*120,960),fill=c)
            if t>=sp['go']: put(b,T('GO!',210,WHT,'a'),540,1160,pop((t-sp['go'])/.2))
        pr=ease((t-sp['go'])/(sp['fin']-sp['go'])) if t>sp['go'] else 0.
        for i,r in enumerate(RC):
            y=660+i*200+90; x=XS-(XS-XF)*(r['pct']/MAXP)*pr
            if t<sp['go']+.6: x=XS
            jig=9*math.sin(t*14+i*1.7) if sp['go']<t<sp['fin'] else (0 if t<sp['go'] else 4*math.sin(t*5+i))
            put(b,r['tok'],x,y+jig); put(b,pill(T(r['id'],44,WHT,'a'),LCOL[i]+(255,),14,4,16),x+70,y-70)
            if t>=sp['go']+.6:
                v=r['pct']*pr; s=f'+{v:.1f}%'; put(b,pill(T(s,46,WHT,'a'),(0,0,0,150),14,4,16),min(990,x+180) if x+180<1000 else x-180,y+40)
            if t<sp['go']+.6 or t>=sp['fin']+.9: put(b,fitT(r['ar'],44,WHT,420),x-280 if t>=sp['fin'] else 640,y-30) if False else None
        # photo finish
        if sp['fin']<=t<sp['fin']+.9:
            ov=Image.new('RGBA',(W,840),(255,255,255,int(160*(1-(t-sp['fin'])/.9)))); b.paste(ov,(0,650),ov); put(b,pill(T('PHOTO FINISH',90,WHT,'a'),INK+(255,),30,10,24),540,1060)
        # results
        if t>=sp['fin']+.9:
            k=t-sp['fin']-.9; srt=sorted(RC,key=lambda r:-r['pct'])
            d.rounded_rectangle((60,650,1020,1480),36,fill=WHT)
            for j,r in enumerate(srt):
                y=735+j*178; a=pop((k-j*.35)/.3)
                if a<=0: continue
                put(b,T(['١','٢','٣','٤'][j],100,[ (212,160,40) if False else RED,BLU,PUR,(110,116,130)][j]),960,y+20,a)
                put(b,r['tok'],820,y+20,.86*a*(1+.06*math.sin(t*6)*(j==0)))
                put(b,fitT(r['ar'],56,INK,430),490,y-24,a); put(b,fitT(r['en'],28,(110,116,130),470,'r'),490,y+30,a)
                put(b,T(f"${r['then']:,.0f} → ${r['now']:,.0f}",36,(70,78,96),'a'),490,y+72,a)
                put(b,pill(T(f"+{r['pct']:.1f}%",46,WHT,'a'),(GRS if j<3 else (110,116,130))+(255,),14,4,16),150,y+20,a)
            rng=np.random.default_rng(int(t*30)%7)
            for q_ in range(24):
                x=(q_*97+t*60*(1+q_%3))%W; y=(650+(q_*53+t*(240+q_*7))%900); d.rounded_rectangle((x,y,x+14,y+26),4,fill=[RED,BLU,PUR,GRS][q_%4])
            if k>2.2 and t<22.2: put(b,pill(T('الفرق بين الأول والثاني: ١.٤٪ بس!',52,WHT),RED+(255,),26,10,22),540,1540,pop((k-2.2)/.25))
        if 22.2<=t<sp['end']:
            d.rounded_rectangle((60,1480,1020,1600),30,fill=BG.getpixel((5,1500)))
            d.rounded_rectangle((60,1300,1020,1480),30,fill=INK); put(b,fitT('مين بيكسب سباق ٢٠٢٧؟ اكتب اسمه بالتعليقات',56,WHT,900),540,1350); put(b,T('واحفظه قبل لا يتغير السعر',44,(170,200,255)),540,1430)
        if t<sp['go']: put(b,pill(T('واحد منهم طلع +30٪ في سنة.. مين؟',60,WHT),RED+(255,),28,12,24),540,1680)
        cap(b,t,1560,900,WHT,INK+(240,),64)
        endcard(b,t,1640,RED,INK,WHT); return b
    def flash(b,t):
        if sp['fin']-.04<=t<sp['fin']+.08: b.paste((255,255,255),(0,640,W,1480))
        return cutf(b,t,INK)
