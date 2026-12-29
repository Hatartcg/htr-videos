"""coaster.py — «أفعوانية الأسعار» higher/lower (29 Dec 2026, for Sun 3 Jan 20:30). New look: a fairground roller coaster. The card rides in a cart, the last known
sale is on the board, the track ahead is in fog, and on the reveal the track itself climbs or drops. The last card (Gengar, the news) is never revealed: answer in the first comment.
python3 coaster.py out.mp4 [prev=t1,..] [words=asr.json]"""
import sys, json, math, subprocess, cv2
from kit import *
import vo
OUT = sys.argv[1]; kw = dict(a.split('=', 1) for a in sys.argv[2:]); HVF = REPO + '/fetch/'
INK = (36, 26, 62); WH = (255, 255, 255); UP = (0, 168, 120); DN = (236, 66, 82); CREAM = (255, 246, 236)
WORLD = [dict(sky=((120, 200, 250), (222, 244, 255)), hill=(126, 206, 160), hill2=(92, 184, 140), rail=(232, 62, 92), tie=(255, 255, 255), post=(250, 250, 255), cart=(44, 98, 226), star=0),
         dict(sky=((255, 138, 120), (255, 214, 196)), hill=(214, 104, 128), hill2=(180, 78, 112), rail=(0, 142, 150), tie=(255, 250, 244), post=(255, 240, 232), cart=(120, 66, 190), star=0),
         dict(sky=((44, 26, 98), (150, 78, 176)), hill=(72, 40, 118), hill2=(52, 28, 92), rail=(110, 226, 210), tie=(236, 226, 255), post=(176, 150, 226), cart=(236, 74, 120), star=1)]
CD = [dict(img='ch1719_im_84196.jpg', name='CHARIZARD', a='يونيو', b='ديسمبر', p0=120000, p1=450000, w=0),
      dict(img='ch1719_im_87419.jpg', name='MEWTWO', a='أكتوبر', b='ديسمبر', p0=384000, p1=148947, w=1),
      dict(img='slab', name='GENGAR', a='يونيو', b='ديسمبر', p0=408000, p1=None, w=2)]
K = 1.12
LN = [(.17, 5.47, .22), (6.44, 10.371, .28), (11.0, 14.337, 1.0), (14.884, 17.043, .34), (17.581, 20.305, 1.0), (20.938, 23.268, .36), (23.835, 26.5, 1.5), (27.059, 30.273, .2), (30.709, 34.125, .2), (34.616, 37.805, 0)]
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '/home/claude/w/coaster.mp3', '-af', f'atempo={K}', 'co_t.wav'], check=True); LN = [(a / K, b / K, g) for a, b, g in LN]
DUR, OFF, WORDS = vo.lay('co_t.wav', LN, .42, 'co_vo.wav', kw.get('words'), scale=K); A = lambda i, s: vo.at(OFF, i, s / K); S0 = [o[0] for o in OFF]; E0 = [o[0] + o[2] - o[1] for o in OFF]
if kw.get('words'): json.dump(WORDS, open('coaster_words.json', 'w'), ensure_ascii=False)
f3 = lambda x: round(x * 30) / 30
SEQ = [(0, 'close', 2), (.93, 'ride', 2), (A(0, 3.7), 'split', 2), (S0[1] - .05, 'gate', 0), (A(1, 8.45), 'three', 0), (S0[2] - .05, 'ask', 0), (E0[2] - .1, 'fog', 0), (S0[3] - .06, 'show', 0), (S0[4] - .05, 'ask', 1), (E0[4] - .1, 'fog', 1), (S0[5] - .06, 'show', 1), (S0[6] - .05, 'ask', 2), (A(6, 24.95), 'fog', 2), (S0[7] - .05, 'write', 0), (A(7, 28.6), 'first', 0), (S0[8] - .05, 'save', 0), (A(8, 33.6), 'follow', 0), (S0[9] - .05, 'room', 0), (A(9, 36.9), 'room2', 0)]
SEQ = [(f3(max(0, a)), b, c) for a, b, c in SEQ]
# ---------------------------------------------------------------- static layers
@lru_cache(None)
def sky(w):
    a, b = WORLD[w]['sky']; g = np.linspace(0, 1, H)[:, None] ** .9; c = (np.array(a) * (1 - g) + np.array(b) * g)[:, None, :]; return np.repeat(c, W, 1).astype(np.uint8)
