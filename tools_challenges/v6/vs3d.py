"""vs3d.py — «أي كرت أغلى؟» template «3D card arena» (2 Dec 2026, content-maker). New look: two real TCGplayer card images
stand on glossy pedestals with a perspective (3D) tilt that sways, floor reflections, a light gradient room whose colour changes
every round, cards spin in/out on the Y axis between rounds, a centre VS medallion that turns into a real 3-second countdown ring.
No answer in the video (answers in the first comment). python3 vs3d.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TXT = lambda s: F('font_readex.ttf', s)
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def eio(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def ebk(x, s=1.6): x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
INK = (28, 24, 48); WHITE = (255, 255, 255)
C1 = (0, 158, 150); C2 = (236, 78, 84)
def text_img(s, f, fill=INK, pad=10):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill); return im
def pill(s, f, bg, fill=WHITE, r=40, px=34, py=14):
    t = text_img(s, f, fill, 4); im = Image.new('RGBA', (t.width + 2 * px, t.height + 2 * py), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=bg + (255,)); im.alpha_composite(t, (px, py)); return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def grad(c0, c1):
    y = np.linspace(0, 1, H)[:, None, None]; a = np.array(c0)[None, None, :] * (1 - y) + np.array(c1)[None, None, :] * y
    a = np.repeat(a, W, 1); xx = np.linspace(-1, 1, W)[None, :, None]; yy = np.linspace(-1, 1, H)[:, None, None]
    a = a + 26 * np.exp(-((xx) ** 2 * 1.4 + (yy + .25) ** 2 * 3))  # soft spotlight behind the cards
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
BGS = {k: grad(tuple(v[0]), tuple(v[1])) for k, v in spec['bgs'].items()}
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((220, 82), Image.LANCZOS)
PILL = Image.new('RGBA', (262, 112), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 261, 111), 26, fill=(255, 255, 255, 245)); PILL.alpha_composite(LOGO, (21, 15))
CW = 400
def load_card(path):
    im = Image.open(path).convert('RGB'); h = int(CW * im.height / im.width); im = im.resize((CW, h), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 18, fill=255); im.putalpha(m); return im
def tilt(card, ang, persp=.16):
    """Y-axis rotation (deg) with perspective: width x cos, the far edge shorter."""
    c = math.cos(math.radians(ang)); w = max(2, int(card.width * abs(c))); h = card.height; sh = int(h * persp * abs(math.sin(math.radians(ang))) / 2)
    out = Image.new('RGBA', (card.width, h), (0, 0, 0, 0)); x0 = (card.width - w) // 2
    if ang >= 0: quad = (x0, 0, x0, h, x0 + w, h - sh, x0 + w, sh)   # right edge further away
    else: quad = (x0, sh, x0, h - sh, x0 + w, h, x0 + w, 0)
    # map output quad <- source rect: use QUAD transform (source corners for output UL, LL, LR, UR)
    src = card.transform(card.size, Image.QUAD, (0, 0, 0, h, card.width, h, card.width, 0), Image.BICUBIC)
    coeffs = _find_coeffs([(quad[0], quad[1]), (quad[2], quad[3]), (quad[4], quad[5]), (quad[6], quad[7])], [(0, 0), (0, h), (card.width, h), (card.width, 0)])
    return card.transform(card.size, Image.PERSPECTIVE, coeffs, Image.BICUBIC)
def _find_coeffs(pa, pb):
    A = []
    for p1, p2 in zip(pa, pb):
        A.append([p1[0], p1[1], 1, 0, 0, 0, -p2[0] * p1[0], -p2[0] * p1[1]]); A.append([0, 0, 0, p1[0], p1[1], 1, -p2[1] * p1[0], -p2[1] * p1[1]])
    return np.linalg.solve(np.array(A, float), np.array(pb, float).reshape(8)).tolist()
def with_reflection(card):
    ref = card.transpose(Image.FLIP_TOP_BOTTOM).crop((0, 0, card.width, int(card.height * .35)))
    g = Image.linear_gradient('L').resize(ref.size).point(lambda v: int((255 - v) * .32)); a = ref.getchannel('A').point(lambda v: v)
    ref.putalpha(Image.fromarray((np.array(a, float) * np.array(g, float) / 255).astype(np.uint8)))
    out = Image.new('RGBA', (card.width, card.height + ref.height + 8), (0, 0, 0, 0)); out.alpha_composite(card, (0, 0)); out.alpha_composite(ref, (0, card.height + 8)); return out
def pedestal(col):
    im = Image.new('RGBA', (460, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 30, 450, 116), fill=(0, 0, 0, 55)); d.ellipse((20, 10, 440, 90), fill=col + (255,)); d.ellipse((60, 22, 400, 70), fill=tuple(min(255, c + 60) for c in col) + (255,))
    return im.filter(ImageFilter.GaussianBlur(1.2))
PED = [pedestal(C1), pedestal(C2)]
rounds = spec['rounds']
for r in rounds: r['im'] = [load_card(p) for p in r['cards']]
def badge(n, col, s=110):
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((0, 0, s - 1, s - 1), fill=col + (255,), outline=WHITE + (255,), width=7)
    t = text_img(str(n), NUM(int(s * .62)), WHITE, 0); im.alpha_composite(t, ((s - t.width) // 2, (s - t.height) // 2 - 4)); return im
D = spec['dur']; NF = int(round(D * FPS))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M',
                      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
CX = [285, 795]; CY = spec.get('cy', 900)
FB = spec.get('faceband')
if FB:
    FBH = FB['h']; FP = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(FB['s0']), '-t', str(D + 1), '-i', FB['src'], '-vf', f"fps={FPS},crop=600:{int(600 * FBH / W)}:60:{FB.get('y', 40)},scale={W}:{FBH}",
                                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    _fade = Image.linear_gradient('L').resize((W, 90)).transpose(Image.FLIP_TOP_BOTTOM)
_pr = np.random.default_rng(11); PART = [(_pr.uniform(0, W), _pr.uniform(0, H), _pr.uniform(40, 140), _pr.uniform(5, 13), _pr.uniform(0, 6.28)) for _ in range(46)]
def particles(fr, t):
    d = ImageDraw.Draw(fr)
    for x, y, v, r, ph in PART:
        yy = (y - v * t) % (H + 40) - 20; xx = x + 22 * math.sin(t * 1.3 + ph); a = int(150 + 90 * math.sin(t * 3 + ph))
        d.ellipse((xx - r, yy - r, xx + r, yy + r), fill=(255, 255, 255, a))
for i in range(NF):
    t = i / FPS
    sc = next((s for s in spec['scenes'] if s['o0'] <= t < s['o1']), spec['scenes'][-1])
    fr = BGS[sc['bg']].copy(); particles(fr, t)
    if FB:
        fb = Image.frombytes('RGB', (W, FBH), FP.stdout.read(W * FBH * 3)).convert('RGBA')
        m = Image.new('L', (W, FBH), 255); m.paste(_fade, (0, FBH - 90)); fb.putalpha(m); fr.alpha_composite(fb, (0, 0))
    if sc['type'] == 'round':
        r = rounds[sc['r']]; u = t - sc['o0']; dur = sc['o1'] - sc['o0']
        spin_in = eo(u / .45) if sc.get('spin_in') else 1; spin_out = eo((t - (sc['o1'] - .4)) / .4) if sc.get('spin_out') else 0
        for k in (0, 1):
            sway = (18 if k == 0 else -18) + 5 * math.sin(t * 1.6 + k * 2) * sc.get('sway', 1)
            ang = sway + (1 - spin_in) * (85 if k == 0 else -85) + spin_out * (85 if k == 0 else -85)
            push = sc.get('push', 0) * eio(u / dur)
            if sc.get('cd'): push += .05 * max(0, 1 - ((t - sc['cd'][0]) % 1) / .3)
            card = with_reflection(tilt(r['im'][k], ang))
            paste(fr, PED[k], CX[k], CY + 350, 1, 1)
            paste(fr, card, CX[k], CY + 70 - 8 * math.sin(t * 2.1 + k), 1 + push, 1)
            bk = badge(k + 1, C1 if k == 0 else C2); paste(fr, bk, CX[k] + (-150 if k == 0 else 150), CY - 230, 1 + .1 * max(0, 1 - ((t - sc['o0']) % 1.0) / .25) * (1 if sc.get('pulse') else 0))
            lab = pill(r['labels'][k], TXT(40), C1 if k == 0 else C2, WHITE, 26, 22, 10)
            if lab.width > 500: lab = lab.resize((500, int(lab.height * 500 / lab.width)), Image.LANCZOS)
            paste(fr, lab, CX[k], CY + 480)
        # centre medallion: VS or countdown
        cd = sc.get('cd')
        if cd and cd[0] <= t < cd[1]:
            uu = t - cd[0]; n = 3 - int(uu)
            ring = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(ring); d.ellipse((8, 8, 292, 292), fill=INK + (240,))
            d.arc((8, 8, 292, 292), -90, -90 + 360 * (1 - min(uu, 3) / 3), fill=(255, 255, 255), width=20)
            lb = text_img(str(max(1, n)), NUM(160), WHITE, 0); ring.alpha_composite(lb, ((300 - lb.width) // 2, (300 - lb.height) // 2 - 6))
            paste(fr, ring, W / 2, CY + 40, 1 + .16 * max(0, 1 - (uu % 1) / .22))
            th = pill('ثبّت جوابك!', AR(70), INK, WHITE); paste(fr, th, W / 2, 1745, 1 + .05 * math.sin(t * 8))
        else:
            vs = Image.new('RGBA', (190, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(vs); d.ellipse((0, 0, 189, 189), fill=INK + (245,), outline=WHITE + (255,), width=8)
            lb = text_img('VS', NUM(92), WHITE, 0); vs.alpha_composite(lb, ((190 - lb.width) // 2, (190 - lb.height) // 2 - 4))
            paste(fr, vs, W / 2, CY + 40, 1, 1, 6 * math.sin(t * 2))
    elif sc['type'] == 'summary':
        u = t - sc['o0']
        for k, r in enumerate(rounds):
            y = 830 + k * 265 + 16 * math.sin(t * 2.4 + k * 1.9); kk = eo((u - k * .12) / .35)
            if kk <= 0: continue
            for j in (0, 1):
                cw_ = int(150 * (1 + .08 * math.sin(t * 3.1 + k + j * 2))); c = r['im'][j].resize((cw_, int(cw_ * r['im'][j].height / r['im'][j].width)), Image.LANCZOS)
                paste(fr, c, 330 + j * 420 - (1 - kk) * 300 * (1 if j == 0 else -1), y, 1, kk, 4 * math.sin(t * 1.5 + k + j))
                paste(fr, badge(j + 1, C1 if j == 0 else C2, 74), 330 + j * 420 - 70, y - 100, kk)
            q = pill(f'الجولة {"١٢٣"[k]}: ؟', AR(52), INK, WHITE, 30, 22, 8); paste(fr, q, W / 2 + 15, y, kk * (1 + .1 * max(0, 1 - ((t + k * .33) % 1.15) / .3)))
    for o in spec['texts']:
        if o['s'] <= t < o['e']:
            k = (t - o['s']) / .25; a = min(1, max(0, k), max(0, (o['e'] - t) / .15)) if o.get('fade', True) else 1
            f = {'ar': AR, 'num': NUM, 'txt': TXT}[o.get('font', 'ar')](o['size'])
            im = pill(o['t'], f, tuple(o.get('bg', INK)), tuple(o.get('fill', WHITE)), 34, 30, 12) if o.get('bg', 1) else text_img(o['t'], f, tuple(o.get('fill', INK)))
            sc_ = ebk(k) if o.get('pop', True) else 1
            paste(fr, im, o.get('x', W / 2), o['y'], max(.01, sc_), a, o.get('rot', 0))
    paste(fr, PILL, 160, 96)
    if SUBS:
        for c in spec.get('subs', []):
            if c['s'] <= t < c['e']:
                im = text_img(c['t'], TXT(38), WHITE, 12); bx = Image.new('RGBA', (im.width + 16, im.height + 4), INK + (225,)); bx.alpha_composite(im, (8, 2))
                if bx.width > W - 60: bx = bx.resize((W - 60, int(bx.height * (W - 60) / bx.width)), Image.LANCZOS)
                paste(fr, bx, W / 2, spec.get('sub_y', 1862))
    for fl in spec.get('flashes', []):
        if fl <= t < fl + .22:
            a = 1 - (t - fl) / .22; fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(230 * a))))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
