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
