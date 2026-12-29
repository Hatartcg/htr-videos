import subprocess,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import sys
SRC,OUT=sys.argv[1:3]
W,H,F=1080,1920,30
raw=subprocess.Popen(['ffmpeg','-v','error','-i',SRC,'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
fr=[]
A,B=int(round(24.434*F)),int(round(27.434*F))
# region: circle c=(175,470) r=160 + LIVE pill around y=640
m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m);d.ellipse((175-159,470-159,175+159,470+159),fill=255)
d.rounded_rectangle((128,614,222,666),26,fill=255); m=m.filter(ImageFilter.GaussianBlur(.8))
box=(0,300,360,680); mk=np.asarray(m.crop(box)).astype(np.float32)[...,None]/255
f=ImageFont.truetype('anton.ttf',46); t=Image.new('L',(140,80),0); ImageDraw.Draw(t).text((70,40),'HTR',font=f,fill=255,anchor='mm'); tm=np.asarray(t).astype(np.float32)[...,None]/255

def arrows(a,T):
    if not (28.2<=T<31.03): return
    import math
    k=min(1,(T-28.2)/.3); k=1-(1-k)**3
    for x0,ph in((190,0),(890,.5)):
        dy=abs(math.sin((T*1.9+ph*0)*math.pi))*70
        im=Image.new('L',(150,190),0); g=ImageDraw.Draw(im); g.rounded_rectangle((55,8,95,110),14,fill=255); g.polygon([(12,96),(138,96),(75,182)],fill=255)
        mm=np.asarray(im).astype(np.float32)[...,None]/255*k; y=int(1290+dy); x=x0-75
        r=a[y:y+190,x:x+150].astype(np.float32); a[y:y+190,x:x+150]=(r*(1-mm)+np.array((92,225,255),np.float32)*mm).astype(np.uint8)
allf=[]
n=W*H*3
i=0; frames={}
enc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',SRC,'-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
buf=[]
def put(a): enc.stdin.write(a.tobytes())
while True:
    b=raw.stdout.read(n)
    if len(b)<n: break
    a=np.frombuffer(b,np.uint8).reshape(H,W,3).copy(); T=i/F
    if 30.333<=T<31.03:
        x=min(1,(T-30.333)/.4); al=1-(1-x)**3; r=a[1600:1680,420:560].astype(np.float32); a[1600:1680,420:560]=(r*(1-tm*al)+255*tm*al).astype(np.uint8)
    arrows(a,T)
    if A<=i: 
        buf.append(a)
        if i==2*B-A:   # have B..B+(B-A)
            for k in range(A,B):
                src=buf[(2*B-1-k)-A]; y0,y1,x0,x1=box[1],box[3],box[0],box[2]
                q=buf[k-A][y0:y1,x0:x1].astype(np.float32); s=src[y0:y1,x0:x1].astype(np.float32)
                buf[k-A][y0:y1,x0:x1]=(q*(1-mk)+s*mk).astype(np.uint8)
            for z in buf: put(z)
            buf=None
        elif buf is None: put(a)
    else: put(a)
    i+=1
    if buf is None:
        for_rest=True
        while True:
            b=raw.stdout.read(n)
            if len(b)<n: break
            a=np.frombuffer(b,np.uint8).reshape(H,W,3).copy(); T=i/F
            if 30.333<=T<31.03:
                x=min(1,(T-30.333)/.4); al=1-(1-x)**3; r=a[1600:1680,420:560].astype(np.float32); a[1600:1680,420:560]=(r*(1-tm*al)+255*tm*al).astype(np.uint8)
            arrows(a,T); put(a); i+=1
        break
enc.stdin.close(); enc.wait(); print(i)
