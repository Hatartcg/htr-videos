"""sx_stream.py (copy of sw_stream.py, 15/16 Dec 2026, builder sx) — three MORE stream-reel looks for Sun 20 – Tue 22 Dec:
  reactsplit (card window on top, his face below, heartbeat monitor across the seam), diary (notebook page, taped
  photos, red-pen circles), rate10 (plum stage, neon monitor, 1–10 score tiles). Shared helpers below come from sw_stream.py.
Original header of sw_stream.py: three NEW stream-reel looks for the 20:30 slot (15 Dec 2026, stream-week builder «sw») for Thu 17 – Sat 19 Dec.
  theme "hottake"  : «HTR · رأي جريء» — charcoal editorial desk: face cam in a big framed window, hands window below, a red
                     rubber stamp «رأي جريء» slams on the opinion, quote marks around his own words, agree/disagree vote card.
  theme "blooper"  : «HTR BLOOPERS» — old CRT television set (wood cabinet, rounded glass, scanlines, OSD «PLAY ▶» + tape counter),
                     colour-bar / static / tracking-noise title cards #1 #2 #3 between three real funny moments, «منشن خويك» end card.
  theme "firstcard": «أول كرت فتحته بحياتي…» — warm cream memory page: hands footage in a soft arched window, face in a small round
                     badge, typewriter sentence, slow-motion reveal with bloom + floating dust light, «كمّل الجملة» end card.
Source: Hadi's vertical stream recording 720x1280 (face cam top, OLD «@HATAR_ANIME» ticker y≈466–528 NEVER shown: the face crop
ends at y<=455 and the hands crop starts at y>=540).
Motion: only smooth smoothstep push-ins (3–8 %) per shot, no punch jumps; overlays bob gently so nothing reads frozen.
python3 sw_stream.py spec.json out.mp4 [--subs]
spec: {theme, src, audio, dur, segs:[{t0,t1,s0,speed,face_s0?,face_speed?,push?,blur?,face_blur?,card?,big?,glow?,tag?,sub_en?}],
       caps:[[t0,t1,text,style]], stamp:t?, quote:[t0,t1,text]?, vote:t?, end:t?, end_lines:[..], type:[t0,t1,text]?}"""
import sys, json, math, subprocess, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
TH = spec['theme']; random.seed(7)
def F(n, s): return ImageFont.truetype(FD + n, s, layout_engine=ImageFont.Layout.RAQM)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def ebk(x, s=1.6): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def is_ar(s): return any('؀' <= c <= 'ۿ' for c in s)
def timg(s, f, fill, pad=12, stroke=0, sfill=(0, 0, 0)):
    kw = {'direction': 'rtl'} if is_ar(s) else {}
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f, stroke_width=stroke, **kw)
    w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill, **kw); return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def box(im, bg, r=18, px=24, py=6, a=250, outline=None, ow=4):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); d = ImageDraw.Draw(bx)
    d.rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (a,), outline=outline, width=ow if outline else 0); bx.alpha_composite(im, (px, py)); return bx
def rmask(w, h, r):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m
def fit(im, maxw, maxh=9999):
    k = min(1.0, maxw / im.width, maxh / im.height); return k
TXC = {}
def T(s, f, col, stroke=0, sfill=(0, 0, 0)):
    k = (s, f, col, stroke, sfill)
    if k not in TXC:
        kind, size = f
        TXC[k] = timg(s, {'ar': AR, 'num': NUM, 'tx': TX}[kind](size), col, stroke=stroke, sfill=sfill)
    return TXC[k]
SRC = spec['src']
def reader(s0, dur, speed, crop, size, flt=''):
    cw, ch, cx, cy = crop
    vf = f"crop={cw}:{ch}:{cx}:{cy},setpts=PTS/{speed},scale={size[0]}:{size[1]}:flags=bicubic,fps={FPS},eq=saturation=1.1:contrast=1.04{flt}"
    pr = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'quiet', '-ss', str(s0), '-t', str(dur * speed + .7), '-i', CUR, '-an', '-vf', vf,
                           '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = size[0] * size[1] * 3; last = None
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes('RGB', size, b); yield last
    while True: yield last