def hill(w, k): x = np.arange(0, 3 * W); return (H - (560 if k else 430) + 90 * np.sin(x / 210. + k * 2 + w) + 46 * np.sin(x / 83. + w * 3))
STARS = [(int(a), int(b), int(c)) for a, b, c in zip(np.random.default_rng(3).integers(0, W, 60), np.random.default_rng(4).integers(280, 1100, 60), np.random.default_rng(5).integers(2, 6, 60))]
CL = [(int(a), int(b), float(c)) for a, b, c in zip(np.random.default_rng(13).integers(0, 1600, 7), np.random.default_rng(14).integers(300, 1000, 7), np.random.default_rng(15).uniform(.6, 1.5, 7))]
def P(v): return tuple(int(round(q * 16)) for q in v)
def circ(im, x, y, r, c, th=-1): cv2.circle(im, P((x, y)), int(r * 16), c, th, cv2.LINE_AA, 4)
def poly(im, pts, c): cv2.fillPoly(im, [np.round(np.array(pts) * 16).astype(np.int32)], c, cv2.LINE_AA, 4)
def line(im, a, b, c, th): cv2.line(im, P(a), P(b), c, th, cv2.LINE_AA, 4)
def cloud(im, x, y, s, c):
    for dx, dy, r in ((-70, 10, 44), (-20, -18, 62), (44, -4, 52), (92, 16, 36)): circ(im, x + dx * s, y + dy * s, r * s, c)
def wheel(im, x, y, r, t, c, c2):
    for k in range(10):
        a = t * .55 + k * math.pi / 5; line(im, (x, y), (x + r * math.cos(a), y + r * math.sin(a)), c, 5)
    circ(im, x, y, r, c, 9); circ(im, x, y, r * .82, c, 4); line(im, (x, y), (x - r * .6, y + r * 1.75), c, 12); line(im, (x, y), (x + r * .6, y + r * 1.75), c, 12); circ(im, x, y, 18, c2)
    for k in range(10): a = t * .55 + k * math.pi / 5; circ(im, x + r * math.cos(a), y + r * math.sin(a) + 16, 21, (c2, WH, c)[k % 3])
def bg(w, t, cx, cy=0):
    Z = WORLD[w]; im = sky(w).copy(); mixc = lambda a, b, k: tuple(int(p * (1 - k) + q * k) for p, q in zip(a, b))
    if Z['star']:
        for x, y, r in STARS: circ(im, x, y + cy * .03, r * (.7 + .3 * math.sin(t * 4 + x)), (255, 240, 255))
        circ(im, 860, 420 + cy * .04, 92, (255, 232, 246)); circ(im, 826, 396 + cy * .04, 84, mixc(*Z['sky'], .16))
    cc = mixc(Z['sky'][1], WH, .75) if not Z['star'] else (122, 74, 168)
    for x, y, s in CL: cloud(im, (x - cx * .18 - t * 14) % (W + 520) - 260, y + cy * .12, s, cc)
    wheel(im, 860 - (cx * .1) % 1500 + (700 if (cx * .1) % 1500 > 1100 else 0), H - 860 + cy * .16, 250, t, mixc(Z['sky'][1], Z['hill2'], .55), Z['cart'])
    for k in (1, 0):
        o = int(cx * (.2 + .12 * (1 - k))) % W; ys = hill(w, k)[o:o + W + 1:12] + cy * (.2 + .1 * (1 - k)); xs = np.arange(0, W + 1, 12)[:len(ys)]; poly(im, [(0, H + 900)] + list(zip(xs, ys)) + [(W, ys[-1]), (W, H + 900)], Z['hill'] if k else Z['hill2'])
    return im
def trackpath(slope0, slope1, xb, r=360):
    """smooth height: slope0 before xb, slope1 after, blended over r px (screen y grows down)"""
    def sl(x): return slope0 + (slope1 - slope0) * ss((x - xb + r / 2) / r)
    xs = np.arange(-1500, 9000, 10.); s = slope0 + (slope1 - slope0) * np.array([ss((x - xb + r / 2) / r) for x in xs]); ys = np.cumsum(s) * 10.; ys -= np.interp(0, xs, ys); return xs, ys, sl
