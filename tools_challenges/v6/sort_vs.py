"""sort_vs.py — «HTR · SORT IT» (15 Dec 2026, challenge builder) for Sat 19 Dec 18:30 (vs series, new look).
Game-show stage: charcoal with hot-pink / electric-blue stage beams, three cards A B C on podiums, a 3-slot sort bar
(CHEAPEST · MIDDLE · PRICIEST) that stays "?" — the order is NEVER shown (first comment). Hadi's real face cam in a round
window with a pink ring top-right. Electric-blue backdrop for the first second, cut to the stage at hook_cut.
The card being read steps forward; 3-s ring countdown; captions with PIL raqm. One smoothstep push-in 1.00 -> 1.03.
python3 sort_vs.py spec.json out.mp4 [t1,t2,..  -> preview PNGs only]
spec: {audio, dur, hook_cut, face:{src,s0}, foot, cards:[{img,name,sub}]x3, sections:[{t0, kind:hook|card|q|count|cta|end,
       card?:i, cap?}], cta_lines, end_lines}"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]
PREV = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
RAQM = ImageFont.Layout.RAQM
def F(n, s): return ImageFont.truetype(FD + n, s, layout_engine=RAQM)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
PINK = (255, 46, 136); BLUE = (40, 120, 255); CYAN = (60, 220, 255); WHITE = (255, 255, 255); DARK = (18, 16, 28); INK = (24, 22, 34)
# ---- motion floor (15 Dec 2026 v2): a soft gloss sheen sweeps the frame from 3.2 s on (montage_qa flagged frozen / dead
# seconds on static beats) and a white tick pulse on every countdown second. Off in 0-3.2 s so the hook stays calm.
_C0 = W + H // 2 + 400
def _sheen_sprite(width=230, peak=.12):
    xs = np.arange(_C0 + 400 + W, dtype=np.float32)[None, :]; ys = np.arange(H, dtype=np.float32)[:, None]
    a = peak * np.exp(-((xs + .5 * ys - _C0) / width) ** 2)
    im = np.zeros((H, xs.shape[1], 4), np.uint8); im[..., :3] = 255; im[..., 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(im, 'RGBA')
_SHEEN = _sheen_sprite()
def sheen_at(t, per=2.0):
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
TXC = {}
SZ = {'h1': lambda: AR(98), 'h2': lambda: AR(70), 'h3': lambda: AR(54), 'cap': lambda: TX(42), 'sub': lambda: TX(30),
      'big': lambda: NUM(124), 'en': lambda: NUM(62), 'en2': lambda: NUM(40), 'lab': lambda: NUM(30), 'cnt': lambda: NUM(300), 'let': lambda: NUM(86), 'q': lambda: NUM(120)}
def T(s, f, col=WHITE):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, SZ[f](), col)
    return TXC[k]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def stage():
    a = np.zeros((H, W, 3), np.float32) + np.array(DARK, np.float32)
    for cx, col, sgn in ((120, PINK, 1), (960, BLUE, -1)):           # two stage beams from the top corners
        ang = np.abs((xx - cx) - sgn * (yy * .32)) / (60 + yy * .22)
        a += np.array(col, np.float32)[None, None] * (np.exp(-ang ** 2) * np.clip(1 - yy / H, 0, 1) * .55)[..., None]
    spot = np.exp(-(((xx - W / 2) / 520) ** 2 + ((yy - 920) / 560) ** 2)); a += 40 * spot[..., None]
    r = np.random.default_rng(9).standard_normal((H, W)).astype(np.float32) * 4; a += r[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    for j in range(9): yv = 1330 + 18 * j + 5 * j * j; d.line((110, yv, W - 110, yv), fill=(255, 255, 255, 16), width=2)   # floor lines (kept off the frame edges)
    d.line((0, 1330, W, 1330), fill=PINK + (120,), width=3)
    return im
BG = stage()
BG_HOOK = Image.fromarray(np.clip(np.array(BLUE, np.float32)[None, None] * (0.55 + .45 * (1 - yy / H))[..., None], 0, 255).astype(np.uint8)).convert('RGBA')
def card(path, h=450):
    c = Image.open(path).convert('RGBA'); w = int(h * c.width / c.height); c = c.resize((w, h), Image.LANCZOS)
    m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=255); c.putalpha(m); return c
CARDS = spec['cards']; CI = [card(c['img']) for c in CARDS]
CX = [200, 540, 880]; CY = 920; LET = 'ABC'; LCOL = [PINK, CYAN, (255, 140, 60)]
def badge(i):
    b = Image.new('RGBA', (120, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.ellipse((4, 4, 116, 116), fill=LCOL[i] + (255,)); d.ellipse((12, 12, 108, 108), outline=WHITE + (255,), width=4)
    paste(b, T(LET[i], 'let', WHITE), 60, 56); return glow(b, LCOL[i], 14, 160)
BADGE = [badge(i) for i in range(3)]
GL = [glow(ci, LCOL[i], 26, 170) for i, ci in enumerate(CI)]
SLOT_LBL = [('CHEAPEST', 'الأرخص'), ('MIDDLE', 'الوسط'), ('PRICIEST', 'الأغلى')]
def slotbar():
    s = Image.new('RGBA', (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    for i, x in enumerate(CX):
        d.rounded_rectangle((x - 150, 40, x + 150, 190), 22, fill=(32, 28, 50, 235), outline=(BLUE if i < 2 else PINK) + (255,), width=4)
        paste(s, T(SLOT_LBL[i][0], 'lab', CYAN if i == 0 else (WHITE if i == 1 else PINK)), x, 18 + 6)
        paste(s, T(SLOT_LBL[i][1], 'sub', WHITE), x, 226)
    for x in (365, 715):
        d.polygon([(x - 14, 100), (x + 12, 115), (x - 14, 130)], fill=WHITE + (220,))
    return s
SLOTS = slotbar(); SY = 1470
QS = T('?', 'q', WHITE)
FS = 300
def reader(src, s0, dur):
    vf = f"scale={FS}:{FS}:force_original_aspect_ratio=increase,crop={FS}:{FS},fps={FPS},eq=saturation=1.06:contrast=1.05"
    pr = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', str(s0), '-t', str(dur + 1), '-i', src, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = FS * FS * 3; last = None
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes('RGB', (FS, FS), b); yield last
    while True: yield last
FM = Image.new('L', (FS, FS), 0); ImageDraw.Draw(FM).ellipse((0, 0, FS - 1, FS - 1), fill=255)
RINGF = Image.new('RGBA', (FS + 40, FS + 40), (0, 0, 0, 0)); ImageDraw.Draw(RINGF).ellipse((4, 4, FS + 35, FS + 35), outline=PINK + (255,), width=10); RINGF = glow(RINGF, PINK, 14, 140)
SEC = spec['sections']; D = spec['dur']; NF = int(round(D * FPS))
def sec_end(i): return SEC[i + 1]['t0'] if i + 1 < len(SEC) else D
if PREV is None:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-ac', '1', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
gf = reader(spec['face']['src'], spec['face']['s0'], D)
FOOT = box(T(spec['foot'], 'sub', WHITE), INK, 12, 16, 2, 225)
PILL = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA'); PILL.thumbnail((210, 110))
PILLB = box(PILL, (255, 255, 255), 18, 12, 8, 245)
RING_BG = Image.new('RGBA', (440, 440), (0, 0, 0, 0)); ImageDraw.Draw(RING_BG).ellipse((10, 10, 430, 430), fill=(20, 18, 32, 230))
for i in (range(NF) if PREV is None else range(int(max(PREV) * FPS) + 1)):
    t = i / FPS; ff = next(gf)
    if PREV is not None and not any(abs(t - q) < .5 / FPS for q in PREV): continue
    si = max([k for k, s in enumerate(SEC) if t >= s['t0']] or [0]); s = SEC[si]; u = t - s['t0']; kind = s['kind']
    hook = t < spec.get('hook_cut', .95); alt = hook or any(a <= t < b for a, b in spec.get('alt', []))
    fr = (BG_HOOK if alt else BG).copy(); bb = 6 * math.sin(t * 2.4)
    paste(fr, T('SORT IT', 'big', WHITE), 255, 240)
    paste(fr, box(T('CHEAPEST → PRICIEST', 'lab', WHITE), PINK, 10, 14, 2), 255, 340)
    paste(fr, T('رتّبها من الأرخص للأغلى', 'h3', WHITE), 255, 408)
    fc = ff.convert('RGBA'); fc.putalpha(FM)
    paste(fr, RINGF, 860, 250); paste(fr, fc, 860, 250)
    paste(fr, box(T('LIVE', 'lab', WHITE), PINK, 10, 14, 1), 860, 410)
    act = s.get('card') if kind == 'card' else None
    dim = kind in ('count', 'cta', 'end')
    for k in range(3):
        sc, a, lift = 1.0, 1.0, 0
        if act is not None:
            if k == act: e = ebk(u / .35); sc = 1 + .16 * e; lift = -30 * e
            else: a = .5
        if dim: a = .35 if kind in ('cta', 'end') else .45
        if kind == 'hook': sc = 1 + .02 * math.sin(t * 3 + k)
        y = CY + lift + 4 * math.sin(t * 2 + k * 2.1)
        im = GL[k] if k == act else CI[k]
        paste(fr, im, CX[k], y, sc * (1 if k == act else .97), a, (-3 + 3 * k) * (0 if k == act else 1))
        paste(fr, BADGE[k], CX[k], y - 268 * sc, 1, max(a, .6) if not dim else a)
        if kind not in ('cta', 'end', 'count'):
            paste(fr, box(T(CARDS[k]['name'], 'lab', WHITE), INK, 10, 12, 2, 235), CX[k], y + 258 * sc, 1, a)
    fr.alpha_composite(SLOTS, (0, SY - 130))
    for k in range(3):
        paste(fr, QS, CX[k], SY + 2 + 5 * math.sin(t * 4 + k), 1, .9)
    if kind == 'hook':
        paste(fr, box(T('+$2,000', 'big', WHITE), PINK, 22, 26, 2), 540, 512 + bb * .5, .82, 1, -3)
        paste(fr, box(T('كلها فوق الألفين دولار!', 'h2', WHITE), INK, 20, 26, 6, 238), 540, 1262)
    if kind == 'card':
        paste(fr, box(T(CARDS[s['card']]['sub'], 'en2', WHITE), LCOL[s['card']], 14, 18, 2), 540, 1262, 1, eo(u / .3))
    if kind == 'q':
        paste(fr, box(T('مين الأرخص… ومين الأغلى؟', 'h2', WHITE), INK, 20, 26, 6, 238), 540, 1262, 1, eo(u / .3))
    if kind == 'count':
        n = max(1, 3 - int(u)); fu = u - int(u)
        ring = RING_BG.copy(); ImageDraw.Draw(ring).arc((10, 10, 430, 430), -90, -90 + 360 * (1 - cl(u / 3)), fill=PINK + (255,), width=24)
        paste(fr, ring, 540, 900); paste(fr, T(str(n), 'cnt', WHITE), 540, 880, 1 + .12 * (1 - eo(fu / .25)))
        paste(fr, box(T('رتّبها بالحروف!', 'h3', WHITE), PINK, 18, 22, 4), 540, 1262)
    if kind in ('cta', 'end'):
        lines = spec['cta_lines'] if kind == 'cta' else spec['end_lines']
        for j, (ln, col, tc, y, d0) in enumerate(lines):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(ln, 'h3' if is_ar(ln) else 'en2', tuple(tc)), tuple(col)), 540, y + 14 * (1 - kk) + 4 * math.sin(u * 2.2 + j), 1, kk)
    if s.get('cap'):
        paste(fr, box(T(s['cap'], 'cap', WHITE), INK, 16, 20, 6, 220), 540, 1668, 1, eo(u / .2))
    if not hook: paste(fr, FOOT, 540, 1756)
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
