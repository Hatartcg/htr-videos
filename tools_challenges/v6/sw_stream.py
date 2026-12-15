"""sw_stream.py — three NEW stream-reel looks for the 20:30 slot (15 Dec 2026, stream-week builder «sw») for Thu 17 – Sat 19 Dec.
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

# ============================ theme geometry + static layers ============================
if TH == 'hottake':
    INK = (18, 18, 22); PAPER = (244, 241, 234); RED = (222, 34, 44); RED2 = (150, 16, 24); GREEN = (22, 150, 90); GREY = (58, 58, 66)
    FACE_BOX = (70, 200, 1010, 794)      # 940x594  (face crop 720x455 → 1.582)
    HAND_BOX = (150, 1050, 930, 1730)    # 780x680
    FCROP = (720, 455, 0, 0); HCROP = (720, 628, 0, 560)
    BG = Image.new('RGBA', (W, H), INK + (255,)); d = ImageDraw.Draw(BG)
    for k in range(-H, W + H, 64): d.line((k, 0, k - H * .35, H), fill=(26, 26, 32), width=22)   # faint diagonal pinstripe
    d.rectangle((0, 0, W, 12), fill=RED); d.rectangle((0, H - 12, W, H), fill=RED)
    for (x0, y0, x1, y1) in (FACE_BOX, HAND_BOX):
        d.rounded_rectangle((x0 - 12, y0 - 12, x1 + 12, y1 + 12), 40, fill=PAPER)
    paste(BG, box(T('LIVE · OPINION', ('num', 34), (255, 255, 255)), RED, 10, 16, 2), 250, FACE_BOX[3] + 16)
    paste(BG, box(T('ON THE TABLE', ('num', 30), INK), PAPER, 10, 16, 2, outline=INK, ow=3), 280, HAND_BOX[1] - 14)
    FM = rmask(FACE_BOX[2] - FACE_BOX[0], FACE_BOX[3] - FACE_BOX[1], 30); HM = rmask(HAND_BOX[2] - HAND_BOX[0], HAND_BOX[3] - HAND_BOX[1], 30)
    PILL = logo_pill()
    # rubber stamp «رأي جريء»
    st = Image.new('RGBA', (640, 250), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((8, 8, 632, 242), 26, outline=RED + (255,), width=14); sd.rounded_rectangle((30, 30, 610, 220), 16, outline=RED + (255,), width=5)
    tx = T('رأي جريء', ('ar', 150), RED); st.alpha_composite(tx, (320 - tx.width // 2, 125 - tx.height // 2 + 4))
    noise = Image.effect_noise((640, 250), 90).point(lambda v: 0 if v < 105 else 255)   # ink texture (holes)
    a = ImageChops.multiply(st.getchannel('A'), noise.convert('L')); st.putalpha(a); STAMP = st
elif TH == 'blooper':
    WOOD = (92, 58, 34); WOOD2 = (70, 42, 24); BEZ = (28, 26, 24); OSD = (120, 255, 140); WHITE = (255, 255, 255); INK = (16, 14, 12)
    SCR = (88, 300, 992, 1500)           # glass 904x1200
    SW_, SH_ = SCR[2] - SCR[0], SCR[3] - SCR[1]
    FACE_SZ = (SW_, int(SW_ * 455 / 720))      # 904x571
    HAND_SZ = (SW_, SH_ - FACE_SZ[1])          # 904x629
    FCROP = (720, 455, 0, 0); HCROP = (720, int(720 * HAND_SZ[1] / HAND_SZ[0]), 0, 560)
    BG = Image.new('RGBA', (W, H), (34, 30, 44, 255)); d = ImageDraw.Draw(BG)
    for y in range(0, H, 6): d.line((0, y, W, y), fill=(38, 34, 50), width=2)       # wallpaper
    d.rounded_rectangle((30, 210, 1050, 1760), 70, fill=WOOD)
    for k in range(240, 1740, 26): d.line((50, k, 1030, k + random.randint(-6, 6)), fill=WOOD2, width=3)     # wood grain
    d.rounded_rectangle((60, 270, 1020, 1530), 60, fill=BEZ)
    d.rounded_rectangle((120, 1560, 960, 1730), 26, fill=(48, 34, 22))
    for kx in (300, 470):       # knobs
        d.ellipse((kx - 52, 1593, kx + 52, 1697), fill=(200, 190, 170)); d.ellipse((kx - 40, 1605, kx + 40, 1685), fill=(150, 140, 125)); d.line((kx, 1612, kx, 1645), fill=INK, width=8)
    for gx in range(620, 930, 22): d.rounded_rectangle((gx, 1590, gx + 10, 1700), 5, fill=(30, 20, 12))   # speaker grille
    d.rounded_rectangle((330, 150, 750, 230), 20, fill=(200, 30, 50))
    paste(BG, T('HTR BLOOPERS', ('num', 58), WHITE), 540, 190)
    d.line((420, 150, 330, 40), fill=(150, 150, 160), width=8); d.line((660, 150, 760, 30), fill=(150, 150, 160), width=8)   # antenna
    GM = rmask(SW_, SH_, 70)
    SCAN = Image.new('RGBA', (SW_, SH_), (0, 0, 0, 0)); sd = ImageDraw.Draw(SCAN)
    for y in range(0, SH_, 4): sd.line((0, y, SW_, y), fill=(0, 0, 0, 46), width=1)
    VIG = Image.new('L', (SW_, SH_), 0); vd = ImageDraw.Draw(VIG)
    for k in range(40):
        vd.rounded_rectangle((k * 3, k * 3, SW_ - 1 - k * 3, SH_ - 1 - k * 3), 70, outline=int(150 * (1 - k / 40) ** 2), width=3)
    VIGI = Image.new('RGBA', (SW_, SH_), (0, 0, 0, 255)); VIGI.putalpha(VIG)
    GLARE = Image.new('RGBA', (SW_, SH_), (0, 0, 0, 0)); ImageDraw.Draw(GLARE).ellipse((-200, -260, 520, 300), fill=(255, 255, 255, 22))
    NOISE = [Image.effect_noise((SW_ // 3, SH_ // 3), 120).convert('RGBA').resize((SW_, SH_), Image.NEAREST) for _ in range(6)]
    BARS = Image.new('RGBA', (SW_, SH_), (0, 0, 0, 255)); bd = ImageDraw.Draw(BARS)
    cols = [(192, 192, 192), (0, 192, 192), (0, 192, 0), (192, 0, 192), (192, 0, 0), (0, 0, 192), (96, 96, 104)]   # SMPTE-like bars WITHOUT yellow (brand rule)
    for k, c in enumerate(cols): bd.rectangle((k * SW_ / 7, 0, (k + 1) * SW_ / 7, SH_ * .68), fill=c)
    bd.rectangle((0, SH_ * .68, SW_, SH_), fill=(20, 20, 24))
    PILL = logo_pill()
elif TH == 'firstcard':
    CREAM = (248, 240, 228); PEACH = (246, 206, 186); INK = (52, 36, 40); ROSE = (214, 72, 96); PLUM = (96, 52, 120); WHITE = (255, 255, 255)
    ARCH = (110, 560, 970, 1640)         # 860x1080 arched window (hands)
    AW, AH = ARCH[2] - ARCH[0], ARCH[3] - ARCH[1]
    HCROP = (int(720 * AW / AH) // 2 * 2, 720, (720 - int(720 * AW / AH) // 2 * 2) // 2, 560)   # 572x720 → y 560..1280 (never above 540: old ticker)
    FCIR = 230; FCROP = (455, 455, 132, 0)      # round face badge, square crop of the face cam
    BG = Image.new('RGBA', (W, H), CREAM + (255,)); d = ImageDraw.Draw(BG)
    for y in range(H):
        k = y / H; c = tuple(int(CREAM[j] * (1 - k * .55) + PEACH[j] * k * .55) for j in range(3)); d.line((0, y, W, y), fill=c)
    for k in range(18):      # paper dots
        x, y = random.randint(40, W - 40), random.randint(40, H - 40); r = random.randint(2, 4); d.ellipse((x - r, y - r, x + r, y + r), fill=(236, 214, 200))
    am = Image.new('L', (AW, AH), 0); ad = ImageDraw.Draw(am); ad.rectangle((0, AW // 2, AW, AH), fill=255); ad.ellipse((0, 0, AW, AW), fill=255)
    AM = am.filter(ImageFilter.GaussianBlur(3))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.paste((120, 70, 60, 70), (ARCH[0] + 8, ARCH[1] + 18), am); sh = sh.filter(ImageFilter.GaussianBlur(22)); BG.alpha_composite(sh)
    fr_ = Image.new('RGBA', (AW + 28, AH + 28), (0, 0, 0, 0)); fm = Image.new('L', (AW + 28, AH + 28), 0); fd = ImageDraw.Draw(fm)
    fd.rectangle((0, (AW + 28) // 2, AW + 28, AH + 28), fill=255); fd.ellipse((0, 0, AW + 28, AW + 28), fill=255); fr_.paste(WHITE + (255,), (0, 0), fm)
    BG.alpha_composite(fr_, (ARCH[0] - 14, ARCH[1] - 14))
    cm = Image.new('L', (FCIR, FCIR), 0); ImageDraw.Draw(cm).ellipse((0, 0, FCIR - 1, FCIR - 1), fill=255); CM = cm
    LEAK = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(LEAK); ld.ellipse((-420, -300, 600, 620), fill=(255, 170, 120, 70)); ld.ellipse((620, 1400, 1500, 2300), fill=(255, 140, 160, 60))
    LEAK = LEAK.filter(ImageFilter.GaussianBlur(120))
    DUST = [(random.uniform(0, W), random.uniform(500, 1700), random.uniform(2, 6), random.uniform(.2, 1), random.uniform(0, 6.28)) for _ in range(40)]
    PILL = logo_pill(outline=INK)

p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M',
                      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ac', '1', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)

def caps_at(fr, t, cy, maxw=960, bob=0.0, styles=None):
    for (c0, c1, txt, st) in CAPS:
        if c0 <= t < c1:
            k = eo((t - c0) / .22); out = cl((c1 - t) / .14)
            im = T(txt, *styles[st]); s = fit(im, maxw, 200)
            paste(fr, im, 540, cy + 18 * (1 - k) + bob, s * (.92 + .08 * k), min(k * 1.4, 1) * out)

cur = -1; cur_full = -1
for i in range(NF):
    t = i / FPS
    si = max([k for k, s in enumerate(SEGS) if t >= s['t0']] or [0]); s = SEGS[si]
    u = t - s['t0']; sd_ = max(.1, s['t1'] - s['t0']); uu = u / sd_
    CUR = s.get('src', SRC)
    bob = 4 * math.sin(t * 2.1)
    # ------------------------------------------------------------------ HOT TAKE
    if TH == 'hottake':
        if si != cur and not s.get('full'):
            cur = si
            gf = reader(s.get('face_s0', s['s0']), sd_, s.get('face_speed', s['speed']), FCROP, (FACE_BOX[2] - FACE_BOX[0], FACE_BOX[3] - FACE_BOX[1]))
            gh = reader(s['s0'], sd_, s['speed'], HCROP, (HAND_BOX[2] - HAND_BOX[0], HAND_BOX[3] - HAND_BOX[1]))
        if s.get('full') and si != cur_full:     # full-bleed INSERT shot of the table (hands crop 405x720 → 1080x1920) + small face window
            cur_full = si; gh = reader(s['s0'], sd_, s['speed'], (405, 720, s.get('fx', 158), 560), (W, H))
            gf = reader(s.get('face_s0', s['s0']), sd_, s.get('face_speed', s['speed']), FCROP, (380, 240))
        ff = next(gf).convert('RGBA'); fh = next(gh).convert('RGBA')
        if s.get('full'):
            fr = push_img(fh, s.get('push', .05), uu, .5)
            for (ex, flip) in ((0, False), (W - 90, True)):     # soft dark side bands: card text at the frame edge reads as cut-off text
                band = fr.crop((ex, 0, ex + 90, H)).filter(ImageFilter.GaussianBlur(14))
                g = Image.linear_gradient('L').rotate(90 if not flip else -90).resize((90, H)); fr.paste(band, (ex, 0), g)
                fr.alpha_composite(Image.merge('RGBA', (*[Image.new('L', (90, H), 0)] * 3, g.point(lambda v: int(v * .75)))), (ex, 0))
            ImageDraw.Draw(fr).rectangle((0, 0, W - 1, H - 1), outline=INK + (255,), width=26)     # insert frame (keeps footage text off the edge)
            fw = Image.new('RGBA', (404, 264), PAPER + (255,)); fw.paste(ff, (12, 12), rmask(380, 240, 18))
            fr.paste(Image.new('RGBA', (W, 230), (0, 0, 0, 255)), (0, 0), Image.linear_gradient('L').rotate(180).resize((W, 230)).point(lambda v: int(v * .55)))
            fr.alpha_composite(rmask(404, 264, 26).convert('RGBA') if False else fw, (W - 404 - 40, 150))
            paste(fr, box(T('INSERT · ON THE TABLE', ('num', 30), (255, 255, 255)), RED, 10, 16, 2), W - 40 - 202, 150 + 264 + 26)
        else:
            ff = push_img(ff, s.get('fpush', s.get('push', .04)), uu, .35); fh = push_img(fh, s.get('push', .04), uu)
            if s.get('blur'): fh = fh.filter(ImageFilter.GaussianBlur(s['blur']))
            if s.get('face_blur'): ff = ff.filter(ImageFilter.GaussianBlur(s['face_blur']))
            fr = BG.copy(); fr.paste(ff, FACE_BOX[:2], FM); fr.paste(fh, HAND_BOX[:2], HM)
        caps_at(fr, t, s.get('cap_y', 1340 if s.get('full') else 922), 980, bob * .5, {'w': (('ar', 92), (255, 255, 255), 6, (0, 0, 0)), 'r': (('ar', 92), RED, 6, (0, 0, 0)), 'en': (('num', 86), (255, 255, 255), 6, (0, 0, 0))})
        q = spec.get('quote')
        if q and q[0] <= t < q[1]:
            k = eo((t - q[0]) / .3); out = cl((q[1] - t) / .2)
            qi = T(q[2], ('ar', 74), INK); s_ = fit(qi, 700, 130)
            card = box(qi.resize((int(qi.width * s_), int(qi.height * s_))), PAPER, 22, 40, 14, outline=RED, ow=6)
            QY = 1700 if s.get('full') else 1540
            paste(fr, card, 540, QY + 30 * (1 - k) + bob, 1, k * out)
            paste(fr, T('«', ('ar', 150), RED), 540 + card.width / 2 - 10, QY - 40 + bob, 1, k * out); paste(fr, T('»', ('ar', 150), RED), 540 - card.width / 2 + 10, QY - 40 + bob, 1, k * out)
        stp = spec.get('stamp')
        if stp is not None and t >= stp:
            k = t - stp; sc = 1.0 + .7 * (1 - ss(k / .28)); a = cl(k / .12)
            jitter = 3 * math.sin(k * 40) * (1 - cl(k / .4))
            paste(fr, STAMP, 560 + jitter, 640 + bob * .4, sc * .95, a * (1 if t < spec.get('stamp_off', 99) else cl(1 - (t - spec['stamp_off']) / .3)), 9)
        v = spec.get('vote')
        vo_ = spec.get('vote_off', 99)
        if v is not None and v <= t < vo_ + .3:
            fo = cl((vo_ + .3 - t) / .3)
            for j, (lab, col, y) in enumerate([('١ = موافق', GREEN, 1290), ('٢ = مو موافق', RED, 1430)]):
                k = eo((t - v - .25 * j) / .35)
                if k > 0: paste(fr, box(T(lab, ('ar', 86), (255, 255, 255)), col, 24, 40, 6), 540 + 60 * (1 - k) * (1 if j else -1), y + bob, 1, k * fo)
            k = eo((t - v - .6) / .3)
            if k > 0: paste(fr, box(T('اكتب رقمك بالتعليقات', ('ar', 62), INK), PAPER, 20, 30, 4), 540, 1570 + bob, 1, k * fo)
        if s.get('end'):
            for j, (ln, col, y, d0) in enumerate(spec['end_lines']):
                k = eo((t - spec.get('end_t', s['t0']) - d0) / .3)
                if k > 0: paste(fr, box(T(ln, ('ar', 66), (255, 255, 255)), tuple(col), 20, 30, 4), 540, y + 16 * (1 - k) + bob, 1, k)
        fr.alpha_composite(PILL, (40, 40))
    # ------------------------------------------------------------------ BLOOPERS (CRT)
    elif TH == 'blooper':
        if s.get('card') is None and si != cur:
            cur = si
            gf = reader(s.get('face_s0', s['s0']), sd_, s.get('face_speed', s['speed']), FCROP, FACE_SZ)
            gh = reader(s['s0'], sd_, s['speed'], HCROP, HAND_SZ)
        elif s.get('card') is not None and si != cur: cur = si
        fr = BG.copy()
        if s.get('card') is not None:
            # title card: static → colour bars with the moment number
            scr = (NOISE[i % 6].copy() if u < .35 else BARS.copy())
            if u >= .35:
                n = s['card']; lab = T(f'#{n}', ('num', 300), (255, 255, 255), 10, (0, 0, 0)); k = ebk((u - .35) / .35)
                paste(scr, lab, SW_ / 2, SH_ * .34 + bob, .6 + .4 * k, cl((u - .35) / .15))
                if s.get('title'):
                    tt = T(s['title'], ('ar', 92), (255, 255, 255)); paste(scr, tt, SW_ / 2, SH_ * .84 + bob, fit(tt, SW_ - 80), cl((u - .55) / .2))
        else:
            ff = push_img(next(gf).convert('RGBA'), s.get('fpush', s.get('push', .05)), uu, .35); fh = push_img(next(gh).convert('RGBA'), s.get('push', .04), uu)
            if s.get('big'):      # face fills the glass (close-up for the laugh)
                ff2 = ff.resize((int(SH_ * 720 / 455), SH_), Image.BICUBIC); x0 = (ff2.width - SW_) // 2; scr = ff2.crop((x0, 0, x0 + SW_, SH_))
            else:
                scr = Image.new('RGBA', (SW_, SH_), (0, 0, 0, 255)); scr.paste(ff, (0, 0)); scr.paste(fh, (0, FACE_SZ[1]))
            if s.get('mono'): scr = scr.convert('L').convert('RGBA')
            # tracking line on the first frames after a cut (rewind feel)
            if u < .25:
                band = int(SH_ * (1 - u / .25)); scr.paste(NOISE[i % 6].crop((0, band, SW_, min(SH_, band + 60))), (0, band))
        scr.alpha_composite(SCAN); scr.alpha_composite(VIGI); scr.alpha_composite(GLARE)
        dd = ImageDraw.Draw(scr)
        if s.get('card') is None:
            osd = 'PLAY ▶' if s.get('speed', 1) >= .99 else 'SLOW ▶'
            paste(scr, T(osd, ('num', 54), OSD, 3, (0, 40, 0)), 150, 70)
            tc = spec.get('tc0', 3600) + t
            paste(scr, T(f"{int(tc // 3600):d}:{int(tc % 3600 // 60):02d}:{int(tc % 60):02d}", ('num', 50), OSD, 3, (0, 40, 0)), SW_ - 160, 70)
        fr.paste(scr, SCR[:2], GM)
        caps_at(fr, t, 1405 if s.get('card') is None else 1890, 840, bob * .4, {'w': (('ar', 84), (255, 255, 255), 6, (0, 0, 0)), 'r': (('ar', 84), (255, 90, 110), 6, (0, 0, 0)), 'en': (('num', 80), (255, 255, 255), 5, (0, 0, 0))})
        if s.get('end'):
            for j, (ln, col, y, d0) in enumerate(spec['end_lines']):
                k = eo((t - spec.get('end_t', s['t0']) - d0) / .3)
                if k > 0: paste(fr, box(T(ln, ('ar', 66), (255, 255, 255)), tuple(col), 20, 30, 4), 540, y + 16 * (1 - k) + bob, 1, k)
        fr.alpha_composite(PILL, (40, 40))
    # ------------------------------------------------------------------ FIRST CARD (memory page)
    elif TH == 'firstcard':
        if si != cur:
            cur = si
            gh = reader(s['s0'], sd_, s['speed'], (406, 720, 157, 560) if s.get('full') else HCROP, (W, H) if s.get('full') else (AW, AH))
            gf = reader(s.get('face_s0', s['s0']), sd_, s.get('face_speed', s['speed']), FCROP, (FCIR, FCIR))
        fh = push_img(next(gh).convert('RGBA'), s.get('push', .05), uu, .45); ff = next(gf).convert('RGBA')
        if s.get('blur'): fh = fh.filter(ImageFilter.GaussianBlur(s['blur']))
        if s.get('warm', True): fh = Image.blend(fh, Image.new('RGBA', fh.size, (255, 196, 150, 255)), .07)
        g = s.get('glow', 0)
        if g:
            gl = cl(g * (1 - abs(uu - .45) * 1.2)) if s.get('glow_peak') else g
            bl = fh.filter(ImageFilter.GaussianBlur(26)); fh = ImageChops.screen(fh, Image.blend(Image.new('RGBA', fh.size, (0, 0, 0, 255)), bl, .55 * gl))
        if s.get('full'):     # full-bleed memory shot (warm, soft cream edges) — the frame change reads as a real cut
            fr = fh.copy(); ed = Image.new('L', (W, H), 0); ImageDraw.Draw(ed).rounded_rectangle((34, 34, W - 35, H - 35), 60, fill=255)
            ed = ed.filter(ImageFilter.GaussianBlur(26)); cr = Image.new('RGBA', (W, H), CREAM + (255,)); cr.paste(fr, (0, 0), ed); fr = cr
        else:
            fr = BG.copy(); fr.paste(fh, ARCH[:2], AM)
        if not s.get('noface'):
            ring = Image.new('RGBA', (FCIR + 20, FCIR + 20), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse((0, 0, FCIR + 19, FCIR + 19), fill=WHITE + (255,))
            ring.paste(ff, (10, 10), CM); paste(fr, ring, 870, 560 + bob, 1, 1)
        fr.alpha_composite(LEAK)
        # dust light
        dl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dl)
        for (x, y, r, sp, ph) in DUST:
            yy = (y - t * 18 * sp) % 1200 + 520; xx = x + 14 * math.sin(t * .8 + ph); a = int(120 * (.5 + .5 * math.sin(t * 1.7 + ph)))
            dd.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 244, 220, a))
        fr.alpha_composite(dl)
        ty = spec.get('type')     # typewriter sentence at the top
        if ty and ty[0] <= t < ty[1]:
            n = int(len(ty[2]) * cl((t - ty[0]) / ty[3])); txt = ty[2][:max(1, n)]
            im = T(txt, ('ar', 84), INK, 7, WHITE); paste(fr, im, 540, 330 + bob * .4, fit(T(ty[2], ('ar', 84), INK, 7, WHITE), 940), 1)
        caps_at(fr, t, 1760, 960, bob * .4, {'w': (('ar', 82), INK, 7, WHITE), 'r': (('ar', 82), ROSE, 7, WHITE), 'en': (('num', 84), PLUM, 7, WHITE)})
        if s.get('tag'):
            k = ebk(u / .4); paste(fr, box(T(s['tag'], ('num', 64), WHITE), ROSE, 20, 28, 4), 540, 1480 + bob, k, cl(u / .15))
        if s.get('end'):
            for j, (ln, col, y, d0) in enumerate(spec['end_lines']):
                k = eo((t - spec.get('end_t', s['t0']) - d0) / .3)
                if k > 0: paste(fr, box(T(ln, ('ar', 64), WHITE), tuple(col), 20, 30, 4), 540, y + 16 * (1 - k) + bob, 1, k)
        fr.alpha_composite(PILL, (40, 40))
    if SUBS and s.get('sub_en'):
        paste(fr, box(T(s['sub_en'], ('tx', 30), (255, 255, 255)), (16, 16, 20), 14, 18, 4), 540, 1860)
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
