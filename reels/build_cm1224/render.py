"""HTR 10:00 «أخبار وأسعار» — price-terminal chart reel (content-maker, 24 Dec 2026). Usage: render.py out.mp4 [--subs]"""
import sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
OUT = sys.argv[1]; SUBS = '--subs' in sys.argv
C = json.load(open('cues.json')); TOTAL = C['total']
S = json.load(open('series.json'))
BG = (246, 247, 249); GRID = (228, 232, 238); CYAN = (8, 145, 178); GREEN = (22, 163, 74); CORAL = (225, 29, 72); WHITE = (15, 23, 42); MUTED = (100, 116, 139); PURE = (255, 255, 255)
def F(name, size): return ImageFont.truetype(name, size, layout_engine=ImageFont.Layout.RAQM)
LZ = lambda s: F('Lalezar-ar.ttf', s); AN = lambda s: F('Anton.ttf', s); RX = lambda s: F('Readex-ar7.ttf', s); RL = lambda s: F('Readex-lat7.ttf', s)
logo = Image.open('htr_logo.png').convert('RGBA'); logo = logo.resize((240, 90), Image.LANCZOS)
cards = {n: Image.open(f'img/{n}.jpg').convert('RGB') for n in ['lugia', 'umbreon', 'mickey', 'kaisa']}
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def card_img(n, h):
    im = cards[n]; w = int(im.width * h / im.height); return im.resize((w, h), Image.LANCZOS)
CARD_H = 760
CI = {n: card_img(n, CARD_H) for n in cards}
def shadow(im):
    m = Image.new('RGBA', (im.width + 80, im.height + 80), (0, 0, 0, 0)); d = ImageDraw.Draw(m)
    d.rounded_rectangle((40, 50, 40 + im.width, 50 + im.height), 24, fill=(0, 0, 0, 170)); return m.filter(ImageFilter.GaussianBlur(22))
SH = {n: shadow(CI[n]) for n in CI}
import cv2
def load_clip(p):
    cap = cv2.VideoCapture(p); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).resize((300, 338), Image.LANCZOS))
    return fr
FACE = {'A': load_clip('sw/faceA.mp4'), 'B': load_clip('sw/faceB.mp4')}
def face_win(im, key, lt, x=40, y=600):
    fr = FACE[key]; f = fr[min(len(fr) - 1, int(lt * FPS))]
    d = ImageDraw.Draw(im); d.rounded_rectangle((x - 6, y - 6, x + 306, y + 344), 20, fill=CYAN)
    m = Image.new('L', (300, 338), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 299, 337), 16, fill=255); im.paste(f, (x, y), m)
    d.rounded_rectangle((x + 14, y + 14, x + 104, y + 52), 10, fill=CORAL); en(d, (x + 59, y + 17), 'LIVE', RL(26), PURE)
def arrow(d, x, y, col=WHITE, w=110):
    d.line((x - w / 2, y, x + w / 2 - 30, y), fill=col, width=12); d.polygon([(x + w / 2, y), (x + w / 2 - 40, y - 28), (x + w / 2 - 40, y + 28)], fill=col)
def tri(d, x, y, col, r=18): d.polygon([(x, y - r), (x - r, y + r * .8), (x + r, y + r * .8)], fill=col)
def ar(d, xy, s, font, fill, anchor='ma'): d.text(xy, s, font=font, fill=fill, anchor=anchor, direction='rtl', language='ar')
def en(d, xy, s, font, fill, anchor='ma'): d.text(xy, s, font=font, fill=fill, anchor=anchor)
# base background with grid
GB = Image.new('RGB', (W, H + 120), BG); bd = ImageDraw.Draw(GB)
for x in range(0, W, 60): bd.line((x, 0, x, H + 120), fill=GRID, width=1)
for y in range(0, H + 120, 60): bd.line((0, y, W, y), fill=GRID, width=1)
vg = Image.new('L', (W, H), 0); ImageDraw.Draw(vg).ellipse((-300, -200, W + 300, H + 200), fill=255); vg = vg.filter(ImageFilter.GaussianBlur(200))
DARK = Image.new('RGB', (W, H), (226, 231, 238))
GLOW = Image.new('L', (900, 900), 0); ImageDraw.Draw(GLOW).ellipse((0, 0, 900, 900), fill=70); GLOW = GLOW.filter(ImageFilter.GaussianBlur(120))
def bg(t):
    o = int((t * 40) % 60); im = Image.composite(GB.crop((0, o, W, o + H)), DARK, vg)
    gx = int(W / 2 - 450 + 380 * math.sin(2 * math.pi * t / 7)); gy = int(H / 2 - 450 + 650 * math.sin(2 * math.pi * t / 11 + 1))
    im.paste(Image.new('RGB', (900, 900), (190, 236, 246)), (gx, gy), GLOW); return im
