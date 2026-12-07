"""silentfilm_stream.py — HTR stream reel as a SILENT FILM that bursts into COLOUR on the hit (7 Dec 2026, content-maker)
for Tue 8 Dec 20:30. Hook: POV text on a calm black&white push-in. Build: B&W film (sepia tone, flicker, scratches, cream
frame) speed-run of the packs with silent-film intertitle cards between, slow B&W approach, COLOUR BURST + white flash on the
hit, colour slow replay, his real reaction in colour, cream intertitle CTA card, loop back to the opening frame.
The old @HATAR_ANIME ticker (src y 466-528) is ALWAYS covered by a cream caption strip.
Palette: cream #F4EBDC, ink #1E1A16, wine #8C1C3C, teal #00968C. No yellow. Fonts: Lalezar / Anton / Readex Pro.
python3 silentfilm_stream.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
CREAM = (244, 235, 220); INK = (30, 26, 22); WINE = (140, 28, 60); TEAL = (0, 150, 140); WHITE = (255, 255, 255)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ebk(x, s=1.6): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill=INK, pad=10, box=None, r=18, stroke=0, sfill=None):
    b = ImageDraw.Draw(Image.new('RGBA', (8, 8))).textbbox((0, 0), s, font=f, stroke_width=stroke); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    if box: dr.rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=box)
    dr.text((pad - b[0], pad - b[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill); return im
def paste(base, im, cx, cy, s=1.0, a=1.0):
    if a <= 0 or s <= .01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (240, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 239, 103), 28, fill=(255, 255, 255, 245)); PILL.alpha_composite(LOGO, (20, 14))
yy, xx = np.mgrid[0:H, 0:W]
VIGA = np.clip(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2, 0, 1) ** 1.4
VIG = Image.fromarray((np.dstack([np.zeros((H, W, 3)), VIGA * 190])).astype(np.uint8), 'RGBA')
def frame_border(fr, col=CREAM, wdt=34):
    d = ImageDraw.Draw(fr); d.rectangle((0, 0, W - 1, H - 1), outline=col + (255,), width=wdt)
SRC = spec['src']
class Seg:
    def __init__(s, g):
        s.g = g; x, y, w, h = g.get('crop', [0, 0, 720, 1280])
        if g.get('freeze') is not None:
            s.still = s.grab(g['freeze'], x, y, w, h); return
        sp = g.get('speed', 1.0); d = (g['o1'] - g['o0']) * sp + .5
        vf = f'setpts=PTS/{sp},fps={FPS},crop={w}:{h}:{x}:{y},scale={W}:{H}'
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(g['s0']), '-t', str(d), '-i', SRC, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); s.last = None
    def grab(s, t, x, y, w, h):
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', SRC, '-frames:v', '1', '-vf', f'crop={w}:{h}:{x}:{y},scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        return Image.frombytes('RGB', (W, H), b).convert('RGBA')
    def next(s):
        if s.g.get('freeze') is not None: return s.still.copy()
        b = s.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: s.last = Image.frombytes('RGB', (W, H), b).convert('RGBA')
        return s.last.copy()
SEGS = spec['segments']; cur = {'i': -1, 'seg': None}
def seg_at(t):
    i = next((k for k, g in enumerate(SEGS) if g['o0'] <= t < g['o1']), len(SEGS) - 1)
    if i != cur['i']: cur['i'] = i; cur['seg'] = Seg(SEGS[i]) if SEGS[i].get('mode') not in ('title',) else None
    return SEGS[i], cur['seg']
def to_film(fr, t, calm=False):
    g = ImageOps.grayscale(fr.convert('RGB')); fl = 1 + (0 if calm else .035 * math.sin(t * 37) + .02 * math.sin(t * 91))
    g = g.point(lambda v: min(255, int(v * fl)))
    sep = ImageOps.colorize(g, (28, 22, 18), (246, 238, 222)).convert('RGBA')
    rnd = random.Random(int(t * FPS)); d = ImageDraw.Draw(sep)
    for _ in range(0 if calm else rnd.randint(1, 3)):
        x = rnd.randint(60, W - 60); d.line((x, 0, x + rnd.randint(-20, 20), H), fill=(250, 245, 235, rnd.randint(40, 110)), width=rnd.randint(1, 3))
    return sep
def intertitle(text, sub=None, lt=0.0):
    im = Image.new('RGBA', (W, H), INK + (255,)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((90, 560, W - 90, 1360), 30, fill=CREAM + (255,)); d.rounded_rectangle((120, 590, W - 120, 1330), 22, outline=WINE + (255,), width=6)
    for cx, cy in ((150, 620), (W - 150, 620), (150, 1300), (W - 150, 1300)): d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=WINE + (255,))
    tt = timg(text, AR(112), fill=INK, pad=0); paste(im, tt, W // 2, 900 if sub else 960, s=ebk(lt / .3))
    if sub: st = timg(sub, AR(64), fill=WINE, pad=0); paste(im, st, W // 2, 1110, a=eo((lt - .25) / .3))
    return im
def strip(fr, y0, y1, text):
    pad = 18; top = int(y0 - pad); h = max(int(y1 + pad) - top, 110)
    bar = Image.new('RGBA', (W, h), CREAM + (255,)); d = ImageDraw.Draw(bar); d.rectangle((0, h - 6, W, h), fill=WINE)
    if text:
        tim = timg(text, AR(min(64, int(h * .6))), fill=INK, pad=0)
        if tim.width > W - 100: tim = tim.resize((W - 100, int(tim.height * (W - 100) / tim.width)), Image.LANCZOS)
        bar.alpha_composite(tim, ((W - tim.width) // 2, (h - 6 - tim.height) // 2))
    fr.alpha_composite(bar, (0, top))
def render(t):
    g, sg = seg_at(t); lt = t - g.get('base', g['o0']); M = g.get('mode', 'bw')
    if M == 'title':
        fr = intertitle(g['title'], g.get('sub'), lt); fl = 1 + .03 * math.sin(t * 37)
        fr = Image.eval(fr.convert('RGB'), lambda v: min(255, int(v * fl))).convert('RGBA')
    else:
        fr = sg.next(); x, y, w, h = g.get('crop', [0, 0, 720, 1280]); sc = W / w
        if g.get('blur'): fr = fr.filter(ImageFilter.GaussianBlur(g['blur']))
        z = 1 + g.get('drift', 0) * lt + (g.get('burst', 0) * (1 - eo(lt / .5)))
        y0t, y1t = (466 - y) * sc, (528 - y) * sc
        if z > 1.0005:
            cw, ch = int(W / z), int(H / z); fr = fr.crop(((W - cw) // 2, (H - ch) // 2, (W - cw) // 2 + cw, (H - ch) // 2 + ch)).resize((W, H), Image.BILINEAR)
            y0t = (y0t - (H - ch) / 2) * z; y1t = (y1t - (H - ch) / 2) * z
        if M in ('bw', 'pov'): fr = to_film(fr, t, g.get('calm', False)); fr.alpha_composite(VIG)
        if -60 < y1t and y0t < H + 60: strip(fr, y0t, y1t, g.get('cap'))
        elif g.get('cap'): strip(fr, 1420, 1480, g['cap'])
        if M == 'color' and lt < .25 and g.get('flash'): fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - lt / .25)))))
        if M in ('bw', 'pov'): frame_border(fr)
        else: frame_border(fr, WHITE, 40)
        if M == 'pov' and lt >= g.get('text_at', 1.2):
            paste(fr, timg(g['pov'], AR(84), fill=INK, pad=22, box=CREAM + (245,), r=26), W // 2, 1640)
        if g.get('chip'): paste(fr, timg(g['chip'], NUM(52), fill=WHITE, pad=14, box=WINE + (255,), r=12), W - 200, 1720)
        if M == 'cta':
            fr.alpha_composite(Image.new('RGBA', (W, H), INK + (g.get('ov', 150),)))
            if t - g['o0'] < .2: fr.alpha_composite(Image.new('RGBA', (W, H), CREAM + (int(230 * (1 - (t - g['o0']) / .2)),)))
            card = Image.new('RGBA', (940, 760), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
            d.rounded_rectangle((0, 0, 939, 759), 30, fill=CREAM + (250,)); d.rounded_rectangle((24, 24, 915, 735), 22, outline=WINE + (255,), width=6)
            for k, (s, f, col, yy_) in enumerate(g['lines']):
                im = timg(s, AR(f), fill=tuple(col), pad=0)
                if im.width > 860: im = im.resize((860, int(im.height * 860 / im.width)), Image.LANCZOS)
                a = eo((lt - k * .35) / .3)
                if a > 0: paste(card, im, 470, yy_, a=a)
            paste(fr, card, W // 2, 1000 + 14 * math.sin(t * 2.2), s=ebk(lt / .35) * (1 + .015 * math.sin(t * 3.3)))
    fr.alpha_composite(PILL, (W - 310, 70))
    if SUBS:
        s = next((u['en'] for u in spec['subs'] if u['s'] <= t < u['e']), None)
        if s: paste(fr, timg(s, TX(40), fill=WHITE, pad=14, box=(0, 0, 0, 190), r=16), W // 2, H - 200)
    return fr.convert('RGB')
dur = spec['dur']; n = int(dur * FPS)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', spec['audio'],
                      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-maxrate', '9M', '-bufsize', '12M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
                      '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(n):
    p.stdin.write(render(i / FPS).tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
