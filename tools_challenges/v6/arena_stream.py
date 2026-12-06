"""arena_stream.py — HTR stream reel as a SPORTS BROADCAST («HTR ARENA · LIVE»). New template 6 Dec 2026 (content-maker)
for Mon 7 Dec 20:30. Hook: «وش طلع؟» freeze-frame (card blurred). Build: fast-forward x6 speed-run, the real last
pack at 1x, freeze + flash, INSTANT REPLAY slow-mo with reaction-cam PiP, his real line, FULL TIME scoreboard CTA.
The old @HATAR_ANIME ticker (src y 466-528) is ALWAYS covered by the broadcast lower-third bar.
Palette: navy #0B1530, red #E63946, electric blue #3A86FF, white. No yellow. Fonts: Lalezar / Anton / Readex Pro.
python3 arena_stream.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
NAVY = (11, 21, 48); RED = (230, 57, 70); BLUE = (58, 134, 255); WHITE = (248, 248, 250)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ebk(x, s=1.6): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill=WHITE, pad=10, box=None, r=18, stroke=0, sfill=None):
    b = ImageDraw.Draw(Image.new('RGBA', (8, 8))).textbbox((0, 0), s, font=f, stroke_width=stroke); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    if box: dr.rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=box)
    dr.text((pad - b[0], pad - b[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill); return im
def paste(base, im, cx, cy, s=1.0, a=1.0):
    if a <= 0 or s <= .01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (240, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 239, 103), 28, fill=(255, 255, 255, 240)); PILL.alpha_composite(LOGO, (20, 14))
VIG = Image.new('RGBA', (W, H), (0, 0, 0, 0))
_vd = ImageDraw.Draw(VIG)
for i in range(130):
    a = int(235 * (1 - i / 130) ** 1.6); _vd.line((i, 0, i, H), fill=(5, 10, 25, a)); _vd.line((W - 1 - i, 0, W - 1 - i, H), fill=(5, 10, 25, a))
SRC = spec['src']; T0 = spec['clock0']  # stream start clock in seconds of day
# ---------- frame sources ----------
class Seg:
    def __init__(s, g):
        s.g = g; x, y, w, h = g.get('crop', [0, 0, 720, 1280]); s.sc = W / w; s.cy = y
        n = int(round((g['o1'] - g['o0']) * FPS)) + 2; s.n = n
        if g.get('freeze') is not None:
            s.frames = None; s.still = s.grab(g['freeze'], x, y, w, h)
        else:
            sp = g.get('speed', 1.0); d = (g['o1'] - g['o0']) * sp + .5
            vf = f'setpts=PTS/{sp},fps={FPS},crop={w}:{h}:{x}:{y},scale={W}:{H}'
            s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(g['s0']), '-t', str(d), '-i', SRC, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            s.last = None
    def grab(s, t, x, y, w, h):
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1', '-vf', f'crop={w}:{h}:{x}:{y},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        return Image.frombytes('RGB', (W, H), b).convert('RGBA')
    def next(s):
        if s.g.get('freeze') is not None: return s.still.copy()
        b = s.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: s.last = Image.frombytes('RGB', (W, H), b).convert('RGBA')
        return s.last.copy()
SEGS = spec['segments']; cur = {'i': -1, 'seg': None}
def seg_at(t):
    i = next((k for k, g in enumerate(SEGS) if g['o0'] <= t < g['o1']), len(SEGS) - 1)
    if i != cur['i']: cur['i'] = i; cur['seg'] = Seg(SEGS[i])
    return SEGS[i], cur['seg']
def face_pip(t):
    pass
# ---------- overlays ----------
def score_bug(fr, t, g):
    sec = g.get('clock_src')
    if sec is None: sec = (g.get('s0', g.get('freeze', 0)) + (t - g['o0']) * g.get('speed', 1.0)) if g.get('freeze') is None else g['freeze']
    c = int(T0 + sec); hh, mm, ss = c // 3600 % 24, c // 60 % 60, c % 60
    bug = Image.new('RGBA', (470, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(bug)
    d.rounded_rectangle((0, 0, 469, 95), 20, fill=NAVY + (235,)); d.rounded_rectangle((0, 0, 150, 95), 20, fill=RED + (255,))
    on = (t * 2) % 2 < 1.4; d.ellipse((18, 36, 42, 60), fill=WHITE if on else (255, 180, 185))
    lv = timg('LIVE', NUM(44), pad=0); bug.alpha_composite(lv, (52, (96 - lv.height) // 2 - 2))
    ar = timg('HTR ARENA', NUM(40), fill=WHITE, pad=0); bug.alpha_composite(ar, (170, 10))
    ck = timg(f'{hh:02d}:{mm:02d}:{ss:02d}', NUM(30), fill=(170, 190, 230), pad=0); bug.alpha_composite(ck, (172, 56))
    fr.alpha_composite(bug, (80, 64))
def lower_third(fr, y0, y1, text, t, g):
    # covers the old ticker band completely; contents = broadcast caption
    pad = 22; top = int(y0 - pad); bot = int(y1 + pad); h = max(bot - top, 120)
    bar = Image.new('RGBA', (W, h), NAVY + (255,)); d = ImageDraw.Draw(bar)
    d.rectangle((0, 0, 22, h), fill=RED); d.rectangle((0, h - 8, W, h), fill=BLUE)
    if text:
        tim = timg(text, AR(min(62, int(h * .62))), fill=WHITE, pad=0)
        if tim.width > W - 80: tim = tim.resize((W - 80, int(tim.height * (W - 80) / tim.width)), Image.LANCZOS)
        bar.alpha_composite(tim, ((W - tim.width) // 2 + 10, (h - 8 - tim.height) // 2))
    fr.alpha_composite(bar, (0, top))
def chip(fr, s, col, x, y, sc=1.0):
    im = timg(s, NUM(54), fill=WHITE, pad=16, box=col + (255,), r=14); paste(fr, im, x, y, s=sc)
def render(t):
    g, sg = seg_at(t); fr = sg.next(); lt = t - g.get('base', g['o0']); L = g['layout']
    x, y, w, h = g.get('crop', [0, 0, 720, 1280]); sc = W / w
    if g.get('blur_cards'):
        yb = int((528 - y) * sc); reg = fr.crop((0, yb, W, H)).filter(ImageFilter.GaussianBlur(30)); fr.paste(reg, (0, yb))
    if g.get('blur'): fr = fr.filter(ImageFilter.GaussianBlur(g['blur']))
    fr.alpha_composite(VIG)
    if g.get('dim'): fr.alpha_composite(Image.new('RGBA', (W, H), (5, 10, 25, int(255 * g['dim']))))
    z = 1 + g.get('drift', 0) * lt
    if z > 1.0005:
        cw, ch = int(W / z), int(H / z); fr = fr.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
        y0t, y1t = (466 - y) * sc, (528 - y) * sc; y0t = (y0t - (H - ch) / 2) * z; y1t = (y1t - (H - ch) / 2) * z
    else:
        y0t, y1t = (466 - y) * sc, (528 - y) * sc
    # ticker cover (always, wherever the band lands on screen)
    if -60 < y1t and y0t < H + 60: lower_third(fr, y0t, y1t, g.get('lt'), t, g)
    elif g.get('lt'): lower_third(fr, 1400, 1460, g.get('lt'), t, g)
    if L in ('hook', 'loop'):
        a = 1 if L == 'hook' else eo(lt / .3)
        q = timg('وش طلع؟', AR(190), fill=WHITE, pad=8, stroke=10, sfill=NAVY); paste(fr, q, W // 2, 1330, s=1 + .02 * math.sin(lt * 3), a=a)
        chip(fr, 'REPLAY ▸'.replace(' ▸', ''), RED, W // 2, 1560, a if L == 'hook' else 1)
    if L == 'speed':
        chip(fr, '>> X6', BLUE, W - 170, 1640)
    if L == 'real':
        pass
    if L == 'freeze':
        if lt < .12: fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - lt / .12)))))
        ex = timg('!!', NUM(260), fill=RED, pad=0, stroke=10, sfill=WHITE); paste(fr, ex, W // 2, 1250, s=ebk(lt / .2))
    if L == 'replay':
        chip(fr, 'INSTANT REPLAY', RED, W // 2, 1700)
        sl = timg('SLOW-MO  0.5X', NUM(36), fill=WHITE, pad=10, box=NAVY + (220,), r=10); paste(fr, sl, W // 2, 1790)
        if 'pip' in g:  # reaction cam: his real face, live
            pass
    if L == 'cta':
        sb = Image.new('RGBA', (960, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(sb); d.rounded_rectangle((0, 0, 959, 399), 30, fill=NAVY + (240,))
        d.rounded_rectangle((0, 0, 959, 80), 30, fill=RED + (255,)); d.rectangle((0, 50, 959, 80), fill=RED + (255,))
        ft = timg('FULL TIME', NUM(56), pad=0); sb.alpha_composite(ft, ((960 - ft.width) // 2, 10))
        l1 = timg('أرسله لخويك اللي يفتح باكات', AR(64), pad=0); sb.alpha_composite(l1, ((960 - l1.width) // 2, 205))
        l2 = timg('تابع  ·  لايك  ·  احفظ', AR(58), fill=(150, 190, 255), pad=0); sb.alpha_composite(l2, ((960 - l2.width) // 2, 300))
        l3 = timg('اكتب توقعك: وش بيطلع بالستريم الجاي؟', AR(52), fill=WHITE, pad=0); sb.alpha_composite(l3, ((960 - l3.width) // 2, 100))
        paste(fr, sb, W // 2, 1180, s=ebk(lt / .35))
    if L == 'show':
        s1 = timg('معرض HTR', AR(110), fill=WHITE, pad=24, box=RED + (255,), r=30); paste(fr, s1, W // 2, 1100, s=ebk(lt / .3) * (1 + .03 * math.sin(lt * 5)))
        s2 = timg('أبحر الجنوبية · العليا سكوير · جدة', AR(62), fill=WHITE, pad=14, box=NAVY + (230,), r=20); paste(fr, s2, W // 2, 1290, a=eo((lt - .3) / .3))
    for tx in spec.get('texts', []):
        if tx['t0'] <= t < tx['t1']:
            im = timg(tx['s'], AR(tx.get('size', 76)), fill=WHITE, pad=18, box=(RED if tx.get('red') else NAVY) + (235,), r=24)
            paste(fr, im, W // 2, tx['y'], s=ebk((t - tx['t0']) / .25))
    d0 = ImageDraw.Draw(fr); d0.rectangle((0, 0, W - 1, H - 1), outline=NAVY + (255,), width=14)
    score_bug(fr, t, g); fr.alpha_composite(PILL, (W - 320, 60))
    if SUBS:
        s = next((u['en'] for u in spec['subs'] if u['s'] <= t < u['e']), None)
        if s: paste(fr, timg(s, TX(40), pad=14, box=(0, 0, 0, 180), r=16), W // 2, H - 230)
    return fr.convert('RGB')
def chip(fr, s, col, x, y, sc=1.0):
    im = timg(s, NUM(54), fill=WHITE, pad=16, box=col + (255,), r=14); paste(fr, im, x, y, s=sc)
dur = spec['dur']; n = int(dur * FPS)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', spec['audio'],
                      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                      '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(n):
    p.stdin.write(render(i / FPS).tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