BASE = bg(0)
# segments: card, start t, end t, old, new, label lines
cue = C['cue']; offB = C['off']['B']; offC = C['off']['C']
SEG = [
    dict(n='lugia', t0=0.0, t1=cue['A'][1] + .12, old=500, new=4500, game='POKÉMON · AQUAPOLIS 149/147', reveal=True),
    dict(n='mickey', t0=5.84 + offB - .15, t1=10.76 + offB, old=1192, new=1950, game='LORCANA · D23 PROMO', reveal=True),
    dict(n='kaisa', t0=10.80 + offB - .1, t1=14.20 + offB, old=3138, new=3829, game='RIFTBOUND · SIGNATURE 299*', reveal=True),
    dict(n='umbreon', t0=14.24 + offB, t1=cue['count'][1], old=2120, new=None, game='POKÉMON · AQUAPOLIS H29', reveal=False),
]
NAMES = {'lugia': 'Lugia', 'mickey': 'Mickey Mouse', 'kaisa': "Kai'Sa", 'umbreon': 'Umbreon'}
def money(v): return f"${v:,.0f}"
def chart(d, box, n, prog, reveal, col):
    x0, y0, x1, y1 = box
    d.rounded_rectangle(box, 22, fill=(255, 255, 255), outline=(214, 221, 230), width=2)
    pts = [p for _, p in S[n]]
    if not reveal: pts = [pts[0]] * 3  # Umbreon: no answer — only the starting price is drawn
    lo, hi = min(pts) * .8, max(pts) * 1.08
    if not reveal: lo, hi = pts[0] * .5, pts[0] * 2.2
    k = len(pts); xs = [x0 + 40 + i * (x1 - x0 - 80) / max(1, k - 1) for i in range(k)]
    ys = [y1 - 40 - (p - lo) / (hi - lo) * (y1 - y0 - 80) for p in pts]
    for g in range(1, 4): yy = y0 + g * (y1 - y0) / 4; d.line((x0 + 20, yy, x1 - 20, yy), fill=(236, 240, 245), width=1)
    span = prog * (k - 1); pl = []
    for i in range(k):
        if i <= span: pl.append((xs[i], ys[i]))
        elif i - 1 < span: f = span - (i - 1); pl.append((xs[i - 1] + (xs[i] - xs[i - 1]) * f, ys[i - 1] + (ys[i] - ys[i - 1]) * f))
    if len(pl) > 1:
        poly = pl + [(pl[-1][0], y1 - 20), (pl[0][0], y1 - 20)]
        ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).polygon(poly, fill=col + (46,)); return ov, pl
    return None, pl
