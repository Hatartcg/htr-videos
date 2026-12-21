"""eng.py — content-maker 21 Dec 2026: three NEW stream-reel looks (28/29/30 Dec 20:30), zero credits.
 player: music-player app (cover window, track list 1-4, lyrics line, progress) · gps: navigation map (route, turn banner, arrival)
 surf: surf report (live sea level rising with the luck, layered waves). python3 eng.py <theme> out.mp4 [--en] [--still t]"""
import sys,json,math,subprocess,random
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1080,1920,30; FD='/home/claude/fonts/'
TH=sys.argv[1]; OUT=sys.argv[2]; EN='--en' in sys.argv; STILL=[float(x) for x in sys.argv[sys.argv.index('--still')+1].split(',')] if '--still' in sys.argv else None
from specs import S as SP
sp=SP[TH]; D=sp['dur']; SRC=sp['src']; SEG=sp['segs']
def F(n,s): return ImageFont.truetype(FD+n,s,layout_engine=ImageFont.Layout.RAQM)
def ar(s): return any('\u0600'<=c<='\u06ff' for c in s)
TC={}
def T(s,size,col,font='l',stroke=0,sc=(0,0,0)):
    k=(s,size,col,font,stroke,sc)
    if k not in TC:
        f=F({'l':'font_lalezar.ttf','a':'font_anton.ttf','r':'font_readex_b.ttf'}[font],size); kw={'direction':'rtl'} if ar(s) else {}
        d=ImageDraw.Draw(Image.new('RGBA',(4,4))); b=d.textbbox((0,0),s,font=f,stroke_width=stroke,**kw); p=8
        im=Image.new('RGBA',(int(b[2]-b[0]+2*p),int(b[3]-b[1]+2*p)),(0,0,0,0)); ImageDraw.Draw(im).text((p-b[0],p-b[1]),s,font=f,fill=col,stroke_width=stroke,stroke_fill=sc,**kw); TC[k]=im
    return TC[k]
def fitT(s,size,col,maxw,font='l',**k):
    while T(s,size,col,font,**k).width>maxw: size-=3
    return T(s,size,col,font,**k)
def cl(x): return max(0.,min(1.,x))
def ss(x): x=cl(x); return x*x*(3-2*x)
def pop(x): x=cl(x)-1; return 1+2.4*x**3+1.4*x**2
def put(b,im,cx,cy,s=1.,a=1.):
    if a<=.01 or s<=.02: return
    if abs(s-1)>.004: im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.BICUBIC)
    if a<1: im=im.copy(); im.putalpha(im.getchannel('A').point(lambda v:int(v*a)))
    b.paste(im,(int(cx-im.width/2),int(cy-im.height/2)),im)
def rr(w,h,r,fill,outline=None,ow=0):
    im=Image.new('RGBA',(w,h),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle((0,0,w-1,h-1),r,fill=fill,outline=outline,width=ow); return im
def pill(txt,bg,px=30,py=12,r=26):
    im=rr(txt.width+2*px,txt.height+2*py,r,bg); im.alpha_composite(txt,(px,py)); return im
def mask(w,h,r):
    m=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,2*w-1,2*h-1),2*r,fill=255); return m.resize((w,h),Image.LANCZOS)
