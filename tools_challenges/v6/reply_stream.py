"""reply_stream.py — «رد هادي» stream reel (17 Dec 2026, content-maker) for Wed 23 Dec 20:30. New look vs every earlier stream reel:
an Instagram-style «reply to a question» layout — a chat bubble with the question «الستريمرز يمثلون ردة الفعل؟» pinned on top,
a mint/forest/pink palette, two stacked rounded windows (face cam on top, table cam below; the old ticker band y 466–528 is never
shown), Hadi's own words as kinetic captions, «الإثبات ١ / ٢» proof stamps before each real hit, and a CTA card.
python3 reply_stream.py spec.json out.mp4 [t,..  -> preview PNGs]
spec: {src, audio, dur, lang, shots:[{t0,t1,s0,rate,hands_s0?,hands_rate?,kind:'two'|'proof'|'cta', label?}], caps:[[t0,t1,ar,en]],
       q_ar, q_en, reply_ar, reply_en, cta_ar[], cta_en[]}"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]
PREV = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
LANG = spec.get('lang', 'ar'); RAQM = ImageFont.Layout.RAQM
def F(n, s): return ImageFont.truetype(FD + n, s, layout_engine=RAQM)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
MINT = (233, 247, 239); FOREST = (15, 81, 50); PINK = (255, 61, 127); WHITE = (255, 255, 255); INK = (16, 24, 32); MID = (120, 140, 130)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ebk(x, s=1.5): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def is_ar(s): return any('\u0600' <= c <= '\u06ff' for c in s)
def timg(s, f, fill=WHITE, pad=10):
    kw = {'direction': 'rtl'} if is_ar(s) else {}
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f, **kw)
    im = Image.new('RGBA', (b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill, **kw); return im
TXC = {}
SZ = {'h1': lambda: AR(118), 'h2': lambda: AR(80), 'h3': lambda: AR(60), 'cap': lambda: TX(50), 'capen': lambda: TX(44), 'sub': lambda: TX(34),
      'big': lambda: NUM(150), 'mid': lambda: NUM(80), 'en': lambda: NUM(54), 'lab': lambda: NUM(34)}
def T(s, f, col=WHITE):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, SZ[f](), col)
    return TXC[k]
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))
def pill(im, bg, r=24, px=26, py=8, alpha=250):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0))
    ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (alpha,)); bx.alpha_composite(im, (px, py)); return bx
def shadow(im, r=18, a=70, dy=12):
    g = Image.new('RGBA', (im.width + 4 * r, im.height + 4 * r + dy), (0, 0, 0, 0)); m = im.getchannel('A').point(lambda v: int(v * a / 255))
    c = Image.new('RGBA', im.size, (10, 40, 25, 255)); c.putalpha(m); g.alpha_composite(c, (2 * r, 2 * r + dy)); g = g.filter(ImageFilter.GaussianBlur(r)); g.alpha_composite(im, (2 * r, 2 * r)); return g
# background: mint with a soft dot grid
bg = Image.new('RGBA', (W, H), MINT + (255,)); d = ImageDraw.Draw(bg)
for y in range(40, H, 56):
    for x in range(28 + (y // 56 % 2) * 28, W, 56): d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(205, 232, 217, 255))
BG = bg
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA'); LOGO.thumbnail((200, 80)); LOGOP = pill(LOGO, WHITE, 20, 16, 10, 250)
WW, FHh, HHh = 960, 560, 560          # window width, face window h, hands window h
def mask(w, h, r=34):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m
MF, MH = mask(WW, FHh), mask(WW, HHh); MFB = mask(WW, 1150); MPIP = mask(330, 250, 24)
SRC = spec['src']
def grab(s0, region, w, h, blur=0):
    # region 'face' = source y 0..460, 'hands' = source y 540..1280 (the ticker band 466-528 is never used)
    crop = 'crop=720:450:0:0' if region == 'face' else 'crop=720:740:0:540'
    vf = f"{crop},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"
    if blur: vf += f",gblur=sigma={blur}"
    b = subprocess.run(['ffmpeg', '-v', 'quiet', '-ss', f'{max(0, s0):.3f}', '-i', SRC, '-frames:v', '1', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    if len(b) < w * h * 3: return Image.new('RGB', (w, h), FOREST)
    return Image.frombytes('RGB', (w, h), b)
class Reader:
    """sequential frame reader for one shot (src time = s0 + rate * lt)"""
    def __init__(s): s.key = None
    def get(s, key, s0, rate, region, w, h, lt, blur=0):
        if key != s.key:
            s.key = key; dur = 40
            crop = 'crop=720:450:0:0' if region == 'face' else 'crop=720:740:0:540'
            vf = f"{crop},setpts=PTS/{rate},fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}" + (f",gblur=sigma={blur}" if blur else '')
            s.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', f'{s0:.3f}', '-t', str(dur), '-i', SRC, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            s.n = 0; s.last = Image.new('RGB', (w, h), FOREST); s.wh = (w, h)
        want = int(round(lt * FPS))
        while s.n <= want:
            b = s.p.stdout.read(s.wh[0] * s.wh[1] * 3)
            if len(b) < s.wh[0] * s.wh[1] * 3: break
            s.last = Image.frombytes('RGB', s.wh, b); s.n += 1
        return s.last
RF, RH, RB = Reader(), Reader(), Reader()
def window(img, m, label=None):
    im = img.convert('RGBA'); im.putalpha(m); fr = Image.new('RGBA', (im.width + 16, im.height + 16), (0, 0, 0, 0))
    ImageDraw.Draw(fr).rounded_rectangle((0, 0, fr.width - 1, fr.height - 1), 40, fill=WHITE + (255,)); fr.alpha_composite(im, (8, 8))
    if label: fr.alpha_composite(pill(T(label, 'lab', WHITE), FOREST, 16, 14, 2, 235), (24, 22))
    return shadow(fr)
def bubble(lt):
    q = T(spec['q_ar'] if LANG == 'ar' else spec['q_en'], 'h3' if LANG == 'ar' else 'en', INK)
    w, h = max(q.width + 140, 560), q.height + 90
    b = Image.new('RGBA', (w, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 40, fill=WHITE + (255,)); d.polygon([(w - 120, h - 2), (w - 70, h - 2), (w - 110, h + 28)], fill=WHITE + (255,))
    d.ellipse((24, h / 2 - 32, 88, h / 2 + 32), fill=PINK + (255,)); qq = T('?', 'en', WHITE); b.alpha_composite(qq, (56 - qq.width // 2, int(h / 2 - qq.height / 2)))
    b.alpha_composite(q, (110 + (w - 140 - q.width) // 2, (h - q.height) // 2)); return shadow(b, 16, 60, 8)
SH = spec['shots']; D = spec['dur']; NF = int(round(D * FPS)); CAPS = spec['caps']
def shot_at(t):
    for i, s in enumerate(SH):
        if s['t0'] <= t < s['t1']: return i, s
    return len(SH) - 1, SH[-1]
def frame(t):
    i, s = shot_at(t); lt = t - s['t0']; k = s['kind']; fr = BG.copy()
    lay = s.get('lay', 'two')
    if k == 'two' and lay == 'face':
        f = RF.get(('F', i), s['s0'], s.get('rate', 1), 'face', WW, 1150, lt)
        paste(fr, window(f, MFB, s.get('flabel')), 540, 940)
    elif k == 'two' and lay == 'hands':
        hs0 = s.get('hands_s0', s['s0']); hr = s.get('hands_rate', s.get('rate', 1))
        hnd = RH.get(('H', i), hs0, hr, 'hands', WW, 1150, lt)
        paste(fr, window(hnd, MFB, s.get('hlabel')), 540, 940)
        f = RF.get(('f', i), s['s0'], s.get('rate', 1), 'face', 330, 250, lt)
        paste(fr, window(f, MPIP), 780, 1430)
    elif k == 'two':
        f = RF.get(('f', i), s['s0'], s.get('rate', 1), 'face', WW, FHh, lt)
        hs0 = s.get('hands_s0', s['s0']); hr = s.get('hands_rate', s.get('rate', 1))
        hnd = RH.get(('h', i), hs0, hr, 'hands', WW, HHh, lt)
        paste(fr, window(f, MF, s.get('flabel')), 540, 640)
        paste(fr, window(hnd, MH, s.get('hlabel')), 540, 1225)
        if s.get('bubble', True): paste(fr, bubble(lt), 540, 300, 1.0)
        if s.get('reply'):
            paste(fr, pill(T(spec['reply_ar'] if LANG == 'ar' else spec['reply_en'], 'sub' if LANG == 'ar' else 'lab', WHITE), PINK, 22, 22, 6, 255), 840, 405, ebk(cl(lt / .25)))
        if s.get('stamp'):
            paste(fr, pill(T(s['stamp'] if LANG == 'ar' else s['stamp_en'], 'h3' if LANG == 'ar' else 'en', WHITE), PINK, 26, 30, 6, 255), 540, 945, ebk(cl(lt / .25)), 1, -4)
    elif k == 'proof':
        hnd = RH.get(('h', i), s['s0'], 1, 'hands', W, H, 0, 0)
        fr = Image.new('RGBA', (W, H), PINK + (255,)); d = ImageDraw.Draw(fr)
        for r_ in range(0, 1400, 90): d.ellipse((540 - r_, 960 - r_, 540 + r_, 960 + r_), outline=(255, 110, 160, 255), width=6)
        paste(fr, T(s['label'] if LANG == 'ar' else s['label_en'], 'h1' if LANG == 'ar' else 'big', WHITE), 540, 960, ebk(cl(lt / .22)) * 1.0)
    elif k == 'show' and t >= s.get('cut', 99):
        fr = Image.new('RGBA', (W, H), FOREST + (255,)); big = LOGO.copy(); big = big.resize((big.width * 3, big.height * 3), Image.LANCZOS)
        la = t - s['cut']; d_ = ImageDraw.Draw(fr)
        for r_ in range(0, 1500, 110):
            rr = (r_ + la * 260) % 1500; d_.ellipse((540 - rr, 900 - rr, 540 + rr, 900 + rr), outline=(30, 110, 72, 255), width=5)
        paste(fr, pill(big, WHITE, 40, 40, 24, 255), 540, 860, ebk(cl(la / .25)) * (1 + .035 * math.sin(la * 7)))
        paste(fr, pill(T('@hatar_tcg', 'mid', FOREST), WHITE, 24, 30, 4, 250), 540, 1130, ebk(cl((la - .15) / .25)))
    elif k == 'show':
        f = RF.get(('f', i), s['s0'], 1, 'face', WW, FHh, lt)
        paste(fr, window(f, MF), 540, 640)
        paste(fr, pill(T(spec['show_ar'][0] if LANG == 'ar' else spec['show_en'][0], 'h1' if LANG == 'ar' else 'big', WHITE), FOREST, 30, 36, 8, 250), 540, 1110, ebk(cl(lt / .3)))
        paste(fr, pill(T(spec['show_ar'][1] if LANG == 'ar' else spec['show_en'][1], 'h3' if LANG == 'ar' else 'en', FOREST), WHITE, 26, 28, 6, 245), 540, 1270, ebk(cl((lt - .25) / .3)))
        paste(fr, pill(T('htrtcg.com', 'mid', WHITE), PINK, 24, 30, 4, 250), 540, 1400, ebk(cl((lt - .5) / .3)))
    else:  # cta
        b = RB.get(('b', i), s['s0'], 1, 'face', W, H, lt, 18).convert('RGBA'); fr = b
        fr.alpha_composite(Image.new('RGBA', (W, H), MINT + (150,)))
        lines = spec['cta_ar'] if LANG == 'ar' else spec['cta_en']
        for j, ln in enumerate(lines):
            col = PINK if j == 0 else (FOREST if j % 2 else WHITE)
            tc = WHITE if col != WHITE else FOREST
            paste(fr, pill(T(ln, 'h3' if LANG == 'ar' else 'en', tc), col, 26, 26, 6, 250), 540 + 10 * math.sin(t * 3 + j), 560 + j * 160, ebk(cl((lt - .35 * j) / .3)) * (1 + .03 * math.sin(t * 5 + j)))
        paste(fr, pill(T('htrtcg.com', 'mid', WHITE), FOREST, 24, 30, 4, 245), 540, 560 + len(lines) * 160 + 30, ebk(cl((lt - .35 * len(lines)) / .3)))
    paste(fr, LOGOP, 150, 110)
    for a, b_, ar, en in CAPS:
        if a <= t < b_:
            c = pill(T(ar if LANG == 'ar' else en, 'cap' if LANG == 'ar' else 'capen', FOREST if k != 'proof' else PINK), WHITE, 26, 26, 8, 245)
            paste(fr, c, 540, 1690, 1.0, cl((t - a) / .1)); break
    return fr.convert('RGB')
if PREV is not None:
    for t in PREV: frame(t).save(f'{OUT}_{t:05.2f}.png')
    sys.exit()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-ac', '1', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n in range(NF): p.stdin.write(frame(n / FPS).tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