def _frame(t):
    B0 = bg(t); im = B0.copy(); d = ImageDraw.Draw(im)
    # top bar: logo + terminal label (whole video)
    im.paste(logo, (40, 46), logo)
    en(d, (W - 44, 70), 'TCGPLAYER MARKET · 30D', RL(30), MUTED, 'ra')
    blink = CORAL if int(t * 2) % 2 == 0 else (120, 30, 48)
    d.ellipse((W - 470, 78, W - 452, 96), fill=blink)
    # news bumper
    a, b = cue['news']
    if a - .1 <= t < b:
        p = ease((t - a + .1) / .35)
        ar(d, (W / 2, 330), 'أخبار وأسعار', LZ(int(150 * (1 + .04 * math.sin(2 * math.pi * t / .9)))), WHITE)
        en(d, (W / 2, 520 + 14 * math.sin(2 * math.pi * t / 1.1)), 'TCG', AN(170), CYAN)
        ar(d, (W / 2, 720), 'مع', LZ(90), MUTED)
        en(d, (W / 2, 830), 'HTR', AN(190), WHITE)
        ar(d, (W / 2, 1100), 'الأحد ٢٧ ديسمبر، أسعار آخر ٣٠ يوم', RX(44), MUTED)
        # mini ticker of the 3 movers
        y = 1260
        for n, o, nw in [('lugia', 500, 4500), ('mickey', 1192, 1950), ('kaisa', 3138, 3829)]:
            en(d, (170, y), NAMES[n], RL(46), WHITE, 'la'); en(d, (W - 210, y), f'+{(nw - o) / o * 100:.0f}%', AN(54), GREEN, 'ra'); tri(d, W - 175, y + 32, GREEN); y += 92
        ar(d, (W / 2, y + 20), 'والرابع؟', LZ(76), CORAL)
        return im
    CU = [(3.10, cue['news'][0], 'lugia', 4500, '+800%', GREEN, 'في شهر واحد'), (8.48 + offB, 10.76 + offB, 'mickey', 1950, '+$758', GREEN, 'Lorcana'),
          (12.72 + offB, 14.20 + offB, 'kaisa', 3829, '+$691', GREEN, 'Riftbound'), (18.96 + offB, cue['count'][0], 'umbreon', None, '$ ???', CORAL, 'كم صار اليوم؟')]
    for c0, c1, n, val, tag, col, sub in CU:
        if c0 <= t < c1:
            lt = t - c0; z = 1 + .04 * ease(lt / (c1 - c0))
            th = CI[n].resize((int(CI[n].width * .42 * z), int(CI[n].height * .42 * z)), Image.BICUBIC)
            im.paste(th, (int(W / 2 - th.width / 2), int(210 + 6 * math.sin(2 * math.pi * t / 2.6)))); d = ImageDraw.Draw(im)
            if n == 'lugia': face_win(im, 'A', t, 40, 230); d = ImageDraw.Draw(im)
            if n == 'umbreon': face_win(im, 'B', t - SEG[3]['t0'], 40, 230); d = ImageDraw.Draw(im)
            OLD = {'lugia': 500, 'mickey': 1192, 'kaisa': 3138}
            if val: en(d, (W / 2, 640), money(OLD[n] + (val - OLD[n]) * ease((lt - .6) / 1.4)), AN(int(230 * (.92 + .08 * ease(lt / .3)))), GREEN)
            else: en(d, (W / 2, 640), '$ ???', AN(int(240 * (.92 + .08 * ease(lt / .3)))), CORAL)
            bx = (W / 2 - 230, 960, W / 2 + 230, 1080); d.rounded_rectangle(bx, 60, fill=(220, 252, 231) if val else (255, 228, 232))
            en(d, (W / 2, 972), tag if val else 'TODAY', AN(80), col)
            if any('\u0600' <= ch <= '\u06ff' for ch in sub): ar(d, (W / 2, 1130), sub, LZ(110), WHITE)
            else: en(d, (W / 2, 1170), sub.upper(), AN(110), WHITE)
            if not val:
                ar(d, (W / 2, 1290), 'اكتب رقمك بالتعليقات', LZ(84), CYAN)
            ov, pl = chart(d, (70, 1460, W - 70, 1800), n, 1, bool(val), col)
            if ov: im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'); d = ImageDraw.Draw(im)
            if len(pl) > 1: d.line(pl, fill=col, width=8, joint='curve'); d.ellipse((pl[-1][0] - 12, pl[-1][1] - 12, pl[-1][0] + 12, pl[-1][1] + 12), fill=col)
            if not val: en(d, (W - 130, 1520), '?', AN(150), CORAL)
            if SUBS: subs(d, t)
            # glowing sweep line
            gx = int(((t * 500) % (W + 400)) - 200); d.line((gx, 1430, gx + 160, 1430), fill=col, width=6)
            if lt > c1 - c0 - 1e-3: pass
            return im
    ca, cb = cue['count']
    if ca <= t < cb:
        k = int(t - ca - .04); num = max(1, 3 - k); fr = max(0, (t - ca - .04) - k)
        flash = int(60 * max(0, 1 - fr * 4)); im = Image.blend(im, Image.new('RGB', (W, H), (8, 145, 178)), flash / 255)
        d = ImageDraw.Draw(im)
        th = CI['umbreon'].resize((int(CI['umbreon'].width * .32), int(CI['umbreon'].height * .32)))
        im.paste(Image.blend(th, Image.new('RGB', th.size, (0, 0, 0)), .4), (W - th.width - 60, 1450)); d = ImageDraw.Draw(im)
        r = int(260 * (1.06 - .06 * ease(fr / .25))); cxm, cym = W / 2, 820
        d.ellipse((cxm - r, cym - r, cxm + r, cym + r), fill=(255, 255, 255), outline=(214, 221, 230), width=22)
        d.arc((cxm - r, cym - r, cxm + r, cym + r), -90, -90 + 360 * (1 - fr), fill=CYAN, width=22)
        en(d, (cxm, cym - 190), str(num), AN(340), WHITE)
        ar(d, (W / 2, 1180), 'اكتب رقمك بالتعليقات', LZ(96), CYAN)
        ar(d, (W / 2, 1330), 'Umbreon كم صار؟', LZ(70), WHITE) if False else en(d, (W / 2 - 260, 1530), 'UMBREON H29', AN(70), WHITE)
        en(d, (W / 2 - 360, 1630), '$2,120', AN(70), WHITE, 'la'); arrow(d, W / 2 - 60, 1672, CORAL, 90); en(d, (W / 2 + 20, 1630), '?', AN(70), CORAL, 'la')
        if SUBS: subs(d, t)
        return im
    if 14.24 + offB <= t < 15.28 + offB:
        q = ease((t - 14.24 - offB) / .25)
        ar(d, (W / 2, 700), 'بس السؤال', LZ(int(190 * (.85 + .15 * q))), WHITE)
        ar(d, (W / 2, 960), 'الكرت الرابع', LZ(100), CORAL)
        if SUBS: subs(d, t)
        return im
    for s in SEG:
        if s['t0'] <= t < s['t1']:
            n = s['n']; lt = t - s['t0']; dur = s['t1'] - s['t0']
            calm = n == 'lugia'
            pin = 1 if calm else ease(lt / .35)
            ci = CI[n]; cx = int(W / 2 - ci.width / 2 + (1 - pin) * 500); cy = int(175 + 8 * math.sin(2 * math.pi * t / 2.6))
            drift = 1 + 0.03 * ease(lt / dur)  # slow smooth push-in
            ci2 = ci.resize((int(ci.width * drift), int(ci.height * drift)), Image.BICUBIC)
            cx2 = cx - (ci2.width - ci.width) // 2; cy2 = cy - (ci2.height - ci.height) // 2
            if n == 'umbreon' and t >= cue['count'][0]: ci2 = Image.blend(ci2, Image.new('RGB', ci2.size, (0, 0, 0)), .55)
            im.paste(SH[n], (cx2 - 40, cy2 - 40), SH[n]); im.paste(ci2, (cx2, cy2)); d = ImageDraw.Draw(im)
            if n == 'lugia': face_win(im, 'A', lt)
            if n == 'umbreon': face_win(im, 'B', lt)
            d = ImageDraw.Draw(im)
            en(d, (W / 2, 960), s['game'], RL(30), MUTED)
            # big price line
            col = GREEN if s['reveal'] else CORAL
            if s['reveal']:
                pr = 1 if calm else ease((lt - .3) / 1.6)
                cur = s['old'] + (s['new'] - s['old']) * pr
                en(d, (300, 1010), money(s['old']), AN(96), MUTED, 'ma'); d.line((190, 1072, 410, 1062), fill=CORAL, width=6)
                arrow(d, 540, 1065)
                en(d, (790, 1000), money(cur), AN(128), GREEN, 'ma')
                gain = s['new'] - s['old']
                if pr > .98:
                    bx = (W / 2 - 270, 1160, W / 2 + 270, 1250); d.rounded_rectangle(bx, 46, fill=(220, 252, 231))
                    tri(d, W / 2 + 228, 1203, GREEN); en(d, (W / 2 - 25, 1174), f"+{money(gain)}   {gain / s['old'] * 100:.0f}%", AN(58), GREEN)
                if n == 'lugia':
                    ar(d, (W / 2, 1290), 'في شهر واحد', LZ(110), WHITE)
            else:
                en(d, (300, 1010), money(s['old']), AN(110), WHITE, 'ma'); arrow(d, 540, 1065)
                en(d, (800, 990), '$ ???', AN(140), CORAL, 'ma')
                ar(d, (W / 2, 1180), 'كم صار اليوم؟', LZ(104), WHITE)
            # chart
            box = (70, 1440, W - 70, 1800)
            prog = 1 if calm else ease((lt - .2) / max(1.2, dur * .7))
            ov, pl = chart(d, box, n, prog if s['reveal'] else 1, s['reveal'], col)
            if ov: im = Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'); d = ImageDraw.Draw(im)
            if len(pl) > 1: d.line(pl, fill=col, width=8, joint='curve'); d.ellipse((pl[-1][0] - 12, pl[-1][1] - 12, pl[-1][0] + 12, pl[-1][1] + 12), fill=col)
            if not s['reveal']:
                en(d, (W - 130, 1500), '?', AN(150), CORAL, 'ma')
            en(d, (110, 1460), '23 NOV', RL(26), MUTED, 'la'); en(d, (W - 110, 1460), '23 DEC', RL(26), MUTED, 'ra')
            # countdown
            ca, cb = cue['count']
            if ca <= t < cb:
                k = int(t - ca - .04); num = 3 - k
                if num >= 1:
                    fr = (t - ca - .04) - k; r = 170
                    cxm, cym = W / 2, 560
                    d.ellipse((cxm - r, cym - r, cxm + r, cym + r), fill=(255, 255, 255), outline=(214, 221, 230), width=16)
                    d.arc((cxm - r, cym - r, cxm + r, cym + r), -90, -90 + 360 * (1 - fr), fill=CYAN, width=16)
                    en(d, (cxm, cym - 120), str(num), AN(230), WHITE, 'ma')
                ar(d, (W / 2, 1310), 'اكتب رقمك بالتعليقات', LZ(84), CYAN)
            break
    # showroom card
    a, b = cue['show']
    if a <= t < b:
        p = ease((t - a) / .3)
        ar(d, (W / 2, 520), 'معرضنا في جدة', LZ(120), WHITE)
        ar(d, (W / 2, 700), 'أبحر الجنوبية، العليا سكوير', LZ(84), CYAN)
        en(d, (W / 2, 1000), 'HTR', AN(int(260 * (1 + .05 * math.sin(2 * math.pi * (t - a) / 1.0)))), WHITE)
        gx = int(((t * 600) % (W + 400)) - 200); d.line((gx, 1400, gx + 200, 1400), fill=CYAN, width=6)
    # CTA + end
    a = cue['C'][0]
    if t >= a:
        lt = t - a; d = ImageDraw.Draw(im)
        if t < 24.96 + offC - .1:
            q = ease(lt / .3)
            ar(d, (W / 2, 560), 'أرسله لخويك', LZ(int(150 * (.9 + .1 * q))), WHITE)
            ar(d, (W / 2, 770), 'اللي باع كروته القديمة', LZ(90), CYAN)
            for i, n in enumerate(['lugia', 'mickey', 'kaisa']):
                th = CI[n].resize((int(CI[n].width * .3), int(CI[n].height * .3)))
                im.paste(th, (int(W / 2 - 1.5 * th.width - 30 + i * (th.width + 30)), int(1050 + 14 * math.sin(2 * math.pi * (t + i * .3) / 1.4))))
            if SUBS: subs(ImageDraw.Draw(im), t)
            return im
        en(d, (W / 2, 330 + 30 * math.sin(2 * math.pi * t / 1.2)), 'HTR', AN(int(200 * (1 + .08 * math.sin(2 * math.pi * t / .6)))), WHITE)
        y = 620
        for ic, txt, tt in [('لايك', 'لايك', 24.96 + offC), ('احفظ', 'احفظه', 25.36 + offC), ('تابع', 'تابعنا', 26.04 + offC), ('رد', 'الجواب بأول تعليق', 26.96 + offC)]:
            if t >= tt - .1:
                q = ease((t - tt + .1) / .25); col = CYAN if txt.startswith('الجواب') else WHITE
                bx = (180, y, W - 180, y + 110); d.rounded_rectangle(bx, 55, outline=col, width=4, fill=(255, 255, 255))
                ar(d, (W / 2, y + 18), txt, LZ(int(64 * (.8 + .2 * q) * (1 + .06 * math.sin(2 * math.pi * (t * 1.5 + y / 300))))), col)
            y += 140
    if SUBS: subs(d, t)
    return im
