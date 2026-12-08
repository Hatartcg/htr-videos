"""fightnight_vs.py — HTR «أي كرت أغلى؟» as a boxing FIGHT NIGHT poster (8 Dec 2026, content-maker) for Wed 9 Dec 18:30.
New vs look (differs from split / 3D arena / ticker / NR vs.py): light canvas fight poster, RED CORNER vs BLUE CORNER, the two real
cards as fighters, a «TALE OF THE TAPE» table (set · year · rarity — no prices), round bell + real 3-second countdown, answers NOT in
the video (first comment). Hook: split-screen versus with the card names spoken in English in the first second.
python3 fightnight_vs.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s); TXL = lambda s: F('font_readex.ttf', s)
INK = (22, 24, 34); RED = (214, 40, 57); BLUE = (40, 88, 226); WHITE = (255, 255, 255); CREAM = (246, 242, 234); GREY = (120, 124, 136)
BGS = [(244, 238, 228), (232, 240, 248), (246, 234, 238), (238, 236, 248)]
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def timg(s, f, fill=INK, pad=8, stroke=0, sfill=None):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f, stroke_width=stroke); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill); return im
TXC = {}
def T(s, f, col=INK, stroke=0, sfill=None):
    k = (s, f, col, stroke)
    if k not in TXC: TXC[k] = timg(s, {'h1': AR(96), 'h2': AR(70), 'h3': AR(54), 'sub': TX(34), 'body': TX(30), 'big': NUM(230), 'en': NUM(84), 'en2': NUM(52), 'en3': NUM(36), 'tiny': TXL(26)}[f], col, 10, stroke, sfill)
    return TXC[k]
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= .01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def box(im, bg, r=14, px=22, py=6, a=245):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (a,)); bx.alpha_composite(im, (px, py)); return bx
def canvas(col):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    rng = np.random.default_rng(3); n = rng.normal(0, 2.2, (H // 4, W // 4)).repeat(4, 0).repeat(4, 1)
    rays = (np.sin(np.arctan2(yy - 820, xx - 540) * 18) > .6).astype(np.float32) * 7
    a = np.array(col, np.float32)[None, None, :] + n[..., None] - rays[..., None] - (yy / H * 12)[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    d.polygon([(0, 260), (540, 300), (0, 1340)], fill=RED + (34,)); d.polygon([(W, 260), (540, 300), (W, 1340)], fill=BLUE + (34,))
    return im
BG = [canvas(c) for c in BGS]
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
def card_img(path, h):
    im = Image.open(path).convert('RGB'); bb = Image.eval(im.convert('L'), lambda v: 255 if v < 245 else 0).getbbox()
    if bb: im = im.crop(bb)
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 16, fill=255); im.putalpha(m)
    sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((34, 40, im.width + 30, im.height + 34), 20, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(im, (30, 30)); return sh
R = spec['rounds']; CARDS = [[card_img(c['img'], 520) for c in r['cards']] for r in R]
SRC = T(spec['source'], 'tiny', GREY)
def corner(label, col):
    return box(T(label, 'en3', WHITE), col, 10, 18, 4)
CR, CB = corner('RED CORNER · 1', RED), corner('BLUE CORNER · 2', BLUE)
VS = Image.new('RGBA', (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(VS); d.ellipse((6, 6, 214, 214), fill=INK + (255,), outline=WHITE + (255,), width=8)
v = T('VS', 'en', WHITE); VS.alpha_composite(v, ((220 - v.width) // 2, (220 - v.height) // 2 - 4))
def tape(r):
    """tale of the tape: 3 rows, left value | label | right value"""
    im = Image.new('RGBA', (980, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 979, 299), 22, fill=(255, 255, 255, 240), outline=INK + (255,), width=4)
    hdr = T('TALE OF THE TAPE', 'en3', INK); im.alpha_composite(hdr, ((980 - hdr.width) // 2, 8))
    for k, (lab, a, b) in enumerate(r['tape']):
        y = 78 + k * 72; d.line((30, y - 6, 950, y - 6), fill=(220, 214, 204, 255), width=2)
        L = T(a, 'body', RED); Rr = T(b, 'body', BLUE); M = T(lab, 'en3', GREY)
        im.alpha_composite(L, (40, y)); im.alpha_composite(Rr, (940 - Rr.width, y)); im.alpha_composite(M, ((980 - M.width) // 2, y + 4))
    return im
TAPES = [tape(r) for r in R]
def bell(ang):
    im = Image.new('RGBA', (150, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.pieslice((15, 20, 135, 140), 180, 360, fill=(196, 200, 210, 255), outline=INK + (255,), width=5); d.rectangle((15, 78, 135, 92), fill=INK + (255,)); d.ellipse((64, 92, 86, 114), fill=INK + (255,))
    return im.rotate(ang, resample=Image.BICUBIC)
TM = spec['timing']; END = TM['end']
DARKF = Image.new('RGBA', (W, H), (18, 18, 28, 235))
CUTS = [(0.0, 1.0), (0.95, 1.035), (3.2, 1.0)]
for q in TM['q']:
    CUTS += [(q['in'], 1.0), (q['in'] + 1.6, 1.04), (q['cd'], 1.0), (q['cd'] + 1.0, 1.03), (q['cd'] + 2.0, 1.06), (q['cd'] + 3.0, 1.0)]
CUTS += [(END + 2.2 * k, (1.0, 1.05)[k % 2]) for k in range(8)]; CUTS.sort()
D = spec['dur']; NF = int(round(D * FPS))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(NF):
    t = i / FPS
    if t < END:
        qi = max(j for j in range(3) if t >= TM['q'][j]['in']); q = TM['q'][qi]; r = R[qi]; u = t - q['in']
        fr = BG[qi].copy()
        paste(fr, T('HTR FIGHT NIGHT', 'en2', INK), 600, 200)
        paste(fr, box(T(f'ROUND {qi + 1}/3', 'en3', WHITE), INK, 10, 18, 4), 600, 268)
        paste(fr, box(T(r['game'], 'sub', WHITE), (0, 140, 120), 10, 16, 2), 900, 268)
        k = 1 if qi == 0 else eo(u / .35)
        paste(fr, CR, 290, 400); paste(fr, CB, 790, 400)
        bob = 9 * math.sin(t * 2.6); paste(fr, CARDS[qi][0], 290 - 300 * (1 - k), 760 + bob, 1, 1, 3 + .8 * math.sin(t * 1.7)); paste(fr, CARDS[qi][1], 790 + 300 * (1 - k), 760 - bob, 1, 1, -3 - .8 * math.sin(t * 1.7))
        paste(fr, VS, 540, 760, 1 + (.05 * math.sin(u * 5) if t >= q['cd'] and t < q['cd'] + 3 else 0))
        paste(fr, T(r['cards'][0]['name'], 'en3', RED), 290, 1080); paste(fr, T(r['cards'][1]['name'], 'en3', BLUE), 790, 1080)
        paste(fr, TAPES[qi], 540, 1290)
        if t >= q['cd']:
            uu = t - q['cd']
            if uu < 3:
                n = 3 - int(uu); kk = uu % 1
                paste(fr, bell(18 * math.sin(kk * 18) * max(0, 1 - kk * 2)), 170, 1560)
                paste(fr, T(str(n), 'big', RED if n != 2 else BLUE, 8, WHITE), 540, 1585, 1 + .3 * max(0, 1 - kk / .15))
                paste(fr, bell(-18 * math.sin(kk * 18) * max(0, 1 - kk * 2)), 910, 1560)
            else:
                paste(fr, box(T('ثبّت جوابك!', 'h2', WHITE), INK), 540, 1585)
        else:
            paste(fr, box(T(r['ask'], 'h2', WHITE), INK), 540, 1585)
        fr.alpha_composite(SRC, ((W - SRC.width) // 2, H - 80))
        if SUBS and r.get('en'): paste(fr, box(T(r['en'], 'sub', WHITE), INK), 540, 1740)
        z = 1 + .025 * min(1, u / 6)
    else:
        u = t - END; fr = BG[3].copy()
        paste(fr, T('HTR FIGHT NIGHT', 'en2', INK), 600, 200)
        for j in range(3):   # small recap row of the 3 bouts (no answers)
            x = 200 + j * 340
            bb = 8 * math.sin(t * 2.6 + j); paste(fr, CARDS[j][0], x - 55, 560 + bb, .36, 1, 4); paste(fr, CARDS[j][1], x + 55, 560 - bb, .36, 1, -4)
            paste(fr, box(T(f'R{j + 1}: 1 / 2 ?', 'en3', WHITE), INK, 10, 12, 2), x, 720)
        for j, (s, col, y, d0) in enumerate(spec['end_lines']):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(s, 'h3', WHITE), tuple(col)), 540 + 6 * math.sin(t * 2.2 + j), y + 20 * (1 - kk), 1, kk)
        if SUBS: paste(fr, box(T(spec['end_en'], 'sub', WHITE), INK), 540, 1740)
        z = 1 + .02 * min(1, u / 6)
    rz = 1.0
    for ct, cz in CUTS:
        if ct <= t: rz = cz
    z *= rz
    if z > 1.001:
        cw, ch = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) * .45, (W - cw) / 2 + cw, (H - ch) * .45 + ch))
    for fl in [q['in'] for q in TM['q'][1:]] + [END] + [END + 2.2 * k for k in range(1, 8)]:
        if 0 <= t - fl < .2: fr.alpha_composite(DARKF)
    fr.alpha_composite(PILL, (40, 30))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
