"""ticket_jump_guess.py — «HTR · 2026 JUMPS» (15 Dec 2026, challenge builder c22) for Tue 22 Dec 18:30 (guess series, new look).
Ticket-stub look: forest green with mint and coral. Each card stands in the middle with a cream «JAN 2026» stub that shows its
TCGplayer market price on 2 Jan 2026 and a coral «TODAY $???» stub joined by a dashed arc; three cream answer tickets A/B/C
(today's price options) tear in under it. The right answer is NEVER shown (first comment). Hadi's real face cam sits in a
ticket window top-right (stream, muted). Coral backdrop for the first second (hook_cut), then forest; flips on words (alt).
One smoothstep push-in 1.00 -> 1.03, gentle bob, soft sheen from 3.2 s, tick pulse on the countdown.
python3 ticket_jump_guess.py spec.json out.mp4 [t1,t2,..  -> preview PNGs only]
spec: {audio, dur, hook_cut, face:{src,s0}, foot, cards:[{img,name,sub,jan,opts:[a,b,c]}]x3,
       sections:[{t0, kind:hook|card|q|count|cta|end, card?:i, cap?}], cta_lines, end_lines, alt}"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]
PREV = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
RAQM = ImageFont.Layout.RAQM
def F(n, s): return ImageFont.truetype(FD + n, s, layout_engine=RAQM)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
FOR0 = (22, 74, 54); FOR1 = (8, 34, 25); MINT = (120, 240, 190); CORAL = (255, 104, 86); CREAM = (255, 244, 222); INK = (20, 34, 28); WHITE = (255, 255, 255)
_C0 = W + H // 2 + 400
def _sheen_sprite(width=230, peak=.10):
    xs = np.arange(_C0 + 400 + W, dtype=np.float32)[None, :]; ys = np.arange(H, dtype=np.float32)[:, None]
    a = peak * np.exp(-((xs + .5 * ys - _C0) / width) ** 2)
    im = np.zeros((H, xs.shape[1], 4), np.uint8); im[..., :3] = 255; im[..., 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(im, 'RGBA')
_SHEEN = _sheen_sprite()
def sheen_at(t, per=2.1):
    p = -400 + ((t - 3.2) % per) / per * (W + H / 2 + 800); o = int(_C0 - p)
    return _SHEEN.crop((o, 0, o + W, H))
def tick_pulse(u):
    a = int(255 * .16 * math.exp(-(u - int(u)) / .12)); return Image.new('RGBA', (W, H), (255, 255, 255, a))
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def ebk(x, s=1.4): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def is_ar(s): return any('؀' <= c <= 'ۿ' for c in s)
def timg(s, f, fill=WHITE, pad=12):
    kw = {'direction': 'rtl'} if is_ar(s) else {}
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f, **kw); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill, **kw); return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))
def box(im, bg, r=18, px=22, py=6, alpha=250):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (alpha,)); bx.alpha_composite(im, (px, py)); return bx
def glow(im, col, r=22, a=150):
    g = Image.new('RGBA', (im.width + 4 * r, im.height + 4 * r), (0, 0, 0, 0)); m = im.getchannel('A').point(lambda v: int(v * a / 255))
    c = Image.new('RGBA', im.size, col + (255,)); c.putalpha(m); g.alpha_composite(c, (2 * r, 2 * r)); g = g.filter(ImageFilter.GaussianBlur(r)); g.alpha_composite(im, (2 * r, 2 * r)); return g
def shadow(im, r=16, off=(0, 12), a=120):
    sh = Image.new('RGBA', (im.width + 4 * r, im.height + 4 * r), (0, 0, 0, 0))
    m = im.getchannel('A').point(lambda v: int(v * a / 255)); blk = Image.new('RGBA', im.size, (0, 12, 6, 255)); blk.putalpha(m)
    sh.alpha_composite(blk, (2 * r + off[0], 2 * r + off[1])); sh = sh.filter(ImageFilter.GaussianBlur(r)); sh.alpha_composite(im, (2 * r, 2 * r)); return sh
TXC = {}
SZ = {'h1': lambda: AR(92), 'h2': lambda: AR(68), 'h3': lambda: AR(54), 'cap': lambda: TX(42), 'sub': lambda: TX(30),
      'big': lambda: NUM(116), 'en': lambda: NUM(62), 'en2': lambda: NUM(40), 'lab': lambda: NUM(30), 'cnt': lambda: NUM(300), 'pr': lambda: NUM(62), 'let': lambda: NUM(48)}
def T(s, f, col=WHITE):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, SZ[f](), col)
    return TXC[k]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def forest():
    g = (yy / H)[..., None]; a = np.array(FOR0, np.float32) * (1 - g) + np.array(FOR1, np.float32) * g
    spot = np.exp(-(((xx - W / 2) / 540) ** 2 + ((yy - 860) / 560) ** 2)); a += 30 * spot[..., None]
    stripe = ((xx + yy) % 90 < 3).astype(np.float32); a += 7 * stripe[..., None]
    a += np.random.default_rng(3).standard_normal((H, W)).astype(np.float32)[..., None] * 3
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
BG = forest()
BG_HOOK = Image.fromarray(np.clip(np.array(CORAL, np.float32)[None, None] * (0.66 + .34 * (1 - yy / H))[..., None], 0, 255).astype(np.uint8)).convert('RGBA')
def ticket(w, h, fill=CREAM, notch=18, edge=None):
    t = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 16, fill=fill + (255,))
    for y in (h // 2,):
        d.ellipse((-notch, y - notch, notch, y + notch), fill=(0, 0, 0, 0)); d.ellipse((w - notch, y - notch, w + notch, y + notch), fill=(0, 0, 0, 0))
    for x in range(30, w - 20, 22): d.line((x, 10, x + 10, 10), fill=(edge or INK) + (60,), width=2)
    return t
def stub(top, price, fill, col_top, col_pr, w=260):
    t = ticket(w, 150, fill); paste(t, T(top, 'lab', col_top), w / 2, 42); paste(t, T(price, 'pr', col_pr), w / 2, 100); return shadow(t, 10, (0, 8), 90)
def card(path, h=560):
    c = Image.open(path).convert('RGBA'); w = int(h * c.width / c.height); c = c.resize((w, h), Image.LANCZOS)
    m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 20, fill=255); c.putalpha(m); return c
CARDS = spec['cards']; CI = [glow(card(c['img']), MINT, 24, 140) for c in CARDS]; CS = [card(c['img'], 300) for c in CARDS]
def money(v): return f"${v:,.0f}"
JAN = [stub('JAN 2026', money(c['jan']), CREAM, INK, CORAL) for c in CARDS]
TODAY = stub('TODAY', '$???', CORAL, WHITE, WHITE)
HK = spec.get('hook_card')                                                  # hook example (not one of the 3 quiz cards): shows a real jump
if HK: HCI = glow(card(HK['img']), MINT, 24, 140); HJAN = stub('JAN 2026', money(HK['jan']), CREAM, INK, CORAL); HTOD = stub('TODAY', money(HK['now']), CORAL, WHITE, WHITE)
LET = 'ABC'
def opt_ticket(k, price):
    t = ticket(300, 150, CREAM); d = ImageDraw.Draw(t); d.ellipse((18, 41, 86, 109), fill=CORAL + (255,))
    paste(t, T(LET[k], 'let', WHITE), 52, 72); paste(t, T(money(price), 'pr', INK), 190, 75); return shadow(t, 10, (0, 8), 100)
OPTS = [[opt_ticket(k, p) for k, p in enumerate(c['opts'])] for c in CARDS]
def arc_img():
    a = Image.new('RGBA', (520, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(a); pts = []
    for i in range(41):
        u = i / 40; pts.append((20 + 480 * u, 140 - 120 * math.sin(math.pi * u * .85 + .15)))
    for i in range(0, 40, 2): d.line((pts[i], pts[i + 1]), fill=MINT + (255,), width=6)
    x1, y1 = pts[-1]; d.polygon([(x1 + 6, y1 + 2), (x1 - 22, y1 - 12), (x1 - 12, y1 + 20)], fill=MINT + (255,))
    return a
ARC = arc_img()
FS = (300, 220)
def face_reader(src, s0, dur):
    vf = f"scale={FS[0]}:{FS[1]}:force_original_aspect_ratio=increase,crop={FS[0]}:{FS[1]},fps={FPS},eq=saturation=1.05:contrast=1.05"
    pr = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', str(s0), '-t', str(dur + 1), '-i', src, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = FS[0] * FS[1] * 3; last = None
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes('RGB', FS, b); yield last
    while True: yield last
FT = ticket(FS[0] + 60, FS[1] + 90, CREAM); paste(FT, T('LIVE · HTR', 'lab', CORAL), FT.width / 2, FT.height - 34); FT = shadow(FT, 12, (0, 10), 110)
FM = Image.new('L', FS, 0); ImageDraw.Draw(FM).rounded_rectangle((0, 0, FS[0] - 1, FS[1] - 1), 14, fill=255)
SEC = spec['sections']; D = spec['dur']; NF = int(round(D * FPS))
if PREV is None:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-ac', '1', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
gf = face_reader(spec['face']['src'], spec['face']['s0'], D)
FOOT = box(T(spec['foot'], 'sub', WHITE), INK, 12, 16, 2, 225)
PILL = Image.open('/home/claude/ch2022/repo/brand/brand_htr_logo_sig.png').convert('RGBA'); PILL.thumbnail((210, 110))
PILLB = box(PILL, (255, 255, 255), 18, 12, 8, 245)
RING_BG = Image.new('RGBA', (440, 440), (0, 0, 0, 0)); ImageDraw.Draw(RING_BG).ellipse((10, 10, 430, 430), fill=(8, 30, 22, 235))
OX = [200, 540, 880]; OY = 1365
for i in (range(NF) if PREV is None else range(int(max(PREV) * FPS) + 1)):
    t = i / FPS; ff = next(gf)
    if PREV is not None and not any(abs(t - q) < .5 / FPS for q in PREV): continue
    si = max([k for k, s in enumerate(SEC) if t >= s['t0']] or [0]); s = SEC[si]; u = t - s['t0']; kind = s['kind']
    hook = t < spec.get('hook_cut', .95); alt = hook or any(a <= t < b for a, b in spec.get('alt', []))
    fr = (BG_HOOK if alt else BG).copy(); bob = 6 * math.sin(t * 2.2)
    paste(fr, T('2026 JUMPS', 'big', WHITE), 335, 236)
    paste(fr, box(T('JAN → TODAY', 'lab', INK), MINT, 10, 14, 2), 335, 330)
    paste(fr, T('خمّن كم صار سعره', 'h3', WHITE), 335, 400)
    fc = ff.convert('RGBA'); fc.putalpha(FM)
    paste(fr, FT, 860, 300, 1, 1, 3); paste(fr, fc, 858, 280, 1, 1, 3)
    if kind == 'hook' and HK:
        paste(fr, HCI, 540, 870 + bob, 1, 1, -2)
        paste(fr, HJAN, 205, 660 + bob * .5, 1, 1, 7); paste(fr, ARC, 540, 500, 1, .9); paste(fr, HTOD, 875, 660 + bob * .5, 1, 1, -7)
        paste(fr, box(T(HK['name'], 'en2', WHITE), INK, 12, 18, 2, 235), 540, 1190)
        paste(fr, box(T(HK['line'], 'h2', WHITE), INK, 20, 26, 6, 238), 540, 1370)
    elif kind in ('hook', 'card'):
        k = 0 if kind == 'hook' else s['card']; e = 1 if kind == 'hook' else ebk(u / .4)
        paste(fr, CI[k], 540, 870 + bob + 40 * (1 - e), .92 + .08 * e, eo(u / .25) if kind == 'card' else 1, -2)
        ja = 1 if kind == 'hook' else eo((u - .3) / .3)
        paste(fr, JAN[k], 205, 660 + bob * .5, 1, ja, 7)
        paste(fr, ARC, 540, 500, 1, ja * .9)
        paste(fr, TODAY, 875, 660 + bob * .5, 1, ja, -7)
        paste(fr, box(T(CARDS[k]['name'], 'en2', WHITE), INK, 12, 18, 2, 235), 540, 1190, 1, ja)
        if kind == 'card':
            paste(fr, box(T(CARDS[k]['sub'], 'sub', INK), MINT, 12, 16, 2), 540, 1250, 1, eo((u - .4) / .3))
            for j in range(3):
                kk = eo((u - 1.0 - .25 * j) / .3)
                if kk > 0: paste(fr, OPTS[k][j], OX[j], OY + 30 * (1 - kk) + 4 * math.sin(t * 2.4 + j), 1, kk, (-3 + 3 * j))
            for j in range(3):
                paste(fr, box(T(str(j + 1), 'lab', INK if j == k else WHITE), MINT if j == k else (40, 90, 70), 10, 14, 0), 70 + j * 64, 560)
        else:
            paste(fr, box(T('كان بـ $213… واليوم؟', 'h2', WHITE), INK, 20, 26, 6, 238), 540, 1370)
    if kind in ('q', 'count', 'cta', 'end'):
        dim = .35 if kind in ('cta', 'end') else (.55 if kind == 'count' else 1)
        for j in range(3):
            y = 860 + 5 * math.sin(t * 2 + j * 2)
            paste(fr, CS[j], OX[j], y, 1, dim, (-4 + 4 * j))
            paste(fr, box(T('$???', 'en2', WHITE), CORAL, 12, 14, 0), OX[j], y + 200, 1, dim)
    if kind == 'q':
        paste(fr, box(T('A ولا B ولا C؟', 'h2', WHITE), INK, 20, 26, 6, 238), 540, 1300, 1, eo(u / .3))
    if kind == 'count':
        n = max(1, 3 - int(u)); fu = u - int(u)
        ring = RING_BG.copy(); ImageDraw.Draw(ring).arc((10, 10, 430, 430), -90, -90 + 360 * (1 - cl(u / 3)), fill=CORAL + (255,), width=24)
        paste(fr, ring, 540, 860); paste(fr, T(str(n), 'cnt', WHITE), 540, 840, 1 + .12 * (1 - eo(fu / .25)))
        paste(fr, box(T('اكتب حروفك بالتعليقات!', 'h3', WHITE), CORAL, 18, 22, 4), 540, 1300)
    if kind in ('cta', 'end'):
        lines = spec['cta_lines'] if kind == 'cta' else spec['end_lines']
        for j, (ln, col, tc, y, d0) in enumerate(lines):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(ln, 'h3' if is_ar(ln) else 'en2', tuple(tc)), tuple(col)), 540, y + 14 * (1 - kk) + 4 * math.sin(u * 2.2 + j), 1, kk)
    if s.get('cap'):
        paste(fr, box(T(s['cap'], 'cap', WHITE), INK, 16, 20, 6, 220), 540, 1690, 1, eo(u / .2))
    if not hook: paste(fr, FOOT, 540, 1790)
    if t >= 3.2: fr.alpha_composite(sheen_at(t))
    if kind == 'count': fr.alpha_composite(tick_pulse(u))
    z = 1 + .03 * ss(t / D)
    if z > 1.0005:
        cw2, ch2 = W / z, H / z; x0 = (W - cw2) / 2; y0 = (H - ch2) * .5
        fr = fr.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw2, y0 + ch2))
    fr.alpha_composite(PILLB, (40, 34))
    if PREV is None: p.stdin.write(fr.convert('RGB').tobytes())
    else: fr.convert('RGB').save(f'{OUT}_{t:05.2f}.png')
if PREV is None: p.stdin.close(); p.wait()
print('done', OUT)