def push_img(im, amt, u, yf=.5):
    z = 1 + amt * ss(u)
    if z <= 1.0005: return im
    cw, ch = im.width / z, im.height / z
    return im.resize(im.size, Image.BICUBIC, box=((im.width - cw) / 2, (im.height - ch) * yf, (im.width + cw) / 2, (im.height - ch) * yf + ch))
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
def logo_pill(bg=(255, 255, 255), outline=None):
    P = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(P).rounded_rectangle((0, 0, 237, 103), 22, fill=bg + (250,), outline=outline, width=3 if outline else 0)
    P.alpha_composite(LOGO, (19, 14)); return P
SEGS = spec['segs']; CAPS = spec.get('caps', []); D = spec['dur']; NF = int(round(D * FPS))

# ============================ sx themes (16 Dec 2026 batch, builder sx) ============================
def heart(sz, col):
    im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = sz * .27
    d.ellipse((sz * .5 - 2 * r, sz * .12, sz * .5, sz * .12 + 2 * r), fill=col); d.ellipse((sz * .5, sz * .12, sz * .5 + 2 * r, sz * .12 + 2 * r), fill=col)
    d.polygon([(sz * .5 - 2 * r + 2, sz * .12 + r * 1.25), (sz * .5 + 2 * r - 2, sz * .12 + r * 1.25), (sz * .5, sz * .92)], fill=col); return im
def side_bands(fr, w=90):
    for (ex, flip) in ((0, False), (W - w, True)):
        band = fr.crop((ex, 0, ex + w, H)).filter(ImageFilter.GaussianBlur(14))
        g = Image.linear_gradient('L').rotate(90 if not flip else -90).resize((w, H)); fr.paste(band, (ex, 0), g)
        fr.alpha_composite(Image.merge('RGBA', (*[Image.new('L', (w, H), 0)] * 3, g.point(lambda v: int(v * .7)))), (ex, 0))
def kf(keys, t):
    if t <= keys[0][0]: return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if a <= t <= b: return va + (vb - va) * ss((t - a) / max(1e-6, b - a))
    return keys[-1][1]
def circ_mask(r):
    m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255); return m
def badge(ff, r, ring):
    b = Image.new('RGBA', (2 * r + 20, 2 * r + 20), (0, 0, 0, 0)); ImageDraw.Draw(b).ellipse((0, 0, 2 * r + 19, 2 * r + 19), fill=ring + (255,))
    b.paste(ff.resize((2 * r, 2 * r), Image.BICUBIC), (10, 10), circ_mask(r)); return b

