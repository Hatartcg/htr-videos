"""heist_guess.py — «كم سرقوا؟» news-challenge (guess, A/B/C) in a NIGHT CCTV look (news-script, 30 Dec 2026, for Tue 5 Jan 2027 20:30).
Story: Vancouver Pokémon card shop break-in, Dec 25 2026 ~03:30 (VPD advisory Dec 29 + CTV/CP24 Dec 29). NO answer in the video
(answer in the first comment). Dark slate CCTV frame, REC dot, timestamp, scanlines, flicker on the power cut, hard punch-ins.
python3 heist_guess.py t0 t1 out.mp4   (renders frames t0..t1 seconds; run two halves in parallel and concat)"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/w/'; R = ImageFont.Layout.RAQM
REPO = '/home/claude/htr-videos/'
T0, T1, OUT = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
TM = json.load(open('/home/claude/heist/timing.json'))      # video-second cue points written by audio step
DUR = TM['dur']
@lru_cache(None)
def font(k, s): return ImageFont.truetype(FD + {'ar': 'lalezar.ttf', 'num': 'anton.ttf', 'tx': 'plex.ttf'}[k], s, layout_engine=R)
isar = lambda s: any('\u0600' <= c <= '\u06ff' for c in s)
@lru_cache(None)
def T(s, k, size, fill=(255, 255, 255)):
    kw = {'direction': 'rtl'} if isar(s) else {}
    f = font(k, size); b = ImageDraw.Draw(Image.new('L', (8, 8))).textbbox((0, 0), s, font=f, **kw)
    im = Image.new('RGBA', (b[2] - b[0] + 16, b[3] - b[1] + 16), fill + (0,)); ImageDraw.Draw(im).text((8 - b[0], 8 - b[1]), s, font=f, fill=fill + (255,), **kw); return im
def pill(im, bg, px=30, py=14, r=None, border=None, bw=6):
    b = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); ImageDraw.Draw(b).rounded_rectangle((0, 0, b.width - 1, b.height - 1), r if r is not None else b.height // 2, fill=bg + (255,), outline=border, width=bw if border else 0)
    b.alpha_composite(im, (px, py)); return b
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= .01 or s <= .01: return
    if abs(s - 1) > 1e-3: im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    x, y = round(cx - im.width / 2), round(cy - im.height / 2)
    l, t = max(0, -x), max(0, -y); r_, b_ = min(im.width, base.width - x), min(im.height, base.height - y)
    if r_ <= l or b_ <= t: return
    if l or t or r_ < im.width or b_ < im.height: im = im.crop((l, t, r_, b_)); x, y = x + l, y + t
    base.alpha_composite(im, (x, y))
cl = lambda x: min(max(x, 0), 1); eo = lambda x: 1 - (1 - cl(x)) ** 3
def ebk(x, s=1.6): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
WH = (255, 255, 255); RED = (239, 68, 68); INK = (14, 18, 32); SLATE = (72, 76, 84); MUTE = (222, 226, 236); TEAL = (20, 184, 166); BLU = (59, 130, 246); VIO = (168, 85, 247); MINT = (120, 230, 200)
OPT = [('A', '$30,000', BLU), ('B', '$300,000', TEAL), ('C', '$3,000,000', VIO)]
# ---------- static layers ----------
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - .55 * np.clip(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2, 0, 1)
BGA = np.clip(np.array(SLATE)[None, None, :] * vig[..., None] + (np.sin(yy / 2.2) > .6)[..., None] * 6, 0, 255).astype(np.uint8)
BG = Image.fromarray(BGA).convert('RGBA')
LOGO = Image.open(REPO + 'brand/brand_htr_logo_sig.png').convert('RGBA'); LOGO = LOGO.resize((300, round(LOGO.height * 300 / LOGO.width)), Image.LANCZOS)
LOGOP = pill(LOGO, WH, 28, 16, 26)
def bracket(d, a=255):
    c = WH + (a,); L = 90; m = 54
    for x0, y0, sx, sy in ((m, m + 130, 1, 1), (W - m, m + 130, -1, 1), (m, H - m - 40, 1, -1), (W - m, H - m - 40, -1, -1)):
        d.line((x0, y0, x0 + sx * L, y0), fill=c, width=7); d.line((x0, y0, x0, y0 + sy * L), fill=c, width=7)
BAND = Image.new('RGBA', (W, 180), (255, 255, 255, 0)); BAND.putalpha(Image.fromarray((np.sin(np.linspace(0, np.pi, 180))[:, None] * np.ones((1, W)) * 22).astype(np.uint8)))
def hud(base, t):
    base.alpha_composite(BAND, (0, int((t * 520) % (H + 180)) - 180)); d = ImageDraw.Draw(base); bracket(d, 200)
    if int(t * 2) % 2 == 0: d.ellipse((92, 108, 132, 148), fill=RED + (255,))
    paste(base, T('REC', 'num', 46), 190, 128)
    sec = 30 * 60 + 0 + t * 1.0
    ts = '25.12.2026  03:%02d:%02d' % (int(sec // 60) % 60, int(sec % 60))
    paste(base, T(ts, 'num', 40, (230, 236, 250)), W - 300, 128)
    paste(base, T('CAM 02', 'num', 36, MUTE), W - 160, H - 120)
# ---------- drawn props ----------
@lru_cache(None)
def shopfront():
    im = Image.new('RGBA', (820, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((40, 120, 780, 690), fill=(44, 54, 84, 255)); d.rectangle((0, 60, 820, 170), fill=(60, 72, 108, 255))
    d.rectangle((0, 60, 820, 72), fill=RED + (255,)); s = T('TCG CARD SHOP', 'num', 70, WH); im.alpha_composite(s, ((820 - s.width) // 2, 80))
    d.rectangle((90, 230, 420, 560), fill=(18, 24, 40, 255), outline=(120, 140, 180, 255), width=8)
    for i in range(5):
        for j in range(4): d.rounded_rectangle((112 + i * 61, 252 + j * 76, 160 + i * 61, 316 + j * 76), 6, fill=[(239, 68, 68), (59, 130, 246), (20, 184, 166), (168, 85, 247)][(i + j) % 4] + (230,))
    d.rectangle((480, 230, 730, 690), fill=(30, 38, 62, 255), outline=(120, 140, 180, 255), width=8); d.ellipse((690, 450, 712, 472), fill=(200, 210, 230, 255))
    return im
@lru_cache(None)
def frontdoor():
    im = Image.new('RGBA', (560, 820), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((40, 40, 520, 800), fill=(36, 46, 74, 255), outline=(150, 165, 200, 255), width=12)
    d.rectangle((110, 110, 450, 430), fill=(18, 24, 40, 255), outline=(150, 165, 200, 255), width=8); d.ellipse((430, 470, 470, 510), fill=(210, 215, 230, 255))
    s = T('FRONT', 'num', 54, MUTE); im.alpha_composite(s, ((560 - s.width) // 2, 640)); return im
@lru_cache(None)
def bay(k):                              # rear bay door, k = 0 closed .. 1 open (rolled up)
    im = Image.new('RGBA', (820, 860), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 820, 860), fill=(40, 48, 72, 255)); d.rectangle((60, 90, 760, 860), fill=(8, 10, 18, 255))
    h = int(770 * (1 - k)); top = 90
    for i in range(0, h, 44): d.rectangle((60, top + i, 760, top + min(h, i + 40)), fill=(120, 132, 160, 255))
    d.rectangle((60, top, 760, top + 26), fill=(80, 90, 120, 255)); s = T('REAR · BAY 1', 'num', 50, WH); im.alpha_composite(s, ((820 - s.width) // 2, 22)); return im
@lru_cache(None)
def tub(seed):
    im = Image.new('RGBA', (430, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im); rng = np.random.default_rng(seed)
    for i in range(9):
        x = 40 + i * 40 + rng.integers(-8, 8); c = [(239, 68, 68), (59, 130, 246), (20, 184, 166), (168, 85, 247), (240, 240, 250)][i % 5]
        d.rounded_rectangle((x, 20 + rng.integers(0, 40), x + 70, 170), 8, fill=c + (255,), outline=(255, 255, 255, 255), width=3)
    d.polygon([(10, 110), (420, 110), (395, 320), (35, 320)], fill=(170, 190, 215, 235)); d.rectangle((0, 96, 430, 124), fill=(200, 215, 235, 255)); return im
def bolt(sz):
    im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im); k = sz / 100
    d.polygon([(55 * k, 0), (15 * k, 58 * k), (45 * k, 58 * k), (35 * k, 100 * k), (85 * k, 38 * k), (55 * k, 38 * k), (70 * k, 0)], fill=RED + (255,)); return im
BOLT = bolt(220)
def xmark(sz, w=34):
    im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.line((20, 20, sz - 20, sz - 20), fill=RED + (255,), width=w); d.line((sz - 20, 20, 20, sz - 20), fill=RED + (255,), width=w); return im
XM = xmark(420)
def stamp(txt, col, rot=-10, size=120):
    s = T(txt, 'ar', size, col); b = Image.new('RGBA', (s.width + 60, s.height + 30), (0, 0, 0, 0)); ImageDraw.Draw(b).rounded_rectangle((0, 0, b.width - 1, b.height - 1), 20, outline=col + (255,), width=10); b.alpha_composite(s, (30, 15)); return b.rotate(rot, resample=Image.BICUBIC, expand=True)
@lru_cache(None)
def optpill(i, big=False, dim=False):
    L, P, C = OPT[i]; col = tuple(int(v * .45 + 30) for v in C) if dim else C
    l = pill(T(L, 'num', 70 if big else 54, col), WH, 22, 6, 18)
    row = Image.new('RGBA', (l.width + 24 + T(P, 'num', 92 if big else 70).width, max(l.height, T(P, 'num', 92 if big else 70).height)), (0, 0, 0, 0))
    p = T(P, 'num', 92 if big else 70); row.alpha_composite(p, (0, (row.height - p.height) // 2)); row.alpha_composite(l, (p.width + 24, (row.height - l.height) // 2))
    return pill(row, col, 40, 16, 34)
def options(base, y0, t, hi=None, gap=170, big=False, start=None):
    for i in range(3):
        k = 1 if start is None else eo((t - start - i * .12) / .3)
        s = (1.08 if hi == i else 1.0) * (.6 + .4 * ebk(k)); dim = hi is not None and hi != i
        paste(base, optpill(i, big, dim), W / 2, y0 + i * gap, s, cl(k * 1.3))
# ---------- scenes ----------
def cue(n): return TM[n]
def frame(t):
    CUR[0] = t; f = BG.copy(); z = 1.0; flick = 0
    C = TM
    if t < C['l2']:                                   # HOOK: question + options from frame 1, power cut flicker
        cut = C['hook_cut']; zz = 1 + .01 * t if t < cut else 1.06 + .02 * (t - cut)
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        paste(lay, T('كم سرقوا؟', 'ar', 230, WH), W / 2, 450)
        if not (C['power'] <= t < C['power'] + 2.6): paste(lay, pill(T('ليلة الكريسماس · فانكوفر', 'tx', 52, WH), RED, 34, 10), W / 2, 630)
        paste(lay, shopfront(), W / 2, 960, .72 if t < cut else .8)
        options(lay, 1300, t, gap=150)
        if C['power'] <= t < C['power'] + 2.6:
            k = (t - C['power']); paste(lay, BOLT, W - 150, 640, .6, eo(k / .4))
            paste(lay, pill(T('قطعوا الكهرباء', 'ar', 74, WH), (20, 24, 36), 30, 8, 20, border=RED), W / 2, 640, 1, eo(k / .4))
        if t > C['ask']: paste(lay, pill(T('اكتب حرفك بالتعليقات', 'tx', 44, INK), MINT, 28, 8), W / 2, 1745, eo((t - C['ask']) / .3))
        f.alpha_composite(zoom(lay, zz, 0, -20))
    elif t < C['l3']:                                 # 4 days earlier: front door attempt failed
        lt = t - C['l2']; lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        paste(lay, pill(T('٢١ ديسمبر', 'ar', 96, WH), BLU, 40, 10), W / 2, 330, ebk(lt / .3))
        paste(lay, T('قبلها بـ٤ أيام بس', 'ar', 120, WH), W / 2, 500)
        paste(lay, frontdoor(), W / 2, 1120, .95)
        if t > C['fail']: k = (t - C['fail']); paste(lay, XM, W / 2, 1100, ebk(k / .25)); paste(lay, stamp('فشلوا', RED), W / 2, 1640, ebk(k / .3))
        elif t > C['door']: paste(lay, T('حاولوا يكسرون الباب الأمامي', 'ar', 70, MUTE), W / 2, 1640, eo((t - C['door']) / .3))
        f.alpha_composite(zoom(lay, 1.06 + .025 * lt, math.sin(lt * 9) * 6 if C['fail'] < t < C['fail'] + .4 else 0, 0))
    elif t < C['l4']:                                 # 3:30 am, rear bay door forced
        lt = t - C['l3']; lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if t < C['bay']:
            paste(lay, T('3:30', 'num', 420, WH), W / 2, 820, ebk(lt / .3)); paste(lay, T('الفجر · ٢٥ ديسمبر', 'ar', 110, RED), W / 2, 1160)
            paste(lay, T('رجعوا…', 'ar', 130, WH), W / 2, 1420, eo((lt - .9) / .3))
            f.alpha_composite(zoom(lay, 1 + .05 * lt, 0, 0))
        else:
            k = (t - C['bay']) / 1.6; paste(lay, T('فتحوا الباب الخلفي بالقوة', 'ar', 82, WH), W / 2, 380)
            paste(lay, bay(round(cl(k) * 20) / 20), W / 2, 1100)
            f.alpha_composite(zoom(lay, 1.04 + .06 * cl(k), math.sin(t * 40) * 5 * (k < .5), 0))
    elif t < C['l5']:                                 # tubs full of cards + police quote
        lt = t - C['l4']; lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        paste(lay, T('صناديق مليانة كروت بوكيمون', 'ar', 74, WH), W / 2, 400)
        for i in range(3):
            k = eo((lt - i * .25) / .35); paste(lay, tub(i), 300 + i * 240 + (1 - k) * 300, 800 + (i % 2) * 120, .85 * k + .01, k)
        if t > C['police']:
            k = t - C['police']; q = pill(T('«شكلها مو سرقة عادية»', 'ar', 84, INK), WH, 44, 18, 30)
            paste(lay, q, W / 2, 1380, ebk(k / .3)); paste(lay, T('— شرطة فانكوفر', 'tx', 54, MUTE), W / 2, 1530, eo((k - .2) / .3))
        f.alpha_composite(zoom(lay, 1.0 + .03 * lt if t < C['police'] else 1.06 + .02 * (t - C['police']), 0, 0 if t < C['police'] else -30))
    elif t < C['l6']:                                 # options, one by one
        lt = t - C['l5']; lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); hi = 0 if t < C['ob'] else (1 if t < C['oc'] else 2)
        paste(lay, T('كم قيمة اللي راح؟', 'ar', 112, WH), W / 2, 420)
        options(lay, 780, t, hi=hi, gap=260, big=True)
        f.alpha_composite(zoom(lay, 1.0 + .02 * lt + (.04 if hi == 1 else 0) + (.08 if hi == 2 else 0), 0, 0))
    elif t < C['room']:                               # CTA + 3 s countdown, no answer
        lt = t - C['l6']; lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        n = 3 - int(min(lt, 2.99)); ring = Image.new('RGBA', (420, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(ring)
        d.ellipse((10, 10, 410, 410), outline=(60, 70, 100, 255), width=26); d.arc((10, 10, 410, 410), -90, -90 + 360 * (1 - (lt % 1)), fill=RED + (255,), width=26)
        nn = T(str(n), 'num', 250, WH); ring.alpha_composite(nn, ((420 - nn.width) // 2, (420 - nn.height) // 2))
        if lt < 3: paste(lay, ring, W / 2, 640, 1 + .08 * (1 - (lt % 1)) ** 4)
        else: paste(lay, T('?', 'num', 380, RED), W / 2, 640, ebk((lt - 3) / .3))
        paste(lay, pill(T('اكتب A أو B أو C', 'ar', 100, WH), RED, 44, 14), W / 2, 1060)
        paste(lay, T('الجواب بأول تعليق', 'ar', 96, MINT), W / 2, 1240)
        if t > C['share']: paste(lay, pill(T('أرسلها لخويك اللي يخلي كروته بالمحل', 'tx', 46, INK), WH, 30, 12), W / 2, 1480, ebk((t - C['share']) / .3))
        if t > C['save']: paste(lay, pill(T('احفظها وتابعنا', 'ar', 84, WH), TEAL, 40, 12), W / 2, 1660, ebk((t - C['save']) / .3))
        f.alpha_composite(zoom(lay, 1.0 + .015 * lt, 0, 0))
    else:                                             # showroom
        lt = t - C['room']; lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        paste(lay, LOGOP, W / 2, 560, ebk(lt / .35)); paste(lay, T('زورونا', 'ar', 190, WH), W / 2, 850, ebk((lt - .1) / .3))
        paste(lay, T('معرضنا · أبحر الجنوبية · العُليا سكوير', 'ar', 62, WH), W / 2, 1060, eo((lt - .4) / .3))
        paste(lay, pill(T('htrtcg.com', 'num', 96, WH), RED, 44, 14), W / 2, 1260, ebk((lt - .7) / .3))
        f.alpha_composite(zoom(lay, 1.0 + .03 * lt, 0, 0))
    hud(f, t)
    if flick: f = Image.blend(f, Image.new('RGBA', (W, H), (0, 0, 0, 255)), flick)
    return f.convert('RGB')
STEPS = [0.93, 4.6, 8.25, 9.4, 12.5, 14.6, 16.9, 17.7, 18.5, 19.3, 20.0, 20.8, 22.6, 23.57, 24.6, 25.57, 26.5, 28.33, 29.65, 31.0, 32.4, 33.4, 35.3, 36.2, 37.0, 37.6]
BOUNDS = ['l2', 'l3', 'bay', 'l4', 'l5', 'l6', 'room']
CUR = [0.0]
def zoom(lay, z, dx, dy):
    t = CUR[0]; s0 = max([0] + [TM[b] for b in BOUNDS if TM[b] <= t]); k = sum(1 for c in STEPS if s0 < c <= t)
    if k % 2: z *= 1.13; dy += 30
    if abs(z - 1) < 1e-3 and not dx and not dy: return lay
    s = lay.resize((round(W * z), round(H * z)), Image.BICUBIC); o = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    o.alpha_composite(s.crop((round((s.width - W) / 2 - dx), round((s.height - H) / 2 - dy), round((s.width - W) / 2 - dx) + W, round((s.height - H) / 2 - dy) + H))); return o
if __name__ == '__main__':
    if OUT.endswith('.png'):
        frame(T0).save(OUT); sys.exit()
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    i0, i1 = round(T0 * FPS), round(min(T1, DUR) * FPS)
    for i in range(i0, i1): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
