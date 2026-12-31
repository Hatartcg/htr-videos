"""hilo_night.py (copy of hilo_show.py, night-indigo theme, cairo fonts; challenge task 31 Dec 2026) — «خمّن السعر» slot as a HIGHER/LOWER game show «HTR HIGHER or LOWER» (10 Dec 2026, content-maker) for Sun 13 Dec 18:30.
Teal studio with slowly turning spotlight rays, Hadi's real face cam as the HOST window (stream, muted), two cards side by side:
the left one shows its TCGplayer price, the right one hides it behind «?»; big HIGHER (green, up arrow) / LOWER (magenta, down
arrow) buttons, a bulb ring countdown 3-2-1 — answers NOT in the video (first comment). Hook: split-screen versus on frame 1.
python3 hilo_show.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_cairo.ttf', s); TXL = lambda s: F('font_cairo.ttf', s)
WHITE = (255, 255, 255); NAVY = (16, 30, 56); TEAL = (46, 38, 104); MAG = (224, 54, 122); GRN = (22, 170, 96); CREAM = (255, 246, 230)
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
    if k not in TXC: TXC[k] = timg(s, {'h1': AR(96), 'h2': AR(70), 'h3': AR(54), 'h4': AR(44), 'sub': TX(30), 'big': NUM(170), 'en': NUM(58), 'en2': NUM(40), 'lab': NUM(30), 'tiny': TXL(26)}[f], col, 10, stroke, sfill)
    return TXC[k]
yy, xx = np.mgrid[0:H, 0:W]; ANG = np.arctan2(yy - 1900, xx - 540)
def studio(rot, alt=False):
    rays = (np.sin(ANG * 14 + rot) > 0).astype(float)
    base = np.array(TEAL if not alt else (70, 54, 140), float)
    a = base[None, None, :] * (1 + .07 * rays[..., None]) - (yy / H * 26)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
BGS = [studio(k * .12) for k in range(12)]; BGA = [studio(k * .12, True) for k in range(12)]
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
def card_img(path, h, blur=0):
    im = Image.open(path).convert('RGB'); bb = Image.eval(im.convert('L'), lambda v: 255 if v < 245 else 0).getbbox()
    if bb: im = im.crop(bb)
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    im = im.convert('RGBA'); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 16, fill=255); im.putalpha(m)
    sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((34, 40, im.width + 30, im.height + 34), 22, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(im, (30, 30)); return sh
def button(up, lit):
    col = GRN if up else MAG; im = Image.new('RGBA', (400, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 14, 399, 149), 40, fill=(0, 0, 0, 70)); d.rounded_rectangle((0, 0, 392, 136), 40, fill=col + (255,), outline=(WHITE if lit else CREAM) + (255,), width=8 if lit else 4)
    if up: d.polygon([(70, 92), (110, 40), (150, 92)], fill=WHITE + (255,))
    else: d.polygon([(70, 44), (110, 96), (150, 44)], fill=WHITE + (255,))
    L = T('أعلى' if up else 'أقل', 'h2', WHITE); im.alpha_composite(L, (270 - L.width // 2, 68 - L.height // 2)); return im
BUT = {(u, l): button(u, l) for u in (True, False) for l in (True, False)}
R = spec['rounds']; QS = spec['timing']['q']; END = spec['timing']['end']
CL = [card_img(r['img_a'], 520) for r in R]; CR = [card_img(r['img_b'], 520) for r in R]
SRC = T(spec['source'], 'tiny', CREAM)
FACE = (70, 180, 1010, 560); FW, FH = FACE[2] - FACE[0], FACE[3] - FACE[1]
fs = spec['face']; chh0 = int(720 * FH / FW)
face = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', str(fs['s0']), '-i', fs['src'], '-t', str(spec['dur'] + 1), '-an',
    '-vf', f"crop=720:{chh0}:0:{fs.get('y0', 90)},scale={FW}:{FH},fps={FPS},eq=saturation=1.08", '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
FMASK = Image.new('L', (FW, FH), 0); ImageDraw.Draw(FMASK).rounded_rectangle((0, 0, FW - 1, FH - 1), 26, fill=255)
lastf = None
CUTS = [(0.0, 1.0, .4)]  # calm hook: no cut in 1-3 s (gate)
for q in QS: CUTS += [(q['in'], 1.0, .4), (q['in'] + 2.0, 1.06, .45), (q['b'], 1.0, .5), (q['cd'], 1.04, .7), (q['cd'] + 1.5, 1.07, .75), (q['cd'] + 3.0, 1.0, .45)]
CUTS += [(END + 1.7 * k, (1.0, 1.06)[k % 2], .4) for k in range(9)]
CUTS.sort()
DARKF = Image.new('RGBA', (W, H), (10, 24, 40, 230))
D = spec['dur']; NF = int(round(D * FPS))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(NF):
    t = i / FPS
    alt = (t >= END and int((t - END) / 1.7) % 2)
    for q in QS:
        if q['in'] <= t < q['cd']:
            alt = sum(t >= x for x in (q['in'] + 2.0, q['b'])) % 2 == 1
    fr = (BGA if alt else BGS)[0 if t < QS[0]['in'] else int(t * 6) % 12].copy()
    b = face.stdout.read(FW * FH * 3)
    if len(b) == FW * FH * 3 and (lastf is None or t >= QS[0]['in']): lastf = Image.frombytes('RGB', (FW, FH), b).convert('RGBA')  # face still during hook
    d = ImageDraw.Draw(fr); d.rounded_rectangle((FACE[0] - 10, FACE[1] - 10, FACE[2] + 10, FACE[3] + 10), 32, fill=NAVY + (255,))
    if lastf is not None: fr.paste(lastf, FACE[:2], FMASK)
    paste(fr, box(T('HOST · HTR', 'lab', WHITE), MAG, 12, 14, 2), 900, 585)
    paste(fr, T('HIGHER or LOWER', 'en2', CREAM), 600, 72)
    if t < QS[0]['in']:                 # HOOK — split-screen versus, calm 1–3 s
        r = R[0]
        paste(fr, CL[0], 290, 980, .92, 1, -4); paste(fr, CR[0], 790, 980, .92, 1, 4)
        paste(fr, box(T(r['price_a'], 'en', WHITE), GRN, 14, 20, 2), 290, 1290)
        paste(fr, box(T('$ ?', 'en', WHITE), MAG, 14, 20, 2), 790, 1290)
        paste(fr, box(T(spec['hook1'], 'h1', WHITE), NAVY, 24, 30, 6), 540, 1470)
        paste(fr, BUT[(True, False)], 300, 1700, .8); paste(fr, BUT[(False, False)], 780, 1700, .8)
        if SUBS: paste(fr, box(T(spec['hook_en'], 'sub', WHITE), NAVY), 540, 650)
        z = 1.0
    elif t < END:
        qi = max(j for j in range(3) if t >= QS[j]['in']); q = QS[qi]; r = R[qi]; u = t - q['in']
        paste(fr, box(T(f'ROUND {qi + 1}/3', 'en2', WHITE), NAVY, 12, 16, 2), 230, 655, 1, min(1, u / .2))
        paste(fr, box(T(r['game'], 'h4', WHITE), MAG, 12, 16, 2), 850, 655, 1, min(1, u / .2))
        ka = eo(u / .35); paste(fr, CL[qi], 290 - 60 * (1 - ka), 980, .92, ka, -4)
        paste(fr, box(T(r['name_a'], 'lab', WHITE), NAVY, 10, 12, 2), 290, 1305 - 0, min(1, 420 / max(1, T(r['name_a'], 'lab').width + 24)), ka)
        paste(fr, box(T(r['price_a'], 'en', WHITE), GRN, 14, 20, 2), 290, 1385, 1, ka)
        if t >= q['b']:
            kb = eo((t - q['b']) / .35); paste(fr, CR[qi], 790 + 60 * (1 - kb), 980, .92, kb, 4)
            paste(fr, box(T(r['name_b'], 'lab', WHITE), NAVY, 10, 12, 2), 790, 1305, min(1, 420 / max(1, T(r['name_b'], 'lab').width + 24)), kb)
            paste(fr, box(T('$ ?', 'en', WHITE), MAG, 14, 20, 2), 790, 1385, 1 + .05 * math.sin(t * 6), kb)
        cd = q['cd'] <= t < q['cd'] + 3
        lit = int(t * 4) % 2 == 0 if cd else False
        paste(fr, BUT[(True, lit)], 300, 1640, .85); paste(fr, BUT[(False, not lit and cd)], 780, 1640, .85)
        if t >= q['cd']:
            uu = t - q['cd']
            if uu < 3:
                n = 3 - int(uu); kk = uu % 1
                for k in range(12):
                    a = -math.pi / 2 + k * 2 * math.pi / 12; on = k < 12 * (1 - uu / 3)
                    d.ellipse((540 + 120 * math.cos(a) - 12, 1820 - 0 + 0 * math.sin(a) - 12, 540 + 120 * math.cos(a) + 12, 1820 + 0 * math.sin(a) + 12), fill=((255, 255, 255) if on else (120, 150, 150)) + (255,)) if False else None
                paste(fr, T(str(n), 'big', WHITE, 8, MAG), 540, 1180, .8 + .3 * max(0, 1 - kk / .15))
                d.arc((420, 1060, 660, 1300), -90, -90 + 360 * (1 - uu / 3), fill=WHITE + (255,), width=14)
            else:
                paste(fr, box(T('ثبّت جوابك!', 'h3', WHITE), MAG), 540, 1180)
        fr.alpha_composite(SRC, ((W - SRC.width) // 2, 1782))
        if SUBS and r.get('en'): paste(fr, box(T(r['en'], 'sub', WHITE), NAVY), 540, 650)
        z = 1 + .025 * min(1, u / 5) + (.035 if cd and (t - q['cd']) % 1 < .12 else 0)
    else:
        u = t - END
        for j in range(3):
            paste(fr, CL[j], 200 + j * 340, 900 + 10 * math.sin(u * 2 + j), .5, 1, (-5, 0, 5)[j])
            paste(fr, box(T(f'{j + 1}', 'en2', WHITE), NAVY, 12, 16, 2), 200 + j * 340, 1080)
        for j, (s, col, y, d0) in enumerate(spec['end_lines']):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(s, 'h4', WHITE), tuple(col)), 540, y + 14 * (1 - kk) + 6 * math.sin(u * 2.3 + j), 1, kk)
        paste(fr, BUT[(True, int(u * 3) % 2 == 0)], 300, 1700, .8); paste(fr, BUT[(False, int(u * 3) % 2 == 1)], 780, 1700, .8)
        if SUBS: paste(fr, box(T(spec['end_en'], 'sub', WHITE), NAVY), 540, 650)
        z = 1 + .02 * min(1, u / 6)
    rz, rf = 1.0, .4
    for (ct, cz, cf) in CUTS:
        if ct <= t: rz, rf = cz, cf
    z *= rz
    if z > 1.001:
        cw, chh = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - chh) * rf, (W - cw) / 2 + cw, (H - chh) * rf + chh))
    for fl in [q['in'] for q in QS] + [q['b'] for q in QS] + [END]:
        if 0 <= t - fl < .2: fr.alpha_composite(DARKF)
    fr.alpha_composite(PILL, (40, 22))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); face.kill(); print('done', OUT)
