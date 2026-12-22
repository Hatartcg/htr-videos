"""eng22.py (base copied from cm1221/eng.py) — content-maker 21 Dec 2026: three NEW stream-reel looks (28/29/30 Dec 20:30), zero credits.
 player: music-player app (cover window, track list 1-4, lyrics line, progress) · gps: navigation map (route, turn banner, arrival)
 surf: surf report (live sea level rising with the luck, layered waves). python3 eng.py <theme> out.mp4 [--en] [--still t]"""
import sys,json,math,subprocess,random
import numpy as np, cv2
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W,H,FPS=1080,1920,30; FD='/home/claude/fonts/'
TH=sys.argv[1]; OUT=sys.argv[2]; EN='--en' in sys.argv; STILL=[float(x) for x in sys.argv[sys.argv.index('--still')+1].split(',')] if '--still' in sys.argv else None
from specs22 import S as SP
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
LOGO=Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA'); LOGO=LOGO.resize((190,int(190*LOGO.height/LOGO.width)),Image.LANCZOS)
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
