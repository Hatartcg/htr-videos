"""binder_top10.py — «HTR TOP 10 · BINDER» (15 Dec 2026, challenge builder) for Thu 17 Dec 18:30.
Vintage-collector look: dark green leather backdrop with cream stitching, a 10-pocket binder page at the bottom that fills as
each rank is read (#1 pocket stays locked «?»), the current card big in the middle with an Anton rank, coral price chip and
English name; Hadi's real face cam (muted stream) in a rounded window top-right. #1 = blurred + 3-s ring countdown, NO reveal.
Arabic captions drawn with PIL raqm (Readex Pro). One continuous smoothstep push-in 1.00→1.05 (no jumps).
python3 binder_top10.py spec.json out.mp4
spec: {audio, dur, face:{src,s0}, foot, cards:{k:{img,name,price,tag}}, rank_of:{k:rank}, hidden, hook_card,
       sections:[{t0, kind:hook|title|rank|q|count|cta|end, cards?:[k..], cap?}], end_lines, cta_lines}"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]
RAQM = ImageFont.Layout.RAQM
def F(n, s): return ImageFont.truetype(FD + n, s, layout_engine=RAQM)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
CREAM = (248, 240, 224); INK = (14, 34, 30); CORAL = (236, 94, 78); MINT = (126, 222, 192); WHITE = (255, 255, 255); WINE = (120, 30, 48)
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
TXC = {}
SZ = {'h1': lambda: AR(92), 'h2': lambda: AR(66), 'h3': lambda: AR(54), 'cap': lambda: TX(40), 'sub': lambda: TX(34), 'rank': lambda: NUM(250),
      'big': lambda: NUM(118), 'en': lambda: NUM(64), 'en2': lambda: NUM(42), 'lab': lambda: NUM(30), 'cnt': lambda: NUM(300), 'q': lambda: NUM(220)}
def T(s, f, col=WHITE):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, SZ[f](), col)
    return TXC[k]
# ---------- leather backdrop with stitching ----------
rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:H, 0:W]
def leather(c1, c2, seed):
    r = np.random.default_rng(seed); n = r.standard_normal((H // 4, W // 4)).astype(np.float32)
    n = np.array(Image.fromarray(((n - n.min()) / (n.max() - n.min()) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))) / 255.0
    k = np.clip(yy / H * .8 + .2 * np.sin(xx / W * 2.0), 0, 1)
    a = np.array(c1) * (1 - k[..., None]) + np.array(c2) * k[..., None]
    a = a * (0.9 + 0.16 * n[..., None])
    vig = 1 - 0.35 * (((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2)
    im = Image.fromarray(np.clip(a * vig[..., None], 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    for x in range(30, W - 30, 28): d.line((x, 26, x + 14, 26), fill=CREAM + (150,), width=3); d.line((x, H - 26, x + 14, H - 26), fill=CREAM + (150,), width=3)
    for y in range(30, H - 30, 28): d.line((26, y, 26, y + 14), fill=CREAM + (150,), width=3); d.line((W - 26, y, W - 26, y + 14), fill=CREAM + (150,), width=3)
    return im
BG = leather((18, 70, 62), (10, 40, 36), 3)
BG_HOOK = leather((240, 230, 208), (212, 196, 166), 4)   # cream leather: first second + spec['alt'] beats (real, detectable cuts)
ALT = spec.get('alt', [])
def is_alt(t): return t < spec.get('hook_cut', .95) or any(a <= t < b for a, b in ALT)
# ---------- binder page (bottom) ----------
PK = []  # pocket centres, index = rank-1
GX0, GY0, PW, PH = 70, 1556, 188, 168
for r in range(10):
    row, col = r // 5, r % 5
    PK.append((GX0 + col * PW + PW // 2, GY0 + row * PH + PH // 2))
def binder_base():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((50, 1536, 1030, 1904), 26, fill=(236, 228, 210, 235))
    for i, (x, y) in enumerate(PK):
        d.rounded_rectangle((x - 82, y - 76, x + 82, y + 76), 10, fill=(214, 204, 184, 255), outline=(190, 178, 156, 255), width=2)
        d.line((x - 70, y - 50, x + 70, y - 50), fill=(255, 255, 255, 120), width=2)
    for i, (x, y) in enumerate(PK):
        lab = T(f'#{i + 1}', 'lab', (120, 104, 86)); im.alpha_composite(lab, (x - lab.width // 2, y - lab.height // 2))
    return im
BINDER = binder_base()
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
# ---------- face window ----------
FW = (470, 44, 1040, 384); FS = (FW[2] - FW[0], FW[3] - FW[1])
FM = Image.new('L', FS, 0); ImageDraw.Draw(FM).rounded_rectangle((0, 0, FS[0] - 1, FS[1] - 1), 30, fill=255)
FRAME = Image.new('RGBA', (FS[0] + 14, FS[1] + 14), (0, 0, 0, 0)); ImageDraw.Draw(FRAME).rounded_rectangle((0, 0, FS[0] + 13, FS[1] + 13), 36, fill=CREAM + (255,))
def reader(src, s0, dur):
    vf = f"scale={FS[0]}:{FS[1]},fps={FPS},eq=saturation=1.06:contrast=1.04"
    pr = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', str(s0), '-t', str(dur + 1), '-i', src, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = FS[0] * FS[1] * 3; last = None
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes('RGB', FS, b); yield last
    while True: yield last
# ---------- cards ----------
def card(path, h, blur=0):
    im = Image.open(path).convert('RGBA'); s = h / im.height; im = im.resize((int(im.width * s), h), Image.LANCZOS)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur)); im = Image.blend(im, Image.new('RGBA', im.size, (40, 20, 50, 255)), .45)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), int(h * .035), fill=255); im.putalpha(m)
    sh = Image.new('RGBA', (im.width + 70, im.height + 70), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((35, 48, im.width + 35, im.height + 48), 20, fill=(0, 10, 8, 140))
    sh = sh.filter(ImageFilter.GaussianBlur(16)); sh.alpha_composite(im, (35, 35)); return sh
C = spec['cards']; RANK = spec['rank_of']; HID = spec['hidden']
BIG = {k: card(v['img'], 660, 34 if k == HID else 0) for k, v in C.items()}
DUO = {k: card(v['img'], 540) for k, v in C.items()}
THUMB = {k: card(v['img'], 146, 10 if k == HID else 0) for k, v in C.items()}
QMARK = box(T('?', 'en', WHITE), CORAL, 14, 30, 4)
SEC = spec['sections']; D = spec['dur']; NF = int(round(D * FPS))
def sec_end(i): return SEC[i + 1]['t0'] if i + 1 < len(SEC) else D
def placed(t):
    out = []
    for i, s in enumerate(SEC):
        if s['kind'] == 'rank' and t >= sec_end(i) - .35: out += s['cards']
    return out
PREV = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
if PREV is None: p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-ac', '1', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
gf = reader(spec['face']['src'], spec['face']['s0'], D)
FOOT = box(T(spec['foot'], 'sub', CREAM), INK, 12, 16, 2, 200)
for i in (range(NF) if PREV is None else range(int(max(PREV) * FPS) + 1)):
    t = i / FPS
    if PREV is not None and not any(abs(t - q) < .5 / FPS for q in PREV): next(gf); continue
    si = max([k for k, s in enumerate(SEC) if t >= s['t0']] or [0]); s = SEC[si]; u = t - s['t0']; se = sec_end(si) - s['t0']
    al = is_alt(t); HC = INK if al else CREAM
    fr = (BG_HOOK if al else BG).copy()
    ff = next(gf)
    fr.alpha_composite(FRAME, (FW[0] - 7, FW[1] - 7)); fr.paste(ff.convert('RGBA'), FW[:2], FM)
    paste(fr, box(T('LIVE', 'lab', WHITE), CORAL, 10, 14, 1), FW[0] + 64, FW[3] - 32)
    # left header
    if s['kind'] != 'hook':
        paste(fr, T('TOP 10', 'big', HC), 250, 236)
        paste(fr, box(T('LEGENDARY COLLECTION', 'lab', INK), MINT, 10, 14, 2), 250, 324)
        paste(fr, T('أغلى ١٠ كروت', 'h3', HC), 250, 384)
    fr.alpha_composite(BINDER)
    for k in placed(t):
        x, y = PK[RANK[k] - 1]; bob = 2.5 * math.sin(t * 2.2 + RANK[k])
        paste(fr, THUMB[k], x, y + 10 + bob)
    x1, y1 = PK[0]; paste(fr, QMARK, x1, y1 + 2 * math.sin(t * 3), 1 + .06 * math.sin(t * 4))
    bb = 8 * math.sin(t * 2.4)
    if s['kind'] == 'hook':
        k = spec['hook_card']
        paste(fr, BIG[k], 600, 960, .98, 1, 0)   # hook held still: calm, readable 1-3 s
        paste(fr, box(T('COMMON', 'en2', WHITE), WINE, 14, 18, 2), 300, 560, 1, 1, -6)
        paste(fr, box(T('$1,000', 'big', WHITE), CORAL, 22, 26, 2), 830, 600, 1, 1, 4)
        paste(fr, box(T('كرت عادي… بألف دولار؟!', 'h2', WHITE), INK, 20, 26, 6, 235), 540, 1350)
        paste(fr, box(T('ومو حتى رقم ١!', 'h3', INK), MINT, 18, 22, 4), 540, 1462)
        paste(fr, T('TOP 10', 'big', HC), 250, 236); paste(fr, box(T('LEGENDARY COLLECTION', 'lab', INK), MINT, 10, 14, 2), 250, 324)
    elif s['kind'] == 'title':
        k = HID; ki = ebk(u / .4)
        paste(fr, BIG[k], 600, 930 + bb, .9 * max(.05, ki), 1, 2 * math.sin(t * 1.5))
        paste(fr, T('?', 'q', WHITE), 600, 900 + bb, 1, ki)
        paste(fr, box(T('#1 = ?', 'en', WHITE), CORAL, 18, 22, 2), 600, 1310, 1, eo((u - .3) / .3))
        paste(fr, box(T('خمّن رقم ١ قبل لا ينكشف!', 'h3', WHITE), INK, 18, 22, 4, 235), 540, 1420, 1, eo((u - .6) / .3))
    elif s['kind'] == 'rank':
        ks = s['cards']; ki = ebk(u / .38); out = eo((u - (se - .6)) / .5)
        cnt = len(ks)
        for j, k in enumerate(ks):
            c = C[k]; r = RANK[k]
            if cnt == 1: cx, cy, im = 610, 900, BIG[k]
            else: cx, cy, im = (330 if j == 0 else 770), 930, DUO[k]
            tx, ty = PK[r - 1]
            x = cx + (1 - ki) * 520 + (tx - cx) * out; y = cy + bb * .5 + (ty - cy) * out
            sc = (1 - out) * 1.0 + out * (146 / im.height * 1.0) * (660 / 660)
            paste(fr, im, x, y, max(.05, sc * (1 + .02 * cl(u / 3))), 1, (-2 + 4 * j) * (1 - out))
            if out < .5:
                a = 1 - out * 2
                if cnt == 1:
                    paste(fr, T(f'#{r}', 'rank', HC), 185 if r < 10 else 200, 640, 1 if r < 10 else .8, a * ki)
                    paste(fr, box(T(c['price'], 'big', WHITE), CORAL, 22, 26, 2), 610, 1300, 1, a * ki)
                    paste(fr, box(T(c['name'], 'en2', INK), CREAM, 14, 18, 2), 610, 1405, 1, a * ki)
                    paste(fr, box(T(c['tag'], 'lab', WHITE), WINE, 10, 14, 1), 860, 520, 1, a * ki, 5)
                else:
                    paste(fr, T(f'#{r}', 'h1', HC), cx, 560, 1, a * ki)
                    paste(fr, box(T(c['price'], 'en', WHITE), CORAL, 18, 22, 2), cx, 1250, 1, a * ki)
                    paste(fr, box(T(c['name'], 'en2', INK), CREAM, 14, 18, 2), cx, 1345, 1, a * ki)
                    paste(fr, box(T(c['tag'], 'lab', WHITE), WINE, 10, 14, 1), cx, 1420, 1, a * ki)
    elif s['kind'] in ('q', 'count'):
        k = HID
        paste(fr, BIG[k], 600, 900 + bb, 1.0 + .03 * cl((t - s['t0']) / 6), 1, 1.5 * math.sin(t * 1.3))
        paste(fr, T('#1', 'rank', HC), 150, 640)
        paste(fr, box(T('$ ? ? ? ?', 'big', WHITE), CORAL, 22, 26, 2), 610, 1300)
        if s['kind'] == 'q':
            paste(fr, box(T('أغلى من Gengar… مين هو؟', 'h3', WHITE), INK, 18, 22, 4, 235), 540, 1420, 1, eo(u / .3))
            paste(fr, T('?', 'q', WHITE), 600, 880 + bb, 1, eo(u / .3))
        else:
            n = 3 - int(u); n = max(1, n); fu = u - int(u)
            ring = Image.new('RGBA', (420, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(ring)
            d.ellipse((10, 10, 410, 410), fill=(14, 34, 30, 215))
            d.arc((10, 10, 410, 410), -90, -90 + 360 * (1 - cl(u / 3)), fill=CORAL + (255,), width=22)
            paste(fr, ring, 600, 900)
            paste(fr, T(str(n), 'cnt', WHITE), 600, 880, 1 + .12 * (1 - eo(fu / .25)))
            paste(fr, box(T('اكتب اسمه قبل لا يخلص الوقت!', 'h3', INK), MINT, 18, 22, 4), 540, 1420)
    elif s['kind'] in ('cta', 'end'):
        lines = spec['cta_lines'] if s['kind'] == 'cta' else spec['end_lines']
        paste(fr, BIG[HID], 600, 860 + bb, .62, .55, 2 * math.sin(t))
        for j, (ln, col, tc, y, d0) in enumerate(lines):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(ln, 'h3' if is_ar(ln) else 'en2', tuple(tc)), tuple(col)), 540, y + 14 * (1 - kk) + 4 * math.sin(u * 2.2 + j), 1, kk)
    if s.get('cap'):
        paste(fr, box(T(s['cap'], 'cap', WHITE), INK, 16, 20, 6, 215), 540, 1488, 1, eo(u / .2))
    if s['kind'] not in ('hook',): paste(fr, FOOT, 540, 470)
    # one slow continuous push-in for the whole video (smoothstep, 1.00 -> 1.035, anchored low so the binder stays in frame), logo pill stays fixed
    if t >= 3.2: fr.alpha_composite(sheen_at(t))
    if s['kind'] == 'count': fr.alpha_composite(tick_pulse(u))
    z = 1 + .035 * ss(t / D)
    if z > 1.0005:
        cw2, ch2 = W / z, H / z; x0 = (W - cw2) / 2; y0 = (H - ch2) * .8
        fr = fr.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw2, y0 + ch2))
    fr.alpha_composite(PILL, (44, 38))
    if PREV is None: p.stdin.write(fr.convert('RGB').tobytes())
    else: fr.convert('RGB').save(f'{OUT}_{t:05.2f}.png')
if PREV is None: p.stdin.close(); p.wait()
print('done', OUT)
