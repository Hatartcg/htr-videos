"""timemachine_sealed.py — «HTR TIME MACHINE» (15 Dec 2026, challenge builder c22) for Sun 20 Dec 18:30 (sealed series, new look).
Sealed then-vs-now: a retro-future time-machine console in deep teal with orange neon. A glowing portal ring turns slowly behind
the active booster box; the console has two odometers: YEAR (the box's release year) and PRICE that rolls from THEN ($144 = 36
packs x $3.99) up to today's TCGplayer price. The 3rd box's PRICE odometer stays «$????» — the answer is NEVER shown (first
comment). Hadi's real face cam in a CRT monitor top-right (stream, muted). Orange backdrop for the first second (hook_cut), then
the teal lab; backdrop flips on words (alt ranges). One smoothstep push-in 1.00 -> 1.03, gentle bob, soft sheen from 3.2 s.
python3 timemachine_sealed.py spec.json out.mp4 [t1,t2,..  -> preview PNGs only]
spec: {audio, dur, hook_cut, face:{src,s0}, foot, then, boxes:[{img,name,year,now}]x3 (now=null for the hidden one),
       sections:[{t0, kind:hook|box|q|count|cta|end, box?:i, cap?}], cta_lines, end_lines, alt:[[a,b],..]}"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]
PREV = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
RAQM = ImageFont.Layout.RAQM
def F(n, s): return ImageFont.truetype(FD + n, s, layout_engine=RAQM)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
TEAL0 = (6, 34, 42); TEAL1 = (10, 62, 72); ORANGE = (255, 128, 36); MINT = (92, 240, 200); WHITE = (255, 255, 255); INK = (8, 22, 28)
CREAM = (255, 236, 210)
_C0 = W + H // 2 + 400
def _sheen_sprite(width=230, peak=.10):
    xs = np.arange(_C0 + 400 + W, dtype=np.float32)[None, :]; ys = np.arange(H, dtype=np.float32)[:, None]
    a = peak * np.exp(-((xs + .5 * ys - _C0) / width) ** 2)
    im = np.zeros((H, xs.shape[1], 4), np.uint8); im[..., :3] = 255; im[..., 3] = np.clip(a * 255, 0, 255).astype(np.uint8)
    return Image.fromarray(im, 'RGBA')
_SHEEN = _sheen_sprite()
def sheen_at(t, per=2.2):
    p = -400 + ((t - 3.2) % per) / per * (W + H / 2 + 800); o = int(_C0 - p)
    return _SHEEN.crop((o, 0, o + W, H))
def tick_pulse(u):
    a = int(255 * .16 * math.exp(-(u - int(u)) / .12)); return Image.new('RGBA', (W, H), (255, 200, 150, a))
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
SZ = {'h1': lambda: AR(92), 'h2': lambda: AR(68), 'h3': lambda: AR(54), 'cap': lambda: TX(42), 'sub': lambda: TX(30),
      'big': lambda: NUM(116), 'en': lambda: NUM(60), 'en2': lambda: NUM(40), 'lab': lambda: NUM(30), 'cnt': lambda: NUM(300), 'odo': lambda: NUM(88)}
def T(s, f, col=WHITE):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, SZ[f](), col)
    return TXC[k]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def lab_bg():
    g = (yy / H)[..., None]; a = np.array(TEAL1, np.float32) * (1 - g) + np.array(TEAL0, np.float32) * g
    spot = np.exp(-(((xx - W / 2) / 560) ** 2 + ((yy - 860) / 520) ** 2)); a += 34 * spot[..., None]
    a += np.random.default_rng(5).standard_normal((H, W)).astype(np.float32)[..., None] * 3.5
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    for j in range(10):                                                     # perspective floor grid below the console line
        yv = 1190 + 14 * j + 4 * j * j; d.line((70, yv, W - 70, yv), fill=MINT + (22,), width=2)
    for k in range(-3, 4):                                                  # kept inside the frame (QA: no line touching an edge)
        d.line((W / 2 + k * 40, 1190, W / 2 + k * 140, 1900), fill=MINT + (16,), width=2)
    for x in range(60, W, 120): d.line((x, 470, x, 1180), fill=(255, 255, 255, 7), width=1)   # faint wall panels
    return im
BG = lab_bg()
BG_HOOK = Image.fromarray(np.clip(np.array(ORANGE, np.float32)[None, None] * (0.62 + .38 * (1 - yy / H))[..., None], 0, 255).astype(np.uint8)).convert('RGBA')
def ring_sprite(R, col, w=10, dash=None):
    s = Image.new('RGBA', (2 * R + 40, 2 * R + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    if dash:
        for a0 in range(0, 360, dash * 2): d.arc((20, 20, 2 * R + 20, 2 * R + 20), a0, a0 + dash, fill=col + (255,), width=w)
    else: d.ellipse((20, 20, 2 * R + 20, 2 * R + 20), outline=col + (255,), width=w)
    return glow(s, col, 16, 170)
RING1 = ring_sprite(330, ORANGE, 8, 14); RING2 = ring_sprite(285, MINT, 5, 24); RING3 = ring_sprite(250, ORANGE, 3)
def boximg(path, h):
    c = Image.open(path).convert('RGBA'); a = np.array(c)                 # knock out the white product-photo backdrop
    from scipy import ndimage
    wh = (a[..., :3].min(axis=2) > 236); lab, _ = ndimage.label(wh)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bgm = np.isin(lab, list(edge)); al = np.where(bgm, 0, 255).astype(np.uint8)
    al = np.array(Image.fromarray(al).filter(ImageFilter.GaussianBlur(1.2))); a[..., 3] = al; c = Image.fromarray(a)
    bb = c.getchannel('A').getbbox(); c = c.crop(bb) if bb else c; w = int(h * c.width / c.height)
    if w > 620: w = 620; h = int(w * c.height / c.width)
    return c.resize((w, h), Image.LANCZOS)
BOX = spec['boxes']; BI = [boximg(b['img'], 520) for b in BOX]; BS = [boximg(b['img'], 200) for b in BOX]
BG_ACT = [glow(b, ORANGE, 30, 150) for b in BI]
SIL = []
for b in BI:                                                                # the hidden box: dark silhouette with a mint rim
    s = Image.new('RGBA', b.size, INK + (255,)); s.putalpha(b.getchannel('A')); s = glow(s, MINT, 18, 200)
    q = T('?', 'cnt', ORANGE); q.thumbnail((int(b.size[0] * .55), int(b.size[1] * .6))); paste(s, q, s.width / 2, s.height / 2)
    SIL.append(s)
LET = 'ABC'
def console():
    c = Image.new('RGBA', (W - 80, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, c.width - 1, c.height - 1), 34, fill=(14, 44, 52, 245), outline=ORANGE + (255,), width=4)
    d.rounded_rectangle((14, 14, c.width - 15, c.height - 15), 26, outline=(255, 255, 255, 30), width=2)
    for i, (x0, x1, lab) in enumerate(((40, 360, 'YEAR'), (400, c.width - 40, 'PRICE'))):
        d.rounded_rectangle((x0, 70, x1, 230), 18, fill=(4, 14, 18, 255), outline=MINT + (200,), width=3)
        paste(c, T(lab, 'lab', MINT), (x0 + x1) / 2, 44)
    for k in range(6): d.ellipse((60 + k * 46, 262, 84 + k * 46, 286), fill=(ORANGE if k % 2 == 0 else MINT) + (200,))
    paste(c, T('TCGplayer', 'lab', (180, 210, 210)), c.width - 160, 274)
    return c
CON = console(); CONY = 1340
def odo(txt, cx, cy, roll=0.0, col=CREAM):
    im = T(txt, 'odo', col); return im
def face_reader(src, s0, dur, FS=(300, 230)):
    vf = f"scale={FS[0]}:{FS[1]}:force_original_aspect_ratio=increase,crop={FS[0]}:{FS[1]},fps={FPS},eq=saturation=1.05:contrast=1.05"
    pr = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', str(s0), '-t', str(dur + 1), '-i', src, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = FS[0] * FS[1] * 3; last = None
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes('RGB', FS, b); yield last
    while True: yield last
FS = (300, 230)
CRT = Image.new('RGBA', (FS[0] + 44, FS[1] + 70), (0, 0, 0, 0)); dc = ImageDraw.Draw(CRT)
dc.rounded_rectangle((0, 0, CRT.width - 1, CRT.height - 1), 26, fill=(30, 34, 36, 255), outline=ORANGE + (255,), width=5)
dc.ellipse((CRT.width - 44, CRT.height - 40, CRT.width - 26, CRT.height - 22), fill=(255, 60, 60, 255))
CRT = glow(CRT, ORANGE, 12, 110)
SCAN = Image.new('RGBA', FS, (0, 0, 0, 0)); ds = ImageDraw.Draw(SCAN)
for y in range(0, FS[1], 4): ds.line((0, y, FS[0], y), fill=(0, 0, 0, 40))
FM = Image.new('L', FS, 0); ImageDraw.Draw(FM).rounded_rectangle((0, 0, FS[0] - 1, FS[1] - 1), 18, fill=255)
SEC = spec['sections']; D = spec['dur']; NF = int(round(D * FPS))
if PREV is None:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-ac', '1', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
gf = face_reader(spec['face']['src'], spec['face']['s0'], D)
FOOT = box(T(spec['foot'], 'sub', WHITE), INK, 12, 16, 2, 225)
PILL = Image.open('/home/claude/ch2022/repo/brand/brand_htr_logo_sig.png').convert('RGBA'); PILL.thumbnail((210, 110))
PILLB = box(PILL, (255, 255, 255), 18, 12, 8, 245)
RING_BG = Image.new('RGBA', (440, 440), (0, 0, 0, 0)); ImageDraw.Draw(RING_BG).ellipse((10, 10, 430, 430), fill=(6, 24, 30, 235))
THEN = spec.get('then', 144)
def money(v): return f"${v:,.0f}"
for i in (range(NF) if PREV is None else range(int(max(PREV) * FPS) + 1)):
    t = i / FPS; ff = next(gf)
    if PREV is not None and not any(abs(t - q) < .5 / FPS for q in PREV): continue
    si = max([k for k, s in enumerate(SEC) if t >= s['t0']] or [0]); s = SEC[si]; u = t - s['t0']; kind = s['kind']
    hook = t < spec.get('hook_cut', .95); alt = hook or any(a <= t < b for a, b in spec.get('alt', []))
    fr = (BG_HOOK if alt else BG).copy(); bob = 6 * math.sin(t * 2.3)
    paste(fr, T('HTR TIME MACHINE', 'en', WHITE), 330, 245)
    paste(fr, box(T(f'THEN {money(THEN)}  →  NOW ?', 'lab', INK), MINT, 10, 14, 2), 330, 322)
    paste(fr, T('رجّعناك بالزمن', 'h3', WHITE), 330, 392)
    fc = ff.convert('RGBA'); fc.alpha_composite(SCAN); fc.putalpha(FM)
    paste(fr, CRT, 868, 300); paste(fr, fc, 868, 290)
    paste(fr, box(T('LIVE', 'lab', WHITE), (230, 40, 40), 10, 12, 1), 800, 445)
    act = s.get('box') if kind == 'box' else None
    # portal rings behind the stage (slow constant rotation = motion floor)
    cy0 = 860
    if not hook:
        paste(fr, RING1.rotate(t * 14, resample=Image.BICUBIC), 540, cy0, 1, .85 if act is not None else .55)
        paste(fr, RING2.rotate(-t * 22, resample=Image.BICUBIC), 540, cy0, 1, .8 if act is not None else .5)
        paste(fr, RING3, 540, cy0, 1 + .02 * math.sin(t * 3), .6)
    if kind in ('hook', 'q', 'count', 'cta', 'end') or act is None:
        dim = .35 if kind in ('cta', 'end') else (.55 if kind == 'count' else 1)
        for k, x in enumerate((215, 540, 865)):
            y = cy0 + 30 + 5 * math.sin(t * 2 + k * 2)
            im = SIL[k] if BOX[k].get('now') is None and kind != 'hook' else BI[k]
            if kind == 'hook' and BOX[k].get('now') is None: im = SIL[k]
            paste(fr, im, x, y, .5 * (1 + .015 * math.sin(t * 3 + k)), dim)
            paste(fr, box(T(LET[k], 'en2', INK), ORANGE, 14, 16, 0), x, y - 175, 1, dim)
    else:
        k = act; e = ebk(u / .4)
        im = SIL[k] if BOX[k].get('now') is None else BG_ACT[k]
        paste(fr, im, 540, cy0 + 20 + bob + 40 * (1 - e), .9 + .1 * e, eo(u / .25))
        paste(fr, box(T(BOX[k]['name'], 'en2', WHITE), INK, 12, 18, 2, 235), 540, 1205, 1, eo((u - .15) / .3))
        for j, x in enumerate((215, 540, 865)):                              # tiny lineup chips: which box we are on
            paste(fr, box(T(LET[j], 'lab', INK if j == k else WHITE), ORANGE if j == k else (40, 70, 78), 10, 14, 0), 70 + j * 70, 560)
    # console + odometers
    fr.alpha_composite(CON, (40, CONY))
    yr, pr = '----', money(THEN)
    if kind == 'box':
        b = BOX[s['box']]; yr = str(b['year'])
        if b.get('now') is None:
            pr = '$????' if u > .9 else money(THEN)
        else:
            r = eo((u - s.get('roll', .9)) / 1.3); v = THEN + (b['now'] - THEN) * r; pr = money(v)
    elif kind in ('q', 'count', 'cta', 'end'):
        b = BOX[2]; yr = str(b['year']); pr = '$????'
    pc = ORANGE if pr == '$????' else CREAM
    paste(fr, T(yr, 'odo', CREAM), 40 + 200, CONY + 150)
    paste(fr, T(pr, 'odo', pc), 40 + (400 + W - 120) / 2, CONY + 150)
    if kind == 'box' and BOX[s['box']].get('now') is not None and u > s.get('roll', .9):
        b = BOX[s['box']]; mult = b['now'] / THEN; kk = eo((u - s.get('roll', .9) - 1.2) / .3)
        if kk > 0: paste(fr, box(T(f'x{mult:.0f}', 'en', WHITE), (220, 50, 70), 16, 18, 0), 920, CONY - 40, 1, kk, -6)
    if kind == 'hook':
        paste(fr, box(T(spec.get('hook_big', '$144 → ???'), 'big', WHITE), INK, 22, 26, 2), 540, 1185 + bob * .4, .8, 1, -2)
    if kind == 'q':
        paste(fr, box(T('كم صار سعره اليوم؟', 'h2', WHITE), INK, 20, 26, 6, 238), 540, 1205, 1, eo(u / .3))
    if kind == 'count':
        n = max(1, 3 - int(u)); fu = u - int(u)
        ring = RING_BG.copy(); ImageDraw.Draw(ring).arc((10, 10, 430, 430), -90, -90 + 360 * (1 - cl(u / 3)), fill=ORANGE + (255,), width=24)
        paste(fr, ring, 540, 860); paste(fr, T(str(n), 'cnt', WHITE), 540, 840, 1 + .12 * (1 - eo(fu / .25)))
        paste(fr, box(T('اكتب رقمك بالتعليقات!', 'h3', WHITE), (220, 50, 70), 18, 22, 4), 540, 1205)
    if kind in ('cta', 'end'):
        lines = spec['cta_lines'] if kind == 'cta' else spec['end_lines']
        for j, (ln, col, tc, y, d0) in enumerate(lines):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(ln, 'h3' if is_ar(ln) else 'en2', tuple(tc)), tuple(col)), 540, y - 260 + 14 * (1 - kk) + 4 * math.sin(u * 2.2 + j), 1, kk)
    if s.get('cap'):
        paste(fr, box(T(s['cap'], 'cap', WHITE), INK, 16, 20, 6, 220), 540, 1730, 1, eo(u / .2))
    if not hook: paste(fr, FOOT, 540, 1810)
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
