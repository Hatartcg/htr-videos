"""auction_guess.py — HTR «خمّن السعر» as an AUCTION HOUSE «مزاد HTR» (3 Dec 2026, content-maker). Same test rules (3 cards,
English A/B/C, real 3-second countdown, NO answer in the video — answers in the first comment), new look: burgundy velvet
curtains, spotlight on a card easel «LOT 01/03», three bidder paddles A/B/C carrying the prices, a gavel ticking «GOING
ONCE / TWICE / …» on the countdown, hard reframes on lots and ticks. python3 auction_guess.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s); TXL = lambda s: F('font_readex.ttf', s)
WINE = (92, 16, 34); CREAM = (246, 238, 228); TEAL = (0, 150, 140); WHITE = (255, 255, 255); INK = (30, 20, 24); SILVER = (205, 210, 220); CORAL = (236, 84, 84)
PAD_COL = [(40, 110, 220), (0, 150, 140), (200, 50, 90)]
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def eio(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def ebk(x, s=1.7): x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill=WHITE, pad=8):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill); return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def box(im, bg, r=18, px=22, py=6, a=240):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (a,)); bx.alpha_composite(im, (px, py)); return bx
# ---------- stage: velvet curtains + spotlight + wooden floor ----------
yy, xx = np.mgrid[0:H, 0:W]
fold = (np.sin(xx / 34.0) * .5 + .5) ** 1.5
cur = np.array(WINE)[None, None, :] * (0.55 + 0.6 * fold)[..., None]
spot = np.exp(-(((xx - W / 2) / 330) ** 2 + ((yy - 760) / 620) ** 2))
cur = cur * (1 - .55 * spot[..., None]) + np.array([250, 226, 214])[None, None, :] * (.55 * spot[..., None])
floor = yy > 1380
wood = np.array([96, 58, 40])[None, None, :] + (np.sin(xx / 6 + yy / 40) * 8)[..., None]
cur = np.where(floor[..., None], wood * (1 + .4 * spot[..., None]), cur)
STAGE = Image.fromarray(np.clip(cur, 0, 255).astype(np.uint8)).convert('RGBA')
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
def card_img(path, h):
    im = Image.open(path).convert('RGB'); bb = Image.eval(im.convert('L'), lambda v: 255 if v < 245 else 0).getbbox()
    if bb: im = im.crop(bb)
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 20, fill=255); im.putalpha(m)
    fr = Image.new('RGBA', (im.width + 44, im.height + 44), (0, 0, 0, 0)); d = ImageDraw.Draw(fr)
    d.rounded_rectangle((0, 0, fr.width - 1, fr.height - 1), 26, fill=SILVER + (255,)); d.rounded_rectangle((8, 8, fr.width - 9, fr.height - 9), 22, fill=(60, 60, 70, 255))
    fr.alpha_composite(im, (22, 22)); sh = Image.new('RGBA', (fr.width + 80, fr.height + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((50, 60, fr.width + 40, fr.height + 50), 30, fill=(0, 0, 0, 130)); sh = sh.filter(ImageFilter.GaussianBlur(18)); sh.alpha_composite(fr, (40, 40)); return sh
def easel():
    im = Image.new('RGBA', (560, 700), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (70, 44, 30, 255)
    d.line((280, 0, 60, 700), fill=c, width=26); d.line((280, 0, 500, 700), fill=c, width=26); d.line((280, 40, 280, 700), fill=(58, 36, 24, 255), width=20); return im
EASEL = easel()
def paddle(letter, price, col):
    im = Image.new('RGBA', (300, 470), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((132, 250, 168, 470), 14, fill=(120, 80, 52, 255))
    d.ellipse((10, 0, 290, 280), fill=col + (255,), outline=WHITE + (255,), width=10)
    L = timg(letter, NUM(110), WHITE); im.alpha_composite(L, ((300 - L.width) // 2, 20))
    P = timg(price, NUM(58), WHITE); im.alpha_composite(P, ((300 - P.width) // 2, 168)); return im
def gavel(rot):
    im = Image.new('RGBA', (340, 340), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((150, 120, 180, 330), 12, fill=(110, 70, 44, 255)); d.rounded_rectangle((60, 60, 270, 140), 30, fill=(140, 90, 56, 255))
    d.rectangle((90, 60, 110, 140), fill=SILVER + (255,)); d.rectangle((220, 60, 240, 140), fill=SILVER + (255,))
    return im.rotate(rot, resample=Image.BICUBIC, center=(165, 320))
Q = spec['rounds']; TM = spec['timing']; QS = TM['q']; END = TM['end']
CARDS = [card_img(r['img'], 560) for r in Q]
PADS = [[paddle(L, v, PAD_COL[j]) for j, (L, v) in enumerate(zip('ABC', r['options']))] for r in Q]
TXC = {}
def T(s, f, col=WHITE):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, {'h1': AR(104), 'h2': AR(76), 'h3': AR(58), 'sub': TX(36), 'en': NUM(64), 'en2': NUM(44), 'tiny': TXL(28)}[f], col, 10)
    return TXC[k]
SRC = T(spec['source'], 'tiny', (240, 220, 220))
PAD_X = [210, 540, 870]; PAD_Y = 1560
PUNCH = []
for q in QS:
    PUNCH += [(q['cd'] - 1.0, 1.02, .5), (q['in'], 1.0, .45), (q['in'] + 1.0, 1.05, .32), (q['opts'], 1.0, .6), (q['opts'] + 1.4, 1.04, .7), (q['cd'], 1.0, .55), (q['cd'] + 1, 1.05, .45), (q['cd'] + 2, 1.1, .4)]
PUNCH += [(END, 1.0, .45)] + [(END + 1.3 + k * 1.3, (1.05, 1.0, 1.06, 1.02, 1.07, 1.0)[k % 6], (.45, .5, .4, .5, .45, .5)[k % 6]) for k in range(8)]
PUNCH += [(1.6, 1.0, .45)]
PUNCH.sort()
D = spec['dur']; NF = int(round(D * FPS))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(NF):
    t = i / FPS; fr = STAGE.copy()
    if t < QS[0]['in']:   # HOOK: calm stage, title, 3 covered lots
        paste(fr, T('AUCTION', 'en', SILVER), 540, 270); paste(fr, T('مزاد HTR', 'h3', SILVER), 540, 350)
        sp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sx = 200 + (t / QS[0]['in']) * 680
        ImageDraw.Draw(sp).ellipse((sx - 260, 760, sx + 260, 1280), fill=(255, 240, 230, 120)); fr.alpha_composite(sp.filter(ImageFilter.GaussianBlur(40)))
        if t >= 0.4: paste(fr, T(spec['hook1'], 'h2', WHITE), 540, 440)
        if t >= 2.3: paste(fr, box(T(spec['hook2'], 'h1', WHITE), CORAL), 540, 580)
        for j, c in enumerate(CARDS): paste(fr, c.filter(ImageFilter.GaussianBlur(10)), 230 + j * 310, 1020, .5, 1, (-6, 0, 6)[j])
        if t >= 1.6: paste(fr, T('LOT 01 · 02 · 03', 'en2', SILVER), 540, 1330)
        if SUBS: paste(fr, box(T('Can you spot the real price?', 'sub', WHITE), INK), 540, 1840)
        z, fy = 1 + .02 * t / QS[0]['in'], .45
    elif t < END:
        qi = max(j for j in range(3) if t >= QS[j]['in']); q = QS[qi]; r = Q[qi]; u = t - q['in']
        paste(fr, EASEL, 540, 1100)
        k = eo(u / .35); paste(fr, CARDS[qi], 540 + 300 * (1 - k), 760, .96 + .04 * k, k, 4 * (1 - k))
        paste(fr, box(T(f'LOT 0{qi + 1}/03', 'en2', WHITE), WINE, 14, 18, 4), 200, 260, 1, min(1, u / .2))
        paste(fr, T(r['game'], 'h3', WHITE), 860, 270, 1, min(1, u / .2))
        paste(fr, box(T(r['label'], 'sub', WHITE), INK, 14, 18, 4), 540, 1150, 1, min(1, max(0, (u - .3) / .2)))
        for j in range(3):
            kk = eo((t - q['opts'] - j * .18) / .35)
            if kk <= 0: continue
            lift = 0
            if t >= q['cd'] and t < q['cd'] + 3: lift = 18 * math.sin((t - q['cd']) * 9 + j * 2)
            paste(fr, PADS[qi][j], PAD_X[j], PAD_Y + 300 * (1 - kk) + lift, 1, kk, (-6, 0, 6)[j] * (1 - kk))
        if t >= q['cd']:
            uu = t - q['cd']
            if uu < 3:
                n = 3 - int(uu); kk = uu % 1
                paste(fr, gavel(-35 + 45 * eo(kk / .12) if kk < .12 else 10 - 45 * eo((kk - .12) / .5)), 880, 1180, 1)
                paste(fr, box(T(['GOING ONCE', 'GOING TWICE', 'LAST CALL'][int(uu)], 'en2', WHITE), CORAL, 14, 18, 4), 300, 1180)
                paste(fr, T(str(n), 'en', WHITE), 880, 1000, 1.6 + .3 * max(0, 1 - kk / .15))
            else:
                paste(fr, box(T('ثبّت جوابك!', 'h3', WHITE), CORAL), 540, 1180)
        fr.alpha_composite(SRC, ((W - SRC.width) // 2, H - 70))
        if SUBS and r.get('en'): paste(fr, box(T(r['en'], 'sub', WHITE), INK), 540, 1860)
        z, fy = 1 + .03 * min(1, u / 5), .45
    else:
        u = t - END
        paste(fr, T('SOLD?', 'en', SILVER), 540, 300)
        for j, (s, col, y, d0) in enumerate(spec['end_lines']):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(s, 'h3', WHITE), tuple(col)), 540, y + 20 * (1 - kk), 1, kk)
        kn = (u % 1.3) / 1.3; paste(fr, gavel(-30 + 40 * eo(kn / .1) if kn < .1 else 10 - 40 * eo((kn - .1) / .6)), 540, 1300, 1.6)
        if SUBS: paste(fr, box(T(spec['end_en'], 'sub', WHITE), INK), 540, 1860)
        z, fy = 1 + .02 * min(1, u / 6), .45
    pz, pfy = 1.0, fy
    for (pt, zz, ff) in PUNCH:
        if pt <= t: pz, pfy = zz, ff
    if t < QS[0]['in']: pz, pfy = 1.0, .45
    z *= pz
    if z > 1.001:
        cw, ch = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) * pfy, (W - cw) / 2 + cw, (H - ch) * pfy + ch))
    for fl in [QS[0]['in']] + [END + 1.3 + k * 1.3 for k in range(8)]:
        if 0 <= t - fl < 2 / FPS: fr.alpha_composite(Image.new('RGBA', (W, H), (255, 236, 228, 170)))
    fr.alpha_composite(PILL, (40, 30))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
