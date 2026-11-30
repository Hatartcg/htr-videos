"""doc_pricetag.py — HTR «خمّن السعر: قبل شهر… واليوم؟» template. New 30 Nov 2026.
Look: documentary slow push-ins on REAL HTR showroom footage (Hadi at the 30th-celebration wall, local tournament tables),
emerald/bone/cyan grade, the card flips in like a physical card with a paper price tag on a string («30 OCT · $428»),
English A/B/C option pills, a real 3-second ring countdown on the card, NO answer in the video.
python3 doc_pricetag.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s); TXR = lambda s: F('font_readex.ttf', s)
EM, EMD, BONE, CY, LIL, INK = (14, 92, 70), (8, 46, 36), (246, 241, 232), (0, 200, 240), (185, 166, 255), (10, 26, 20)
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ebk(x, s=1.6): x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill=BONE, pad=10, box=None, r=22, stroke=0, sfill=INK):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f, stroke_width=stroke); w, h = b[2] - b[0], b[3] - b[1]
    px = pad + (18 if box else 0)
    im = Image.new('RGBA', (w + 2 * px, h + 2 * pad), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    if box: dr.rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=box)
    dr.text((px - b[0], pad - b[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill); return im
def paste(base, im, cx, cy, s=1.0, a=1.0, sx=1.0, rot=0):
    if a <= 0 or s <= 0: return
    w, h = int(im.width * s * sx), int(im.height * s)
    if w < 2 or h < 2: return
    if (w, h) != im.size: im = im.resize((w, h), Image.LANCZOS)
    if rot: im = im.rotate(rot, Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
# ---------- real footage backdrop ----------
def load_shot(sh):
    w, h = W, H; n = int(round((sh['e'] - sh['s']) * FPS)) + 2
    sp = sh.get('speed', 1.0); dur = (sh['e'] - sh['s']) * sp + .2
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(sh['src_s']), '-t', str(dur), '-i', sh['src'], '-vf',
           f"setpts=PTS/{sp},fps={FPS},scale={w}:{h}", '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    return a
GRAD = np.zeros((H, W, 1), np.float32)
for y in range(H):
    top = max(0, 1 - y / 520) ** 1.4; bot = min(1, max(0, (y - 1150) / 160))
    GRAD[y] = min(.97, .34 + .55 * top + .63 * bot)
EMF = np.array(EMD, np.float32).reshape(1, 1, 3)
shots = spec['shots']; cache = {}
def backdrop(t):
    for i, sh in enumerate(shots):
        if sh['s'] <= t < sh['e'] or i == len(shots) - 1: break
    if i not in cache:
        cache.clear(); cache[i] = load_shot(sh)
    fr = cache[i]; k = min(len(fr) - 1, int((t - sh['s']) * FPS)); a = fr[k].astype(np.float32)
    z = sh.get('z0', 1.0) + (sh.get('z1', 1.06) - sh.get('z0', 1.0)) * min(1, (t - sh['s']) / max(.1, sh['e'] - sh['s']))
    im = Image.fromarray(a.astype(np.uint8))
    if z != 1:
        cw, ch = int(W / z), int(H / z); cx, cy = sh.get('cx', .5), sh.get('cy', .45)
        x0 = int((W - cw) * cx); y0 = int((H - ch) * cy); im = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR)
    a = np.asarray(im).astype(np.float32)
    g = sh.get('dim', 1.0)
    a = a * (1 - GRAD * g) + EMF * GRAD * g
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
# ---------- assets ----------
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA'); LOGO = LOGO.resize((210, int(210 * LOGO.height / LOGO.width)), Image.LANCZOS)
PILL = Image.new('RGBA', (LOGO.width + 44, LOGO.height + 30), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, PILL.width - 1, PILL.height - 1), 26, fill=BONE + (255,)); PILL.alpha_composite(LOGO, (22, 15))
CW = 520
def mkcard(path):
    im = Image.open(path).convert('RGBA'); h = int(im.height * CW / im.width); im = im.resize((CW, h), Image.LANCZOS)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CW, h), 24, fill=255); im.putalpha(m)
    base = Image.new('RGBA', (CW + 90, h + 90), (0, 0, 0, 0)); sh = Image.new('RGBA', base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((45, 62, 45 + CW, 62 + h), 26, fill=(0, 0, 0, 150)); base.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20)))
    base.alpha_composite(im, (45, 45)); return base
def mkback(h):
    im = Image.new('RGBA', (CW + 90, h + 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((45, 45, 45 + CW, 45 + h), 24, fill=EM + (255,)); d.rounded_rectangle((62, 62, 28 + CW, 28 + h), 18, outline=BONE + (255,), width=6)
    for k in range(0, CW + h, 54): d.line((62 + k, 62, 62 + k - h, 62 + h), fill=CY + (40,), width=8)
    paste(im, PILL, im.width / 2, im.height / 2, 1.1); return im
def mktag(date, price):
    t = Image.new('RGBA', (300, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(t)
    d.polygon([(40, 0), (300, 0), (300, 190), (40, 190), (0, 95)], fill=BONE + (255,)); d.ellipse((22, 83, 46, 107), fill=INK + (255,))
    a = timg(date, NUM(40), fill=EM, pad=0); t.alpha_composite(a, (70, 18))
    b = timg(price, NUM(92), fill=INK, pad=0); t.alpha_composite(b, (66, 68)); return t
cards = {}
for r in spec['rounds']:
    c = mkcard(r['img']); cards[r['img']] = (c, mkback(c.height - 90), mktag(r['tag_date'], r['before']))
def opt(letter, price, hi=0.0):
    w, h = 620, 104; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    col = tuple(int(BONE[i] * (1 - hi) + CY[i] * hi) for i in range(3))
    d.rounded_rectangle((0, 0, w - 1, h - 1), 52, fill=col + (255,)); d.ellipse((10, 10, 94, 94), fill=EM + (255,))
    L = timg(letter, NUM(58), fill=BONE, pad=0); im.alpha_composite(L, (52 - L.width // 2, 50 - L.height // 2 - 4))
    P = timg(price, NUM(66), fill=INK, pad=0); im.alpha_composite(P, (360 - P.width // 2, 50 - P.height // 2 - 4)); return im
def ring(n, p):
    s = 330; im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, s - 1, s - 1), fill=INK + (215,)); d.arc((14, 14, s - 15, s - 15), -90, -90 + 360 * (1 - p), fill=CY + (255,), width=22)
    T = timg(str(n), NUM(190), fill=BONE, pad=0); im.alpha_composite(T, ((s - T.width) // 2, (s - T.height) // 2 - 10)); return im
SUBS_L = spec.get('subs', [])
FRAME = Image.new('RGBA', (W, H), EMD + (255,)); _m = Image.new('L', (W, H), 255); ImageDraw.Draw(_m).rounded_rectangle((26, 26, W - 27, H - 27), 40, fill=0)
FRAME.putalpha(_m); ImageDraw.Draw(FRAME).rounded_rectangle((26, 26, W - 27, H - 27), 40, outline=CY + (255,), width=4)
def subs(fr, t):
    for s in SUBS_L:
        if s['s'] <= t < s['e']:
            paste(fr, timg(s['t'], TX(38), fill=INK, pad=10, box=BONE + (235,), r=18), W / 2, 1765)
def frame(t):
    fr = backdrop(t)
    sc = next((s for s in spec['scenes'] if s['s'] <= t < s['e']), spec['scenes'][-1])
    u = t - sc['s']
    if sc['type'] == 'round':
        r = spec['rounds'][sc['r']]; c, bk, tag = cards[r['img']]
        fl = sc.get('flip', None)
        # header
        paste(fr, timg('GUESS THE PRICE', NUM(54), fill=CY, pad=0), W / 2, 228)
        paste(fr, timg(sc.get('head', 'خمّن السعر'), AR(70), fill=BONE, pad=4), W / 2, 312)
        cy = 830 + 8 * math.sin(t * 1.4)
        if fl is not None and u < fl + .5:
            p = (u - fl) / .5
            if p < 0: paste(fr, bk, W / 2, cy, 1.0, sx=1.0)
            elif p < .5: paste(fr, bk, W / 2, cy, 1.0, sx=max(.02, 1 - 2 * p))
            else: paste(fr, c, W / 2, cy, 1.0 + .04 * (1 - eo((p - .5) * 2)), sx=max(.02, (p - .5) * 2))
        else:
            paste(fr, c, W / 2, cy, 1.0 + .01 * u)
        tg = sc.get('tag', 0)
        if u >= tg:
            k = eo((u - tg) / .35); paste(fr, tag, 840, 470 + 40 * (1 - k), 1.0, a=k, rot=-9 + 3 * math.sin(t * 2))
            paste(fr, timg('قبل شهر', AR(46), fill=BONE, pad=4, box=EM + (240,), r=16), 860, 600, a=k)
        paste(fr, timg(r['name'], NUM(58), fill=BONE, pad=2), W / 2, 1222)
        paste(fr, timg(r['set'], TXR(34), fill=(200, 230, 220), pad=2), W / 2, 1282)
        oa = sc.get('opts', 99)
        if u < oa:
            paste(fr, timg('$ ? ? ?', NUM(160), fill=CY, pad=0), W / 2, 1480 + 6 * math.sin(t * 3))
            paste(fr, timg('كم صار اليوم؟', AR(66), fill=BONE, pad=4), W / 2, 1625)
        if u >= oa:
            paste(fr, timg('واليوم كم؟', AR(56), fill=INK, pad=6, box=CY + (255,), r=20), 250, 600, a=eo((u - oa) / .3), rot=6)
            for i, (L, P) in enumerate(zip('ABC', r['opts'])):
                k = eo((u - oa - .12 * i) / .3); hi = 0.0
                cd = sc.get('count')
                if cd is not None and cd <= u < cd + 3: hi = .35 + .35 * math.sin((u - cd) * 6 + i * 2)
                paste(fr, opt(L, P, max(0, hi)), W / 2 + 80 * (1 - k), 1385 + 122 * i, 1.0, a=k)
        cd = sc.get('count')
        if cd is not None and cd <= u < cd + 3:
            n = 3 - int(u - cd); p = (u - cd) % 1
            paste(fr, ring(n, p), W / 2, cy, 1.0 + .12 * (1 - eo(p / .25)))
            paste(fr, timg('ثبّت حرفك!', AR(58), fill=BONE, pad=6, box=EM + (245,), r=20), W / 2, 1105)
    elif sc['type'] == 'cta':
        paste(fr, timg('اكتب حروفك الثلاثة', AR(84), fill=BONE, pad=6), W / 2, 330)
        bx = Image.new('RGBA', (150, 170), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, 149, 169), 26, fill=BONE + (255,))
        q = timg('?', NUM(120), fill=EM, pad=0); bx.alpha_composite(q, ((150 - q.width) // 2, (170 - q.height) // 2 - 8))
        for i in range(3):
            k = ebk((u - .1 * i) / .4); paste(fr, bx, W / 2 + (i - 1) * 190, 560, max(.01, k))
        for i, (nm, x) in enumerate(zip(['1', '2', '3'], [-190, 0, 190])):
            paste(fr, timg(nm, NUM(40), fill=CY, pad=0), W / 2 + x, 680)
        paste(fr, timg('الجواب بأول تعليق', AR(62), fill=INK, pad=8, box=CY + (255,), r=22), W / 2, 820, a=eo((u - .3) / .3))
        for i, s in enumerate(sc.get('lines', [])):
            if u >= s['at']:
                k = eo((u - s['at']) / .3); paste(fr, timg(s['t'], AR(s.get('size', 60)), fill=BONE, pad=8, box=EM + (240,), r=22), W / 2 + 60 * (1 - k), 1010 + 130 * i, a=k)
    elif sc['type'] == 'end':
        k = ebk(u / .5)
        paste(fr, PILL, W / 2, 760, 2.3 * max(.05, k) * (1 + .03 * math.sin(u * 5)), rot=2 * math.sin(u * 2.2))
        for j in range(14):
            a = j / 14 * 2 * math.pi + u * .8; rr = 430 + 30 * math.sin(u * 3 + j)
            paste(fr, timg('✦' if False else '•', NUM(60), fill=CY if j % 2 else LIL, pad=0), W / 2 + rr * math.cos(a), 760 + rr * .55 * math.sin(a))
        paste(fr, timg('معرضنا: أبحر الجنوبية · العليا سكوير', AR(54), fill=BONE, pad=8, box=EM + (240,), r=22), W / 2, 1040, a=eo((u - .2) / .3))
        paste(fr, timg('تابع HTR · لايك · احفظ', AR(56), fill=INK, pad=8, box=CY + (255,), r=22), W / 2, 1180, a=eo((u - .4) / .3))
    if sc['type'] != 'end':
        paste(fr, timg(spec['source'], TXR(27), fill=(205, 225, 215), pad=2), W / 2, 1858)
    for (pt, amt, pd) in spec.get('punch', []):
        if pt <= t < pt + pd:
            cw, ch = int(W / amt), int(H / amt); fr = fr.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BICUBIC)
    paste(fr, PILL, W / 2, 112)
    if SUBS: subs(fr, t)
    fr.alpha_composite(FRAME)
    return fr.convert('RGB')
DUR = spec['dur']; NF = int(DUR * FPS)
import os
if os.environ.get('STILLS'):
    ims = [frame(float(x)).resize((270, 480)) for x in os.environ['STILLS'].split(',')]
    sheet = Image.new('RGB', (270 * len(ims), 480))
    for i, im in enumerate(ims): sheet.paste(im, (270 * i, 0))
    sheet.save(OUT); print('stills', OUT); sys.exit()
p =subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(NF):
    p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait(); print('ok', OUT)
