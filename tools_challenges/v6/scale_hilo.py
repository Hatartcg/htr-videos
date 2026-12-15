"""scale_hilo.py — «HTR · MAGIC vs LORCANA» on a brass balance scale (15 Dec 2026, challenge builder c22) for Mon 21 Dec 18:30
(higher-lower series, new look). Burgundy velvet with gold: a brass scale whose beam keeps swaying and NEVER settles. The left pan
holds a Magic card with its TCGplayer price tag; the right pan holds a Lorcana card whose tag stays «$?». Two pills under it:
أغلى ↑ / أرخص ↓. Three rounds, a 3-s ring countdown, the answers are NEVER shown (first comment). Hadi's real face cam in a gold
oval frame top-right (stream, muted). Gold backdrop for the first second (hook_cut), then burgundy; flips on words (alt).
One smoothstep push-in 1.00 -> 1.03, soft sheen from 3.2 s, tick pulse on the countdown.
python3 scale_hilo.py spec.json out.mp4 [t1,t2,..  -> preview PNGs only]
spec: {audio, dur, hook_cut, face:{src,s0}, foot, rounds:[{m:{img,name,sub,price}, l:{img,name,sub}}]x3,
       sections:[{t0, kind:hook|round|count|cta|end, r?:i, cap?}], cta_lines, end_lines, alt}"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]
PREV = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
RAQM = ImageFont.Layout.RAQM
def F(n, s): return ImageFont.truetype(FD + n, s, layout_engine=RAQM)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
BUR0 = (96, 20, 40); BUR1 = (38, 8, 18); GOLD = (232, 186, 96); GOLD_D = (168, 122, 50); CREAM = (255, 244, 226); INK = (34, 10, 18); WHITE = (255, 255, 255)
UP = (40, 180, 110); DN = (226, 70, 110)
_C0 = W + H // 2 + 400
def _sheen_sprite(width=230, peak=.09):
    xs = np.arange(_C0 + 400 + W, dtype=np.float32)[None, :]; ys = np.arange(H, dtype=np.float32)[:, None]
    a = peak * np.exp(-((xs + .5 * ys - _C0) / width) ** 2)
    im = np.zeros((H, xs.shape[1], 4), np.uint8); im[..., :3] = 255; im[..., 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(im, 'RGBA')
_SHEEN = _sheen_sprite()
def sheen_at(t, per=2.3):
    p = -400 + ((t - 3.2) % per) / per * (W + H / 2 + 800); o = int(_C0 - p)
    return _SHEEN.crop((o, 0, o + W, H))
def tick_pulse(u):
    a = int(255 * .16 * math.exp(-(u - int(u)) / .12)); return Image.new('RGBA', (W, H), (255, 230, 180, a))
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
SZ = {'h1': lambda: AR(92), 'h2': lambda: AR(66), 'h3': lambda: AR(54), 'cap': lambda: TX(42), 'sub': lambda: TX(28),
      'big': lambda: NUM(96), 'en': lambda: NUM(60), 'en2': lambda: NUM(38), 'lab': lambda: NUM(30), 'cnt': lambda: NUM(300), 'pr': lambda: NUM(56)}
def T(s, f, col=WHITE):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, SZ[f](), col)
    return TXC[k]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def velvet():
    g = (yy / H)[..., None]; a = np.array(BUR0, np.float32) * (1 - g) + np.array(BUR1, np.float32) * g
    spot = np.exp(-(((xx - W / 2) / 520) ** 2 + ((yy - 820) / 600) ** 2)); a += 38 * spot[..., None] * np.array([1, .7, .55])[None, None]
    fold = .5 + .5 * np.sin(xx / 46 + np.sin(yy / 300) * 1.4); a *= (0.92 + .08 * fold)[..., None]
    a += np.random.default_rng(11).standard_normal((H, W)).astype(np.float32)[..., None] * 3
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
BG = velvet()
BG_HOOK = Image.fromarray(np.clip(np.array(GOLD, np.float32)[None, None] * (0.62 + .38 * (1 - yy / H))[..., None], 0, 255).astype(np.uint8)).convert('RGBA')
PX, PY, HALF, CH = 540, 610, 330, 300       # pivot, half beam, chain length
def stand():
    s = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rectangle((PX - 16, PY, PX + 16, 1350), fill=GOLD_D + (255,)); d.rectangle((PX - 8, PY, PX + 2, 1350), fill=GOLD + (255,))
    d.polygon([(PX - 170, 1400), (PX + 170, 1400), (PX + 90, 1340), (PX - 90, 1340)], fill=GOLD_D + (255,))
    d.rectangle((PX - 200, 1400, PX + 200, 1426), fill=GOLD + (255,))
    d.ellipse((PX - 30, PY - 70, PX + 30, PY - 10), fill=GOLD + (255,), outline=GOLD_D + (255,), width=4)
    return glow(s, (0, 0, 0), 14, 120).crop((28, 28, W + 28, H + 28))
STAND = stand()
def beam_img():
    b = Image.new('RGBA', (2 * HALF + 60, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(b)
    d.rounded_rectangle((0, 8, b.width - 1, 32), 12, fill=GOLD + (255,), outline=GOLD_D + (255,), width=3)
    for x in (30, b.width - 30): d.ellipse((x - 16, 4, x + 16, 36), fill=GOLD_D + (255,))
    return b
BEAM = beam_img()
def pan_img():
    p = Image.new('RGBA', (380, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.chord((0, -40, 379, 69), 0, 180, fill=GOLD + (255,), outline=GOLD_D + (255,), width=4); return p
PAN = pan_img()
def card(path, h=330):
    c = Image.open(path).convert('RGBA'); w = int(h * c.width / c.height); c = c.resize((w, h), Image.LANCZOS)
    m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 14, fill=255); c.putalpha(m); return c
R = spec['rounds']
CM = [glow(card(r['m']['img']), GOLD, 18, 150) for r in R]; CL = [glow(card(r['l']['img']), (120, 200, 255), 18, 150) for r in R]
def tag(txt, bg, fg):
    t = box(T(txt, 'pr', fg), bg, 14, 20, 0); g = Image.new('RGBA', (t.width, t.height + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.line((t.width / 2, 0, t.width / 2, 40), fill=GOLD + (255,), width=3); g.alpha_composite(t, (0, 40)); return g
def money(v): return f"${v:,.0f}"
TAGM = [tag(money(r['m']['price']), CREAM, INK) for r in R]; TAGL = tag('$ ?', (60, 120, 200), WHITE)
PILLS = []
for txt, col, arr in (('أغلى', UP, '▲'), ('أرخص', DN, '▼')):
    PILLS.append(box(T(txt, 'h2', WHITE), col, 30, 46, 4))
FS = (240, 300)
def face_reader(src, s0, dur):
    vf = f"scale={FS[0]}:{FS[1]}:force_original_aspect_ratio=increase,crop={FS[0]}:{FS[1]},fps={FPS},eq=saturation=1.05:contrast=1.05"
    pr = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', str(s0), '-t', str(dur + 1), '-i', src, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = FS[0] * FS[1] * 3; last = None
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes('RGB', FS, b); yield last
    while True: yield last
FM = Image.new('L', FS, 0); ImageDraw.Draw(FM).ellipse((0, 0, FS[0] - 1, FS[1] - 1), fill=255)
OVAL = Image.new('RGBA', (FS[0] + 40, FS[1] + 40), (0, 0, 0, 0)); do = ImageDraw.Draw(OVAL)
do.ellipse((2, 2, OVAL.width - 3, OVAL.height - 3), outline=GOLD + (255,), width=12); do.ellipse((14, 14, OVAL.width - 15, OVAL.height - 15), outline=GOLD_D + (255,), width=3)
OVAL = glow(OVAL, GOLD, 12, 120)
SEC = spec['sections']; D = spec['dur']; NF = int(round(D * FPS))
if PREV is None:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-ac', '1', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
gf = face_reader(spec['face']['src'], spec['face']['s0'], D)
FOOT = box(T(spec['foot'], 'sub', WHITE), INK, 12, 16, 2, 225)
PILL = Image.open('/home/claude/ch2022/repo/brand/brand_htr_logo_sig.png').convert('RGBA'); PILL.thumbnail((210, 110))
PILLB = box(PILL, (255, 255, 255), 18, 12, 8, 245)
RING_BG = Image.new('RGBA', (440, 440), (0, 0, 0, 0)); ImageDraw.Draw(RING_BG).ellipse((10, 10, 430, 430), fill=(40, 8, 18, 235))
for i in (range(NF) if PREV is None else range(int(max(PREV) * FPS) + 1)):
    t = i / FPS; ff = next(gf)
    if PREV is not None and not any(abs(t - q) < .5 / FPS for q in PREV): continue
    si = max([k for k, s in enumerate(SEC) if t >= s['t0']] or [0]); s = SEC[si]; u = t - s['t0']; kind = s['kind']
    hook = t < spec.get('hook_cut', .95); alt = hook or any(a <= t < b for a, b in spec.get('alt', []))
    fr = (BG_HOOK if alt else BG).copy()
    paste(fr, T('MAGIC', 'big', INK if alt else GOLD), 205, 232); paste(fr, T('vs', 'en2', WHITE), 345, 240); paste(fr, T('LORCANA', 'big', (30, 70, 150) if alt else (150, 210, 255)), 520, 232)
    paste(fr, T('أغلى ولا أرخص؟', 'h3', WHITE), 330, 335)
    fc = ff.convert('RGBA'); fc.putalpha(FM); paste(fr, OVAL, 905, 250); paste(fr, fc, 905, 250)
    paste(fr, box(T('LIVE', 'lab', WHITE), (200, 30, 50), 10, 12, 1), 905, 420)
    r = s.get('r', 0) if kind == 'round' else (0 if kind == 'hook' else None)
    fr.alpha_composite(STAND)
    th = math.radians(3.2 * math.sin(t * 1.5) + 1.2 * math.sin(t * 3.7))       # the beam sways and never settles
    lx, ly = PX - HALF * math.cos(th), PY - HALF * math.sin(th); rx, ry = PX + HALF * math.cos(th), PY + HALF * math.sin(th)
    d = ImageDraw.Draw(fr)
    for ex, ey in ((lx, ly), (rx, ry)):
        d.line((ex, ey, ex - 175, ey + CH), fill=GOLD + (230,), width=3); d.line((ex, ey, ex + 175, ey + CH), fill=GOLD + (230,), width=3)
    paste(fr, BEAM, PX, PY, 1, 1, -math.degrees(th))
    if r is not None:
        e = 1 if kind == 'hook' else ebk(u / .45)
        paste(fr, CM[r], lx, ly + CH - 175 - 60 * (1 - e), 1, 1 if kind == 'hook' else eo(u / .25))
        el = 1 if kind == 'hook' else ebk((u - .35) / .45)
        paste(fr, CL[r], rx, ry + CH - 175 - 60 * (1 - el), 1, 1 if kind == 'hook' else eo((u - .35) / .25))
    for ex, ey in ((lx, ly), (rx, ry)): paste(fr, PAN, ex, ey + CH + 18)
    if r is not None:
        paste(fr, TAGM[r], lx, ly + CH + 92); paste(fr, TAGL, rx, ry + CH + 92)
        paste(fr, box(T(R[r]['m']['name'], 'en2', INK), GOLD, 12, 14, 2), 230, 1548)
        paste(fr, box(T(R[r]['l']['name'], 'en2', WHITE), (60, 120, 200), 12, 14, 2), 850, 1548)
        paste(fr, T(R[r]['m']['sub'], 'sub', CREAM), 230, 1608); paste(fr, T(R[r]['l']['sub'], 'sub', CREAM), 850, 1608)
        for j in range(3):
            paste(fr, box(T(f'R{j + 1}', 'lab', INK if j == r else WHITE), GOLD if j == r else (90, 40, 55), 10, 12, 0), 70 + j * 74, 450)
    if kind in ('hook', 'round'):
        pu = .5 + .5 * math.sin(t * 4)
        paste(fr, PILLS[0], 390, 1440, 1 + .03 * pu); paste(fr, PILLS[1], 690, 1440, 1 + .03 * (1 - pu))
    if kind == 'count':
        n = max(1, 3 - int(u)); fu = u - int(u)
        ring = RING_BG.copy(); ImageDraw.Draw(ring).arc((10, 10, 430, 430), -90, -90 + 360 * (1 - cl(u / 3)), fill=GOLD + (255,), width=24)
        paste(fr, ring, 540, 1000); paste(fr, T(str(n), 'cnt', WHITE), 540, 980, 1 + .12 * (1 - eo(fu / .25)))
        paste(fr, box(T('جاوب الثلاث!', 'h3', WHITE), DN, 18, 22, 4), 540, 1440)
    if kind in ('cta', 'end'):
        veil = Image.new('RGBA', (W, H), (30, 6, 14, 150)); fr.alpha_composite(veil)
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
