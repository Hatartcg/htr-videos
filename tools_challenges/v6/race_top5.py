"""race_top5.py — HTR «أكبر قفزات الأسعار» as a RACE (new template, 29 Nov 2026 run for Mon 30 Nov 18:30).
Idea: race-animation (idea-bank 20261123-race-animation) + lane pick «اكتب رقمك». Top: Hadi's REAL face cam from a stream
(muted, ticker never shown: crop is above it). Bottom: light race track, 5 lanes with blurred mystery cards, real 3-s countdown,
the race, then rank reveals 5→1 synced to the voice, CTA + showroom. Fonts: Lalezar / Anton / Readex Pro only. No yellow.
python3 race_top5.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
CREAM = (255, 244, 230); INK = (27, 27, 47); TOM = (233, 80, 58); TEAL = (31, 163, 154); BLUE = (47, 91, 234); SAND = (246, 226, 204); WHITE = (255, 255, 255)
LANEC = [(255, 236, 222), (236, 246, 244), (255, 236, 222), (236, 246, 244), (255, 236, 222)]
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def eio(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def ebk(x, s=1.7): x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill=INK, pad=12, box=None, r=24, stroke=0, sfill=None):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f, stroke_width=stroke); w, h = b[2] - b[0], b[3] - b[1]
    bx = 26 if box else 0
    im = Image.new('RGBA', (w + 2 * pad + 2 * bx, h + 2 * pad + bx), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    if box: dr.rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=box)
    dr.text((pad + bx - b[0], pad + bx // 2 - b[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill); return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def rounded(im, r):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255); im = im.convert('RGBA'); im.putalpha(m); return im
def shadow(im, off=10, blur=14, a=90):
    sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); m = im.getchannel('A').point(lambda v: int(v * a / 255))
    sh.paste((0, 0, 0, 255), (30 + off // 2, 30 + off), m); sh = sh.filter(ImageFilter.GaussianBlur(blur)); sh.alpha_composite(im, (30, 30)); return sh
# ---------- assets ----------
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (240, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 239, 103), 28, fill=(255, 255, 255, 240)); PILL.alpha_composite(LOGO, (20, 14))
CARDS = {}
for k, c in spec['cards'].items():
    im = Image.open(c['img']).convert('RGB'); bb = Image.eval(im.convert('L'), lambda v: 255 if v < 245 else 0).getbbox()
    if bb: im = im.crop(bb)
    CARDS[k] = {**c, 'im': rounded(im, 18)}
def card_thumb(k, h, blur=0):
    im = CARDS[k]['im']; im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    if blur: a = im.getchannel('A'); im = im.filter(ImageFilter.GaussianBlur(blur)); im.putalpha(a)
    return im
# face cam reader (muted): source 720x1280, crop the face area (top, above the old ticker)
FC = spec['face']; FACE_H = 640
class Face:
    def __init__(s):
        x, y, w, h = FC['crop']
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(FC['s0']), '-i', FC['src'], '-t', str(spec['dur'] + 1), '-vf', f'fps={FPS},crop={w}:{h}:{x}:{y},scale={W}:{int(W * h / w)}',
                                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); s.h = int(W * h / w); s.last = None
    def next(s):
        b = s.p.stdout.read(W * s.h * 3)
        if len(b) == W * s.h * 3: s.last = Image.frombytes('RGB', (W, s.h), b).convert('RGBA')
        return s.last
face = Face()
LANE_Y0, LANE_H = 780, 168; X0, XF = 170, 940
LANES = spec['lanes']  # lane i (0..4) -> card key
def lane_y(i): return LANE_Y0 + i * LANE_H + LANE_H // 2
def track(fr, t, hi=None, shown=()):
    d = ImageDraw.Draw(fr)
    for i in range(5):
        y0 = LANE_Y0 + i * LANE_H; col = LANEC[i]
        if hi == i: col = (255, 214, 200)
        d.rectangle((44, y0, W - 44, y0 + LANE_H - 6), fill=col + (255,))
        for x in range(X0 + 60, XF - 40, 70): d.rectangle((x, y0 + LANE_H // 2 - 3, x + 30, y0 + LANE_H // 2 + 1), fill=(220, 200, 185, 255))
        circ = Image.new('RGBA', (84, 84), (0, 0, 0, 0)); ImageDraw.Draw(circ).ellipse((0, 0, 83, 83), fill=INK + (255,))
        lab = timg(str(i + 1), NUM(52), fill=WHITE, pad=0); circ.alpha_composite(lab, ((84 - lab.width) // 2, (84 - lab.height) // 2 - 2))
        paste(fr, circ, 96, lane_y(i))
    for yy in range(LANE_Y0, LANE_Y0 + 5 * LANE_H, 28):  # checkered finish line
        for j in range(2):
            d.rectangle((XF + 20 + j * 14, yy + (14 if j else 0), XF + 34 + j * 14, yy + (28 if j else 14)), fill=INK + (255,))
def runner_x(i, t):
    R = spec['race']; k = CARDS[LANES[i]]; fin = k['finish']  # finish fraction 0..1 (1 = winner at the line)
    if t < R['go']: return X0
    u = (t - R['go']) / (R['end'] - R['go']); wig = .04 * math.sin(t * 7 + i * 1.7) * (1 - u) * (u < 1)
    return X0 + (XF - 60 - X0) * fin * eio(min(1, u) + wig * (u < 1))
def board_bg(fr):
    ImageDraw.Draw(fr).rectangle((0, FACE_H - 30, W, H), fill=CREAM + (255,))
def put_face(fr, t, z=1.0):
    f = face.next()
    if t < spec.get('face_freeze', 0):
        if not hasattr(face, 'still'): face.still = f
        f = face.still
    if f is None: return
    if z != 1:
        w, h = W / z, f.height / z; f = f.resize((W, f.height), Image.BICUBIC, box=((W - w) / 2, (f.height - h) / 2 * .6, (W + w) / 2, (f.height - h) / 2 * .6 + h))
    fc = f.crop((0, 0, W, FACE_H)).resize((W - 80, int(FACE_H * (W - 80) / W)), Image.LANCZOS)
    m = Image.new('L', fc.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, -40, fc.width - 1, fc.height - 1), 40, fill=255); fc.putalpha(m)
    fr.alpha_composite(fc, (40, FACE_H - fc.height - 30))

def scene_at(t):
    for sc in spec['scenes']:
        if sc['s'] <= t < sc['e']: return sc
    return spec['scenes'][-1]
def fmt(v): return f"${v:,.2f}" if v < 1000 else f"${v:,.0f}" if v % 1 == 0 else f"${v:,.2f}"
def arrow(col):
    im = Image.new('RGBA', (60, 50), (0, 0, 0, 0)); ImageDraw.Draw(im).polygon([(6, 6), (54, 6), (30, 44)], fill=col + (255,)); return im
def detail(fr, k, u, n):
    c = CARDS[k]; im = card_thumb(k, 620); paste(fr, shadow(im), 315, 1230, .9 + .1 * eo(u * 3), min(1, u * 5), rot=-4 * (1 - eo(u * 3)))
    x = 800
    paste(fr, timg(f"#{n}", NUM(170), fill=TOM, pad=0), x, 870, ebk(u * 4))
    nm = timg(c['name'], NUM(62), fill=INK, pad=0)
    if nm.width > 480: nm = nm.resize((480, int(nm.height * 480 / nm.width)), Image.LANCZOS)
    paste(fr, nm, x, 1010, a=min(1, u * 5))
    gm = timg(c['game'], TX(34), fill=(90, 90, 110), pad=0)
    if gm.width > 480: gm = gm.resize((480, int(gm.height * 480 / gm.width)), Image.LANCZOS)
    paste(fr, gm, x, 1080, a=min(1, u * 5))
    paste(fr, timg(fmt(c['before']), NUM(72), fill=(140, 140, 150), pad=0), x, 1200, a=min(1, u * 4))
    paste(fr, arrow((150, 150, 160)), x, 1285, a=min(1, u * 4))
    cur = c['before'] + (c['now'] - c['before']) * eo(min(1, max(0, u * 2.2 - .3)))
    paste(fr, timg(fmt(cur), NUM(104), fill=TEAL, pad=0), x, 1390, 1 + .08 * max(0, 1 - abs(u * 2.2 - 1.3) / .2))
    paste(fr, timg(f"+${c['now'] - c['before']:,.0f}", NUM(78), fill=WHITE, box=TOM, pad=6), x, 1545, ebk(max(0, u * 3 - 1.2)))
def ladder(fr, t, upto):
    # bottom row: the 5 lanes' cards, revealed ones sharp with their rank, others blurred
    order = spec['reveal_order']
    for j, k in enumerate(order):
        x = 175 + j * 182; rev = j < upto
        paste(fr, shadow(card_thumb(k, 170, 0 if rev else 10), 6, 8, 60), x, 1745, 1.0 if rev else .9)
        if rev: paste(fr, timg(f"#{5 - j}", NUM(40), fill=WHITE, box=INK, pad=2, r=14), x, 1655)
segs_seen = set()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', spec['audio'],
                      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
NF = int(round(spec['dur'] * FPS))
for fi in range(NF):
    t = fi / FPS; sc = scene_at(t); u = (t - sc['s']) / max(.01, sc['e'] - sc['s']); ul = t - sc['s']
    fr = Image.new('RGBA', (W, H), tuple(sc.get('bg', CREAM)) + (255,))
    zface = 1 + sum(pz[1] for pz in spec.get('punch', []) if pz[0] <= t < pz[0] + pz[2])
    put_face(fr, t, zface)
    typ = sc['type']
    if typ == 'hook':  # calm, readable: big number + the card, from frame 1
        paste(fr, timg(sc['big'], NUM(210), fill=TOM, pad=0), W / 2, 820, 1 + .02 * u)
        paste(fr, timg(sc['sub'], AR(92), fill=INK, pad=0), W / 2, 1010)
        paste(fr, shadow(card_thumb(sc['card'], 640)), W / 2, 1480, 1 + .03 * u, rot=-3)
        paste(fr, timg(sc['src'], TX(30), fill=(110, 110, 125), pad=8), W / 2, 1880)
    elif typ in ('pick', 'count', 'race'):
        hi = None
        track(fr, t, hi)
        for i in range(5):
            x = runner_x(i, t) if typ == 'race' else X0
            blur = 14 if typ != 'race' or t < spec['race']['end'] - .2 else 14 * max(0, 1 - (t - spec['race']['end'] + .2) / .4)
            paste(fr, shadow(card_thumb(LANES[i], 132, blur), 6, 8, 70), x + 40, lane_y(i), rot=-6 * math.sin(t * 14 + i) * (typ == 'race') + 5 * math.sin(t * 22 + i * 2) * (typ == 'count'))
        if typ == 'pick':
            paste(fr, timg(sc['l1'], AR(84), fill=WHITE, box=INK, pad=4), W / 2, 700, ebk(ul * 3.5))
            paste(fr, timg(sc['l2'], AR(70), fill=WHITE, box=TOM, pad=4), W / 2, 1720, ebk(max(0, ul - .5) * 3.5), rot=1.5 * math.sin(t * 5))
        elif typ == 'count':
            n = 3 - int(ul); ring = Image.new('RGBA', (320, 320), (0, 0, 0, 0)); d = ImageDraw.Draw(ring)
            d.ellipse((8, 8, 312, 312), fill=INK + (235,)); d.arc((8, 8, 312, 312), -90, -90 + 360 * (1 - min(ul, 3) / 3), fill=TOM, width=24)
            lab = timg(str(max(1, n)), NUM(190), fill=WHITE, pad=0); ring.alpha_composite(lab, ((320 - lab.width) // 2, (320 - lab.height) // 2 - 8))
            paste(fr, ring, W / 2, 1200, 1 + .15 * max(0, 1 - (ul % 1) / .22))
            paste(fr, timg(sc['l1'], AR(70), fill=WHITE, box=TOM, pad=4), W / 2, 1720)
        else:
            if t < spec['race']['go'] + .7: paste(fr, timg('GO!', NUM(200), fill=TOM, pad=0), W / 2, 1200, ebk((t - spec['race']['go']) * 4), a=max(0, 1 - (t - spec['race']['go'] - .4) / .3))
            paste(fr, timg(sc['l1'], AR(70), fill=WHITE, box=INK, pad=4), W / 2, 1720)
    elif typ == 'rank':
        k = sc['card']; detail(fr, k, ul / max(.01, sc['e'] - sc['s']) * (sc['e'] - sc['s']) / 1.6 if False else min(1, ul / 1.6), sc['n'])
        ladder(fr, t, 5 - sc['n'] + 1)
        if sc.get('tag') and ul > 1.2: paste(fr, timg(sc['tag'], AR(58), fill=WHITE, box=INK, pad=4), 290, 872, ebk((ul - 1.2) * 4))
    elif typ == 'big':
        paste(fr, shadow(card_thumb(sc['card'], 900)), W / 2 - 40, 1290, 1 + .06 * ul, rot=-3 + 2.5 * math.sin(ul * 2.2))
        paste(fr, timg(sc['l1'], NUM(150), fill=WHITE, box=TOM, pad=4), 830, 820, ebk(ul * 3.5), rot=6)
        paste(fr, timg(sc['l2'], AR(80), fill=WHITE, box=INK, pad=4), W / 2, 1790, ebk(max(0, ul - .4) * 3.5))
    elif typ == 'cta':
        for (st, txt, col, y, sz) in sc["lines"]:
            if t >= st: paste(fr, timg(txt, AR(sz), fill=WHITE if col != 'ink' else INK, box=None if col == 'ink' else {'tom': TOM, 'teal': TEAL, 'blue': BLUE, 'inkb': INK}[col], pad=6), W / 2, y, ebk((t - st) * 4))
        if not sc.get('shop'):
            for j, k in enumerate(spec['reveal_order']):
                paste(fr, shadow(card_thumb(k, 360), 8, 10, 70), 240 + j * 150, 1500 + 20 * abs(j - 2), ebk(max(0, ul - .15 * j) * 3), rot=(2 - j) * 7)
        if sc.get('shop'):
            card = Image.new('RGBA', (900, 300), (0, 0, 0, 0)); ImageDraw.Draw(card).rounded_rectangle((0, 0, 899, 299), 40, fill=WHITE + (255,), outline=INK + (255,), width=6)
            card.alpha_composite(LOGO.resize((240, 90)), (330, 26))
            for j, s in enumerate(['معرض HTR', 'أبحر الجنوبية · العليا سكوير']):
                l = timg(s, AR(60) if j == 0 else TX(42), fill=INK, pad=0); card.alpha_composite(l, ((900 - l.width) // 2, 135 + j * 78))
            paste(fr, shadow(card), W / 2, 1180, ebk(ul * 3))
            paste(fr, shadow(card_thumb('exodia', 380), 8, 10, 70), W / 2, 1530, ebk(max(0, ul - .3) * 3) * (1 + .04 * math.sin(ul * 5)), rot=-5 + 6 * math.sin(ul * 2.4))
    # flash on scene start (dark/white alternating so the cut is seen)
    fl = spec.get('flash', .22)
    if ul < fl and sc.get('flash', True) and sc is not spec['scenes'][0]:
        col = (27, 27, 47) if sc.get('dark_flash') else (255, 255, 255)
        fr = Image.alpha_composite(fr, Image.new('RGBA', (W, H), col + (int(235 * (1 - ul / fl)),)))
    fr.alpha_composite(PILL, (30, 30))
    if SUBS:
        for c in spec.get('subs', []):
            if c['s'] <= t < c['e']:
                im = timg(c['t'], TX(36), fill=WHITE, pad=8, box=INK, r=20)
                if im.width > W - 80: im = im.resize((W - 80, int(im.height * (W - 80) / im.width)), Image.LANCZOS)
                paste(fr, im, W / 2, 1880)
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('ok', OUT)
