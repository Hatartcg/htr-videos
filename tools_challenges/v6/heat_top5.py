"""heat_top5.py — «HTR HEAT CHECK» weekly top-5 price jumps (9 Dec 2026, content-maker) for Thu 10 Dec 18:30.
New template (differs from kinetic / race / flapboard / ticker / receipt): warm coral "heat" backdrop, Hadi's REAL face cam band
on top (muted stream), each card FLIPS from an HTR card back to its front, a glass THERMOMETER beside it fills to the jump %
with a count-up of the dollars, rank badge #5→#2; #1 stays face-down («كم زاد؟») with a real 3-s ring countdown — the answer is
NOT in the video (first comment). The old @HATAR_ANIME ticker (y 466–528 of the stream) is never shown (face crop stops at 460).
python3 heat_top5.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
INK = (34, 16, 24); WHITE = (255, 255, 255); RED = (214, 32, 58); NAVY = (22, 30, 66); PLUM = (110, 36, 96); MINT = (30, 170, 140)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def eio(x): x = cl(x); return x * x * (3 - 2 * x)
def timg(s, f, fill=INK, pad=8):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill); return im
TXC = {}
FONTS = {'h0': lambda: AR(128), 'h1': lambda: AR(96), 'h2': lambda: AR(70), 'h3': lambda: AR(54), 'body': lambda: TX(40), 'sub': lambda: TX(32),
         'n0': lambda: NUM(150), 'n1': lambda: NUM(104), 'n2': lambda: NUM(64), 'n3': lambda: NUM(40), 'n4': lambda: NUM(30)}
def T(s, f, col=INK):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, FONTS[f](), col)
    return TXC[k]
def paste(base, im, cx, cy, s=1.0, a=1.0):
    if a <= 0: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def pill(lines, bg=WHITE, r=26, padx=30, pady=12, outline=None):
    ims = [T(s, f, c) for s, f, c in lines]; ww = max(i.width for i in ims) + 2 * padx; hh = sum(i.height for i in ims) + 2 * pady
    pl = Image.new('RGBA', (ww + 12, hh + 14), (0, 0, 0, 0)); d = ImageDraw.Draw(pl)
    d.rounded_rectangle((5, 9, ww + 5, hh + 9), r, fill=(60, 10, 20, 60)); d.rounded_rectangle((0, 0, ww, hh), r, fill=bg + (255,), outline=outline, width=3)
    y = pady
    for i in ims: pl.alpha_composite(i, ((ww - i.width) // 2, y)); y += i.height
    return pl
# warm "heat" backdrop: peach-pink top → coral bottom, soft diagonal heat waves
def bgimg(ph=0.0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    top = np.array([250, 196, 190], np.float32); bot = np.array([236, 104, 104], np.float32)
    k = (yy / H)[..., None]; a = top * (1 - k) + bot * k
    wave = (np.sin((xx * .6 + yy) / 70 + ph) > .92).astype(np.float32)[..., None] * 10
    return Image.fromarray(np.clip(a + wave, 0, 255).astype(np.uint8)).convert('RGBA')
BGS = [bgimg(p) for p in np.linspace(0, 2 * math.pi, 12, endpoint=False)]
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
CW, CH = 500, 698
def rounded(im, r):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255); im = im.convert('RGBA'); im.putalpha(m); return im
def card_front(path):
    im = Image.open(path).convert('RGB'); s = max(CW / im.width, CH / im.height); im = im.resize((int(im.width * s + .5), int(im.height * s + .5)), Image.LANCZOS)
    l, t = (im.width - CW) // 2, (im.height - CH) // 2; return rounded(im.crop((l, t, l + CW, t + CH)), 26)
def card_back():
    im = Image.new('RGBA', (CW, CH), NAVY + (255,)); d = ImageDraw.Draw(im)
    for k in range(0, CW + CH, 46): d.line((k, 0, k - CH, CH), fill=(36, 48, 96, 255), width=14)
    d.rounded_rectangle((22, 22, CW - 22, CH - 22), 20, outline=(230, 120, 130, 255), width=6)
    lg = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((320, 120), Image.LANCZOS)
    pad = Image.new('RGBA', (360, 160), (0, 0, 0, 0)); ImageDraw.Draw(pad).rounded_rectangle((0, 0, 359, 159), 30, fill=(255, 255, 255, 255)); pad.alpha_composite(lg, (20, 20))
    im.alpha_composite(pad, ((CW - 360) // 2, (CH - 160) // 2)); return rounded(im, 26)
BACK = card_back()
def shadowed(im, off=18, blur=16):
    out = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); sh = Image.new('RGBA', out.size, (0, 0, 0, 0))
    sh.paste((60, 10, 20, 110), (30 + off // 2, 30 + off, 30 + off // 2 + im.width, 30 + off + im.height), im.getchannel('A'))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(blur))); out.alpha_composite(im, (30, 30)); return out
def flipped(front, u, dur=.42):
    """u = time since flip start; returns card image (back → front) squeezed horizontally"""
    x = cl(u / dur)
    if x < .5: img = BACK; sx = 1 - eio(x * 2)
    else: img = front; sx = eio((x - .5) * 2)
    sx = max(.02, sx); return img.resize((max(2, int(img.width * sx)), img.height), Image.BICUBIC)
# thermometer
TX0, TY0, TY1 = 820, 760, 1330   # tube x, top, bottom (bulb below)
def thermo(fr, level, label=None, flicker=False):
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((TX0 - 44, TY0 - 30, TX0 + 44, TY1 + 30), 44, fill=(255, 255, 255, 235), outline=(255, 255, 255, 255), width=4)
    d.ellipse((TX0 - 74, TY1 - 10, TX0 + 74, TY1 + 138), fill=(255, 255, 255, 240))
    for k in range(9):
        y = TY1 - 20 - k * (TY1 - TY0 - 40) / 8; d.line((TX0 + 46, y, TX0 + 70, y), fill=INK + (255,), width=4)
    lv = cl(level); y = TY1 - lv * (TY1 - TY0 - 10)
    col = tuple(int(a * (1 - lv) + b * lv) for a, b in zip((240, 120, 140), RED))
    if flicker: col = PLUM
    d.rounded_rectangle((TX0 - 26, y, TX0 + 26, TY1 + 20), 26, fill=col + (255,)); d.ellipse((TX0 - 56, TY1 + 8, TX0 + 56, TY1 + 120), fill=col + (255,))
    if label: paste(fr, T(label, 'n3', WHITE), TX0, TY1 + 64)
# face band from the real stream (muted)
FACE = spec['face']
def grab_face():
    x, y, w, h = FACE['crop']; s0 = FACE['s0']; dur = spec['dur'] * FACE.get('speed', 1) + .5
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(s0), '-t', str(dur), '-i', spec['src'], '-vf', f"setpts=PTS/{FACE.get('speed', 1)},fps={FPS},crop={w}:{h}:{x}:{y},scale=600:{int(600 * h / w)}", '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout; hh = int(600 * h / w); n = len(raw) // (600 * hh * 3)
    return [Image.frombuffer('RGB', (600, hh), raw[i * 600 * hh * 3:(i + 1) * 600 * hh * 3]) for i in range(n)]
FACES = grab_face()
def face_band(fr, t, big=False):
    f = FACES[min(len(FACES) - 1, int(t * FPS))]
    w, h = (520, 412) if not big else (600, 476)
    s = max(w / f.width, h / f.height); f = f.resize((int(f.width * s + 1), int(f.height * s + 1)), Image.BICUBIC)
    l, tp = (f.width - w) // 2, (f.height - h) // 2; f = rounded(f.crop((l, tp, l + w, tp + h)), 30)
    frame = Image.new('RGBA', (w + 16, h + 16), (0, 0, 0, 0)); ImageDraw.Draw(frame).rounded_rectangle((0, 0, w + 15, h + 15), 36, fill=WHITE + (255,)); frame.alpha_composite(f, (8, 8))
    return shadowed(frame, 12, 12)
CARDS = spec['cards']; FRONTS = {k: card_front(v['img']) for k, v in CARDS.items()}
SEC = spec['sections']; D = spec['dur']; NF = int(round(D * FPS))
FLASHES = [s['t0'] for s in SEC if s.get('flash')]
DARKF = Image.new('RGBA', (W, H), (40, 8, 20, 225))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(NF):
    t = i / FPS
    sec = [s for s in SEC if s['t0'] <= t][-1]; u = t - sec['t0']; kind = sec['kind']
    fr = BGS[int(t * 3) % 12].copy(); bob = 7 * math.sin(2 * math.pi * .42 * t); bob2 = 6 * math.sin(2 * math.pi * .36 * t + 1.1)
    # header: title + window
    paste(fr, pill([(spec['title'], 'h3', INK)], r=28), 640, 118)
    paste(fr, pill([(spec['window'], 'n4', WHITE)], bg=INK, r=20), 640, 206)
    # face band (top-left) + rank badge (top-right)
    if kind != 'cta': paste(fr, face_band(fr, t), 330, 450 + bob2)
    if kind in ('rank', 'hidden'):
        rk = sec['rank']; k = eo(u / .3)
        paste(fr, T('#' + str(rk), 'n0', WHITE if kind == 'rank' else (255, 230, 236)), 820, 450 + bob, .6 + .4 * k, k)
        paste(fr, T('RANK', 'n3', INK), 820, 340 + bob, 1, k)
    if kind == 'rank':
        c = CARDS[sec['card']]; inst = sec.get('instant'); uu = u + (5 if inst else 0); img = flipped(FRONTS[sec['card']], uu)
        paste(fr, shadowed(img), 330, 1080 + bob)
        lv = eo((uu - .45) / .9) * c['level']; thermo(fr, lv, c['pct'] if uu > 1.0 else None)
        cnt = int(round(c['delta_n'] * eo((uu - .45) / .9)))
        paste(fr, pill([('+$' + f'{cnt:,}', 'n1', RED)], r=30), 540, 1560 + bob2, 1, eo((uu - .4) / .3))
        paste(fr, pill([(c['was'] + '  →  ' + c['now'], 'n2', INK)], r=24), 540, 1700, 1, eo((uu - .9) / .3))
        if not SUBS: paste(fr, pill([(c['name'], 'sub', WHITE)], bg=INK, r=20), 540, 1800, 1, eo((uu - 1.1) / .3))
        if sec.get('cap'): paste(fr, pill([(sec['cap'], 'h3', WHITE)], bg=RED, r=28), 540, 700 + bob, 1, eo((u - sec.get('cap_at', .2)) / .3))
    elif kind == 'hidden':
        q = eo(u / .4)
        paste(fr, shadowed(flipped(FRONTS[sec['card']], u)), 330, 1080 + bob)
        paste(fr, pill([(spec['hidden_was'] + '  →  $ ? ? ?', 'n2', INK)], r=24), 540, 1450 + bob2, 1, eo((u - .5) / .3))
        thermo(fr, .55 + .4 * abs(math.sin(t * 5)), '???', flicker=True)
        paste(fr, pill([('كم زاد الأول؟', 'h1', WHITE)], bg=RED, r=34), 540, 1580 + bob2, 1, q)
        paste(fr, pill([('اكتب رقمك بالتعليقات', 'h3', INK)], r=26), 540, 1735, 1, eo((u - 1.0) / .3))
        if not SUBS: paste(fr, pill([(spec['hidden_name'], 'sub', WHITE)], bg=INK, r=20), 540, 1830, 1, eo((u - .6) / .3))
    elif kind == 'count':
        paste(fr, shadowed(FRONTS[spec['hidden_card']]), 330, 1080 + bob)
        n = 3 - int(u); n = max(1, n); frac = u - int(u)
        ring = Image.new('RGBA', (420, 420), (0, 0, 0, 0)); d = ImageDraw.Draw(ring)
        d.ellipse((10, 10, 410, 410), fill=(255, 255, 255, 235)); d.arc((10, 10, 410, 410), -90, -90 + 360 * (1 - frac), fill=RED + (255,), width=26)
        ring.alpha_composite(T(str(n), 'n0', INK), (210 - T(str(n), 'n0', INK).width // 2, 210 - T(str(n), 'n0', INK).height // 2))
        paste(fr, ring, 330, 1080 + bob, 1 + .06 * (1 - frac))
        thermo(fr, .55 + .4 * abs(math.sin(t * 5)), '???', flicker=True)
        paste(fr, pill([('ثبّت رقمك!', 'h1', WHITE)], bg=RED, r=34), 540, 1600 + bob2)
        paste(fr, pill([('الجواب بأول تعليق', 'h3', INK)], r=26), 540, 1750)
    elif kind == 'cta':
        paste(fr, face_band(fr, t, big=True), 540, 560 + bob2)
        order = spec.get('row', [])
        for j, key in enumerate(order):
            th = FRONTS[key].resize((170, 237), Image.BICUBIC); kk = eo((u - .2 - .12 * j) / .3)
            x = 540 + (j - 2) * 190; y = 1700 + 10 * math.sin(2 * math.pi * .5 * t + j)
            paste(fr, shadowed(th, 8, 8), x, y + 20 * (1 - kk), 1, kk)
            paste(fr, pill([('#' + str(5 - j), 'n4', WHITE)], bg=RED if key == spec['hidden_card'] else INK, r=16), x, y - 140, 1, kk)
        lines = sec['lines']
        for j, (s, f, col, d0) in enumerate(lines):
            k = eo((u - d0) / .3)
            if k > 0: paste(fr, pill([(s, f, tuple(col) if col != 'W' else WHITE)], bg=RED if j == 0 else WHITE, r=30), 540, 1020 + j * 175 + bob * (j == 0) + 14 * (1 - k), 1, k)
    # gentle camera reframes
    z = 1.0
    for ct, cz in sec.get('reframe', []):
        if u >= ct: z *= cz
    if z > 1.001:
        cw, ch = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) * .5, (W - cw) / 2 + cw, (H - ch) * .5 + ch))
    for fl in FLASHES:
        if 0 <= t - fl < .2: fr.alpha_composite(DARKF)
    fr.alpha_composite(PILL, (36, 30))
    if SUBS:
        for sb in spec['subs']:
            if sb['s'] <= t < sb['e']:
                im = T(sb['en'], 'sub', WHITE); bx = Image.new('RGBA', (im.width + 40, im.height + 14), INK + (235,)); bx.alpha_composite(im, (20, 7)); paste(fr, bx, 540, 1872)
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
