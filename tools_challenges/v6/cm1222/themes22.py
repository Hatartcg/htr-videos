# ------------------------------------------------------------------ COMPLAINT (official complaint form + rubber stamps)
def fz(s0):
    r=subprocess.run(['ffmpeg','-v','error','-ss',str(s0),'-i',SRC,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(1280,720,3)
def cutf(b,t,col):
    for c in sp.get('cuts',[]):
        if c<=t<c+.12: b.paste(col,(0,0,W,H)); put(b,LP,W/2,H/2,1.6)
    return b
def stamp(txt,col,size=110,ang=-10,font='l',w=None):
    tx=T(txt,size,col,font); pw=(w or tx.width)+70; ph=tx.height+44
    im=Image.new('RGBA',(pw,ph),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((4,4,pw-5,ph-5),18,outline=col+(255,),width=10); d.rounded_rectangle((18,18,pw-19,ph-19),10,outline=col+(255,),width=3)
    im.alpha_composite(tx,((pw-tx.width)//2,(ph-tx.height)//2))
    a=np.array(im); n=np.random.default_rng(len(txt)).random(a.shape[:2]); a[...,3]=(a[...,3]*np.where(n<.13,.35,1)).astype(np.uint8)   # worn ink
    return Image.fromarray(a).rotate(ang,expand=True,resample=Image.BICUBIC)
if TH=='complaint':
    NAVY=(27,42,107); RED=(210,35,42); GRN=(15,138,75); PAPER=(244,239,227)
    BG=Image.new('RGB',(W,H),(66,44,32)); q=ImageDraw.Draw(BG); rg=np.random.default_rng(3)
    for y in range(0,H,9): q.line((0,y,W,y+int(rg.integers(-6,6))),fill=tuple(int(v) for v in (66+rg.integers(-10,12),44+rg.integers(-8,9),32+rg.integers(-6,6))),width=5)
    q.rectangle((52,190,1048,1736),fill=(30,20,14)); q.rectangle((40,176,1036,1722),fill=PAPER)
    for y in range(250,1722,64): q.line((40,y,1036,y),fill=(206,214,232),width=2)
    q.line((990,176,990,1722),fill=(232,150,150),width=3)
    FRZ=fz(sp['segs'][0]['s0'])
    ST_N=[stamp('عادي',RED,104,a) for a in (-12,8,-4,14,-9,5,-15,10)]
    ST_OK=stamp('الشكوى مرفوضة!',GRN,120,-8); ST_Q=stamp('وش طلع؟',RED,150,-6)
    FIELDS=[('المشتكي:','HTR'),('ضد:','MEGA EVOLUTION'),('السبب:','ما يعطيني أي شي!')]
    def frame(t,f,g,sg,u):
        b=BG.copy(); d=ImageDraw.Draw(b)
        d.rounded_rectangle((60,196,W-60,326),30,fill=NAVY); put(b,LP,190,261); put(b,T('شكوى رسمية',84,(255,255,255)),620,258); put(b,T('No.0031',40,(170,184,230),'a'),900,300)
        wx,wy,ww,wh=100,680,880,770; v=sg['v']
        if v=='freeze':
            win(b,HAND(FRZ)[60:700],wx,wy,ww,wh,30,blur=26,border=(255,255,255),bw=10,push=.14*ss(t/3.1 if t<3.2 else (t-29.4)/.6))
            win(b,FACE(g)[10:450,150:590],wx+ww-330,wy+24,306,306,153,border=RED,bw=8)
            put(b,ST_Q,W/2,wy+wh/2+40,(1.35-.35*pop(t/.3 if t<3.2 else (t-29.4)/.25)))
        elif v=='face': win(b,FACE(g)[:,100:620],wx,wy,ww,wh,30,push=.05*ss(u),border=(255,255,255),bw=10)
        elif v=='hand':
            win(b,HAND(f)[30:700],wx,wy,ww,wh,30,push=.04*ss(u),border=(255,255,255),bw=10)
            win(b,FACE(g)[10:450,150:590],wx+ww-260,wy+22,236,236,118,border=NAVY,bw=8)
        elif v=='split':
            win(b,FACE(g)[:,60:660],wx,wy,ww,370,30,border=(255,255,255),bw=10); win(b,HAND(f)[80:620],wx,wy+400,ww,370,30,push=.04*ss(u),border=(255,255,255),bw=10)
        # paper clip
        d.rounded_rectangle((150,wy-32,196,wy+68),22,outline=(150,156,170),width=8); d.rounded_rectangle((162,wy-16,184,wy+48),11,outline=(150,156,170),width=6)
        if 13.6<=t<15.0: 
            ov=Image.new('RGBA',(ww,wh),(0,0,0,int(90*ss((t-13.6)/.5)))); b.paste(ov,(wx,wy),ov)
        # stamps «عادي» on the speed-run
        for i,ts in enumerate(sp['stamps']):
            if ts<=t<15.0:
                k=(t-ts)/.16; rng=np.random.default_rng(i); x=wx+170+rng.random()*(ww-340); y=wy+190+rng.random()*(wh-380)
                put(b,ST_N[i],x,y,1.5-.5*pop(k),1. if i>=len([s for s in sp['stamps'] if s<=t])-3 else .35)
        if t>=sp['hit'] and t<21.0:
            k=(t-sp['hit'])/.18; put(b,ST_OK,wx+360,wy+150,(1.6-.6*pop(k))*.72)
        # form fields area
        fy=360
        if 2.7<=t<8.3:
            for i,(a_,v_) in enumerate(FIELDS):
                st=2.9+i*1.6; 
                if t<st: continue
                n=int(len(v_)*cl((t-st)/.9)); y=fy+i*100
                put(b,T(a_,62,(110,116,140)),900,y+40); tx=T(v_[:n] if n else ' ',64 if ar(v_) else 58,NAVY,'l' if ar(v_) else 'a'); b.paste(tx,(int(790-tx.width),int(y+40-tx.height/2)),tx)
                d.line((140,y+82,960,y+82),fill=(150,160,190),width=3)
        elif 8.3<=t<21.0:
            n=len([s for s in sp['stamps'] if s<=t]); d.rounded_rectangle((140,fy,940,fy+250),30,fill=(255,255,255),outline=(220,214,200),width=4)
            put(b,T('عدد الكروت العادية',52,(110,116,140)),540,fy+60)
            put(b,T(f'× {n}',150,RED,'a'),540,fy+168,1+.15*max(0,1-(t-max([s for s in sp['stamps'] if s<=t] or [0]))/.2))
            if t>=sp['hit']: d.rounded_rectangle((140,fy,940,fy+250),30,fill=GRN); put(b,T('هِت!',150,(255,255,255)),540,fy+125,1.4-.4*pop((t-sp['hit'])/.2))
        elif 21.0<=t<23.6:
            put(b,T('ميغا إيفولوشن.. وش رأيك؟',66,NAVY),540,fy+30)
            for j,(lab,c) in enumerate((('١  تصالحه',GRN),('٢  لسه تكرهه',RED))):
                bx=300+j*480 if False else (760 if j==0 else 320); k=pop((t-21.0-j*.15)/.25)
                put(b,pill(T(lab,70,(255,255,255)),c+(255,),34,14,30),bx,fy+150,k)
            put(b,T('اكتب رقمك بالتعليقات',52,(110,116,140)),540,fy+270)
        cap(b,t,wy+wh-70,840,(255,255,255),NAVY+(240,),70)
        endcard(b,t,1590,RED,NAVY,(255,255,255)); return b
    def flash(b,t):
        if sp['hit']-.04<=t<sp['hit']+.1: b.paste((255,255,255),(100,680,980,1450))
        return cutf(b,t,NAVY)
# ------------------------------------------------------------------ LESSON (language-learning app)
def heart(d,cx,cy,r,col):
    d.ellipse((cx-2*r,cy-r*1.3,cx,cy+r*.7),fill=col); d.ellipse((cx,cy-r*1.3,cx+2*r,cy+r*.7),fill=col); d.polygon([(cx-1.86*r,cy+r*.18),(cx+1.86*r,cy+r*.18),(cx,cy+2*r)],fill=col)
if TH=='lesson':
    INK=(238,244,255); GR=(46,196,120); GRD=(28,150,90); COR=(255,75,90); SKY=(28,176,246); BGc=tuple(int(v) for v in __import__('os').environ.get('LBG','92,40,170').split(',')); CARD=tuple(int(v) for v in __import__('os').environ.get('LCARD','120,70,200').split(',')); DIM=(220,205,250)
    BG=Image.new('RGB',(W,H),BGc)
    L={1:('مزيان بزاف','= حلو مرة (زين كثير)'),2:('واعر بزاف','= رهيب مرة'),3:('وش راك داير؟','= كيف حالك؟')}
    def xp(t): return 0 if t<3.0 else 10 if t<5.3 else 20 if t<7.8 else 30 if t<sp['hit'] else 130
    def hearts(t): return 3 if t<17.2 else 2 if t<17.9 else 1 if t<18.6 else 0
    def frame(t,f,g,sg,u):
        b=BG.copy(); d=ImageDraw.Draw(b); k=sg['k']
        # top bar
        d.line((84,232,120,268),fill=(170,180,184),width=8); d.line((84,268,120,232),fill=(170,180,184),width=8)
        pr=cl(t/19.6); d.rounded_rectangle((160,232,700,268),18,fill=(70,30,130)); d.rounded_rectangle((160,232,160+max(36,540*pr),268),18,fill=GR)
        hn=hearts(t); heart(d,760,240,16,COR if hn else (200,206,210)); put(b,T(str(hn),56,COR if hn else (160,166,170),'a'),812,250)
        xv=xp(t); bump=1+.25*max(0,1-abs(t-sp['hit']-.3)/.3); put(b,pill(T(f'XP {xv}',40,(255,255,255),'a'),SKY+(255,),20,8,20),950,250,bump)
        put(b,LP,W/2,340)
        ttl='سعودي يتعلم مغربي.. على الهواء!' if k=='hook' else 'الدرس ١ · اللهجة المغربية'
        put(b,fitT(ttl,70 if k=='hook' else 62,INK,900),W/2,438)
        wx,wy,ww,wh=90,850,900,640; v=sg['v']
        if v=='face': win(b,FACE(g)[:,90:630],wx,wy,ww,wh,40,push=.05*ss(u),border=(150,110,225),bw=6)
        elif v=='hand': win(b,HAND(f)[40:680],wx,wy,ww,wh,40,push=.04*ss(u),border=(150,110,225),bw=6); win(b,FACE(g)[10:450,150:590],wx+24,wy+24,230,230,115,border=GR,bw=8)
        elif v=='split': win(b,FACE(g)[:,60:660],wx,wy,ww,310,40,border=(150,110,225),bw=6); win(b,HAND(f)[80:620],wx,wy+330,ww,310,40,push=.04*ss(u),border=(150,110,225),bw=6)
        # card
        cx0,cy0,cx1,cy1=80,500,1000,810; sh=Image.new('RGBA',(cx1-cx0+40,cy1-cy0+40),(0,0,0,0)); ImageDraw.Draw(sh).rounded_rectangle((20,28,cx1-cx0+20,cy1-cy0+20),40,fill=(0,0,0,40)); b.paste(sh,(cx0-20,cy0-20),sh)
        d.rounded_rectangle((cx0,cy0,cx1,cy1),40,fill=CARD,outline=(150,110,225),width=4)
        if k=='hook':
            d.rounded_rectangle((540,cy0+30,970,cy1-30),30,fill=GR); d.rounded_rectangle((110,cy0+30,520,cy1-30),30,fill=COR)
            put(b,T('سعودي',50,(230,255,240)),755,cy0+90); put(b,T('حلو مرة',92,(255,255,255)),755,cy0+200)
            put(b,T('مغربي',50,(255,230,232)),315,cy0+90); put(b,T('؟؟؟' if t<1.0 else 'مزيان بزاف',92 if t<1.2 else 80,(255,255,255)),315,cy0+200,pop((t-1.0)/.25) if t>=1.0 else 1)
            put(b,pill(T('VS',54,(255,255,255),'a'),(40,16,80,255),18,6,30),530,cy0+155)
        elif k in (1,2,3):
            ph,mn=L[k]; a=pop((t-sg['t0'])/.25); put(b,fitT(ph,104,INK,820),W/2,cy0+100,.9+.1*a); put(b,fitT(mn,56,DIM,820,'r'),W/2,cy0+205)
            if t-sg['t0']>.6:
                kk=ss((t-sg['t0']-.6)/.2); im=pill(T('صح!  +10 XP',50,(255,255,255)),GR+(255,),30,8,24); put(b,im,W/2,cy1-10,kk)
        elif k=='bonus':
            if t<sp['hit']: put(b,T('انتبه.. فيه شي يلمع؟',76,INK),W/2,cy0+155,1+.05*math.sin(t*8))
            else:
                d.rounded_rectangle((cx0,cy0,cx1,cy1),40,fill=COR); a=pop((t-sp['hit'])/.25)
                put(b,T('BONUS!',110,(255,255,255),'a'),W/2,cy0+100,a); put(b,T('هِت بالباك  +100 XP',66,(255,255,255)),W/2,cy0+225,a)
                rng=np.random.default_rng(int(t*3))
                for _ in range(26):
                    x=rng.integers(80,1000); y=rng.integers(840,1480); d.rounded_rectangle((x,y,x+16,y+30),5,fill=[GR,SKY,COR,(140,90,255)][int(rng.integers(0,4))])
        elif k=='over':
            if t<sp['over']: put(b,T('الاختبار النهائي: تكلم مغربي',72,INK),W/2,cy0+155,1+.04*math.sin(t*8))
            else:
                d.rounded_rectangle((cx0,cy0,cx1,cy1),40,fill=(8,12,22)); a=pop((t-sp['over'])/.25)
                put(b,T('GAME OVER',110,COR,'a'),W/2,cy0+105,a); put(b,T('خلصت القلوب.. نسيتها!',62,(255,255,255)),W/2,cy0+225,a)
        elif k=='task':
            put(b,T('مهمتك اليوم',54,(200,255,225)),W/2,cy0+70); put(b,fitT('اكتب «حلو مرة» بلهجة بلدك',82,INK,860),W/2,cy0+165); put(b,T('بالتعليقات',62,COR),W/2,cy0+255)
        cap(b,t,wy+wh-60,840,(255,255,255),(8,12,22,235),70)
        endcard(b,t,1620,GRD,(18,52,59),(255,255,255)); return b
    def flash(b,t):
        if sp['hit']-.04<=t<sp['hit']+.12: b.paste((255,255,255),(0,0,W,H))
        return cutf(b,t,(46,196,120))