MK={}
def win(b,arr,x,y,w,h,r=36,push=0.,blur=0,border=None,bw=8):
    """arr: source crop (np rgb). cover-fit into w×h with smooth sub-pixel push."""
    ah,aw=arr.shape[:2]; k=max(w/aw,h/ah)*(1+push); M=np.array([[k,0,w/2-k*aw/2],[0,k,h/2-k*ah/2]],np.float32)
    o=cv2.warpAffine(arr,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if blur: o=cv2.GaussianBlur(cv2.resize(cv2.resize(o,(max(2,w//blur),max(2,h//blur)),interpolation=cv2.INTER_AREA),(w,h),interpolation=cv2.INTER_NEAREST),(0,0),3)
    if border: 
        kk=('b',w,h,r,border,bw)
        if kk not in MK: MK[kk]=rr(w+2*bw,h+2*bw,r+bw,border+(255,))
        b.paste(MK[kk],(x-bw,y-bw),MK[kk])
    kk=(w,h,r)
    if kk not in MK: MK[kk]=mask(w,h,r)
    b.paste(Image.fromarray(o),(x,y),MK[kk])
def reader(s0,speed):
    pr=subprocess.Popen(['ffmpeg','-nostdin','-v','quiet','-ss',f'{s0:.3f}','-i',SRC,'-an','-vf',f'setpts=(PTS-STARTPTS)/{speed},fps={FPS},eq=saturation=1.12:contrast=1.05:brightness=0.02','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
    last=None
    while True:
        r=pr.stdout.read(720*1280*3)
        if len(r)<720*1280*3: break
        last=np.frombuffer(r,np.uint8).reshape(1280,720,3); yield last
    while True: yield last
FACE=lambda f:f[0:455]            # ticker (466-528) is never inside a crop
HAND=lambda f:f[540:1276]
LOGO=Image.open('/home/claude/w/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA'); LOGO=LOGO.resize((190,int(190*LOGO.height/LOGO.width)),Image.LANCZOS)
LP=rr(232,LOGO.height+28,24,(255,255,255,255)); LP.alpha_composite(LOGO,(21,14))
def cap(b,t,cy,maxw,col,bg,size=74,encol=(255,255,255),enbg=(20,20,30,235)):
    for c in sp['caps']:
        if c[0]<=t<c[1]:
            tx=fitT(c[2],size,col,maxw); im=pill(tx,bg,34,16,30); put(b,im,W/2,cy,.86+.14*pop((t-c[0])/.22))
            if EN and len(c)>3: put(b,pill(fitT(c[3],40,encol,maxw,'r'),enbg,24,10,16),W/2,cy+im.height/2+44)
def endcard(b,t,cy,c1,c2,bg):
    e=sp['end']
    if t<e: return
    a=ss((t-e)/.25); im=rr(860,262,44,bg+(250,)); 
    x=T('معرض HTR',112,c1); im.alpha_composite(x,((860-x.width)//2,14)); y=fitT('أبحر الجنوبية · العليا سكوير',62,c2,800); im.alpha_composite(y,((860-y.width)//2,160)); put(b,im,W/2,cy,.92+.08*pop((t-e)/.3),a)
    if EN: put(b,pill(T('HTR showroom · South Abhur, Al Olaya Square',34,(255,255,255),'r'),(20,20,30,235),22,9,16),W/2,cy+172)
def grad(c0,c1):
    y=np.linspace(0,1,H)[:,None,None]; return Image.fromarray(np.broadcast_to((np.array(c0)*(1-y)+np.array(c1)*y),(H,W,3)).astype(np.uint8))
# ------------------------------------------------------------------ PLAYER
if TH=='player':
    INK=(38,18,66); HOT=(255,64,110); LIL=(206,186,255); CR=(255,246,240)
    BGS=[grad((222,206,255),(255,214,200)),grad((255,206,214),(206,226,255)),grad((200,236,232),(226,206,255)),grad((255,222,196),(232,196,248))]
    TR=[('Vikavolt','VIKAVOLT'),("Iono's Kilowattrel",''),("Iono's Bellibolt ex",''),('Sprigatito ex','')]
    def frame(t,f,g,sg,u):
        b=BGS[sg.get('bg',0)].copy(); d=ImageDraw.Draw(b); k=sg['trk']
        d.rounded_rectangle((60,196,W-60,1660),56,fill=CR)
        put(b,LP,W/2,254); put(b,T('NOW PLAYING',34,(140,120,170),'a'),200,254)
        d.ellipse((880,238,912,270),fill=HOT if int(t*2)%2 else (255,170,190)); put(b,T('LIVE',34,HOT,'a'),950,254)
        wx,wy,ww,wh=100,326,880,760
        if sg['v']=='face': win(b,FACE(g)[:,sg.get('fx',150):sg.get('fx',150)+527],wx,wy,ww,wh,40,push=sg.get('push',.05)*ss(u))
        elif sg['v']=='hand': win(b,HAND(f)[40:660],wx,wy,ww,wh,40,push=.05*ss(u)); win(b,FACE(g)[20:440,190:610],wx+22,wy+22,240,240,120,border=CR,bw=8)
        if t<sp['hook']:
            put(b,pill(T('لبس النظارة..',92,(255,255,255)),HOT+(255,),36,12,34),W/2,wy+wh-150); put(b,pill(T('وطلعت ٤ هِتس؟!',104,INK),(255,255,255,255),36,12,34),W/2,wy+wh-20)
        # track title
        ty=1170 if t>=sp['hook'] else 1200
        if sg.get('title') and t>=sp['hook']:
            x=fitT(sg['title'],84,INK,640,'l' if ar(sg['title']) else 'a'); b.paste(x,(110,ty-x.height//2),x)
            put(b,T(sg['sub'],36,(140,120,170),'r'),110+T(sg['sub'],36,(140,120,170),'r').width/2,ty+72)
        if t<sp['hook']:
            x=fitT('أقوى تراك؟ اكتب رقمه ١–٤',64,INK,680); b.paste(x,(110,ty-x.height//2+14),x)
        # heart (like) – fills on the like cue
        lk=t>=sp['like']; s=1+.35*max(0,1-abs(t-sp['like']-.15)/.15) if lk else 1
        hx,hy=920,ty+10; r=24*s; col=HOT if lk else (190,176,206)
        d.ellipse((hx-2*r,hy-r*1.3,hx,hy+r*.7),fill=col); d.ellipse((hx,hy-r*1.3,hx+2*r,hy+r*.7),fill=col); d.polygon([(hx-1.86*r,hy+r*.18),(hx+1.86*r,hy+r*.18),(hx,hy+2*r)],fill=col)
        # progress
        py=1312; d.rounded_rectangle((110,py,970,py+14),7,fill=(222,210,236)); px=110+860*t/D; d.rounded_rectangle((110,py,px,py+14),7,fill=HOT); d.ellipse((px-17,py-10,px+17,py+24),fill=HOT)
        # equaliser instead of numbers
        for i in range(30):
            h=8+34*abs(math.sin(t*5.2+i*1.7)*math.sin(t*3.1+i*.6)); x=120+i*28.7; d.rounded_rectangle((x,1396-h/2,x+12,1396+h/2),6,fill=(255,150,176) if i/30<t/D else (222,210,236))
        # four hit slots
        for i in range(4):
            x=236+i*203; on=i<k; cur=(i==k-1); rr_=46*(1+.12*max(0,1-(t-sp['trk_t'][i])/.4) if on and t>=sp['trk_t'][i] else 1)
            d.ellipse((x-rr_,1530-rr_,x+rr_,1530+rr_),fill=(INK if on else (232,222,242))); put(b,T(str(i+1),58,(255,255,255) if on else (180,166,200),'a'),x,1530)
            if cur: d.ellipse((x-60,1470,x+60,1590),outline=HOT,width=6)
        put(b,T('HITS',26,(140,120,170),'a'),118,1530)
        cap(b,t,1012 if t>=sp['hook'] else -400,820,(255,255,255),INK+(245,),70)
        endcard(b,t,960,HOT,INK,(255,255,255)); return b
# ------------------------------------------------------------------ GPS
if TH=='gps':
    LAND=(98,128,160); ROAD=(255,255,255); BLUE=(38,110,255); GREEN=(8,128,92); INK=(24,34,52); RED=(236,52,72)
    random.seed(4); MW,MH=1500,5200
    MAP=Image.new('RGB',(MW,MH),LAND); d=ImageDraw.Draw(MAP)
    for _ in range(46):
        x,y=random.randint(-80,MW),random.randint(0,MH); d.rounded_rectangle((x,y,x+random.randint(120,340),y+random.randint(100,300)),24,fill=random.choice([(84,140,132),(112,140,176),(120,132,158),(70,112,168)]))
    for y in range(120,MH,310): d.line((0,y+random.randint(-40,40),MW,y+random.randint(-60,60)),fill=(140,166,192),width=54); 
    for x in (180,620,1010,1380): d.line((x,0,x+random.randint(-80,80),MH),fill=(140,166,192),width=46)
    pts=[(750,5200),(750,4300),(430,4000),(430,3300),(1040,2900),(1040,2100),(620,1800),(620,1100),(750,900),(750,0)]
    P=[]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        n=int(math.hypot(x1-x0,y1-y0)/6)
        P+= [(x0+(x1-x0)*i/n,y0+(y1-y0)*i/n) for i in range(n)]
    A=np.array(P); ker=np.ones(45)/45; A=np.stack([np.convolve(np.pad(A[:,j],22,'edge'),ker,'valid') for j in(0,1)],1)
    L=[tuple(p) for p in A]; d.line(L,fill=(255,255,255),width=74,joint='curve'); d.line(L,fill=(150,186,255),width=46,joint='curve'); d.line(L,fill=BLUE,width=30,joint='curve')
    def arrow(kind,sz=112):
        im=Image.new('RGBA',(sz*2,sz*2),(0,0,0,0)); q=ImageDraw.Draw(im); c=(255,255,255,255)
        if kind=='up': q.line((sz,sz*1.7,sz,sz*.7),fill=c,width=34); q.polygon([(sz*.45,sz*.85),(sz*1.55,sz*.85),(sz,sz*.18)],fill=c)
        elif kind=='pin': q.ellipse((sz*.4,sz*.2,sz*1.6,sz*1.4),fill=c); q.polygon([(sz*.5,sz*1.1),(sz*1.5,sz*1.1),(sz,sz*1.9)],fill=c); q.ellipse((sz*.75,sz*.55,sz*1.25,sz*1.05),fill=GREEN+(255,))
        else:
            q.line((sz*.7,sz*1.7,sz*.7,sz*.8,),fill=c,width=34); q.line((sz*.62,sz*.8,sz*1.3,sz*.8),fill=c,width=34); q.polygon([(sz*1.2,sz*.3),(sz*1.2,sz*1.3),(sz*1.85,sz*.8)],fill=c)
            if kind=='left': im=im.transpose(Image.FLIP_LEFT_RIGHT)
        return im.resize((sz,sz),Image.LANCZOS)
    AR_={k:arrow(k) for k in('up','right','left','pin')}
    def frame(t,f,g,sg,u):
        pr=np.interp(t,[0,2.8,sp['arr'],D],[.14,.20,.68,.70]); i=int(pr*(len(L)-1)); px,py=L[i]
        ox=min(max(px-540,0),MW-W); oy=min(max(py-1345,0),MH-H); b=MAP.crop((int(ox),int(oy),int(ox)+W,int(oy)+H)); d=ImageDraw.Draw(b)
        # banner
        nb=next(n for n in sp['nav'] if n[0]<=t<n[1]); bc=RED if nb[2]=='pin' and t<2.8 else GREEN
        d.rounded_rectangle((50,206,1030,440),44,fill=bc); put(b,AR_[nb[2]],930,322,.9+.1*pop((t-nb[0])/.25))
        put(b,fitT(nb[3],88,(255,255,255),720),470,292); put(b,fitT(nb[4],48,(214,255,236) if bc==GREEN else (255,226,230),720,'r'),470,384)
        v=sg['v']; wy=480
        if v=='hand': win(b,HAND(f)[30:700],70,wy,940,840,44,push=.05*ss(u),border=(255,255,255),bw=10,blur=sg.get('blur',0))
        elif v=='face': win(b,FACE(g)[:,110:620],70,wy,940,840,44,push=.05*ss(u),border=(255,255,255),bw=10)
        if t<2.8:
            put(b,T('؟',420,(255,255,255),stroke=16,sc=INK),540,wy+400,1+.03*math.sin(t*5))
        # puck with his face on the route
        cx,cy=px-ox,py-oy
        if v!='face':
            d.ellipse((cx-116,cy-116,cx+116,cy+116),fill=(255,255,255)); d.ellipse((cx-106,cy-106,cx+106,cy+106),fill=BLUE); win(b,FACE(g)[20:440,180:600],int(cx-94),int(cy-94),188,188,94)
        else:
            r=60; d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(255,255,255)); d.polygon([(cx,cy-42),(cx-32,cy+32),(cx,cy+14),(cx+32,cy+32)],fill=BLUE)
        # bottom ETA bar
        d.rounded_rectangle((50,1478,1030,1652),44,fill=(255,255,255)); put(b,LP,190,1565)
        left=max(0,sp['arr']-t); put(b,T('ARRIVED' if left<=0 else f'0:{int(math.ceil(left)):02d}',84,GREEN if left<=0 else INK,'a'),800,1540); put(b,T('وصلت' if left<=0 else 'باقي على الوصول',38,(110,120,140),'r'),800,1616)
        cap(b,t,1180-(56 if EN else 0),900,(255,255,255),INK+(245,),76); endcard(b,t,1160-(50 if EN else 0),GREEN,INK,(255,255,255)); return b
# ------------------------------------------------------------------ SURF
if TH=='surf':
    NAVY=(8,52,84); CORAL=(255,94,72); SAND=(255,240,214); SKY0=(255,196,170); SKY1=(255,238,214)
    BG=grad(SKY0,SKY1); q=ImageDraw.Draw(BG); q.ellipse((640,120,1040,520),fill=(255,150,120))
    X=np.arange(0,W+20,20)
    def wave(d,y,amp,wl,ph,col,foam=None):
        ys=y+amp*np.sin(X/wl+ph)+amp*.35*np.sin(X/wl*2.3+ph*1.7); p=list(zip(X.tolist(),ys.tolist())); d.polygon(p+[(W+20,H),(0,H)],fill=col)
        if foam: d.line(p,fill=foam,width=10,joint='curve')
    def frame(t,f,g,sg,u):
        b=BG.copy(); d=ImageDraw.Draw(b); lv=float(np.interp(t,*zip(*sp['level']))); y=1700-lv*9.2
        wave(d,y-70,30,150,t*1.5,(120,214,214)); wave(d,y,34,120,-t*1.9,(38,172,188),(255,255,255))
        # header
        d.rounded_rectangle((50,196,1030,316),36,fill=NAVY); put(b,LP,176,256); put(b,T('نشرة الحظ',80,(255,255,255)),545,256); 
        gc=CORAL if lv>70 else (38,172,188); d.rounded_rectangle((780,212,1012,300),26,fill=gc); put(b,T(f'{int(round(lv))}%',62,(255,255,255),'a'),896,256)
        v=sg['v']
        if v=='face': win(b,FACE(g)[:,110:630],80,352,920,804,46,push=.05*ss(u),border=(255,255,255),bw=10); 
        elif v=='split': win(b,FACE(g),80,352,920,520,46,push=.04*ss(u),border=(255,255,255),bw=10); win(b,HAND(f)[60:560],80,898,920,560,46,push=.04*ss(u),border=(255,255,255),bw=10)
        elif v=='hand': win(b,HAND(f)[20:720],80,352,920,1000,46,push=.05*ss(u),border=(255,255,255),bw=10); win(b,FACE(g)[20:440,180:600],104,376,270,270,135,border=CORAL,bw=8)
        wave(d,max(y+120,1500),26,100,t*2.4+1,(14,120,150),(214,248,246)); wave(d,max(y+230,1610),22,140,-t*2.1,NAVY)
        if t<sp['hook']:
            put(b,pill(T('حظ.. مو طبيعي!',118,(255,255,255)),CORAL+(255,),40,14,36),W/2,1236); put(b,pill(T('شوف آخر كرت',70,NAVY),(255,255,255,255),30,10,28),W/2,1386)
        put(b,fitT(sg.get('lab','مستوى الحظ'),66,(255,255,255),860),W/2,1640)
        cap(b,t,sg.get('cy',1300),880,(255,255,255),NAVY+(245,),78); endcard(b,t,1240,CORAL,NAVY,(255,255,255)); return b
def flash(b,t):
    for x in sp.get('flash',[]):
        if x-.02<=t<x+.2:
            if TH=='player': b.paste((38,18,66),(100,326,980,1086)); put(b,T('NEXT TRACK',120,(255,64,110),'a'),540,700)
            else: b.paste((8,128,92),(70,480,1010,1320)); put(b,T('وصلت!',300,(255,255,255)),540,900)
    return b
# ------------------------------------------------------------------ render
def seg(t): return next((s for s in SEG if s['t0']<=t<s['t1']),SEG[-1])
if STILL:
    fs=[]
    for t in STILL:
        s=seg(t); u=(t-s['t0'])/(s['t1']-s['t0']); f=next(reader(s['s0']+(t-s['t0'])*s.get('sp',1),1)); g=next(reader(s['f0']+(t-s['t0'])*s.get('fsp',1),1)) if 'f0' in s else f
        fs.append(frame(t,f,g,s,u).resize((432,768)))
    o=Image.new('RGB',(432*min(5,len(fs)),768*((len(fs)+4)//5)))
    for i,x in enumerate(fs): o.paste(x,(i%5*432,i//5*768))
    o.save(OUT); sys.exit()
enc=subprocess.Popen(['ffmpeg','-y','-nostdin','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',sp['audio'],'-c:v','libx264','-preset','medium','-crf','20','-maxrate','9M','-bufsize','18M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-t',str(D),'-movflags','+faststart',OUT],stdin=subprocess.PIPE)
cur=None
for n in range(int(round(D*FPS))):
    t=n/FPS; s=seg(t)
    if s is not cur: cur=s; A_=reader(s['s0'],s.get('sp',1)); B_=reader(s['f0'],s.get('fsp',1)) if 'f0' in s else None
    f=next(A_); g=next(B_) if B_ else f
    enc.stdin.write(flash(frame(t,f,g,s,(t-s['t0'])/(s['t1']-s['t0'])),t).tobytes())
enc.stdin.close(); enc.wait(); print('done',OUT)
