"""chart_top10.py — «توب ١٠ أغلى كروت في السيت الجديد» as a MUSIC-CHART countdown «HTR TOP 10 CHART» (10 Dec 2026, content-maker)
for Sat 12 Dec 18:30. Sky-blue stage with diagonal stripes, a giant rank number with pink outline, the card sliding out of a
record sleeve, a chart table at the bottom that fills row by row (rank · ▲ · name · price), #1 hidden behind a frosted sleeve
with a real 3-second countdown — answer NOT in the video (first comment). Hook: number slam «$2,500?» on frame 1.
python3 chart_top10.py spec.json out.mp4 [--subs]
spec: {audio, dur, set_en, game, source, hook_num, hook1, hook_en, items:[{rank,name,price,img,t}] (10..1, rank 1 hidden), cd, end, end_lines}"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s); TXL = lambda s: F('font_readex.ttf', s)
WHITE = (255, 255, 255); NAVY = (18, 30, 78); PINK = (255, 64, 129); SKY = (127, 196, 236); COBALT = (36, 84, 214); MINT = (20, 168, 132)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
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
    if k not in TXC: TXC[k] = timg(s, {'h1': AR(100), 'h2': AR(72), 'h3': AR(54), 'h4': AR(44), 'sub': TX(32), 'rank': NUM(330), 'big': NUM(190), 'en': NUM(56), 'en2': NUM(40), 'row': NUM(38), 'tiny': TXL(26)}[f], col, 10, stroke, sfill)
    return TXC[k]
def stage(shift=0, alt=False):
    yy, xx = np.mgrid[0:H, 0:W]
    stripe = (((xx + yy + shift) // 70) % 2).astype(float)
    base = np.array(SKY if not alt else (150, 206, 240), float)
    a = base[None, None, :] * (1 - .05 * stripe[..., None]) - (yy / H * 22)[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 1300, 1040, 1890), 34, fill=(250, 252, 255, 250), outline=NAVY + (255,), width=5)   # chart table
    return im
BGS = [stage(0), stage(35, True)]
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
def card_img(path, h, blur=0):
    im = Image.open(path).convert('RGB'); bb = Image.eval(im.convert('L'), lambda v: 255 if v < 245 else 0).getbbox()
    if bb: im = im.crop(bb)
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    im = im.convert('RGBA'); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 18, fill=255); im.putalpha(m)
    sh = Image.new('RGBA', (im.width + 70, im.height + 70), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 46, im.width + 34, im.height + 40), 24, fill=(10, 20, 60, 120))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(im, (35, 35)); return sh
def sleeve(w, h, col):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 20, fill=col + (255,)); d.ellipse((w // 2 - 150, h // 2 - 150, w // 2 + 150, h // 2 + 150), outline=WHITE + (160,), width=10)
    d.ellipse((w // 2 - 30, h // 2 - 30, w // 2 + 30, h // 2 + 30), fill=WHITE + (200,)); return im
IT = spec['items']; CD = spec['cd']; END = spec['end']
CARDS = {it['rank']: card_img(it['img'], 560, 28 if it['rank'] == 1 else 0) for it in IT}
SLEEVE = sleeve(420, 580, COBALT)
SRC = T(spec['source'], 'tiny', NAVY)
def row(it, hl=False):
    im = Image.new('RGBA', (900, 56), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if hl: d.rounded_rectangle((0, 0, 899, 55), 12, fill=PINK + (60,))
    r = T(f"{it['rank']:02d}", 'row', PINK); im.alpha_composite(r, (8, 28 - r.height // 2))
    d.polygon([(96, 38), (110, 16), (124, 38)], fill=MINT + (255,))
    nm0 = it['name'].split(',')[0].split(' · ')[0]; nm0 = nm0 if len(nm0) <= 30 else nm0[:29] + '…'
    n = T(nm0 if it['rank'] != 1 else '???', 'row', NAVY); im.alpha_composite(n, (140, 28 - n.height // 2))
    p = T(it['price'] if it['rank'] != 1 else '$2,500 · ???', 'row', COBALT); im.alpha_composite(p, (892 - p.width, 28 - p.height // 2))
    return im
ROWS = {it['rank']: row(it) for it in IT}; ROWSH = {it['rank']: row(it, True) for it in IT}
order = sorted(IT, key=lambda x: x['t'])
CUTS = [(0.0, 1.0, .4), (0.95, 1.05, .35), (3.3, 1.0, .4)]
for k, it in enumerate(order):
    CUTS += [(it['t'], 1.0, .40), (it['t'] + (1.3 if it['rank'] <= 4 else .5), 1.06, .35)]
CUTS += [(CD, 1.0, .4), (CD + 1.0, 1.05, .35), (CD + 2.0, 1.09, .35), (END, 1.0, .4)] + [(END + 1.6 * k, (1.0, 1.06)[k % 2], .4) for k in range(1, 8)]
CUTS.sort()
DARKF = Image.new('RGBA', (W, H), (14, 22, 60, 230))
FACE = (70, 200, 1010, 560); FW, FH = FACE[2] - FACE[0], FACE[3] - FACE[1]
fs = spec['face']; chh0 = int(720 * FH / FW)
face = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', str(fs['s0']), '-i', fs['src'], '-t', str(spec['dur'] + 1), '-an',
    '-vf', f"crop=720:{chh0}:0:{fs.get('y0', 40)},scale={FW}:{FH},fps={FPS},eq=saturation=1.08", '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
FMASK = Image.new('L', (FW, FH), 0); ImageDraw.Draw(FMASK).rounded_rectangle((0, 0, FW - 1, FH - 1), 26, fill=255)
lastf = None
D = spec['dur']; NF = int(round(D * FPS))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(NF):
    t = i / FPS
    cur = [it for it in order if it['t'] <= t]
    fr = BGS[(len(cur) + (1 if t >= END else 0) + (1 if 0.95 <= t < 3.3 else 0)) % 2].copy()
    b = face.stdout.read(FW * FH * 3)
    if len(b) == FW * FH * 3: lastf = Image.frombytes('RGB', (FW, FH), b).convert('RGBA')
    dd = ImageDraw.Draw(fr); dd.rounded_rectangle((FACE[0] - 10, FACE[1] - 10, FACE[2] + 10, FACE[3] + 10), 32, fill=NAVY + (255,))
    if lastf is not None: fr.paste(lastf, FACE[:2], FMASK)
    paste(fr, box(T('HTR · LIVE', 'en2', WHITE), PINK, 12, 14, 2), 900, 590)
    paste(fr, T(spec['set_en'], 'en2', NAVY), 640, 70); paste(fr, box(T(spec['game'], 'h4', WHITE), PINK, 14, 16, 2), 640, 140)
    # chart rows (latest 9 shown, newest highlighted)
    shown = [it for it in cur]
    for j, it in enumerate(sorted(shown, key=lambda x: -x['rank'])[-8:]):
        fr.alpha_composite(ROWSH[it['rank']] if it is cur[-1] and t < END else ROWS[it['rank']], (90, 1322 + j * 58))
    if not cur:      # HOOK: number slam, calm 1–3 s
        paste(fr, SLEEVE, 720, 890, 1, 1, 3)
        paste(fr, CARDS[1], 720, 890, .92)
        paste(fr, box(T(spec['hook_num'], 'big', WHITE), PINK, 30, 30, 0), 540, 820, 1 + .02 * math.sin(t * 3))
        paste(fr, box(T(spec['hook1'], 'h3', WHITE), NAVY, 18, 24, 4), 540, 1180)
        paste(fr, T('#1', 'rank', NAVY, 10, WHITE), 190, 1040, .5)
        if SUBS: paste(fr, box(T(spec['hook_en'], 'sub', WHITE), NAVY), 540, 640)
        z = 1 + .02 * t / max(1, order[0]['t'])
    else:
        it = cur[-1]; u = t - it['t']; rk = it['rank']
        k = eo(u / .35)
        paste(fr, SLEEVE, 760 - 30 * k, 900, 1, 1, 3 + 2 * k)
        paste(fr, CARDS[rk], 760 + 40 * (1 - k), 900 - 60 * (1 - k), .98 + .02 * k, k)
        if not (rk == 1 and CD <= t < CD + 3): paste(fr, T(f'#{rk}', 'rank', PINK if rk == 1 else NAVY, 10, WHITE), 220, 900, (.7 if rk < 10 else .55) + .12 * eo(u / .25))
        nm = it['name'] if rk != 1 else '؟؟؟'
        paste(fr, box(T(nm, 'en' if rk != 1 else 'h2', WHITE), NAVY, 16, 22, 4), 540, 1205, 1 if T(nm, 'en').width < 980 else 980 / T(nm, 'en').width, min(1, u / .2))
        pr = it['price'] if rk != 1 else '$2,500'
        paste(fr, box(T(pr, 'en', WHITE), PINK, 16, 22, 4), 900, 1262, .85, min(1, max(0, (u - .15) / .2)))
        if rk == 1 and t >= CD:
            uu = t - CD
            if uu < 3:
                n = 3 - int(uu); kk = uu % 1
                d = ImageDraw.Draw(fr); d.arc((80, 760, 360, 1040), -90, -90 + 360 * (1 - uu / 3), fill=PINK + (255,), width=18)
                paste(fr, T(str(n), 'big', WHITE, 8, NAVY), 220, 900, .9 + .3 * max(0, 1 - kk / .15))
            elif t < END:
                paste(fr, box(T('ثبّت جوابك!', 'h3', WHITE), PINK), 230, 1100)
        if t >= END:
            u2 = t - END
            for j, (s, col, y, d0) in enumerate(spec['end_lines']):
                kk = eo((u2 - d0) / .3)
                if kk > 0: paste(fr, box(T(s, 'h4', WHITE), tuple(col)), 540, y + 14 * (1 - kk) + 6 * math.sin(u2 * 2.3 + j), 1, kk)
        if SUBS and it.get('en'): paste(fr, box(T(it['en'], 'sub', WHITE), NAVY), 540, 640)
        z = 1 + .02 * min(1, u / 4) + (.03 if rk == 1 and CD <= t < CD + 3 and (t - CD) % 1 < .12 else 0)
    fr.alpha_composite(SRC, ((W - SRC.width) // 2, 1800))
    rz, rf = 1.0, .4
    for (ct, cz, cf) in CUTS:
        if ct <= t: rz, rf = cz, cf
    z *= rz
    if z > 1.001:
        cw, chh = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - chh) * rf, (W - cw) / 2 + cw, (H - chh) * rf + chh))
    for fl in [it['t'] for it in order if it['rank'] in (4, 3, 2, 1)] + [END]:
        if 0 <= t - fl < .2: fr.alpha_composite(DARKF)
    fr.alpha_composite(PILL, (40, 22))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); face.kill(); print('done', OUT)
