"""rocket_sealed.py — weekly sealed-boxes video as a ROCKET LAUNCH «HTR LAUNCH» (10 Dec 2026, content-maker) for Sat 12 Dec 20:30.
Each sealed box rides a rocket from the launch pad ($144 = 36 packs × $3.99 at release) up an altitude ruler marked in dollars
to today's TCGplayer price; flame trail, clouds sliding past, a mission panel (year · THEN · NOW · ×N). The 3rd box launches
into the clouds and its altitude is hidden behind «???» + a real 3-second countdown — answer NOT in the video (first comment).
Hook: «لو اشتريتها بـ $144…؟» on frame 1 with the three boxes on the pad. python3 rocket_sealed.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s); TXL = lambda s: F('font_readex.ttf', s)
WHITE = (255, 255, 255); NAVY = (26, 22, 70); CORAL = (255, 92, 92); VIOLET = (110, 70, 200); TEAL = (0, 160, 150); FLAME = (255, 120, 40)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def timg(s, f, fill=WHITE, pad=8, stroke=0, sfill=None):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f, stroke_width=stroke); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill); return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def box(im, bg, r=16, px=22, py=6, a=245):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (a,)); bx.alpha_composite(im, (px, py)); return bx
TXC = {}
def T(s, f, col=WHITE, stroke=0, sfill=None):
    k = (s, f, col, stroke, sfill)
    if k not in TXC: TXC[k] = timg(s, {'h1': AR(96), 'h2': AR(70), 'h3': AR(54), 'h4': AR(44), 'sub': TX(32), 'big': NUM(170), 'en': NUM(60), 'en2': NUM(42), 'tick': NUM(30), 'tiny': TXL(26)}[f], col, 10, stroke, sfill)
    return TXC[k]
# sky: mid-tone dusk gradient (coral → violet), scrolls with altitude
SKYH = 6000
def sky_strip():
    y = np.linspace(0, 1, SKYH)[:, None]
    top = np.array([118, 104, 214.]); mid = np.array([236, 140, 160.]); bot = np.array([250, 190, 160.])
    c = np.where(y < .5, top + (mid - top) * (y / .5), mid + (bot - mid) * ((y - .5) / .5))
    a = np.repeat(c[:, None, :], W, axis=1)
    rng = np.random.default_rng(5)
    for _ in range(260):     # stars high up
        sy, sx = rng.integers(0, SKYH // 2), rng.integers(0, W); a[sy:sy + 3, sx:sx + 3] = 255
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    for _ in range(26):      # clouds
        cy, cx = rng.integers(600, SKYH - 300), rng.integers(-100, W); r = rng.integers(60, 120)
        for k in range(5): d.ellipse((cx + k * r * .7 - r, cy - r * (0.6 + .4 * (k % 2)), cx + k * r * .7 + r, cy + r * .6), fill=(255, 255, 255, 170))
    return im
SKY = sky_strip()
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
def prod(path, w, blur=0):
    im = Image.open(path).convert('RGB'); bb = Image.eval(im.convert('L'), lambda v: 255 if v < 245 else 0).getbbox()
    if bb: im = im.crop(bb)
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    return im.convert('RGBA')
def rocket(prod_im, flame_k, t):
    w = 420; im = Image.new('RGBA', (w + 160, 1150), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx = (w + 160) // 2
    ph = prod_im.height; y0 = 60
    d.polygon([(cx - w // 2, y0 + 40), (cx, y0 - 50), (cx + w // 2, y0 + 40)], fill=CORAL + (255,))              # nose
    d.rounded_rectangle((cx - w // 2 - 6, y0 + 34, cx + w // 2 + 6, y0 + 52 + ph + 30), 24, fill=(245, 245, 250, 255), outline=NAVY + (255,), width=6)
    im.alpha_composite(prod_im, (cx - prod_im.width // 2, y0 + 50))
    yb = y0 + 52 + ph + 30
    d.polygon([(cx - w // 2 - 6, yb - 140), (cx - w // 2 - 80, yb + 40), (cx - w // 2 - 6, yb)], fill=VIOLET + (255,))
    d.polygon([(cx + w // 2 + 6, yb - 140), (cx + w // 2 + 80, yb + 40), (cx + w // 2 + 6, yb)], fill=VIOLET + (255,))
    d.rectangle((cx - 70, yb, cx + 70, yb + 40), fill=NAVY + (255,))
    if flame_k > 0:
        L = int((180 + 80 * math.sin(t * 30)) * flame_k)
        d.polygon([(cx - 66, yb + 40), (cx, yb + 40 + L), (cx + 66, yb + 40)], fill=FLAME + (235,))
        d.polygon([(cx - 34, yb + 40), (cx, yb + 40 + int(L * .6)), (cx + 34, yb + 40)], fill=(255, 230, 200, 255))
    return im
B = spec['boxes']; HIDE = spec['hidden']
PRODS = [prod(b['img'], 380, 0) for b in B]; PRODS_HID = prod(B[HIDE]['img'], 380, 0)
SRC = T(spec['source'], 'tiny', NAVY)
MAXV = spec['ruler_max']
def alt_y(v): return SKYH - 700 - (math.log10(max(v, 100)) - 2) / (math.log10(MAXV) - 2) * (SKYH - 1700)   # log ruler
def ruler(base, cam):
    d = ImageDraw.Draw(base)
    for v in spec['ticks']:
        y = alt_y(v) - cam
        if -40 < y < H + 40:
            d.line((70, y, 130, y), fill=NAVY + (255,), width=5); paste(base, T(f'${v:,}', 'tick', NAVY), 210, y)
D = spec['dur']; NF = int(round(D * FPS)); TM = spec['timing']; END = spec['end']; CD = spec['cd']
CUTS = [(0.0, 1.0, .4), (0.95, 1.05, .35), (3.3, 1.0, .4)]
for r in TM: CUTS += [(r['in'], 1.0, .4), (r['in'] + 1.9, 1.06, .3), (r['now'], 1.0, .45), (r['now'] + 1.6, 1.05, .5)]
CUTS += [(CD, 1.0, .4), (CD + 1.0, 1.05, .4), (CD + 2.0, 1.09, .4), (END, 1.0, .4)] + [(END + 1.6 * k, (1.0, 1.06)[k % 2], .4) for k in range(1, 8)]
CUTS.sort()
DARKF = Image.new('RGBA', (W, H), (40, 22, 70, 230))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
PAD = alt_y(144)
WIN = (70, 180, 1010, 590); WW, WH = WIN[2] - WIN[0], WIN[3] - WIN[1]
cam_src = spec['cam']; chc = int(720 * WH / WW)
camr = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', str(cam_src['s0']), '-i', cam_src['src'], '-t', str(D + 1), '-an',
    '-vf', f"crop=720:{chc}:0:{cam_src.get('y0', 300)},scale={WW}:{WH},fps={FPS},eq=saturation=1.05", '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
WMASK = Image.new('L', (WW, WH), 0); ImageDraw.Draw(WMASK).rounded_rectangle((0, 0, WW - 1, WH - 1), 26, fill=255)
lastc = None
for i in range(NF):
    t = i / FPS
    ri = max([k for k, r in enumerate(TM) if t >= r['in']] or [-1])
    if ri < 0 or t >= END and False:
        cam = PAD - 1250; fr = SKY.crop((0, int(cam), W, int(cam) + H))
        ruler(fr, cam); d = ImageDraw.Draw(fr); d.rectangle((0, PAD - cam + 520, W, H), fill=(70, 58, 120, 255))
        for j, b in enumerate(B):
            pi = PRODS[j] if j != HIDE else PRODS_HID
            paste(fr, pi, 240 + j * 300, PAD - cam + 330, .62, 1, (-4, 0, 4)[j])
            paste(fr, box(T(b['year'], 'en2', WHITE), NAVY, 12, 14, 2), 240 + j * 300, PAD - cam + 520)
        paste(fr, box(T(spec['hook1'], 'h1', WHITE), CORAL, 26, 30, 6), 540, 860, 1 + .015 * math.sin(t * 3))
        paste(fr, box(T(spec['hook2'], 'h4', WHITE), NAVY, 16, 20, 4), 540, 1010)
        if SUBS: paste(fr, box(T(spec['hook_en'], 'sub', WHITE), NAVY), 540, 1840)
        z = 1 + .02 * t / TM[0]['in']
    else:
        r = TM[ri]; b = B[ri]; u = t - r['in']; hid = ri == HIDE
        target = b['now'] if not hid else spec['hidden_alt']
        # launch: sit on pad until r['go'], then ease up to the target altitude by r['now']
        k = eio((t - r['go']) / max(.1, r['now'] - r['go']))
        val = 144 * (target / 144) ** k
        ry = alt_y(val); cam = ry - 1000
        cam = min(cam, PAD - 1250)
        fr = SKY.crop((0, int(cam), W, int(cam) + H))
        if not hid: ruler(fr, cam)
        d = ImageDraw.Draw(fr)
        if PAD - cam + 520 < H: d.rectangle((0, PAD - cam + 520, W, H), fill=(70, 58, 120, 255))
        shake = 6 * math.sin(t * 50) if 0 < k < 1 else 0
        paste(fr, rocket(PRODS[ri] if not hid else PRODS_HID, 1.0 if t >= r['go'] - .2 else .25, t), 600 + shake, ry - cam - 0, .78)
        # mission panel
        d.rounded_rectangle((40, 1460, 1040, 1820), 30, fill=(255, 255, 255, 240), outline=NAVY + (255,), width=5)
        paste(fr, T(b['name'], 'en2', NAVY), 540, 1510)
        paste(fr, box(T(f"{b['year']}", 'en2', WHITE), VIOLET, 12, 16, 2), 170, 1600)
        paste(fr, T('THEN $144', 'en', TEAL), 420, 1600)
        if not hid:
            cur = int(val) if k < 1 else b['now']
            paste(fr, T(f'NOW ${cur:,}', 'en', CORAL), 780, 1600, 1 + (.12 if k >= 1 and (t - r['now']) < .2 else 0))
            if k >= 1: paste(fr, box(T(f"x{b['now'] / 144:.0f}", 'en', WHITE), CORAL, 14, 20, 2), 540, 1700)
        else:
            paste(fr, T('NOW $ ???', 'en', CORAL), 780, 1600)
            if t >= CD and t < CD + 3:
                uu = t - CD; n = 3 - int(uu); kk = uu % 1
                paste(fr, T(str(n), 'big', WHITE, 8, CORAL), 540, 900, .9 + .3 * max(0, 1 - kk / .15))
                d.arc((380, 750, 700, 1070), -90, -90 + 360 * (1 - uu / 3), fill=WHITE + (255,), width=16)
            elif t >= CD + 3 and t < END:
                paste(fr, box(T('ثبّت رقمك!', 'h3', WHITE), CORAL), 540, 900)
            paste(fr, box(T('؟؟؟', 'h1', WHITE), NAVY, 20, 26, 4), 200, 900)
        if SUBS and b.get('en'): paste(fr, box(T(b['en'], 'sub', WHITE), NAVY), 540, 1400)
        if t >= END:
            u2 = t - END
            for j, (s, col, y, d0) in enumerate(spec['end_lines']):
                kk = eo((u2 - d0) / .3)
                if kk > 0: paste(fr, box(T(s, 'h4', WHITE), tuple(col)), 540, y + 14 * (1 - kk) + 6 * math.sin(u2 * 2.2 + j), 1, kk)
        z = 1 + .02 * min(1, u / 4) + (.03 if hid and CD <= t < CD + 3 and (t - CD) % 1 < .12 else 0)
    fr = fr.convert('RGBA'); fr.alpha_composite(SRC, ((W - SRC.width) // 2, 1772))
    cb = camr.stdout.read(WW * WH * 3)
    if len(cb) == WW * WH * 3: lastc = Image.frombytes('RGB', (WW, WH), cb).convert('RGBA')
    dw = ImageDraw.Draw(fr); dw.rounded_rectangle((WIN[0] - 10, WIN[1] - 10, WIN[2] + 10, WIN[3] + 10), 32, fill=NAVY + (255,))
    if lastc is not None: fr.paste(lastc, WIN[:2], WMASK)
    paste(fr, box(T(spec['cam_label'], 'en2', WHITE), CORAL, 12, 14, 2), 860, 620)
    rz, rf = 1.0, .4
    for (ct, cz, cf) in CUTS:
        if ct <= t: rz, rf = cz, cf
    z *= rz
    if z > 1.001:
        cw, chh = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - chh) * rf, (W - cw) / 2 + cw, (H - chh) * rf + chh))
    for fl in [r['in'] for r in TM] + [END]:
        if 0 <= t - fl < .2: fr.alpha_composite(DARKF)
    fr.alpha_composite(PILL, (40, 22))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); camr.kill(); print('done', OUT)