if TH == 'reactsplit':
    NAVY = (214, 234, 228); NAVY2 = (246, 252, 250); CORAL = (255, 86, 92); MINT = (60, 230, 180); WHITE = (255, 255, 255); INK = (8, 10, 22)
    TOP = (40, 168, 1040, 928); BOT = (40, 1008, 1040, 1640)
    TW, TH_ = TOP[2] - TOP[0], TOP[3] - TOP[1]; BW, BH = BOT[2] - BOT[0], BOT[3] - BOT[1]
    HCROP = spec.get('hcrop', [720, int(720 * TH_ / TW) // 2 * 2, 0, 600]); FCROP = spec.get('fcrop', [720, 455, 0, 0])
    BG = Image.new('RGBA', (W, H), NAVY + (255,)); d = ImageDraw.Draw(BG)
    for y in range(H):
        k = abs(y - 968) / 968; c = tuple(int(NAVY2[j] * (1 - k) + NAVY[j] * k) for j in range(3)); d.line((0, y, W, y), fill=c)
    for x in range(0, W, 54): d.line((x, 0, x, H), fill=(190, 216, 208), width=2)
    for y in range(0, H, 54): d.line((0, y, W, y), fill=(190, 216, 208), width=2)
    for (x0, y0, x1, y1), col in ((TOP, MINT), (BOT, CORAL)):
        d.rounded_rectangle((x0 - 8, y0 - 8, x1 + 8, y1 + 8), 38, fill=col)
    TM = rmask(TW, TH_, 32); BM = rmask(BW, BH, 32)
    CHIP_T = box(T('THE PULL', ('num', 34), INK), MINT, 10, 18, 2); CHIP_B = box(T('REACTION', ('num', 34), WHITE), CORAL, 10, 18, 2)
    PILL = logo_pill()
elif TH == 'diary':
    PAPER = (172, 190, 214); LINE = (226, 236, 250); MARG = (232, 110, 120); INK = (28, 44, 110); RED = (214, 52, 66); WHITE = (255, 255, 255)
    LILAC = (196, 170, 240, 215); MINTT = (150, 226, 200, 215)
    PH = (800, 860); PHC = (540, 830)          # main photo (hands) size + centre
    HCROP = spec.get('hcrop', [int(720 * PH[0] / PH[1]) // 2 * 2, 720, (720 - int(720 * PH[0] / PH[1]) // 2 * 2) // 2, 560]); FCROP = spec.get('fcrop', [600, 455, 60, 0])
    FPH = (380, 288)
    BG = Image.new('RGBA', (W, H), PAPER + (255,)); d = ImageDraw.Draw(BG)
    for y in range(330, H, 62): d.line((44, y, W - 44, y), fill=LINE, width=3)
    d.line((W - 110, 0, W - 110, H), fill=MARG, width=4); d.line((W - 102, 0, W - 102, H), fill=MARG, width=2)
    for y in range(120, H, 230): d.ellipse((24, y, 64, y + 40), fill=(132, 150, 176))     # binder holes
    for k in range(1600):          # paper grain
        x, y = random.randint(0, W - 1), random.randint(0, H - 1); v = random.randint(160, 182); d.point((x, y), fill=(v - 6, v + 6, v + 24))
    hdr = T('يوميات الستريم', ('ar', 100), INK); paste(BG, hdr, 620, 165)
    paste(BG, T('STREAM DIARY', ('num', 40), RED), 620, 262)
    d.line((380, 300, 860, 296), fill=RED, width=5)
    def tape(w, h, col, rot):
        t_ = Image.new('RGBA', (w, h), col); td = ImageDraw.Draw(t_)
        for x in range(0, w, 14): td.line((x, 0, x - 10, h), fill=(255, 255, 255, 40), width=5)
        return t_.rotate(rot, expand=True, resample=Image.BICUBIC)
    TAPE1 = tape(190, 52, LILAC, 28); TAPE2 = tape(190, 52, MINTT, -24); TAPE3 = tape(150, 46, MINTT, -8)
    def photo(img, border=18, bottom=18):
        f = Image.new('RGBA', (img.width + 2 * border, img.height + border + bottom), WHITE + (255,)); f.paste(img, (border, border)); return f
    SH_CACHE = {}
    def shadowed(im):
        key = im.size
        if key not in SH_CACHE:
            s = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); ImageDraw.Draw(s).rectangle((30, 36, im.width + 30, im.height + 36), fill=(60, 40, 20, 90))
            SH_CACHE[key] = s.filter(ImageFilter.GaussianBlur(14))
        s = SH_CACHE[key].copy(); s.alpha_composite(im, (30, 30)); return s
    PILL = logo_pill(outline=INK)
elif TH == 'rate10':
    PLUM = (30, 12, 52); PLUM2 = (64, 22, 96); CYAN = (60, 220, 255); WHITE = (255, 255, 255); PINK = (255, 80, 170); INK = (14, 6, 26)
    MON = (70, 190, 1010, 1210); MW, MH = MON[2] - MON[0], MON[3] - MON[1]
    HCROP = spec.get('hcrop', [int(720 * MW / MH) // 2 * 2, 720, (720 - int(720 * MW / MH) // 2 * 2) // 2, 560]); FCROP = spec.get('fcrop', [455, 455, 132, 0])
    BG = Image.new('RGBA', (W, H), PLUM + (255,)); d = ImageDraw.Draw(BG)
    for y in range(H):
        k = y / H; c = tuple(int(PLUM2[j] * (1 - k) + PLUM[j] * k) for j in range(3)); d.line((0, y, W, y), fill=c)
    cone = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cone)
    cd.polygon([(180, 0), (300, 0), (620, H), (-120, H)], fill=(200, 170, 255, 26)); cd.polygon([(780, 0), (900, 0), (1200, H), (460, H)], fill=(160, 220, 255, 22))
    BG.alpha_composite(cone.filter(ImageFilter.GaussianBlur(30)))
    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).rounded_rectangle((MON[0] - 14, MON[1] - 14, MON[2] + 14, MON[3] + 14), 44, outline=CYAN + (255,), width=16)
    BG.alpha_composite(glow.filter(ImageFilter.GaussianBlur(18))); d = ImageDraw.Draw(BG)
    d.rounded_rectangle((MON[0] - 10, MON[1] - 10, MON[2] + 10, MON[3] + 10), 40, fill=INK, outline=CYAN, width=6)
    MM = rmask(MW, MH, 30)
    TILE = 84; GAP = 10; TX0 = (W - (10 * TILE + 9 * GAP)) // 2; TY = 1400
    def tile(n, on):
        im = Image.new('RGBA', (TILE, TILE + 20), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
        dd.rounded_rectangle((0, 0, TILE - 1, TILE + 19), 16, fill=(PINK if on else (54, 30, 86)) + (255,), outline=WHITE if on else (110, 80, 150), width=3)
        tx = T(str(n), ('num', 58), WHITE); im.alpha_composite(tx, ((TILE - tx.width) // 2, (TILE + 20 - tx.height) // 2)); return im
    TILES = [[tile(n, False), tile(n, True)] for n in range(1, 11)]
    PILL = logo_pill()

p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M',
                      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ac', '1', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)

def caps_at(fr, t, cy, maxw=960, bob=0.0, styles=None):
    for (c0, c1, txt, st) in CAPS:
        if c0 <= t < c1:
            k = eo((t - c0) / .22); out = cl((c1 - t) / .14)
            im = T(txt, *styles[st]); s = fit(im, maxw, 200)
            paste(fr, im, 540, cy + 18 * (1 - k) + bob, s * (.92 + .08 * k), min(k * 1.4, 1) * out)
def end_cards(fr, t, s, bob, size=64, txtcol=(255, 255, 255)):
    if not s.get('end'): return
    for j, (ln, col, y, d0) in enumerate(spec['end_lines']):
        k = eo((t - spec.get('end_t', s['t0']) - d0) / .3)
        if k > 0: paste(fr, box(T(ln, ('ar', size), txtcol), tuple(col), 20, 30, 4), 540, y + 16 * (1 - k) + bob, 1, k)

def full_crop(s, fx_default=158):
    return s.get('fcrop_full', [405, 720, s.get('fx', fx_default), 560])

cur = -1
for i in range(NF):
    t = i / FPS
    si = max([k for k, s in enumerate(SEGS) if t >= s['t0']] or [0]); s = SEGS[si]
    u = t - s['t0']; sd_ = max(.1, s['t1'] - s['t0']); uu = u / sd_
    CUR = s.get('src', SRC)
    bob = 4 * math.sin(t * 2.1)
    hc = s.get('hcrop', HCROP); fc = s.get('fcrop', FCROP)
    if TH == 'reactsplit':
        if si != cur:
            cur = si
            if s.get('full'):
                gh = reader(s['s0'], sd_, s['speed'], full_crop(s), (W, H)); gf = reader(s.get('face_s0', s['s0']), sd_, s.get('face_speed', s['speed']), [455, 455, 132, 0], (300, 300))
            else:
                gh = reader(s['s0'], sd_, s['speed'], hc, (TW, TH_)); gf = reader(s.get('face_s0', s['s0']), sd_, s.get('face_speed', s['speed']), fc, (BW, BH))
        fh = next(gh).convert('RGBA'); ff = next(gf).convert('RGBA')
        if s.get('mono'): fh = fh.convert('L').convert('RGBA'); ff = ff.convert('L').convert('RGBA')
        if s.get('full'):
            fr = push_img(fh, s.get('push', .05), uu, .5); side_bands(fr)
            ImageDraw.Draw(fr).rectangle((0, 0, W - 1, H - 1), outline=CORAL + (255,), width=26)
            fr.paste(Image.new('RGBA', (W, 260), (0, 0, 0, 255)), (0, 0), Image.linear_gradient('L').rotate(180).resize((W, 260)).point(lambda v: int(v * .5)))
            paste(fr, badge(ff, 150, CORAL), 860, 400 + bob, 1, 1)
            paste(fr, box(T('CLOSE UP', ('num', 34), WHITE), CORAL, 10, 18, 2), 860, 580 + bob)
            cy = 1720
        else:
            fh = push_img(fh, s.get('push', .04), uu, .5); ff = push_img(ff, s.get('fpush', .04), uu, .35)
            if s.get('blur'): fh = fh.filter(ImageFilter.GaussianBlur(s['blur'])); ff = ff.filter(ImageFilter.GaussianBlur(s['blur']))
            fr = BG.copy(); fr.paste(fh, TOP[:2], TM); fr.paste(ff, BOT[:2], BM)
            fr.alpha_composite(CHIP_T, (TOP[2] - CHIP_T.width - 26, TOP[1] + 22)); fr.alpha_composite(CHIP_B, (BOT[2] - CHIP_B.width - 26, BOT[1] + 22))
            # heartbeat monitor across the seam
            bpm = kf(spec.get('bpm', [[0, 80]]), t); hot = cl((bpm - 100) / 50)
            col = tuple(int(MINT[j] * (1 - hot) + CORAL[j] * hot) for j in range(3))
            band = Image.new('RGBA', (W, 80), (0, 0, 0, 0)); bd = ImageDraw.Draw(band)
            bd.rounded_rectangle((130, 8, 950, 72), 30, fill=INK + (235,))
            pts = []; per = 60 / bpm; amp = 18 + 14 * hot
            for x in range(150, 880, 3):
                ph = ((x - 150) / 240 + t / per) % 1.0
                y = 40 - (amp * math.exp(-((ph - .5) / .025) ** 2) - amp * .4 * math.exp(-((ph - .56) / .02) ** 2))
                pts.append((x, y))
            bd.line(pts, fill=col + (255,), width=5)
            hb = heart(46, col + (255,)); sc = 1 + .18 * math.exp(-((t / per) % 1.0) / .12)
            paste(band, hb, 905, 40, sc)
            fr.alpha_composite(band, (0, 928))
            bt = T(f'{int(bpm)}', ('num', 40), col); paste(fr, bt, 1000, 968)
            cy = 1760
        caps_at(fr, t, s.get('cap_y', cy), 900, bob * .5, {'w': (('ar', 90), WHITE, 7, INK), 'r': (('ar', 90), CORAL, 7, INK), 'm': (('ar', 90), MINT, 7, INK), 'en': (('num', 86), WHITE, 6, INK)})
        if s.get('tag'):
            k = ebk(u / .4); paste(fr, box(T(s['tag'], ('num', 62), INK), MINT, 20, 28, 4), 540, s.get('tag_y', 820) + bob, k, cl(u / .15))
        if s.get('like'):
            k = ebk((t - s['like']) / .45)
            if t >= s['like']:
                lk = Image.new('RGBA', (560, 150), (0, 0, 0, 0)); ImageDraw.Draw(lk).rounded_rectangle((0, 0, 559, 149), 75, fill=CORAL + (255,))
                lk.alpha_composite(heart(100, WHITE + (255,)), (440, 25)); tx = T('لايك لو صارت معك', ('ar', 60), WHITE); lk.alpha_composite(tx, (220 - tx.width // 2 + 2, 75 - tx.height // 2))
                paste(fr, lk, 540, s.get('like_y', 968) + bob, k, cl((t - s['like']) / .15))
        end_cards(fr, t, s, bob)
        fr.alpha_composite(PILL, (40, 40))
    elif TH == 'diary':
        if si != cur:
            cur = si
            if s.get('full'):
                gh = reader(s['s0'], sd_, s['speed'], full_crop(s), (W - 120, H - 120)); gf = None
            else:
                gh = reader(s['s0'], sd_, s['speed'], hc, PH); gf = reader(s.get('face_s0', s['s0']), sd_, s.get('face_speed', s['speed']), fc, FPH)
        fh = next(gh).convert('RGBA'); ff = next(gf).convert('RGBA') if gf else None
        warm = Image.new('RGBA', fh.size, (255, 226, 190, 255))
        if s.get('full'):
            fh = Image.blend(push_img(fh, s.get('push', .05), uu, .5), warm, .06)
            fr = Image.new('RGBA', (W, H), PAPER + (255,)); fr.paste(fh, (60, 60))
            dd = ImageDraw.Draw(fr); dd.rectangle((60, 60, W - 61, H - 61), outline=WHITE + (255,), width=14)
            fr.alpha_composite(TAPE1, (10, 10)); fr.alpha_composite(TAPE2, (W - TAPE2.width - 10, 10)); fr.alpha_composite(TAPE3, (W // 2 - TAPE3.width // 2, H - 90))
            cy = s.get('cap_y', 1640)
        else:
            fh = Image.blend(push_img(fh, s.get('push', .04), uu, .5), warm, .05)
            if s.get('blur'): fh = fh.filter(ImageFilter.GaussianBlur(s['blur']))
            fr = BG.copy()
            ph = shadowed(photo(fh)); rot = s.get('rot', -2.0) + .6 * math.sin(t * .9)
            ph = ph.rotate(rot, resample=Image.BICUBIC, expand=True)
            paste(fr, ph, PHC[0], PHC[1] + bob * .5)
            paste(fr, TAPE1, PHC[0] - 360, PHC[1] - 450 + bob * .5); paste(fr, TAPE2, PHC[0] + 360, PHC[1] - 450 + bob * .5)
            if ff is not None and not s.get('noface'):
                fp = shadowed(photo(push_img(ff, .04, uu, .35), 12, 40)).rotate(5 + .5 * math.sin(t * 1.1), resample=Image.BICUBIC, expand=True)
                paste(fr, fp, 290, 1370 + bob); paste(fr, TAPE3, 290, 1205 + bob)
            cy = s.get('cap_y', 1720)
        # red-pen doodles: circle around the moment, stars
        for (c0, cx_, cy_, rr) in spec.get('circles', []):
            if c0 <= t < s['t1'] + 9 and s['t0'] <= c0 < s['t1']:
                k = cl((t - c0) / .5); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ov)
                od.arc((cx_ - rr, cy_ - rr * .8, cx_ + rr, cy_ + rr * .8), -90, -90 + 370 * k, fill=RED + (255,), width=10); fr.alpha_composite(ov)
        caps_at(fr, t, cy, 800, bob * .4, {'w': (('ar', 84), INK, 7, WHITE), 'r': (('ar', 84), RED, 7, WHITE), 'en': (('num', 80), RED, 6, WHITE)})
        for (ty0, ty1, txt, tdur, tyy) in spec.get('type', []):
            if ty0 <= t < ty1 and not s.get('full'):
                n = int(len(txt) * cl((t - ty0) / tdur)); im = T(txt[:max(1, n)], ('ar', 70), INK, 6, PAPER)
                paste(fr, im, 520, tyy + bob * .3, fit(T(txt, ('ar', 70), INK, 6, PAPER), 880), cl((ty1 - t) / .2))
        if s.get('tag'):
            k = ebk(u / .4); paste(fr, box(T(s['tag'], ('num', 60), WHITE), RED, 18, 26, 4), 540, s.get('tag_y', 1310) + bob, k, cl(u / .15), -4)
        end_cards(fr, t, s, bob, 62)
        fr.alpha_composite(PILL, (100, 40))
    elif TH == 'rate10':
        if si != cur:
            cur = si
            if s.get('full'):
                gh = reader(s['s0'], sd_, s['speed'], full_crop(s), (W, H))
            else:
                gh = reader(s['s0'], sd_, s['speed'], hc, (MW, MH))
            gf = reader(s.get('face_s0', s['s0']), sd_, s.get('face_speed', s['speed']), fc, (300, 300))
        fh = next(gh).convert('RGBA'); ff = next(gf).convert('RGBA')
        if s.get('full'):
            fr = push_img(fh, s.get('push', .05), uu, .5); side_bands(fr)
            ImageDraw.Draw(fr).rectangle((0, 0, W - 1, H - 1), outline=CYAN + (255,), width=26)
            paste(fr, box(T('PULL CAM', ('num', 36), INK), CYAN, 10, 18, 2), 540, 200 + bob)
            paste(fr, badge(ff, 130, PINK), 880, 1480 + bob)
            cy = s.get('cap_y', 1720)
        else:
            fh = push_img(fh, s.get('push', .04), uu, .5)
            if s.get('blur'): fh = fh.filter(ImageFilter.GaussianBlur(s['blur']))
            fr = BG.copy(); fr.paste(fh, MON[:2], MM)
            paste(fr, badge(push_img(ff, .04, uu, .4), 120, PINK), 900, 1190 + bob * .6)
            paste(fr, box(T('LIVE', ('num', 34), WHITE), PINK, 10, 18, 2), 190, 250)
            cy = s.get('cap_y', 1690)
            # score tiles 1..10 with a wandering needle
            mt = spec.get('meter')
            if mt and t >= mt[0]:
                ka = eo((t - mt[0]) / .4); q = spec.get('meter_q', 99)
                if t < q: pos = 4.5 + 4.5 * math.sin((t - mt[0]) * 2.3) * math.cos((t - mt[0]) * .7)
                else: pos = None
                for n in range(10):
                    on = pos is not None and abs(n - pos) < .5
                    paste(fr, TILES[n][1 if on else 0], TX0 + n * (TILE + GAP) + TILE / 2, TY + 30 * (1 - ka) + bob * .4, 1.08 if on else 1, ka)
                if pos is None:
                    k = ebk((t - q) / .45); qq = box(T('؟', ('ar', 150), WHITE), PINK, 30, 50, 0, outline=WHITE, ow=6)
                    paste(fr, qq, 540, TY - 150 + bob, k, cl((t - q) / .15))
        caps_at(fr, t, cy, 900, bob * .5, {'w': (('ar', 88), WHITE, 7, INK), 'p': (('ar', 88), PINK, 7, INK), 'c': (('ar', 88), CYAN, 7, INK), 'en': (('num', 84), WHITE, 6, INK)})
        if s.get('tag'):
            k = ebk(u / .4); paste(fr, box(T(s['tag'], ('num', 60), INK), CYAN, 20, 28, 4), 540, s.get('tag_y', 1120) + bob, k, cl(u / .15))
        end_cards(fr, t, s, bob)
        fr.alpha_composite(PILL, (40, 40))
    if SUBS and s.get('sub_en'):
        paste(fr, box(T(s['sub_en'], ('tx', 30), (255, 255, 255)), (16, 16, 20), 14, 18, 4), 540, 1860)
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
