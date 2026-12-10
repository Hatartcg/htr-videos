"""lab_stream.py — stream reel as a lab test «HTR LAB · خرافة ولا حقيقة؟» (10 Dec 2026, content-maker) for Fri 11 Dec 20:30.
Lilac graph paper, two specimen windows cut from Hadi's real stream (face cam on top, hands/cards below — the old ticker band
y≈466–528 is never inside a crop), taped labels, rubber stamps (خرافة؟ / النتيجة), a clipboard step tracker and a 1/2 vote board.
python3 lab_stream.py spec.json out.mp4 [--subs]
spec: {audio, dur, src, segs:[{t0,t1,s0,speed,face?:[s0,speed],step,cap,cap_en,stamp?,blur?}], vote_from, end_lines, ...}"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s); TXL = lambda s: F('font_readex.ttf', s)
WHITE = (255, 255, 255); INK = (28, 24, 64); LILAC = (185, 167, 227); GRID = (160, 140, 212); RED = (214, 36, 64); GREEN = (16, 150, 104)
TAPE = (246, 236, 214); BLUE = (52, 92, 222)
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
    k = (s, f, col, stroke)
    if k not in TXC: TXC[k] = timg(s, {'h1': AR(92), 'h2': AR(70), 'h3': AR(54), 'h4': AR(44), 'sub': TX(32), 'big': NUM(150), 'en': NUM(60), 'en2': NUM(40), 'tiny': TXL(26), 'lab': NUM(30)}[f], col, 10, stroke, sfill)
    return TXC[k]
def stamp(s, col, f='h2'):
    t = T(s, f, col); im = Image.new('RGBA', (t.width + 50, t.height + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, im.width - 5, im.height - 5), 14, outline=col + (255,), width=7); im.alpha_composite(t, (25, 15))
    m = np.array(im); noise = np.random.default_rng(3).random(m.shape[:2]) > .12; m[..., 3] = (m[..., 3] * noise).astype(np.uint8); return Image.fromarray(m)
def paper(shift=0, tint=(0, 0, 0)):
    im = Image.new('RGBA', (W, H), tuple(min(255, c + t) for c, t in zip(LILAC, tint)) + (255,)); d = ImageDraw.Draw(im)
    for x in range(-60 + shift % 60, W, 60): d.line((x, 0, x, H), fill=GRID + (255,), width=1 if (x - shift) % 300 else 3)
    for y in range(0, H, 60): d.line((0, y, W, y), fill=GRID + (255,), width=1 if y % 300 else 3)
    return im
PAPERS = [paper(0), paper(30, (12, 6, -8))]
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
FACE = (90, 290, 990, 797); HAND = (90, 845, 990, 1470)
def window_mask(r):
    m = Image.new('L', (r[2] - r[0], r[3] - r[1]), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), 22, fill=255); return m
FM, HM = window_mask(FACE), window_mask(HAND)
def frame_bg(r):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((r[0] + 12, r[1] + 16, r[2] + 12, r[3] + 16), 26, fill=(40, 20, 80, 70))
    d.rounded_rectangle((r[0] - 12, r[1] - 12, r[2] + 12, r[3] + 12), 30, fill=WHITE + (255,))
    return im
FRAMES = frame_bg(FACE); FRAMES.alpha_composite(frame_bg(HAND))
def tape(cx, cy, rot):
    im = Image.new('RGBA', (190, 52), TAPE + (215,)); return im, cx, cy, rot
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
FS = (FACE[2] - FACE[0], FACE[3] - FACE[1]); HS = (HAND[2] - HAND[0], HAND[3] - HAND[1])
FCROP = (720, int(720 * FS[1] / FS[0]), 0, 30)      # 720x406 from y=30 (ends y=436 < ticker 466)
HCROP = (720, int(720 * HS[1] / HS[0]), 0, 556)     # 720x500 from y=556 (below ticker 528)
assert FCROP[3] + FCROP[1] <= 462 and HCROP[3] >= 532
SEGS = spec['segs']; D = spec['dur']; NF = int(round(D * FPS))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
cur = -1; fr_face = fr_hand = None
STEPS = spec['steps']
DARKF = Image.new('RGBA', (W, H), (30, 16, 60, 230))
for i in range(NF):
    t = i / FPS
    si = max([k for k, s in enumerate(SEGS) if t >= s['t0']] or [0]); s = SEGS[si]
    if si != cur:
        cur = si; dur = s['t1'] - s['t0']
        fsrc = s.get('face', [s['s0'], s['speed']])
        gh = reader(s['s0'], dur, s['speed'], HCROP, HS); gf = reader(fsrc[0], dur, fsrc[1], FCROP, FS)
    u = t - s['t0']
    fh = next(gh); ff = next(gf)
    fr = PAPERS[si % 2].copy()
    fr.alpha_composite(FRAMES)
    hi = fh.convert('RGBA')
    if s.get('blur') and u < s['blur']: hi = hi.filter(ImageFilter.GaussianBlur(22))
    if s.get('slow'): hi = Image.blend(hi, Image.new('RGBA', hi.size, (255, 235, 160, 255)), .10)
    fr.paste(ff.convert('RGBA'), FACE[:2], FM); fr.paste(hi, HAND[:2], HM)
    # tapes + labels
    for (cx, cy, rot, txt) in [(230, 285, 6, 'SUBJECT: HADI'), (850, 840, -5, s.get('tag', 'SPECIMEN'))]:
        tp = Image.new('RGBA', (300, 56), TAPE + (225,)); L = T(txt, 'lab', INK); tp.alpha_composite(L, (150 - L.width // 2, 28 - L.height // 2)); paste(fr, tp, cx, cy, 1, 1, rot)
    # header
    paste(fr, T('HTR LAB', 'en', INK), 560, 72); paste(fr, box(T(spec['exp'], 'h4', WHITE), INK, 14, 16, 2), 870, 72)
    if s.get('speedtag'): paste(fr, box(T(s['speedtag'], 'en2', WHITE), BLUE, 12, 16, 2), 900, 1415)
    # caption on clipboard
    d = ImageDraw.Draw(fr)
    d.rounded_rectangle((60, 1505, 1020, 1880), 30, fill=(250, 248, 255, 255), outline=INK + (255,), width=5)
    d.rounded_rectangle((440, 1488, 640, 1528), 12, fill=(120, 124, 140, 255))
    # step tracker
    for k, st in enumerate(STEPS):
        x = 160 + k * 190; on = k <= s['step']
        d.ellipse((x - 26, 1560, x + 26, 1612), fill=(GREEN if k < s['step'] else (RED if on else (210, 206, 226))) + (255,))
        paste(fr, T(st, 'sub', INK if on else (150, 146, 170)), x + 0, 1650)
    if s.get('cap'):
        k = eo(u / .25) if not s.get('static') else 1
        paste(fr, T(s['cap'], 'h3', INK), 540, 1760 + 14 * (1 - k), 1, k)
    if SUBS and s.get('cap_en'): paste(fr, box(T(s['cap_en'], 'sub', WHITE), INK), 540, 1440)
    if s.get('stamp'):
        st = s['stamp']; k = cl((u - st.get('at', 0)) / .18)
        if k > 0: paste(fr, stamp(st['text'], tuple(st['col']), st.get('f', 'h2')), st.get('x', 540), st.get('y', 1150), 1.5 - .5 * k, k, st.get('rot', -8))
    if s.get('hook'):
        paste(fr, box(T(s['hook'], 'h1', WHITE), RED, 24, 34, 8), 540, 1160, 1, 1, -3)
    if s.get('vote'):     # vote board over the hands window
        for j, (lab, col) in enumerate([('١  حقيقة', GREEN), ('٢  خرافة', RED)]):
            bb = box(T(lab, 'h1', WHITE), col, 26, 40, 10); paste(fr, bb, 300 + j * 480, 1160 + 10 * math.sin(u * 2.5 + j * 1.6), 1 + .04 * math.sin(u * 3 + j))
        for j, (ln, col, y, d0) in enumerate(spec['end_lines']):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(ln, 'h4', WHITE), tuple(col)), 540, y + 16 * (1 - kk) + 6 * math.sin(u * 2.2 + j), 1, kk)
    # zoom cuts
    z = 1.0; rf = .4
    for (ct, cz, cf) in spec['cuts']:
        if ct <= t: z, rf = cz, cf
    z *= 1 + .012 * math.sin(t * 1.3)
    if z > 1.001:
        cw, chh = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - chh) * rf, (W - cw) / 2 + cw, (H - chh) * rf + chh))
    for fl in spec.get('flashes', []):
        if 0 <= t - fl < .2: fr.alpha_composite(DARKF)
    fr.alpha_composite(PILL, (40, 22))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
