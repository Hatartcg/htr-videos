"""envelope_guess.py — «HTR · THE RIGHT ENVELOPE» (15 Dec 2026, challenge builder) for Fri 18 Dec 18:30.
Light look (new vs. the dark templates of the week): cream paper desk with grain, a graded slab in the middle, three kraft
envelopes with red wax seals (1/2/3) and an amount on each, Hadi's real face cam as a taped, tilted polaroid top-right.
Charcoal paper for the very first second, then the cut to cream at hook_cut. The envelope being read lifts and glows;
3-s ring countdown over the slab; the answer is NEVER shown (first comment). Captions drawn with PIL raqm.
One continuous smoothstep push-in 1.00 -> 1.03 (no jumps).
python3 envelope_guess.py spec.json out.mp4 [t1,t2,..  -> preview PNGs only]
spec: {audio, dur, hook_cut, face:{src,s0}, card, foot, slab_label:[l1,l2], env:[amt1,amt2,amt3],
       sections:[{t0, kind:hook|card|env|q|count|cta|end, env?:i, cap?}], cta_lines, end_lines}"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]
PREV = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
RAQM = ImageFont.Layout.RAQM
def F(n, s): return ImageFont.truetype(FD + n, s, layout_engine=RAQM)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
PAPER = (244, 236, 220); INK = (34, 30, 28); RED = (178, 34, 40); KRAFT = (196, 152, 102); KRAFT_D = (150, 108, 66)
WHITE = (255, 255, 255); TEAL = (22, 120, 120); CHAR = (40, 38, 40)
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
def shadow(im, r=18, off=(0, 14), a=110):
    sh = Image.new('RGBA', (im.width + 4 * r, im.height + 4 * r), (0, 0, 0, 0))
    m = im.getchannel('A').point(lambda v: int(v * a / 255)); blk = Image.new('RGBA', im.size, (20, 14, 8, 255)); blk.putalpha(m)
    sh.alpha_composite(blk, (2 * r + off[0], 2 * r + off[1])); sh = sh.filter(ImageFilter.GaussianBlur(r)); sh.alpha_composite(im, (2 * r, 2 * r)); return sh
TXC = {}
SZ = {'h1': lambda: AR(96), 'h2': lambda: AR(70), 'h3': lambda: AR(56), 'cap': lambda: TX(42), 'sub': lambda: TX(32),
      'big': lambda: NUM(120), 'amt': lambda: F('font_readex_b.ttf', 42), 'en': lambda: NUM(64), 'en2': lambda: NUM(44), 'lab': lambda: NUM(30), 'cnt': lambda: NUM(300), 'seal': lambda: NUM(58)}
def T(s, f, col=WHITE):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, SZ[f](), col)
    return TXC[k]
yy, xx = np.mgrid[0:H, 0:W]
def paper(c1, c2, seed, fib=True):
    r = np.random.default_rng(seed); n = r.standard_normal((H // 3, W // 3)).astype(np.float32)
    n = np.array(Image.fromarray(((n - n.min()) / (n.max() - n.min()) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2))) / 255.0
    k = np.clip(yy / H, 0, 1)
    a = np.array(c1) * (1 - k[..., None]) + np.array(c2) * k[..., None]
    a = a * (0.95 + 0.07 * n[..., None])
    vig = 1 - 0.22 * (((xx - W / 2) / (W * .8)) ** 2 + ((yy - H / 2) / (H * .75)) ** 2)
    im = Image.fromarray(np.clip(a * vig[..., None], 0, 255).astype(np.uint8)).convert('RGBA')
    if fib:
        d = ImageDraw.Draw(im)
        for i in range(260):
            x, y = r.integers(0, W), r.integers(0, H); l = r.integers(6, 22); ang = r.uniform(0, math.pi)
            d.line((x, y, x + l * math.cos(ang), y + l * math.sin(ang)), fill=(120, 100, 80, 40), width=1)
    return im
BG = paper((246, 239, 224), (226, 214, 192), 5)
BG_HOOK = paper((52, 50, 54), (24, 22, 26), 6)   # charcoal: first second + spec['alt'] spotlight beats (real cuts)
ALT = spec.get('alt', [])
# ---------- slab ----------
def slab(path, h=640):
    c = Image.open(path).convert('RGBA'); cw = int(h * .63 * .86); ch = int(cw * c.height / c.width); c = c.resize((cw, ch), Image.LANCZOS)
    m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, cw - 1, ch - 1), 14, fill=255); c.putalpha(m)
    sw, sh_ = cw + 60, ch + 190
    s = Image.new('RGBA', (sw, sh_), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rounded_rectangle((0, 0, sw - 1, sh_ - 1), 26, fill=(232, 238, 244, 235), outline=(170, 182, 196, 255), width=4)
    d.rounded_rectangle((16, 16, sw - 17, 132), 12, fill=(250, 250, 250, 255), outline=(178, 34, 40, 255), width=4)
    l1, l2 = spec['slab_label']
    paste(s, T(l1, 'lab', INK), sw / 2 - 60, 50); paste(s, T(l2, 'lab', INK), sw / 2 - 60, 96)
    paste(s, T('10', 'en', RED), sw - 70, 74)
    s.alpha_composite(c, (30, 158))
    g = Image.new('RGBA', s.size, (0, 0, 0, 0)); ImageDraw.Draw(g).polygon([(sw * .15, 150), (sw * .42, 150), (sw * .05, sh_ - 20), (0, sh_ - 20), (0, sh_ * .55)], fill=(255, 255, 255, 46))
    s.alpha_composite(g)
    return shadow(s, 22, (0, 18), 120)
SLAB = slab(spec['card'], 760)
# ---------- envelopes ----------
def envelope(i, amt):
    ew, eh = 316, 214; e = Image.new('RGBA', (ew, eh), (0, 0, 0, 0)); d = ImageDraw.Draw(e)
    d.rounded_rectangle((0, 0, ew - 1, eh - 1), 10, fill=KRAFT + (255,), outline=KRAFT_D + (255,), width=3)
    d.polygon([(4, 4), (ew - 5, 4), (ew / 2, eh * .52)], fill=(208, 166, 116, 255), outline=KRAFT_D + (255,))
    d.line((4, eh - 5, ew * .42, eh * .58), fill=KRAFT_D + (160,), width=2); d.line((ew - 5, eh - 5, ew * .58, eh * .58), fill=KRAFT_D + (160,), width=2)
    sl = Image.new('RGBA', (96, 96), (0, 0, 0, 0)); sd = ImageDraw.Draw(sl)
    for k in range(14):
        a = k / 14 * 2 * math.pi; sd.ellipse((48 + 34 * math.cos(a) - 14, 48 + 34 * math.sin(a) - 14, 48 + 34 * math.cos(a) + 14, 48 + 34 * math.sin(a) + 14), fill=RED + (255,))
    sd.ellipse((10, 10, 86, 86), fill=(196, 44, 48, 255)); sd.ellipse((20, 20, 76, 76), outline=(130, 20, 26, 255), width=3)
    paste(sl, T(str(i + 1), 'seal', (255, 228, 210)), 48, 46)
    paste(e, sl, ew / 2, eh * .5)
    tag = box(T(amt, 'amt', INK), (252, 248, 238), 8, 14, 0)
    paste(e, tag, ew / 2, eh - 18)
    return e
ENV = [shadow(envelope(i, a), 14, (0, 12), 110) for i, a in enumerate(spec['env'])]
EX = [188, 540, 892]; EY = 1450
# ---------- face polaroid ----------
FS = (380, 286)
def reader(src, s0, dur):
    vf = f"scale={FS[0]}:{FS[1]}:force_original_aspect_ratio=increase,crop={FS[0]}:{FS[1]},fps={FPS},eq=saturation=1.05:contrast=1.04"
    pr = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', str(s0), '-t', str(dur + 1), '-i', src, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = FS[0] * FS[1] * 3; last = None
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes('RGB', FS, b); yield last
    while True: yield last
def polaroid(ph):
    pw, ph_ = FS[0] + 36, FS[1] + 100
    p = Image.new('RGBA', (pw, ph_), (252, 250, 246, 255)); p.paste(ph, (18, 18))
    paste(p, T('LIVE', 'lab', RED), 70, ph_ - 42)
    paste(p, T('HTR STREAM', 'lab', INK), pw - 120, ph_ - 42)
    tape = Image.new('RGBA', (150, 46), (236, 226, 190, 170))
    p2 = Image.new('RGBA', (pw + 60, ph_ + 60), (0, 0, 0, 0)); p2.alpha_composite(p, (30, 30)); paste(p2, tape, (pw + 60) / 2, 34, 1, 1, -4)
    return p2
SEC = spec['sections']; D = spec['dur']; NF = int(round(D * FPS))
def sec_end(i): return SEC[i + 1]['t0'] if i + 1 < len(SEC) else D
if PREV is None:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-ac', '1', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
gf = reader(spec['face']['src'], spec['face']['s0'], D)
FOOT = box(T(spec['foot'], 'sub', PAPER), INK, 12, 16, 2, 225)
PILL = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA'); PILL.thumbnail((210, 110))
PILLB = box(PILL, (255, 255, 255), 18, 12, 8, 245)
RING_BG = Image.new('RGBA', (440, 440), (0, 0, 0, 0)); ImageDraw.Draw(RING_BG).ellipse((10, 10, 430, 430), fill=(28, 26, 26, 225))
def active_env(t):
    for i, s in enumerate(SEC):
        if s['kind'] == 'env' and s['t0'] <= t < sec_end(i): return s['env'], t - s['t0']
    return None, 0
for i in (range(NF) if PREV is None else range(int(max(PREV) * FPS) + 1)):
    t = i / FPS; ff = next(gf)
    if PREV is not None and not any(abs(t - q) < .5 / FPS for q in PREV): continue
    si = max([k for k, s in enumerate(SEC) if t >= s['t0']] or [0]); s = SEC[si]; u = t - s['t0']
    hook = t < spec.get('hook_cut', .95); dk = hook or any(a <= t < b for a, b in ALT)
    fr = (BG_HOOK if dk else BG).copy(); bb = 7 * math.sin(t * 2.3)
    hdr = (240, 232, 214) if dk else INK
    # header (left)
    paste(fr, T('PRICE CHALLENGE', 'lab', WHITE if dk else RED), 270, 196)
    paste(fr, T('WHICH ENVELOPE?', 'en', hdr), 270, 262)
    paste(fr, T('أي ظرف فيه السعر الصح؟', 'h3', hdr), 270, 340)
    # face polaroid (top-right, tilted)
    paste(fr, shadow(polaroid(ff), 14, (0, 12), 100), 820, 250, .92, 1, -4 + .6 * math.sin(t * .9))
    # slab
    kind = s['kind']; dim = kind in ('count', 'cta', 'end')
    sc = .98 + .012 * math.sin(t * 1.4)
    paste(fr, SLAB, 540, 870 + bb * .6, sc * (.86 if kind in ('cta', 'end') else 1), .55 if kind in ('cta', 'end') else 1, 1.2 * math.sin(t * 1.1))
    if kind == 'hook':
        paste(fr, box(T('SOLD · NOV 2026', 'en2', WHITE), RED, 14, 20, 2), 830, 470, 1, 1, 6)
        paste(fr, box(T('انباع بمزاد… وش سعره؟', 'h2', PAPER), INK, 20, 26, 6, 238), 540, 1215)
    if kind == 'card':
        paste(fr, box(T('Charizard Gold Star', 'en2', WHITE), RED, 14, 20, 2), 540, 1170, 1, eo(u / .3))
        paste(fr, box(T('Dragon Frontiers', 'lab', INK), PAPER, 12, 16, 2), 400, 1248, 1, eo((u - 1.4) / .3))
        paste(fr, box(T('PSA 10', 'lab', WHITE), TEAL, 12, 16, 2), 680, 1248, 1, eo((u - 2.6) / .3))
    # envelopes
    ae, au = active_env(t)
    for k in range(3):
        a = 1.0; lift = 0; scl = 1.0
        if ae is not None:
            if k == ae: e = ebk(au / .35); lift = -46 * e; scl = 1 + .12 * e
            else: a = .55
        if kind == 'q': lift = -10 * math.sin(t * 5 + k)
        if kind in ('cta', 'end'): a = .45
        if ae == k:
            gl = Image.new('RGBA', (420, 330), (0, 0, 0, 0)); ImageDraw.Draw(gl).rounded_rectangle((30, 30, 390, 300), 40, fill=(255, 214, 120, 110)); gl = gl.filter(ImageFilter.GaussianBlur(24))
            paste(fr, gl, EX[k], EY + lift, scl)
        paste(fr, ENV[k], EX[k], EY + lift + 2.5 * math.sin(t * 2 + k * 1.7), scl, a, (-3 + 3 * k) * (1 - (k == ae)))
    if kind == 'q':
        paste(fr, box(T('أي ظرف تفتح؟', 'h1', PAPER), INK, 22, 28, 6, 238), 540, 1215, 1, eo(u / .3))
    if kind == 'count':
        n = max(1, 3 - int(u)); fu = u - int(u)
        ring = RING_BG.copy(); ImageDraw.Draw(ring).arc((10, 10, 430, 430), -90, -90 + 360 * (1 - cl(u / 3)), fill=RED + (255,), width=24)
        paste(fr, ring, 540, 860)
        paste(fr, T(str(n), 'cnt', WHITE), 540, 840, 1 + .12 * (1 - eo(fu / .25)))
        paste(fr, box(T('اختار رقم الظرف!', 'h3', WHITE), RED, 18, 22, 4), 540, 1215)
    if kind in ('cta', 'end'):
        lines = spec['cta_lines'] if kind == 'cta' else spec['end_lines']
        for j, (ln, col, tc, y, d0) in enumerate(lines):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(ln, 'h3' if is_ar(ln) else 'en2', tuple(tc)), tuple(col)), 540, y + 14 * (1 - kk) + 4 * math.sin(u * 2.2 + j), 1, kk)
    if s.get('cap'):
        paste(fr, box(T(s['cap'], 'cap', WHITE), INK, 16, 20, 6, 220), 540, 1655, 1, eo(u / .2))
    if not hook: paste(fr, FOOT, 540, 1745)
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
