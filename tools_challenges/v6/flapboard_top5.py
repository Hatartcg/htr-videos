"""flapboard_top5.py — HTR «أكبر قفزات الأسعار هالأسبوع (توب ٥)» as an airport SPLIT-FLAP DEPARTURES board.
New template 6 Dec 2026 (content-maker) for Mon 7 Dec 18:30. Hook: mystery/blur reveal (the #1 card blurred on frame 1
with «×7» flaps). Device: two-choice vote «بيع ولا خلّي؟» + loop ending (last frame = first frame look).
Palette: terminal charcoal #14171C, flap #23272E, white, mint #2BD9A0, coral #FF5A5F, sky #5AB8FF. No yellow graphics.
Fonts: Lalezar (Arabic titles) / Anton (Latin + numbers) / Readex Pro (body).
python3 flapboard_top5.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
BG = (20, 23, 28); FLAP = (35, 39, 46); FLAP2 = (28, 31, 37); WHITE = (245, 246, 248); GREY = (140, 148, 160)
MINT = (43, 217, 160); CORAL = (255, 90, 95); SKY = (90, 184, 255)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ebk(x, s=1.6): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def tsize(s, f):
    b = ImageDraw.Draw(Image.new('RGBA', (8, 8))).textbbox((0, 0), s, font=f); return b
def timg(s, f, fill=WHITE, pad=10, box=None, r=20, stroke=0, sfill=None):
    b = ImageDraw.Draw(Image.new('RGBA', (8, 8))).textbbox((0, 0), s, font=f, stroke_width=stroke); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    if box: dr.rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=box)
    dr.text((pad - b[0], pad - b[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill); return im
def paste(base, im, cx, cy, s=1.0, a=1.0):
    if a <= 0 or s <= .01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def rounded(im, r):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255); im = im.convert('RGBA'); im.putalpha(m); return im
# ---- assets
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (240, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 239, 103), 28, fill=(255, 255, 255, 240)); PILL.alpha_composite(LOGO, (20, 14))
CARDS = spec['cards']; ORDER = spec['order']  # order: rank1..rank5 keys
for k, c in CARDS.items():
    im = Image.open(c['img']).convert('RGB'); c['im'] = rounded(im, int(im.width * .035))
CH = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789$+,.'
# ---- split-flap tile row: text flips char by char from random to target
def flap_text(s, t, t0, w_char=46, h=70, font=None, col=WHITE, dur=.5, seed=0):
    font = font or NUM(54); n = len(s); im = Image.new('RGBA', (n * (w_char + 4), h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, ch in enumerate(s):
        x = i * (w_char + 4); d.rounded_rectangle((x, 0, x + w_char, h - 1), 6, fill=FLAP)
        d.line((x, h // 2, x + w_char, h // 2), fill=BG, width=2)
        ti = t0 + i * .035; u = (t - ti) / dur
        if t < t0: c = ' '
        elif u < 1 and ch != ' ': c = CH[(int((t - ti) * 40) * 7 + i * 13 + seed) % len(CH)]
        else: c = ch
        if c.strip():
            b = d.textbbox((0, 0), c, font=font); cw = b[2] - b[0]; chh = b[3] - b[1]
            d.text((x + (w_char - cw) / 2 - b[0], (h - chh) / 2 - b[1]), c, font=font, fill=col)
    return im
def flipping(t, t0, n, dur=.5): return t0 <= t < t0 + dur + n * .035
# ---- board rows
ROW_Y0, ROW_H = 330, 118
FOCUS = [False]
def board(fr, t, shown):
    if FOCUS[0]: return
    d = ImageDraw.Draw(fr)
    hd = timg('PRICE DEPARTURES', NUM(46), fill=GREY, pad=0); fr.alpha_composite(hd, (60, 250))
    sub = timg('TCGplayer · 28 NOV - 5 DEC', NUM(34), fill=GREY, pad=0); fr.alpha_composite(sub, (W - 60 - sub.width, 258))
    for i in range(5):
        rank = 5 - i; y = ROW_Y0 + i * ROW_H
        d.rounded_rectangle((44, y, W - 44, y + ROW_H - 14), 14, fill=FLAP2)
        k = ORDER[rank - 1]; c = CARDS[k]; t0 = shown.get(rank)
        rk = flap_text(str(rank), t, -1, w_char=56, h=84, font=NUM(64), col=SKY); fr.alpha_composite(rk, (60, y + 10))
        if t0 is None or t < t0:
            q = flap_text('???????', t, -1, w_char=46, h=70, font=NUM(52), col=GREY); fr.alpha_composite(q, (150, y + 17)); continue
        nm = flap_text(c['short'], t, t0, w_char=40, h=70, font=NUM(46), seed=rank); fr.alpha_composite(nm, (150, y + 17))
        dl = flap_text(c['delta'], t, t0 + .25, w_char=40, h=70, font=NUM(46), col=MINT, seed=rank * 3)
        fr.alpha_composite(dl, (W - 60 - dl.width, y + 17))
# ---- featured card on the right/bottom «gate»
def card_img(k, h, blur=0):
    im = CARDS[k]['im']; im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    if blur: a = im.getchannel('A'); im = im.filter(ImageFilter.GaussianBlur(blur)); im.putalpha(a)
    return im
def glow(im, col, rad=40):
    g = Image.new('RGBA', (im.width + 2 * rad, im.height + 2 * rad), (0, 0, 0, 0)); m = Image.new('L', g.size, 0)
    m.paste(im.getchannel('A'), (rad, rad)); m = m.filter(ImageFilter.GaussianBlur(rad / 2)); g.paste(col + (255,), (0, 0), m.point(lambda v: int(v * .7)))
    g.alpha_composite(im, (rad, rad)); return g
def wasnow(a, b):
    i1 = timg(a, NUM(56), fill=(200, 205, 215), pad=0); i2 = timg(b, NUM(56), fill=MINT, pad=0)
    w = i1.width + i2.width + 110; h = max(i1.height, i2.height) + 30
    im = Image.new('RGBA', (w + 30, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, im.width - 1, h - 1), 18, fill=(0, 0, 0, 200))
    im.alpha_composite(i1, (15, (h - i1.height) // 2)); ax = 15 + i1.width + 25; ay = h // 2
    d.line((ax, ay, ax + 55, ay), fill=WHITE, width=8); d.polygon([(ax + 60, ay), (ax + 38, ay - 16), (ax + 38, ay + 16)], fill=WHITE)
    im.alpha_composite(i2, (15 + i1.width + 110, (h - i2.height) // 2)); return im
SC = spec['scenes']
def bg_frame():
    fr = Image.new('RGBA', (W, H), BG + (255,)); d = ImageDraw.Draw(fr)
    for y in range(0, H, 6): d.line((0, y, W, y), fill=(23, 26, 31, 255))
    return fr
BASE = bg_frame()
def bg_focus():
    fr = Image.new('RGBA', (W, H), (16, 52, 64, 255)); d = ImageDraw.Draw(fr)
    for y in range(0, H, 6): d.line((0, y, W, y), fill=(19, 58, 71, 255))
    return fr
BASE2 = bg_focus()
def sub_line(fr, s):
    if not SUBS or not s: return
    im = timg(s, TX(40), fill=WHITE, pad=14, box=(0, 0, 0, 170), r=16); paste(fr, im, W // 2, H - 250)
def render(t):
    sc = next((s for s in SC if s['s'] <= t < s['e']), SC[-1]); fr = (BASE2 if sc.get('focus') else BASE).copy(); typ = sc['type']; lt = t - sc.get('base', sc['s'])
    shown = {int(k): v for k, v in spec['reveal'].items()}
    zoom = sc.get('zoom', 1.0); FOCUS[0] = bool(sc.get('focus'))
    if FOCUS[0]: zoom = 1.14
    if typ == 'hook':
        k = ORDER[0]; ci = card_img(k, 980, blur=26 if not sc.get('clear') else 0)
        paste(fr, glow(ci, CORAL, 50), W // 2, 1060, s=zoom)
        q = timg('?', NUM(420), fill=WHITE, pad=0, stroke=6, sfill=BG); paste(fr, q, W // 2, 1040, a=.9)
        x7 = flap_text('X7', t, -9, w_char=110, h=160, font=NUM(140), col=CORAL); paste(fr, x7, W // 2, 330)
        d3 = flap_text('+$3,000', t, -9, w_char=78, h=120, font=NUM(100), col=MINT, seed=5); paste(fr, d3, W // 2, 520)
        l1 = timg(sc['ar'], AR(96), fill=WHITE, pad=10); paste(fr, l1, W // 2, 1640)
    elif typ == 'title':
        board(fr, t, {}); a = eo(lt / .3)
        tl = timg('أكبر ٥ قفزات أسعار', AR(92), fill=WHITE, pad=16, box=CORAL + (255,), r=26); paste(fr, tl, W // 2, 1150, s=.9 + .1 * ebk(lt / .4), a=a)
        t2 = timg('هالأسبوع', AR(84), fill=WHITE, pad=6); paste(fr, t2, W // 2, 1300, a=a)
        t3 = timg('من بوكيمون لـ Riftbound', TX(46), fill=GREY, pad=6); paste(fr, t3, W // 2, 1420, a=eo((lt - .3) / .3))
    elif typ == 'rank':
        rank = sc['rank']; k = ORDER[rank - 1]; c = CARDS[k]; board(fr, t, {r: v for r, v in shown.items() if v <= t})
        hh = 900 if rank > 1 else 960; ci = card_img(k, hh, blur=(22 if (rank == 1 and lt < .7) else 0))
        p = eo(lt / .35); cx = W // 2 + (1 - p) * 700
        paste(fr, glow(ci, MINT if rank > 1 else CORAL, 40), cx, 1090 + 140, s=zoom)
        tag = timg(c['delta'], NUM(110), fill=BG, pad=18, box=MINT + (255,), r=22)
        paste(fr, tag, W // 2 + 250, 1500, s=ebk((lt - .35) / .3) if lt > .35 else 0)
        wn = wasnow(c['was'], c['now'])
        paste(fr, wn, W // 2, 1640 + 30, a=eo((lt - .5) / .3))
        gm = timg(c['game'], TX(36), fill=WHITE, pad=10, box=(0, 0, 0, 170), r=14); paste(fr, gm, W // 2, 690 + 0 * lt, a=0)
        nmimg = timg(c['name'], NUM(52), fill=WHITE, pad=12, box=(0, 0, 0, 200), r=16); paste(fr, nmimg, W // 2, 1780, a=eo((lt - .2) / .3))
        if rank == 1:
            x7 = timg('X7', NUM(170), fill=CORAL, pad=0, stroke=8, sfill=BG); paste(fr, x7, W // 2 - 300, 1450, s=ebk((lt - 1.0) / .3) if lt > 1.0 else 0)
            if .7 <= lt < .82: fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - (lt - .7) / .12)))))
    elif typ == 'guess':
        board(fr, t, {r: v for r, v in shown.items() if v <= t})
        ci = card_img(ORDER[0], 860, blur=26); paste(fr, glow(ci, CORAL, 45), W // 2, 1230, s=1 + .02 * lt)
        q = timg('?', NUM(380), fill=WHITE, pad=0, stroke=6, sfill=BG); paste(fr, q, W // 2, 1210, a=.9 if lt < 1.2 else 0)
        h1 = timg('خمّن الكرت الأول!', AR(96), fill=WHITE, pad=18, box=CORAL + (255,), r=28); paste(fr, h1, W // 2, 1000, s=ebk(lt / .3))
        for j, (txt, col) in enumerate([('بوكيمون قديم', SKY), ('X7', CORAL), ('+$3,000', MINT)]):
            ch = timg(txt, AR(56) if j == 0 else NUM(60), fill=BG, pad=14, box=col + (255,), r=20)
            paste(fr, ch, W // 2 + (j - 1) * 300, 1700, s=ebk((lt - .4 - j * .15) / .3) if lt > .4 + j * .15 else 0)
        if FOCUS[0]:  # rotating light rays behind the countdown (motion during the silent think-time)
            rays = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(rays)
            for k in range(12):
                a0 = math.radians(k * 30 + lt * 70); a1 = a0 + math.radians(12)
                dr.polygon([(W / 2, 1230), (W / 2 + 1600 * math.cos(a0), 1230 + 1600 * math.sin(a0)), (W / 2 + 1600 * math.cos(a1), 1230 + 1600 * math.sin(a1))], fill=(43, 217, 160, 40))
            fr.alpha_composite(rays); paste(fr, glow(ci, CORAL, 45), W // 2, 1230, s=1 + .03 * math.sin(lt * 9))
        cs = 1.2  # countdown starts 1.2 s into the scene: 3 . 2 . 1
        if cs <= lt < cs + 3:
            n_ = 3 - int(lt - cs); fl = (lt - cs) % 1
            ring = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(ring)
            d.ellipse((10, 10, 290, 290), fill=(0, 0, 0, 200)); d.arc((10, 10, 290, 290), -90, -90 + 360 * (1 - fl), fill=MINT, width=18)
            nn = timg(str(n_), NUM(170), fill=WHITE, pad=0); ring.alpha_composite(nn, ((300 - nn.width) // 2, (300 - nn.height) // 2 - 6))
            paste(fr, ring, W // 2, 1230, s=1 + .15 * (1 - eo(fl / .25)))
        if lt >= cs + 3:
            a1 = timg('اكتب اسمه بالتعليقات', AR(80), fill=WHITE, pad=16, box=(0, 0, 0, 215), r=24); paste(fr, a1, W // 2, 1230, s=ebk((lt - cs - 3) / .25))
            a2 = timg('الجواب بأول تعليق', AR(56), fill=MINT, pad=6); paste(fr, a2, W // 2, 1350, a=eo((lt - cs - 3.1) / .2))
    elif typ == 'cta':
        board(fr, t, shown)
        q = timg('لو عندك واحد منهم..', AR(78), fill=WHITE, pad=8); paste(fr, q, W // 2, 1060)
        b1 = timg('بيع', AR(120), fill=BG, pad=26, box=CORAL + (255,), r=36); b2 = timg('خلّي', AR(120), fill=BG, pad=26, box=MINT + (255,), r=36)
        pulse = 1 + .04 * math.sin(lt * 8)
        paste(fr, b1, W // 2 + 210, 1300, s=ebk(lt / .3) * pulse); paste(fr, b2, W // 2 - 210, 1300, s=ebk((lt - .1) / .3) * (2 - pulse))
        o = timg('ولا', AR(70), fill=GREY, pad=4); paste(fr, o, W // 2, 1300)
        c1 = timg('اكتب «بيع» أو «خلّي» بالتعليقات 👇'.replace(' 👇', ''), AR(64), fill=WHITE, pad=12, box=(0, 0, 0, 200), r=20); paste(fr, c1, W // 2, 1490, a=eo((lt - .9) / .3))
        c2 = timg('احفظ  ·  تابع HTR', AR(58), fill=MINT, pad=6); paste(fr, c2, W // 2, 1620, a=eo((lt - 4.2) / .3))
    elif typ == 'show':
        board(fr, t, shown)
        s1 = timg('زورونا', AR(110), fill=WHITE, pad=10); paste(fr, s1, W // 2, 1090, s=ebk(lt / .3))
        s2 = timg('معرض HTR', AR(96), fill=BG, pad=20, box=MINT + (255,), r=28); paste(fr, s2, W // 2, 1260, s=1 + .05 * math.sin(lt * 6), a=eo((lt - .3) / .3))
        s3 = timg('أبحر الجنوبية · العليا سكوير · جدة', AR(60), fill=WHITE, pad=8); paste(fr, s3, W // 2, 1400, a=eo((lt - .7) / .3))
    elif typ == 'loop':
        k = ORDER[0]; ci = card_img(k, 980, blur=26); paste(fr, glow(ci, CORAL, 50), W // 2, 1060, a=eo(lt / .4))
        q = timg('?', NUM(420), fill=WHITE, pad=0, stroke=6, sfill=BG); paste(fr, q, W // 2, 1040, a=.9 * eo(lt / .4))
        x7 = flap_text('X7', t, sc['s'], w_char=110, h=160, font=NUM(140), col=CORAL); paste(fr, x7, W // 2, 330)
        d3 = flap_text('+$3,000', t, sc['s'] + .2, w_char=78, h=120, font=NUM(100), col=MINT, seed=5); paste(fr, d3, W // 2, 520)
    # logo always
    # documentary push-in on every scene (motivated: the camera leans into the board); hook slower = calm 1-3 s
    z = sc.get('zoomall', 1.0) * (1 + (sc.get('drift', .018)) * lt)
    if z > 1.0005:
        cw, chh = int(W / z), int(H / z); fr = fr.crop(((W - cw) // 2, (H - chh) // 2, (W - cw) // 2 + cw, (H - chh) // 2 + chh)).resize((W, H), Image.BILINEAR)
    fr.alpha_composite(PILL, (W - 240 - 36, 60))
    sub_line(fr, next((s['en'] for s in spec.get('subs', []) if s['s'] <= t < s['e']), None))
    return fr.convert('RGB')
dur = spec['dur']; n = int(dur * FPS)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', spec['audio'],
                      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                      '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(n):
    p.stdin.write(render(i / FPS).tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
