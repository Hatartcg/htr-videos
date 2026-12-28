"""heat_check.py — «HTR · HEAT CHECK» weekly price-moves higher/lower (content-maker, 28 Dec 2026, Mon 18:30 slot
«أكبر قفزات الأسعار» kept as topic, format changed to higher-lower because top5 tested 61%).
Look: night-navy studio, a tall glass THERMOMETER beside each real card. Mercury sits at last week's TCGplayer price; on the
reveal it rises coral (طلع) or drops ice-cyan (نزل) with a rubber stamp; the last round stays «?» behind a 3-s countdown
(answer in the first comment). Hadi's real face cam (stream, muted) in a round window top-left. HTR logo on a white pill top-right
the whole video. python3 heat_check.py spec.json out.mp4 [en=1] [prev=t1,t2]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]
kw = dict(a.split('=', 1) for a in sys.argv[3:])
EN = kw.get('en') == '1'; PREV = [float(x) for x in kw['prev'].split(',')] if 'prev' in kw else None
RAQM = ImageFont.Layout.RAQM
def F(n, s): return ImageFont.truetype(FD + n, s, layout_engine=RAQM)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('readex_arabic-700.ttf', s)
TXL = lambda s: F('readex_latin-700.ttf', s)
NAVY0 = (11, 16, 38); NAVY1 = (30, 40, 84); WHITE = (255, 255, 255); HOT = (255, 77, 94); ICE = (92, 225, 255); INK = (14, 20, 44)
GLASS = (210, 225, 255); MID = (150, 165, 210)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def ebk(x, s=1.5): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def is_ar(s): return any('\u0600' <= c <= '\u06ff' for c in s)
TC = {}
def timg(s, f, fill=WHITE, pad=10):
    k = (s, id(f), fill)
    if k in TC: return TC[k]
    kw2 = {'direction': 'rtl'} if is_ar(s) else {}
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f, **kw2)
    im = Image.new('RGBA', (b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill, **kw2); TC[k] = im; return im
FC = {}
def font(kind, s):
    k = (kind, s)
    if k not in FC: FC[k] = {'ar': AR, 'num': NUM, 'tx': TX, 'txl': TXL}[kind](s)
    return FC[k]
def T(s, kind, size, fill=WHITE): return timg(s, font(kind, size), fill)
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0.01 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))
def pill(im, bg, px=26, py=8, r=None, alpha=255, border=None):
    r = r or (im.height + 2 * py) // 2
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); d = ImageDraw.Draw(bx)
    d.rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (alpha,), outline=border, width=4 if border else 0)
    bx.alpha_composite(im, (px, py)); return bx
def glow(im, col, r=24, a=170):
    g = Image.new('RGBA', (im.width + 4 * r, im.height + 4 * r), (0, 0, 0, 0)); m = im.getchannel('A').point(lambda v: int(v * a / 255))
    c = Image.new('RGBA', im.size, col + (255,)); c.putalpha(m); g.alpha_composite(c, (2 * r, 2 * r)); g = g.filter(ImageFilter.GaussianBlur(r))
    g.alpha_composite(im, (2 * r, 2 * r)); return g
def money(v): return '$' + f'{v:,.0f}'
# ---------- static layers ----------
yy = np.linspace(0, 1, H)[:, None]
bg = (np.array(NAVY0)[None, None, :] * (1 - yy[..., None]) + np.array(NAVY1)[None, None, :] * yy[..., None]) * np.ones((1, W, 1))
rng = np.random.default_rng(7)
for _ in range(160):
    x, y = rng.integers(0, W), rng.integers(0, H); bg[max(0, y - 1):y + 2, max(0, x - 1):x + 2] += rng.uniform(20, 60)
BG = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
vig = Image.new('L', (W, H), 0); ImageDraw.Draw(vig).ellipse((-300, -200, W + 300, H + 300), fill=255); vig = vig.filter(ImageFilter.GaussianBlur(160))
dark = Image.new('RGBA', (W, H), (0, 0, 0, 150)); dark.putalpha(Image.eval(vig, lambda v: int((255 - v) * .6))); BG.alpha_composite(dark)
bg2 = (np.array((34, 12, 48))[None, None, :] * (1 - yy[..., None]) + np.array((66, 26, 82))[None, None, :] * yy[..., None]) * np.ones((1, W, 1))
for _ in range(160):
    x, y = rng.integers(0, W), rng.integers(0, H); bg2[max(0, y - 1):y + 2, max(0, x - 1):x + 2] += rng.uniform(20, 60)
BG2 = Image.fromarray(np.clip(bg2, 0, 255).astype(np.uint8)).convert('RGBA'); BG2.alpha_composite(dark)
PART = rng.uniform(0, 1, (60, 4))
def particles(base, t, mode):
    d = ImageDraw.Draw(base)
    for i, (px, py, sp, sz) in enumerate(PART):
        if mode == 'snow': y = (py * H + t * (60 + 90 * sp)) % H; col = (200, 240, 255, 150)
        else: y = H - (py * H + t * (70 + 110 * sp)) % H; col = (255, 140, 120, 150) if mode == 'hot' else (220, 225, 255, 90)
        x = 50 + px * (W - 100) + math.sin(t * 1.3 + i) * 24; r = 2 + sz * 5
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)
def tint(col, a): return Image.new('RGBA', (W, H), col + (int(a),))
logo = Image.open('/home/claude/work/assets/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
LOGO = pill(logo, WHITE, 18, 10, r=24)
BIGLOGO = pill(Image.open('/home/claude/work/assets/brand_htr_logo_sig.png').convert('RGBA').resize((560, 210), Image.LANCZOS), WHITE, 40, 26, r=46)
cards = {}
def card(path, w):
    k = (path, w)
    if k not in cards:
        im = Image.open(path).convert('RGBA'); h = int(im.height * w / im.width); im = im.resize((w, h), Image.LANCZOS)
        m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=255); im.putalpha(m)
        sh = Image.new('RGBA', (w + 80, h + 80), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 52, w + 40, h + 52), 26, fill=(0, 0, 0, 150))
        sh = sh.filter(ImageFilter.GaussianBlur(18)); sh.alpha_composite(im, (40, 40)); cards[k] = sh
    return cards[k]
# face frames
fr = subprocess.run(['ffmpeg', '-v', 'error', '-i', spec['face'], '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
FW, FH = 330, 366; nf = len(fr) // (FW * FH * 3); FACE = np.frombuffer(fr, np.uint8)[:nf * FW * FH * 3].reshape(nf, FH, FW, 3)
R = 150; fmask = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(fmask).ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=255)
def face_at(t):
    a = FACE[int(t * FPS) % nf]; im = Image.fromarray(a).resize((int(FW * 2 * R / FW * 1.0), int(FH * 2 * R / FW)), Image.BILINEAR)
    im = im.crop((0, (im.height - 2 * R) // 3, 2 * R, (im.height - 2 * R) // 3 + 2 * R)).convert('RGBA'); im.putalpha(fmask)
    ring = Image.new('RGBA', (2 * R + 20, 2 * R + 20), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse((0, 0, 2 * R + 19, 2 * R + 19), fill=WHITE + (255,))
    ring.alpha_composite(im, (10, 10)); return ring
# ---------- thermometer ----------
TX0, TY0, TY1, TW = 870, 640, 1230, 64  # tube center x, top y, bottom y, width
def thermo(base, frac, col, t, label_then=None, label_now=None, now_a=0, shake=0):
    d = ImageDraw.Draw(base)
    x = TX0 + (math.sin(t * 40) * 6 * shake)
    # glass
    d.rounded_rectangle((x - TW / 2 - 10, TY0 - 30, x + TW / 2 + 10, TY1 + 20), 44, fill=(255, 255, 255, 40), outline=GLASS + (230,), width=5)
    d.ellipse((x - 78, TY1 - 20, x + 78, TY1 + 136), fill=(255, 255, 255, 40), outline=GLASS + (230,), width=5)
    # ticks
    for i in range(11):
        y = TY1 - (TY1 - TY0) * i / 10; L = 26 if i % 5 == 0 else 14
        d.line((x - TW / 2 - 18 - L, y, x - TW / 2 - 18, y), fill=MID + (220,), width=4)
    # mercury
    top = TY1 - (TY1 - TY0) * cl(frac)
    d.ellipse((x - 62, TY1 - 4, x + 62, TY1 + 120), fill=col + (255,))
    d.rounded_rectangle((x - TW / 2 + 8, top, x + TW / 2 - 8, TY1 + 40), 22, fill=col + (255,))
    d.rounded_rectangle((x - TW / 2 + 16, top + 14, x - TW / 2 + 28, TY1 + 20), 6, fill=(255, 255, 255, 110))
    return top
# ---------- spec ----------
S = spec; DUR = S['dur']; rounds = S['rounds']
def sec(t):
    cur = None
    for s in S['sections']:
        if t >= s['t0']: cur = s
    return cur
def nxt(s):
    i = S['sections'].index(s); return S['sections'][i + 1]['t0'] if i + 1 < len(S['sections']) else DUR
def frac_of(r, v):
    lo, hi = r['range']; return (v - lo) / (hi - lo)
GAME_COL = {'POKÉMON': (255, 120, 140), 'ONE PIECE': (255, 150, 90), 'RIFTBOUND': (150, 140, 255), 'LORCANA': (120, 200, 255)}
def stamp(txt, col, rot):
    im = T(txt, 'ar', 120, col); bx = Image.new('RGBA', (im.width + 60, im.height + 30), (0, 0, 0, 0))
    ImageDraw.Draw(bx).rounded_rectangle((4, 4, bx.width - 5, bx.height - 5), 26, outline=col + (255,), width=10)
    bx.alpha_composite(im, (30, 15)); return bx.rotate(rot, expand=True, resample=Image.BICUBIC)
def arrow(up, col, size=46):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(size / 2, 2), (size - 2, size - 2), (2, size - 2)] if up else [(2, 2), (size - 2, 2), (size / 2, size - 2)], fill=col + (255,)); return im
def choice_pills(base, cy, a=1.0, pulse=0):
    up = Image.new('RGBA', (300, 110), (0, 0, 0, 0)); u = T('طلع', 'ar', 74); upb = pill(u, HOT, 70, 6); upb.alpha_composite(arrow(True, WHITE), (24, (upb.height - 46) // 2))
    dn = T('نزل', 'ar', 74); dnb = pill(dn, (40, 150, 190), 70, 6); dnb.alpha_composite(arrow(False, WHITE), (24, (dnb.height - 46) // 2))
    s = 1 + .05 * pulse
    paste(base, upb, 330, cy, s, a); paste(base, dnb, 750, cy, s, a)
    paste(base, T('ولا', 'ar', 60, MID), 540, cy, 1, a)
def en_sub(base, t):
    for a0, a1, txt in S.get('en', []):
        if a0 <= t < a1:
            words = txt.split(); lines = ['']
            for w_ in words:
                c_ = (lines[-1] + ' ' + w_).strip()
                if T(c_, 'txl', 38).width > 940 and lines[-1]: lines.append(w_)
                else: lines[-1] = c_
            for j, ln in enumerate(lines):
                paste(base, pill(T(ln, 'txl', 38), (0, 0, 0), 20, 4, alpha=200, r=16), W / 2, 1662 + j * 62 - (len(lines) - 1) * 31)
            return
def hcat(ims, gap=10):
    w = sum(i.width for i in ims) + gap * (len(ims) - 1); h = max(i.height for i in ims)
    o = Image.new('RGBA', (w, h), (0, 0, 0, 0)); x = 0
    for i in ims: o.alpha_composite(i, (x, (h - i.height) // 2)); x += i.width + gap
    return o
FOOT = hcat([T('TCGPLAYER · DEC 20 → 27, 2026', 'num', 30, MID), T('سعر السوق في', 'tx', 28, MID)], 6)
SRCL = hcat([T('TCGplayer', 'num', 50), T('سعر السوق في', 'tx', 44)], 14)
def cut_index(t):
    cs = sorted([x['t0'] for x in S['sections']] + [c[0] for c in S['closeups']] + [c[1] for c in S['closeups']] + [S['hook_cut']])
    return sum(1 for c in cs if c <= t), max([c for c in cs if c <= t] + [0])
def closeup(t):
    for c in S['closeups']:
        if c[0] <= t < c[1]: return c
    return None
CB = {}
def frame(t):
    ci, c0 = cut_index(t); cu = closeup(t)
    if cu:
        img, txt, col = cu[2], cu[3], tuple(cu[4]); u = t - cu[0]
        if img not in CB:
            b = Image.open(img).convert('RGB'); sc = max(W / b.width, H / b.height) * 1.1; b = b.resize((int(b.width * sc), int(b.height * sc)))
            b = b.crop(((b.width - W) // 2, (b.height - H) // 2, (b.width - W) // 2 + W, (b.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(28)).convert('RGBA')
            b.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 120))); CB[img] = b
        im = CB[img].copy(); particles(im, t, 'dust')
        paste(im, card(img, 760), W / 2, 860 - u * 20, 1.0 + .05 * ss(u / (cu[1] - cu[0])), rot=math.sin(t * 1.5) * 2)
        paste(im, glow(T(txt, 'num', 150, col), col, 22, 170), W / 2, 1500, 1.15 - .15 * ebk(u / .3))
        if len(cu) > 5: paste(im, T(cu[5], 'ar', 70), W / 2, 1640)
        paste(im, LOGO, 912, 118)
        if EN: en_sub(im, t)
        return im.convert('RGB'), 0.0
    s = sec(t); k = s['kind']; u = t - s['t0']; D = nxt(s) - s['t0']
    im = (BG if ci % 2 == 0 else BG2).copy()
    pm = 'dust'
    if k == 'reveal': pm = 'hot' if rounds[s['r']]['now'] > rounds[s['r']]['then'] else 'snow'
    if k == 'hook': pm = 'hot'
    particles(im, t, pm)
    # hook flash before first cut
    if t < S['hook_cut']: im.alpha_composite(tint(HOT, 120))
    # header
    if k not in ('show', 'end'):
        paste(im, T('HEAT CHECK', 'num', 92), 560, 130)
        paste(im, T('أكبر تحركات الأسعار هالأسبوع', 'ar', 50, MID), 560, 222)
    paste(im, LOGO, 912, 118)
    # face
    if k not in ('show', 'end'):
        fa = face_at(t); paste(im, fa, 175, 470 if k != 'hook' else 470, 1.0)
        paste(im, pill(T('LIVE', 'num', 30), HOT, 14, 2), 175, 640)
    foot = FOOT
    if k == 'hook':
        r = S['hook']; c = card(r['img'], 470); sc = ebk((t - S['hook_cut']) / .3) if t >= S['hook_cut'] else 1.0
        paste(im, c, 440, 960 + math.sin(t * 1.7) * 8, .9 + .1 * sc, rot=-4 + math.sin(t * 1.3) * 1.5)
        v = r['now']; thermo(im, frac_of(r, r['then'] + (r['now'] - r['then']) * (0.82 + .18 * eo((u - .95) / .8))), HOT, t)
        paste(im, pill(T(money(r['then']), 'num', 64, WHITE), (60, 70, 120), 22, 4), 440, 1390)
        paste(im, arrow(True, HOT, 54), 440, 1470)
        paste(im, glow(T(money(v), 'num', 118, HOT), HOT, 20, 140), 440, 1535, 1.12 - .12 * ebk((u - .95) / .4) if u > .95 else 1)
        paste(im, T('بأسبوع واحد!', 'ar', 66), 860, 1460)
        paste(im, T(r['name'], 'num', 46), 650, 380); paste(im, T(r['sub'], 'txl', 26, MID), 650, 435)
        paste(im, pill(T(r['game'], 'num', 30, INK), GAME_COL[r['game']], 16, 2), 650, 315)
        paste(im, foot, W / 2, 1785)
    elif k == 'intro':
        games = ['POKÉMON', 'ONE PIECE', 'RIFTBOUND', 'LORCANA']
        for i, g in enumerate(games):
            a = eo((u - .2 - i * .25) / .35); paste(im, pill(T(g, 'num', 44, INK), GAME_COL[g], 26, 6), W / 2 + (1 - a) * 300, 760 + i * 120, 1, a)
        paste(im, SRCL, W / 2, 1290, 1, eo((u - 1) / .4))
        paste(im, T(S['window'], 'num', 52, ICE), W / 2, 1365, 1, eo((u - 1.2) / .4))
        choice_pills(im, 1500, eo((u - 3.0) / .4), math.sin(u * 8) * .5 + .5 if u > 3.4 else 0)
    elif k in ('round', 'reveal', 'count'):
        r = rounds[s['r']]; rs = [x for x in S['sections'] if x.get('r') == s['r'] and x['kind'] == 'round'][0]; ur = t - rs['t0']
        c = card(r['img'], 470 if r.get('wide') is None else 520)
        if k == 'count':
            paste(im, card(r['img'], 580), W / 2, 930 + math.sin(t * 1.7) * 14, 1, rot=math.sin(t * 1.3) * 3)
            n = 3 - int(u); q = u - int(u)
            ring = Image.new('RGBA', (420, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(ring)
            d.ellipse((10, 10, 410, 410), fill=(10, 14, 34, 215)); d.arc((10, 10, 410, 410), -90, -90 + 360 * (1 - q), fill=ICE + (255,), width=22)
            dg = T(str(max(1, n)), 'num', 240); ring.alpha_composite(dg, (210 - dg.width // 2, 210 - dg.height // 2))
            paste(im, ring, W / 2, 930)
            paste(im, T(money(r['then']) + '  ←  الأسبوع اللي فات', 'ar', 54, MID) if False else hcat([T('الأسبوع اللي فات', 'ar', 54, MID), T(money(r['then']), 'num', 64)], 18), W / 2, 1460)
            choice_pills(im, 1580, 1, math.sin(t * 10) * .5 + .5)
            paste(im, foot, W / 2, 1785)
            if EN: en_sub(im, t)
            return im.convert('RGB'), 0.0
        slide = eo(ur / .5); paste(im, c, 440 + (1 - slide) * 700, 960 + math.sin(t * 1.7) * 14, 1, 1, rot=-4 + (1 - slide) * 25 + math.sin(t * 1.3) * 2.5)
        paste(im, pill(T(r['game'], 'num', 30, INK), GAME_COL[r['game']], 16, 2), 650, 315, 1, eo(ur / .4))
        paste(im, T(r['name'], 'num', 46 if len(r['name']) < 22 else 38), 650, 380, 1, eo(ur / .4)); paste(im, T(r['sub'], 'txl', 26, MID), 650, 435, 1, eo(ur / .4))
        if k == 'reveal':
            p = eo((u - .15) / .9); v = r['then'] + (r['now'] - r['then']) * p; up = r['now'] > r['then']; col = HOT if up else ICE
            im.alpha_composite(tint(col, 34 * ss(u / .4)))
            thermo(im, frac_of(r, v), col, t)
            paste(im, pill(T('الأسبوع اللي فات ' , 'tx', 30, MID), (40, 50, 96), 14, 2), 440, 1365)
            paste(im, T(money(r['then']), 'num', 56, MID), 440, 1430)
            paste(im, glow(T(money(v), 'num', 112, col), col, 20, 150), 440, 1545)
            pct = (r['now'] - r['then']) / r['then'] * 100
            paste(im, pill(T(('+' if up else '−') + f'{abs(pct):.0f}%', 'num', 44, INK), col, 18, 2), 870, 1440, ebk((u - .9) / .35))
            st = stamp('طلع!' if up else 'نزل!', col, 12 if up else -12); paste(im, st, 470, 760, 1.6 - .6 * ebk(u / .3), cl(u / .15))
        else:
            thermo(im, frac_of(r, r['then']), MID, t, shake=(1 if k == 'count' else 0))
            paste(im, pill(T('الأسبوع اللي فات', 'tx', 30, MID), (40, 50, 96), 14, 2), 440, 1365, 1, eo((ur - 1.5) / .4))
            paste(im, T(money(r['then']), 'num', 84), 440, 1450, 1, eo((ur - 1.6) / .4))
            paste(im, T('$ ؟', 'num', 90, ICE) if False else T('الحين؟', 'ar', 76, ICE), 870, 1440, 1, eo((ur - 2.0) / .4))
            if k == 'round' and r.get('ask_at') is not None and t >= r['ask_at']:
                choice_pills(im, 1600, eo((t - r['ask_at']) / .3), math.sin(t * 8) * .5 + .5)
            if k == 'count':
                n = 3 - int(u); q = u - int(u)
                ring = Image.new('RGBA', (360, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(ring)
                d.ellipse((10, 10, 350, 350), fill=(10, 14, 34, 210)); d.arc((10, 10, 350, 350), -90, -90 + 360 * (1 - q), fill=ICE + (255,), width=18)
                ring.alpha_composite(T(str(max(1, n)), 'num', 200), (180 - T(str(max(1, n)), 'num', 200).width // 2, 180 - T(str(max(1, n)), 'num', 200).height // 2))
                paste(im, ring, 440, 960)
                choice_pills(im, 1600, 1, math.sin(t * 10) * .5 + .5)
        paste(im, foot, W / 2, 1785)
    elif k == 'cta':
        paste(im, T('اكتب جوابك بالتعليقات', 'ar', 84), W / 2, 760, ebk(u / .4))
        choice_pills(im, 900, eo((u - .3) / .3), math.sin(t * 7) * .5 + .5)
        paste(im, pill(T('الجواب بأول تعليق', 'ar', 60, INK), ICE, 34, 6), W / 2, 1060, 1, eo((u - 1.6) / .4))
        c = card(rounds[2]['img'], 300); paste(im, c, W / 2, 1380, 1, eo((u - .5) / .4), rot=math.sin(t * 2) * 3)
        paste(im, T('احفظه · وتابع HTR كل أسبوع', 'tx', 44), W / 2, 1640, 1, eo((u - 2.9) / .4))
    elif k == 'htr':
        paste(im, BIGLOGO, W / 2, 900, .8 + .2 * ebk(u / .35))
        paste(im, T('تابع HTR', 'ar', 90), W / 2, 1150, 1, eo(u / .3))
    elif k == 'end':
        im.alpha_composite(tint((255, 255, 255), 235))
        rays = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(rays)
        for j in range(14):
            a0 = t * 40 + j * 360 / 14; cx, cy = W / 2, 760
            p1 = (cx + 2000 * math.cos(math.radians(a0)), cy + 2000 * math.sin(math.radians(a0))); p2 = (cx + 2000 * math.cos(math.radians(a0 + 9)), cy + 2000 * math.sin(math.radians(a0 + 9)))
            dr.polygon([(cx, cy), p1, p2], fill=(92, 120, 255, 46))
        im.alpha_composite(rays)
        for j in range(40):
            x = (j * 97 + t * 260) % W; y = (j * 211 - t * 330) % H; dr2 = ImageDraw.Draw(im); dr2.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(255, 77, 94, 200) if j % 2 else (92, 200, 255, 200))
        paste(im, BIGLOGO, W / 2, 760, 1.12 + .04 * math.sin(t * 6))
        paste(im, T('تابع HTR', 'ar', 110, INK), W / 2, 1040)
        paste(im, pill(T('htrtcg.com', 'num', 60), (40, 60, 200), 30, 8), W / 2, 1200)
        paste(im, T('أبحر الجنوبية · العليا سكوير · جدة', 'ar', 56, (40, 60, 200)), W / 2, 1330)
    elif k in ('show',):
        paste(im, BIGLOGO, W / 2, 640, 1.0 + .04 * math.sin(t * 6))
        paste(im, T('زورونا في معرضنا', 'ar', 92), W / 2, 920, 1, eo(u / .4) if k == 'show' else 1)
        paste(im, T('أبحر الجنوبية · العليا سكوير', 'ar', 76, ICE), W / 2, 1040, 1, eo((u - .5) / .4) if k == 'show' else 1)
        paste(im, T('جدة', 'ar', 60, MID), W / 2, 1140, 1, eo((u - .8) / .4) if k == 'show' else 1)
        paste(im, T('htrtcg.com', 'num', 56), W / 2, 1290, 1, eo((u - 1.2) / .4) if k == 'show' else 1)
    if EN: en_sub(im, t)
    nx = min([x for x in [c for c in sorted([x['t0'] for x in S['sections']] + [c[0] for c in S['closeups']] + [S['hook_cut'], DUR]) if c > t]])
    return im.convert('RGB'), 0.0
import cv2
def render(t):
    im, p = frame(t); a = np.asarray(im); sc = 1 + .045 * p
    M = cv2.getRotationMatrix2D((W / 2, H * .45), 0, sc); return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
if PREV:
    for t in PREV: Image.fromarray(render(t)).save(f'/home/claude/work/prev_{t:05.2f}.png')
    sys.exit()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', S['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)):
    p.stdin.write(render(i / FPS).tobytes())
p.stdin.close(); p.wait(); print('ok', OUT)
