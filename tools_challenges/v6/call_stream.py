"""call_stream.py — stream reel framed as a VIDEO CALL «HTR · مكالمة فيديو» (10 Dec 2026, content-maker) for Sun 13 Dec 20:30.
Mint→peach gradient, a phone in the middle with a live call UI (caller name, running call timer, mute/camera/end buttons),
Hadi's face cam on top of the call screen and his hands/cards below (crops avoid the old ticker band y≈466–528), chat bubbles
popping beside the phone, a big speed-run stopwatch in fast segments. python3 call_stream.py spec.json out.mp4 [--subs]
spec: {audio, dur, src, segs:[{t0,t1,s0,speed,face?:[s0,speed],bubble?,bubble_en?,watch?,slow?}], cuts, flashes, end_lines, ...}"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s); TXL = lambda s: F('font_readex.ttf', s)
WHITE = (255, 255, 255); INK = (20, 34, 44); MINT = (150, 214, 196); PEACH = (247, 184, 160); GREEN = (40, 196, 110); RED = (232, 52, 70); BLUE = (40, 110, 240)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ebk(x, s=1.6): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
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
    if k not in TXC: TXC[k] = timg(s, {'h1': AR(92), 'h2': AR(68), 'h3': AR(52), 'h4': AR(42), 'sub': TX(30), 'big': NUM(150), 'en': NUM(56), 'en2': NUM(38), 'lab': NUM(30), 'tiny': TXL(26)}[f], col, 10, stroke, sfill)
    return TXC[k]
def bubble(s, right=True, col=BLUE):
    t = T(s, 'h4', WHITE); im = Image.new('RGBA', (t.width + 50, t.height + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 16), 26, fill=col + (250,))
    tx = im.width - 40 if right else 20; d.polygon([(tx, im.height - 18), (tx + 20, im.height - 1), (tx + 6, im.height - 18)], fill=col + (250,))
    im.alpha_composite(t, (25, 12)); return im
yy, xx = np.mgrid[0:H, 0:W]
def grad(shift=0.0):
    k = np.clip((yy / H + .25 * np.sin(xx / W * 3 + shift)), 0, 1)[..., None]
    a = np.array(MINT)[None, None, :] * (1 - k) + np.array(PEACH)[None, None, :] * k
    return Image.fromarray(a.astype(np.uint8)).convert('RGBA')
BGS = [grad(k * .5) for k in range(8)]
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
PH = (150, 150, 930, 1790)                     # phone body
FACE = (180, 300, 900, 706); HAND = (180, 716, 900, 1236)
def phone():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((PH[0] + 14, PH[1] + 20, PH[2] + 14, PH[3] + 20), 80, fill=(0, 0, 0, 60))
    d.rounded_rectangle(PH, 80, fill=(24, 26, 30, 255)); d.rounded_rectangle((PH[0] + 18, PH[1] + 18, PH[2] - 18, PH[3] - 18), 64, fill=(12, 14, 18, 255))
    d.rounded_rectangle((470, 170, 610, 200), 15, fill=(0, 0, 0, 255))
    return im
PHONE = phone()
def mask(r, rad=30):
    m = Image.new('L', (r[2] - r[0], r[3] - r[1]), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), rad, fill=255); return m
FM, HM = mask(FACE), mask(HAND)
FS = (FACE[2] - FACE[0], FACE[3] - FACE[1]); HS = (HAND[2] - HAND[0], HAND[3] - HAND[1])
FCROP = (720, int(720 * FS[1] / FS[0]), 0, 30); HCROP = (720, int(720 * HS[1] / HS[0]), 0, 548)
assert FCROP[3] + FCROP[1] <= 462 and HCROP[3] >= 532
SRC = spec['src']
def reader(s0, dur, speed, crop, size):
    cw, ch, cx, cy = crop
    vf = f"crop={cw}:{ch}:{cx}:{cy},setpts=PTS/{speed},scale={size[0]}:{size[1]},fps={FPS},eq=saturation=1.1:contrast=1.05"
    pr = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', str(s0), '-t', str(dur * speed + .5), '-i', SRC, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = size[0] * size[1] * 3; last = None
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes('RGB', size, b); yield last
    while True: yield last
def button(col, kind):
    im = Image.new('RGBA', (130, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((0, 0, 129, 129), fill=col + (255,))
    if kind == 'end': d.rounded_rectangle((28, 56, 102, 76), 10, fill=WHITE + (255,))
    elif kind == 'mic': d.rounded_rectangle((52, 30, 78, 80), 13, fill=WHITE + (255,)); d.arc((40, 50, 90, 96), 0, 180, fill=WHITE + (255,), width=6)
    else: d.rounded_rectangle((30, 44, 84, 88), 10, fill=WHITE + (255,)); d.polygon([(86, 66), (104, 50), (104, 82)], fill=WHITE + (255,))
    return im
BTN = [button((70, 72, 80), 'mic'), button((70, 72, 80), 'cam'), button(RED, 'end')]
SEGS = spec['segs']; D = spec['dur']; NF = int(round(D * FPS))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
cur = -1; DARKF = Image.new('RGBA', (W, H), (16, 30, 36, 230))
for i in range(NF):
    t = i / FPS
    si = max([k for k, s in enumerate(SEGS) if t >= s['t0']] or [0]); s = SEGS[si]
    if si != cur:
        cur = si; dur = s['t1'] - s['t0']; fsrc = s.get('face', [s['s0'], s['speed']])
        gh = reader(s['s0'], dur, s['speed'], HCROP, HS); gf = reader(fsrc[0], dur, fsrc[1], FCROP, FS)
    u = t - s['t0']; fh = next(gh); ff = next(gf)
    fr = BGS[(si + int(t * 2)) % 8].copy(); fr.alpha_composite(PHONE)
    hi = fh.convert('RGBA')
    if s.get('slow'): hi = Image.blend(hi, Image.new('RGBA', hi.size, (255, 240, 210, 255)), .08)
    fr.paste(ff.convert('RGBA'), FACE[:2], FM); fr.paste(hi, HAND[:2], HM)
    d = ImageDraw.Draw(fr)
    paste(fr, T(spec['caller'], 'h4', WHITE), 540, 252)
    secs = int(spec.get('clock0', 754) + t); paste(fr, T(f'{secs // 60:02d}:{secs % 60:02d}', 'lab', (170, 240, 200)), 540, 1262)
    for j, b in enumerate(BTN): paste(fr, b, 330 + j * 210, 1660, .9)
    if s.get('watch'):
        w0 = s['watch']; val = w0[0] + (w0[1] - w0[0]) * cl(u / (s['t1'] - s['t0']))
        paste(fr, box(T(f'{val:05.2f}s', 'en', WHITE), RED, 16, 22, 4), 720, 1340)
    if s.get('tag'): paste(fr, box(T(s['tag'], 'en2', WHITE), INK, 12, 16, 2), 330, 1340)
    if s.get('bubble'):
        k = ebk(u / .35); paste(fr, bubble(s['bubble'], s.get('right', True), tuple(s.get('bcol', BLUE))), 540, 1470 + 30 * (1 - k), max(.01, k))
    if SUBS and s.get('bubble_en'): paste(fr, box(T(s['bubble_en'], 'sub', WHITE), INK), 540, 1560)
    if s.get('end'):
        for j, (ln, col, y, d0) in enumerate(spec['end_lines']):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(ln, 'h4', WHITE), tuple(col)), 540, y + 14 * (1 - kk) + 6 * math.sin(u * 2.2 + j), 1, kk)
    if s.get('hook'): paste(fr, box(T(s['hook'], 'h2', WHITE), RED, 22, 28, 6), 540, 1000, 1, 1, -2)
    z, rf = 1.0, .4
    for (ct, cz, cf) in spec['cuts']:
        if ct <= t: z, rf = cz, cf
    z *= 1 + .01 * math.sin(t * 1.4)
    if z > 1.001:
        cw, chh = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - chh) * rf, (W - cw) / 2 + cw, (H - chh) * rf + chh))
    for fl in spec.get('flashes', []):
        if 0 <= t - fl < .2: fr.alpha_composite(DARKF)
    fr.alpha_composite(PILL, (40, 22))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
