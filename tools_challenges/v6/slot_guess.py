"""slot_guess.py — HTR «خمّن السعر» as a SLOT MACHINE «HTR JACKPOT» (7 Dec 2026, content-maker) for Tue 8 Dec 18:30.
Same test rules (3 cards, English A/B/C, real 3-second countdown, NO answer in the video — answers in the first comment).
New look: bright candy arcade (mint / pink / sky backgrounds per round), chrome slot machine, the card in the top display
window, three reels that spin and land on the A/B/C prices, a lever pull + bulb chase on each 3-2-1, dark flash on round cuts.
Hook: shocking number slam «$3,000?» on frame 1. python3 slot_guess.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s); TXL = lambda s: F('font_readex.ttf', s)
WHITE = (255, 255, 255); INK = (28, 22, 48); PINK = (255, 79, 139); BLUE = (47, 107, 255); PURP = (122, 60, 255); MINT = (0, 170, 140)
CHROME = (214, 220, 232); RED = (232, 48, 72)
BGS = [(222, 250, 242), (255, 228, 238), (224, 236, 255), (236, 228, 255)]
REEL_COL = [BLUE, PINK, PURP]
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ebk(x, s=1.7): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill=WHITE, pad=8, stroke=0, sfill=None):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f, stroke_width=stroke); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill); return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def box(im, bg, r=18, px=22, py=6, a=245):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (a,)); bx.alpha_composite(im, (px, py)); return bx
def bg(col):
    yy, xx = np.mgrid[0:H, 0:W]
    dots = ((xx % 60 < 6) & (yy % 60 < 6)).astype(float)
    a = np.array(col)[None, None, :] * (1 - .06 * dots[..., None]) - (yy / H * 14)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
BG = [bg(c) for c in BGS]
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
# machine body (chrome, pink trim) — display window 700x640 at top, reels row below
MX0, MX1, MY0, MY1 = 70, 1010, 300, 1620
def machine(bulb_phase=0.0, bright=False):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((MX0 + 14, MY0 + 22, MX1 + 14, MY1 + 22), 60, fill=(0, 0, 0, 50))
    d.rounded_rectangle((MX0, MY0, MX1, MY1), 60, fill=PINK + (255,))
    d.rounded_rectangle((MX0 + 22, MY0 + 22, MX1 - 22, MY1 - 22), 46, fill=CHROME + (255,))
    d.rounded_rectangle((MX0 + 60, MY0 + 70, MX1 - 60, MY0 + 790), 30, fill=(250, 250, 255, 255), outline=INK + (255,), width=6)
    d.rounded_rectangle((MX0 + 60, 1140, MX1 - 60, 1450), 26, fill=INK + (255,))
    n = 22
    for k in range(n):   # bulb chase around the trim
        u = k / n; x = MX0 + 30 + u * (MX1 - MX0 - 60); on = ((k + int(bulb_phase * 10)) % 3 == 0) or bright
        for y in (MY0 + 10, MY1 - 10):
            d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(WHITE if on else (255, 170, 200)) + (255,))
    return im
MACH = [machine(p / 10) for p in range(10)]; MACH_ON = machine(0, True)
def lever(ang):
    im = Image.new('RGBA', (160, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((60, 260, 100, 520), 16, fill=CHROME + (255,), outline=INK + (255,), width=4)
    im2 = Image.new('RGBA', (160, 520), (0, 0, 0, 0)); d2 = ImageDraw.Draw(im2)
    d2.line((80, 280, 80, 70), fill=(150, 156, 170, 255), width=18); d2.ellipse((30, 10, 130, 110), fill=RED + (255,), outline=WHITE + (255,), width=6)
    im2 = im2.rotate(ang, resample=Image.BICUBIC, center=(80, 280)); im.alpha_composite(im2); return im
def card_img(path, h):
    im = Image.open(path).convert('RGB'); bb = Image.eval(im.convert('L'), lambda v: 255 if v < 245 else 0).getbbox()
    if bb: im = im.crop(bb)
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 18, fill=255); im.putalpha(m)
    sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((34, 40, im.width + 30, im.height + 34), 22, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(im, (30, 30)); return sh
Q = spec['rounds']; QS = spec['timing']['q']; END = spec['timing']['end']
CARDS = [card_img(r['img'], 600) for r in Q]
TXC = {}
def T(s, f, col=WHITE, stroke=0, sfill=None):
    k = (s, f, col, stroke)
    if k not in TXC: TXC[k] = timg(s, {'h1': AR(110), 'h2': AR(78), 'h3': AR(58), 'sub': TX(36), 'big': NUM(190), 'en': NUM(76), 'en2': NUM(50), 'tiny': TXL(28)}[f], col, 10, stroke, sfill)
    return TXC[k]
SRC = T(spec['source'], 'tiny', (70, 64, 96))
REEL_X = [240, 540, 840]; REEL_Y = 1295
def reel(val, letter, col, spin):
    """one reel window 260x290: letter tag on top, price strip; spin 0..1 = blur/scroll"""
    im = Image.new('RGBA', (270, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 269, 299), 20, fill=WHITE + (255,))
    d.rounded_rectangle((0, 0, 269, 70), 20, fill=col + (255,)); d.rectangle((0, 40, 269, 70), fill=col + (255,))
    L = T(letter, 'en2', WHITE); im.alpha_composite(L, ((270 - L.width) // 2, 4))
    if spin > 0:
        strip = Image.new('RGBA', (270, 230), (0, 0, 0, 0)); off = (spin * 900) % 115
        for k in range(-1, 3):
            P = T(['$7,777', '$1,000', '$250', '$4,500'][k % 4], 'en2', (120, 120, 140)); strip.alpha_composite(P, ((270 - P.width) // 2, int(k * 115 + off)))
        strip = strip.filter(ImageFilter.GaussianBlur(5)); im.alpha_composite(strip, (0, 70))
    else:
        P = T(val, 'en', INK); im.alpha_composite(P, ((270 - P.width) // 2, 70 + (230 - P.height) // 2))
    return im
CUTS = [(0.0, 1.0, .45), (0.95, 1.07, .40), (3.2, 1.0, .45)]
for q in QS:
    CUTS += [(q['in'], 1.0, .45), (q['in'] + 2.0, 1.08, .30), (q['opts'], 1.0, .45), (q['cd'], 1.04, .80), (q['cd'] + 1.5, 1.06, .85), (q['cd'] + 3.0, 1.0, .45)]
CUTS += [(END + 2.0 * k, (1.0, 1.08)[k % 2], (.45, .35)[k % 2]) for k in range(8)]
CUTS.sort()
DARKF = Image.new('RGBA', (W, H), (20, 14, 40, 230))
D = spec['dur']; NF = int(round(D * FPS))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(NF):
    t = i / FPS
    if t < QS[0]['in']:   # HOOK: number slam on frame 1, calm 1-3 s (slow push only), question at ~1.3 s
        fr = BG[3].copy(); fr.alpha_composite(MACH[0])
        for j in range(3): fr.alpha_composite(reel('', 'ABC'[j], REEL_COL[j], .35 + j * .2 + t * .12), (REEL_X[j] - 135, REEL_Y - 150))
        for j, c in enumerate(CARDS): paste(fr, c.filter(ImageFilter.GaussianBlur(14)), 290 + j * 250, 730, .42, 1, (-7, 0, 7)[j])
        paste(fr, T('JACKPOT?', 'en', PINK, 6, WHITE), 540, 220)
        paste(fr, box(T(spec['hook_num'], 'big', WHITE), RED, 30, 30, 0), 540, 650, 1 + .03 * math.sin(t * 4))
        if t >= 1.3: paste(fr, box(T(spec['hook1'], 'h2', WHITE), INK), 540, 880)
        if SUBS: paste(fr, box(T(spec['hook_en'], 'sub', WHITE), INK), 540, 1720)
        z = 1 + .025 * t / QS[0]['in']
    elif t < END:
        qi = max(j for j in range(3) if t >= QS[j]['in']); q = QS[qi]; r = Q[qi]; u = t - q['in']
        fr = BG[qi].copy()
        cd = t >= q['cd'] and t < q['cd'] + 3
        fr.alpha_composite(MACH_ON if cd and int((t - q['cd']) * 6) % 2 else MACH[int(t * 10) % 10])
        k = eo(u / .4); paste(fr, CARDS[qi], 540, 735 - 120 * (1 - k), .98 + .02 * k, k)
        paste(fr, box(T(f'ROUND {qi + 1}/3', 'en2', WHITE), PURP, 14, 18, 4), 250, 225, 1, min(1, u / .2))
        paste(fr, box(T(r['game'], 'h3', WHITE), MINT, 14, 18, 2), 830, 225, 1, min(1, u / .2))
        paste(fr, box(T(r['label'], 'sub', WHITE), INK, 14, 18, 4), 540, 1080, 1, min(1, max(0, (u - .3) / .2)))
        for j in range(3):
            stop = q['opts'] + j * .45; sp = 0 if t >= stop else (1 if t >= q['in'] + .2 else 0)
            if t < q['in'] + .2: continue
            bounce = 1 + .06 * math.sin(cl((t - stop) / .3) * math.pi) if 0 <= t - stop < .3 else 1
            paste(fr, reel(r['options'][j], 'ABC'[j], REEL_COL[j], (t - q['in']) if sp else 0), REEL_X[j], REEL_Y, bounce)
        if t >= q['cd']:
            uu = t - q['cd']
            if uu < 3:
                n = 3 - int(uu); kk = uu % 1
                ang = -40 * math.sin(cl(kk / .35) * math.pi)
                paste(fr, lever(ang), 1040, 900)
                paste(fr, T(str(n), 'big', PINK, 8, WHITE), 540, 1560, 1.0 + .35 * max(0, 1 - kk / .15))
            else:
                paste(fr, box(T('ثبّت جوابك!', 'h3', WHITE), RED), 540, 1560)
        else:
            paste(fr, lever(0), 1040, 900)
        fr.alpha_composite(SRC, ((W - SRC.width) // 2, H - 70))
        if SUBS and r.get('en'): paste(fr, box(T(r['en'], 'sub', WHITE), INK), 540, 1760)
        z = 1 + .03 * min(1, u / 5) + (.04 if cd and (t - q['cd']) % 1 < .12 else 0)
    else:
        u = t - END; fr = BG[(3, 0)[int(u / 2.0) % 2]].copy(); fr.alpha_composite(MACH_ON if int(u * 4) % 2 else MACH[0])
        paste(fr, T('JACKPOT?', 'en', PINK, 6, WHITE), 540, 220)
        for j, (s, col, y, d0) in enumerate(spec['end_lines']):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(s, 'h3', WHITE), tuple(col)), 540, y + 20 * (1 - kk), 1, kk)
        for j in range(3): paste(fr, reel('?', 'ABC'[j], REEL_COL[j], u + j * .3), REEL_X[j], REEL_Y)
        paste(fr, lever(-40 * abs(math.sin(u * 2.4))), 1040, 900)
        if SUBS: paste(fr, box(T(spec['end_en'], 'sub', WHITE), INK), 540, 1760)
        z = 1 + .02 * min(1, u / 6) + .012 * math.sin(u * 3.1)
    rz, rf = 1.0, .45
    for (ct, cz, cf) in CUTS:
        if ct <= t: rz, rf = cz, cf
    z *= rz
    if z > 1.001:
        cw, ch = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) * rf, (W - cw) / 2 + cw, (H - ch) * rf + ch))
    for fl in [q['in'] for q in QS] + [END] + [END + 2.0 * k for k in range(1, 8)]:
        if 0 <= t - fl < .2: fr.alpha_composite(DARKF)
    fr.alpha_composite(PILL, (40, 30))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