PATH = {}
def path(key, *a):
    if key not in PATH: PATH[key] = trackpath(*a)
    return PATH[key]
def track(im, w, xs, ys, ox, oy):
    """ox, oy: screen offset of world (0,0)"""
    Z = WORLD[w]; m = (xs + ox > -120) & (xs + ox < W + 120); X, Y = xs[m] + ox, ys[m] + oy
    for q in range(int((-ox - 200) // 240), int((-ox + W + 400) // 240) + 1):
        x = q * 240; y = np.interp(x, xs, ys) + oy; x2 = x + 240; y2 = np.interp(x2, xs, ys) + oy; line(im, (x + ox, y), (x + ox, y + 2600), Z['post'], 15)
        for j in range(4): line(im, (x + ox, y + 40 + j * 330), (x2 + ox, y2 + 370 + j * 330), Z['post'], 6); line(im, (x2 + ox, y2 + 40 + j * 330), (x + ox, y + 370 + j * 330), Z['post'], 6)
    for q in range(int((-ox - 100) // 52), int((-ox + W + 200) // 52) + 1):
        x = q * 52; y = np.interp(x, xs, ys) + oy; line(im, (x + ox, y - 12), (x + ox, y + 34), Z['tie'], 11)
    for dy, th in ((34, 14), (0, 22)): cv2.polylines(im, [np.round(np.stack([X, Y + dy], 1) * 16).astype(np.int32)], False, Z['rail'], th, cv2.LINE_AA, 4)
def fogbank(im, x, t, c=(255, 255, 255), a=.93):
    o = im.copy(); rg = np.random.default_rng(21)
    for k in range(34): px, py, r = rg.uniform(0, 620), rg.uniform(250, 1300), rg.uniform(110, 210); circ(o, x + px + 26 * math.sin(t * .9 + k), py + 20 * math.cos(t * .7 + k * 2), r, tuple(int(v - (k % 3) * 7) for v in c))
    cv2.addWeighted(o, a, im, 1 - a, 0, im)
# ---------------------------------------------------------------- sprites
@lru_cache(None)
def cimg(i, w):
    if CD[i]['img'] != 'slab': return card(HVF + CD[i]['img'], w, 20, 0)
    s = Image.open(HVF + 'ep58_gengar_alt.jpg').convert('RGBA').crop((6, 4, 1594, 2678)); h = round(s.height * w / s.width); s = s.resize((w, h), Image.LANCZOS); m = Image.new('L', (2 * w, 2 * h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 2 * w - 1, 2 * h - 1), 60, fill=255); s.putalpha(m.resize((w, h), Image.LANCZOS)); return s
def foil(im, t):
    """moving diagonal glint over the card (reverse-holo feel)"""
    a = np.asarray(im).astype(np.float32).copy(); h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; d = (xx + yy * .55) - ((t * .55) % 1.6 - .3) * (w + h * .55); g = np.exp(-(d / (w * .11)) ** 2)[..., None] * 92; a[..., :3] = np.clip(a[..., :3] + g * np.array([.8, 1., 1.]), 0, 255); return Image.fromarray(a.astype(np.uint8))
@lru_cache(None)
def cartim(col, w=560):
    S = 2; im = Image.new('RGBA', (w * S, 250 * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); dk = tuple(int(v * .72) for v in col); lt = tuple(int(v * .6 + 255 * .4) for v in col)
    d.polygon([(16 * S, 20 * S), ((w - 60) * S, 20 * S), ((w - 6) * S, 96 * S), ((w - 46) * S, 176 * S), (40 * S, 176 * S)], fill=col + (255,)); d.polygon([(40 * S, 176 * S), ((w - 46) * S, 176 * S), ((w - 26) * S, 138 * S), (31 * S, 138 * S)], fill=dk + (255,)); d.rounded_rectangle((8 * S, 6 * S, (w - 52) * S, 34 * S), 14 * S, fill=lt + (255,))
    for x in (120, w - 150): d.ellipse(((x - 38) * S, 158 * S, (x + 38) * S, 234 * S), fill=INK + (255,)); d.ellipse(((x - 15) * S, 181 * S, (x + 15) * S, 211 * S), fill=WH + (255,))
    im = im.resize((w, 250), Image.LANCZOS); l = logo(150, 14, 9); im.alpha_composite(l, (w // 2 - 30 - l.width // 2, 88 - l.height // 2)); return im
def rider(i, t, ang, cw=None):
    """card + cart as one sprite, wheels on the rail at the bottom centre"""
    slab = CD[i]['img'] == 'slab'; cw = cw or (400 if slab else 470); c = cimg(i, cw); c = c if slab else foil(c, t); o = Image.new('RGBA', (1500, 1500), (0, 0, 0, 0)); b = cartim(WORLD[CD[i]['w']]['cart']); y0 = 1180 - 250 - 4
    paste(o, c, 750, y0 + 66 - c.height / 2 + 5 * math.sin(t * 7), rot=1.6 * math.sin(t * 3.1)); o.alpha_composite(b, (750 - b.width // 2, y0)); return o.rotate(ang, Image.BICUBIC, expand=False, center=(750, 1160)) if ang else o
def put(im, i, t, x, y, ang): paste(im, rider(i, t, ang), x, y - 410)
def small(i, t, ang): return rider(i, t, ang).crop((150, 0, 1350, 1240)).resize((780, 806), Image.BICUBIC)      # .65, wheels at y=754
@lru_cache(None)
def sign(txt, col=INK):
    """hanging fairground sign with the logo"""
    m = T(txt, 'ar', 92); l = logo(170, 14, 10); w = m.width + l.width + 110; o = Image.new('RGBA', (w, 250), (0, 0, 0, 0)); d = ImageDraw.Draw(o)
    for x in (90, w - 90): d.line((x, 0, x, 100), fill=(255, 255, 255, 255), width=8)
    d.rounded_rectangle((4, 88, w - 5, 244), 34, fill=col + (255,), outline=(255, 255, 255, 255), width=7); paste(o, m, w - 50 - m.width / 2, 166); paste(o, l, 48 + l.width / 2, 166); return o
def header(im, t, txt='طلع ولا نزل؟', col=INK): paste(im, sign(txt, col), 540, 118, rot=1.2 * math.sin(t * 1.7))
money = lambda v: f'${int(round(v)):,}'
@lru_cache(None)
def plate(top, val, col, w, q=False, size=104):
    o = Image.new('RGBA', (w, 236), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.rounded_rectangle((4, 4, w - 5, 231), 36, fill=(col if q else WH) + (255,), outline=(WH if q else INK) + (255,), width=8); fc = WH if q else INK
    m = T(top, 'ar', 62, fc if q else (118, 98, 150)); paste(o, m, w / 2, 58); v = T(val, 'num', size, fc)
    paste(o, v, w / 2, 152, min(1, (w - 60) / v.width)); return o
def board(im, i, t, now=None, col=INK, u=9):
    c = CD[i]; paste(im, plate(c['a'], money(c['p0']), INK, 440), 268, 1452); paste(im, plate(c['b'], money(now) if now else '$ ? ? ?', col, 500, True, 118 if now else 104), 792, 1452, (.9 + .1 * ebk(u / .3)) if now else 1 + .02 * math.sin(t * 6))
def tag(im, i, u): paste(im, pill(hcat([T('REVERSE HOLO · PSA 10', 'text', 36, WH), T('بيعات مزاد', 'ar', 46, (255, 190, 200))], 18), INK, 26, 12), 540, 1292, 1, eo((u - .1) / .25))
@lru_cache(None)
def arrow(col, s=150, down=False):
    o = Image.new('RGBA', (s * 2, s * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.polygon([(s, 20), (2 * s - 20, s + 10), (s + 56, s + 10), (s + 56, 2 * s - 20), (s - 56, 2 * s - 20), (s - 56, s + 10), (20, s + 10)], fill=col + (255,)); o = o.resize((s, s), Image.LANCZOS); return o.rotate(180) if down else o
def btn(txt, col, down, s=96): return pill(hcat([T(txt, 'ar', s), arrow(WH, int(s * .95), down)], 22), col, 40, 10, border=WH, bw=7)
def bulbs(im, t, x0, y0, x1, y1, n, r=13):
    for k in range(n): x, y = x0 + (x1 - x0) * k / (n - 1), y0 + (y1 - y0) * k / (n - 1); circ(im, x, y, r, (255, 255, 255) if (k + int(t * 5)) % 2 else (255, 132, 150))
def rays(im, t, c0, c1, cx, cy, n=16):
    im[:] = c0
    for q in range(n): a = t * .35 + q * 2 * math.pi / n; b = a + math.pi / n; poly(im, [(cx, cy), (cx + 2600 * math.cos(a), cy + 2600 * math.sin(a)), (cx + 2600 * math.cos(b), cy + 2600 * math.sin(b))], c1)
def confetti(im, u, seed, cols):
    rg = np.random.default_rng(seed); d = ImageDraw.Draw(im)
    for _ in range(46): a, v, k = rg.uniform(0, 6.28), rg.uniform(500, 1500), int(rg.integers(8, 18)); x = 540 + math.cos(a) * v * u * .8; y = 760 + math.sin(a) * v * u - 260 * u + 1400 * u * u; d.ellipse((x - k, y - k, x + k, y + k), fill=cols[int(rg.integers(0, len(cols)))] + (255,))
def pil(a): return Image.fromarray(a).convert('RGBA')
RX, RY = 540, 1236                                  # where the wheels sit on screen
def ride(w, i, t, px, key, spec, fog=0, fc=WH, lift=0):
    """camera follows the cart at world x=px"""
    xs, ys, sl = path(key, *spec); py = float(np.interp(px, xs, ys)); im = bg(w, t, px, -py * .5); track(im, w, xs, ys, RX - px, RY - py + lift)
    if fog: fogbank(im, fog, t, fc)
    ang = -math.degrees(math.atan(sl(px))); return pil(im), ang
def frame(t):
    c = [s for s in SEQ if s[0] <= t + 1e-6][-1]; n = SEQ.index(c); end = SEQ[n + 1][0] if n + 1 < len(SEQ) else DUR; t0, k, i = c; u = t - t0; D = end - t0
    if k == 'close':
        a = np.zeros((H, W, 3), np.uint8); rays(a, t, (74, 40, 140), (92, 52, 164), 540, 900); im = pil(a); paste(im, cimg(2, 900), 540, 760 + 10 * math.sin(t * 2)); o = pill(T('$408,000', 'num', 210), DN, 46, 22, 40, WH, 9); paste(im, o, 540, 1400)
    elif k == 'ride':
        im, ang = ride(2, 2, t, 300 + u * 150, 'hook', (-.10, -.10, 0)); put(im, 2, t, RX, RY, ang); header(im, t); board(im, 2, t, col=(236, 74, 120)); 
    elif k == 'split':
        a = np.zeros((H, W, 3), np.uint8); a[:] = UP; poly(a, [(0, 1130), (W, 790), (W, H), (0, H)], DN)
        for q in range(-1, 9): y = (q * 150 - t * 230) % 1200 - 160; poly(a, [(150, y), (240, y + 90), (195, y + 90), (195, y + 150), (105, y + 150), (105, y + 90), (60, y + 90)], (20, 186, 138)) if y < 760 else None
        for q in range(0, 9): y = 1130 + (q * 150 + t * 230) % 1000; poly(a, [(930, y + 150), (1020, y + 60), (975, y + 60), (975, y), (885, y), (885, y + 60), (840, y + 60)], (248, 92, 106))
        im = pil(a); g = A(0, 4.78); paste(im, cimg(2, 460), 540, 960, .94 + .06 * ebk(u / .25), 1, 3 * math.sin(t * 2.4)); paste(im, pill(T('وفي ديسمبر؟', 'ar', 120), INK, 46, 12), 540, 330)
        for tx, col, dn, y, g0 in (('طلع', UP, False, 500, A(0, 4.72)), ('نزل', DN, True, 1410, A(0, 5.1))): paste(im, btn(tx, INK, dn, 130), 540 if False else (250 if not dn else 830), y if not dn else 1440, .8 + .2 * ebk((t - g0) / .25), eo((t - g0) / .12))
    elif k == 'gate':
        a = bg(0, t, 200 + u * 60); track(a, 0, *path('flat', 0, 0, 0)[:2], -u * 420, 1330); 
        im = pil(a)
        for q in range(3): paste(im, small(2 - q, t, 0), 60 + u * 640 - q * 430, 1330 - 351)
        a = np.asarray(im.convert('RGB')).copy()
        for x in (52, 1028):
            poly(a, [(x - 64, 560), (x + 64, 560), (x + 64, H), (x - 64, H)], DN)
            for y in range(620, H, 170): poly(a, [(x - 64, y), (x + 64, y - 84), (x + 64, y - 14), (x - 64, y + 70)], WH)
        poly(a, [(24, 420), (1056, 420), (1056, 700), (24, 700)], INK); bulbs(a, t, 60, 452, 1020, 452, 15); bulbs(a, t + .1, 60, 668, 1020, 668, 15); im = pil(a); paste(im, T('أفعوانية الأسعار', 'ar', 158), 540, 560, .92 + .08 * ebk(u / .3)); paste(im, logo(300, 30, 20), 540, 318)
    elif k == 'three':
        a = np.zeros((H, W, 3), np.uint8); rays(a, t, (255, 236, 226), (255, 222, 212), 540, 860); im = pil(a); paste(im, T('٣ كروت من نفس الإصدار', 'ar', 118, INK), 540, 330)
        for q, (x, y, r) in enumerate(((250, 800, 8), (830, 800, -8), (540, 930, 0))): paste(im, foil(cimg(q, 400), t) if q < 2 else cimg(2, 400), x, y, .7 + .3 * ebk((u - q * .16) / .3), 1 if u > q * .16 else 0, r + 2 * math.sin(t * 2 + q))
        paste(im, pill(T('LEGENDARY COLLECTION', 'num', 86), DN, 44, 18, 34), 540, 1370, .9 + .1 * ebk((u - .5) / .3)); paste(im, pill(T('2002 · REVERSE HOLO · PSA 10', 'text', 42, INK), WH, 30, 14), 540, 1500, 1, eo((u - .7) / .25))
    elif k == 'ask':
        w = CD[i]['w']; think = False; im, ang = ride(w, i, t, 200 + u * 95, f'r{i}', (-.16, -.16, 0), fog=(900 - (60 * eo((t - E0[(2, 4, 6)[i]]) / .5) if think else 0)), fc=(255, 255, 255) if i < 2 else (222, 204, 246)); put(im, i, t, RX - 60, RY, ang); header(im, t)
        paste(im, pill(hcat([T(CD[i]['name'], 'num', 70), T(f'{i + 1}/3', 'num', 50, (255, 190, 200))], 24), INK, 34, 12, 30), 300, 330, .85 + .15 * ebk(u / .25)); g = A(2, 13.6) if i == 0 else S0[4] + 1.15 if i == 1 else S0[6] + .9
        paste(im, btn('طلع', UP, False, 84), 905, 640, .8 + .2 * ebk((t - g) / .25) + (.03 * math.sin(t * 9) if think else 0), eo((t - g) / .12)); paste(im, btn('نزل', DN, True, 84), 905, 850, .8 + .2 * ebk((t - g - .14) / .25) + (.03 * math.sin(t * 9 + 3) if think else 0), eo((t - g - .14) / .12)); board(im, i, t, col=WORLD[w]['cart']); tag(im, i, u)
    elif k == 'show':
        w = CD[i]['w']; up = CD[i]['p1'] > CD[i]['p0']; v = 520 if up else 900; px = 560 + u * v; im, ang = ride(w, i, t, px, f's{i}', (-.16, -.62 if up else .66, 800, 420)); d = ImageDraw.Draw(im)
        for q in range(12): rx = (q * 293 - t * (900 if up else 1700)) % (W + 400) - 200; ry = 330 + (q * 197) % 900; d.line((rx, ry, rx + 130, ry + 130 * (-.62 if up else .66)), fill=(255, 255, 255, 150), width=6)
        put(im, i, t, RX + (125 if up else -150) * ss(u / .7), RY + (-90 if up else 100) * .6 * ss(u / .7), ang); z = eo((u - .12) / .85); now = CD[i]['p0'] + (CD[i]['p1'] - CD[i]['p0']) * z; col = UP if up else DN; header(im, t, 'طلع!' if up else 'نزل!', col); board(im, i, t, now=now, col=col, u=u)
        if up: confetti(im, u, 4, [WH, DN, (44, 98, 226), UP]) if u < 1.3 else None
        paste(im, arrow(col, 230, not up), 920 if up else 160, 440 + (-1 if up else 1) * 26 * math.sin(t * 6), .7 + .3 * ebk(u / .3))
    elif k == 'fog':
        w = CD[i]['w']; fc = ((255, 255, 255), (255, 236, 228), (222, 204, 246))[i]; a = bg(w, t, 900 + u * 80); fogbank(a, -80, t, fc, .9); fogbank(a, 380, t + 3, tuple(min(255, v + 10) for v in fc), .9); im = pil(a); header(im, t); c = cimg(i, 470 if i == 2 else 520); c = c if i == 2 else foil(c, t)
        paste(im, c, 540, 780 + 14 * math.sin(t * 2.2), .96 + .04 * ebk(u / .3), 1, 2.4 * math.sin(t * 1.6))
        paste(im, plate('ديسمبر · بكم؟' if i == 2 else 'ديسمبر؟', '$ ? ? ?', WORLD[w]['cart'], 760, True, 150), 540, 1440, 1.08 + .02 * math.sin(t * 8)); paste(im, btn('طلع', UP, False, 96), 200, 1230 - 24 * abs(math.sin(t * 4))); paste(im, btn('نزل', DN, True, 96), 880, 1206 + 24 * abs(math.sin(t * 4)))
        z = cl(u / D); d = ImageDraw.Draw(im); d.rounded_rectangle((60, 1590, 1020, 1618), 14, fill=WH + (255,)); d.rounded_rectangle((60, 1590, 60 + max(28, 960 * (1 - z)), 1618), 14, fill=DN + (255,))
    elif k in ('write', 'first'):
        a = np.zeros((H, W, 3), np.uint8); rays(a, t, (0, 138, 150), (0, 152, 162), 540, 760) if k == 'write' else rays(a, t, (44, 98, 226), (58, 112, 238), 540, 1300); im = pil(a); paste(im, logo(210), 540, 200)
        if k == 'write':
            paste(im, T('اكتب رقمك', 'ar', 200), 540, 430, .9 + .1 * ebk(u / .28)); paste(im, cimg(2, 330), 250, 900, 1, 1, 4 + 2 * math.sin(t * 2)); L = ['طلع؟', 'نزل؟', 'بكم؟']
            for q in range(3): e = eo((u - .15 - q * .28) / .25); paste(im, pill(hcat([T(L[q], 'ar', 104, INK), arrow(UP, 84) if q == 0 else arrow(DN, 84, True) if q == 1 else T('$', 'num', 92, (236, 74, 120))], 26), WH, 46, 14, 46), 740 + 80 * (1 - e), 690 + q * 200, 1, e)
            b = Image.new('RGBA', (940, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.rounded_rectangle((4, 4, 935, 165), 84, fill=WH + (255,), outline=INK + (255,), width=8); m = T('$', 'num', 96, INK); paste(b, m, 130, 84)
            if int(t * 3) % 2: d.rectangle((176, 44, 184, 126), fill=INK + (255,))
            paste(b, T('بالتعليقات', 'ar', 84, (150, 140, 176)), 700, 84); paste(im, b, 540, 1420)
        else:
            paste(im, T('وبعدها افتح', 'ar', 130), 540, 470, .9 + .1 * ebk(u / .25)); paste(im, T('أول تعليق', 'ar', 240), 540, 690, .9 + .1 * ebk((u - .1) / .3)); b = Image.new('RGBA', (940, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.rounded_rectangle((4, 4, 935, 325), 54, fill=WH + (255,)); paste(b, logo(150, 12, 8), 130, 90); paste(b, T('hatar_tcg', 'text', 44, INK), 360, 72)
            for q in range(3): d.rounded_rectangle((70 + 0, 170 + q * 46, 70 + (800, 700, 420)[q], 198 + q * 46), 14, fill=(214, 208, 230, 255))
            b2 = pill(T('الجواب هنا', 'ar', 84), DN, 34, 8); paste(b, b2, 640, 224, .94 + .05 * math.sin(t * 8), 1, 3); paste(im, b, 540, 1060, 1, eo((u - .15) / .25)); y = 1330 + 46 * abs(math.sin(t * 4.6))
            for x in (320, 540, 760): paste(im, arrow(WH, 170, True), x, y + 60)
    elif k == 'save':
        a = bg(1, t, 300 + u * 120); track(a, 1, *path('hump', -.3, .34, 900, 700)[:2], 60 - u * 260, 1500); im = pil(a); paste(im, logo(210), 540, 200); paste(im, T('احفظ الرحلة', 'ar', 190, INK), 540, 400, .9 + .1 * ebk(u / .28))
        for q in range(3): xs, ys, sl = path('hump', -.3, .34, 900, 700); wx = 120 + u * 470 + q * 330; r = small(q, t, -math.degrees(math.atan(sl(wx)))); paste(im, r, wx + 60 - u * 260, float(np.interp(wx, xs, ys)) + 1500 - 351)
        paste(im, pill(T('وأرسلها لخويك اللي قلبه ضعيف', 'ar', 78), INK, 40, 14), 540, 1500, 1, eo((u - .55) / .25))
    elif k == 'follow':
        a = np.zeros((H, W, 3), np.uint8); rays(a, t, (120, 66, 190), (136, 82, 206), 540, 860); im = pil(a); paste(im, logo(660, 54, 36), 540, 760, .9 + .1 * ebk(u / .28)); paste(im, T('تابعنا', 'ar', 210), 540, 1090); paste(im, pill(T('@hatar_tcg', 'num', 70), DN, 44, 14), 540, 1290, 1 + .02 * math.sin(t * 8))
    else:
        a = bg(0 if k == 'room' else 1, t, 100 + t * 90)
        for q in range(9): bx = 60 + q * 122 + 24 * math.sin(t * 2 + q * 2); by = H + 100 - ((t * (330 + q * 37) + q * 371) % (H + 300)); line(a, (bx, by + 50), (bx + 8 * math.sin(t * 3 + q), by + 170), WH, 4); circ(a, bx, by, 56, (DN, (44, 98, 226), UP, (120, 66, 190))[q % 4]); circ(a, bx - 18, by - 20, 12, WH)
        im = pil(a); o = Image.new('RGBA', (960, 980), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.rounded_rectangle((4, 150, 955, 975), 40, fill=CREAM + (255,), outline=INK + (255,), width=10)
        for q in range(8): d.pieslice((q * 120, 90, q * 120 + 120, 290), 0, 180, fill=(DN if q % 2 else WH) + (255,)); d.rectangle((q * 120, 60, q * 120 + 119, 192), fill=(DN if q % 2 else WH) + (255,))
        paste(o, T('العليا سكوير', 'ar', 190, INK), 480, 440); paste(o, T('أبحر الجنوبية · جدة', 'ar', 104, (120, 66, 190)), 480, 620); paste(o, pill(T('htrtcg.com', 'num', 92), INK, 50, 16), 480, 810); paste(im, o, 540, (900 if k == 'room' else 880) + 9 * math.sin(t * 2.6), .94 + .06 * ebk(u / .3) if k == 'room' else 1.03, 1, 1.3 * math.sin(t * 2.1)); paste(im, logo(300, 30, 20), 540, 300); paste(im, pill(T('مو بس أونلاين، زورونا', 'ar', 92), UP, 44, 10), 540, 1480, 1 + .02 * math.sin(t * 7))
    return im.convert('RGB')
if __name__ == '__main__':
    print('dur', DUR, [(round(a, 2), b, c) for a, b, c in SEQ])
    if 'prev' in kw:
        for x in kw['prev'].split(','): frame(float(x)).save(f'pp_{x}.jpg')
        sys.exit()
    s = {(b, c): a for a, b, c in SEQ}; ch = ','.join(f'{E0[j] - .1:.2f}:{e:.2f}' for j, e in ((2, s[('show', 0)]), (4, s[('show', 1)])))
    subprocess.run(['python3', 'calliope.py', 'co_mu.wav', str(DUR), '172', '7', 'chain=' + ch, f"up={s[('show', 0)]:.2f}", f"down={s[('show', 1)]:.2f}", f"fog={E0[6]:.2f}:{s[('write', 0)]:.2f}", f"bell=0.93,{s[('gate', 0)]:.2f},{s[('three', 0)]:.2f},{s[('write', 0)]:.2f},{s[('follow', 0)]:.2f}"], check=True); subprocess.run(['python3', 'mixd.py', 'co_vo.wav', 'co_mu.wav', 'co_mix.wav'], check=True); render(frame, DUR, 'co_mix.wav', OUT)