CUTS = [26.96 + offC - .1, 3.10, 5.82, 9.25, 8.48 + offB, 10.80 + offB - .1, 12.72 + offB, 14.24 + offB, 15.28 + offB, 18.96 + offB, 26.26, 29.46, 32.54, 24.96 + offC - .1]
def frame(t):
    im = _frame(t)
    for c in CUTS:
        k = int(round((t - c) * FPS))
        if 0 <= k < 3: im = Image.blend(im, Image.new('RGB', (W, H), (15, 23, 42)), [.75, .4, .15][k])
    return im
EN = [(0.08, 3.0, 'Lugia… $500 a month ago.'), (3.1, 5.6, 'Today? $4,500!'), (5.82, 9.1, 'TCG news & prices with HTR'),
      (5.84 + offB, 10.72 + offB, 'Mickey Mouse D23 (Lorcana): up about $760.'), (10.8 + offB, 14.16 + offB, "Kai'Sa Signature (Riftbound): up about $700."),
      (14.24 + offB, 18.88 + offB, 'But: Umbreon from the same set as Lugia was $2,120.'), (18.96 + offB, 22.72 + offB, 'What is it today? Comment your number before the timer ends!'),
      (cue['show'][0], cue['show'][1], 'Visit our showroom: Abhur Al-Janubiyah, Al-Ulayya Square'),
      (22.8 + offC, 24.88 + offC, 'Send it to the friend who sold his old cards'), (24.96 + offC, 26.88 + offC, 'Like, save it, follow us…'), (26.96 + offC, 28.6 + offC, 'answer in the first comment.')]
def subs(d, t):
    for a, b, s in EN:
        if a <= t < b:
            f = RL(40); w = d.textlength(s, font=f)
            if w > W - 120:
                words = s.split(); mid = len(words) // 2; lines = [' '.join(words[:mid]), ' '.join(words[mid:])]
            else: lines = [s]
            y = 1830 - 56 * len(lines)
            for ln in lines:
                w = d.textlength(ln, font=f); d.rounded_rectangle((W / 2 - w / 2 - 18, y - 6, W / 2 + w / 2 + 18, y + 52), 12, fill=(15, 23, 42))
                en(d, (W / 2, y), ln, f, PURE); y += 58
            break
if __name__ == '__main__':
    if '--still' in sys.argv:
        for t in [float(x) for x in sys.argv[sys.argv.index('--still') + 1].split(',')]: frame(t).save(f'still_{t:05.2f}.jpg', quality=85)
        sys.exit()
    nf = int(TOTAL * FPS)
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-i', 'mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p',
                          '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
    for i in range(nf): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print('done', OUT)
