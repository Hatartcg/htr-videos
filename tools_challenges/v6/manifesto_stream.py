"""manifesto_stream.py — «HTR · بيان» kinetic-typography stream reel (13 Dec 2026, content-maker) for Mon 14 Dec 20:30.
New look for the stream slot: Hadi's real stream cut into a TILTED split (face cam in the top slab, hands/cards in the bottom slab,
cobalt behind), and a white diagonal seam band where big Lalezar words slam in on the beat, one or two at a time (black, a red
key word). ASMR slow-motion pack tear in the hook, speed-run, real-speed reveal, his real reaction, CTA «كمّل الجملة».
The old «@HATAR_ANIME» ticker (y≈466–528 in the source) is never shown: the face crop ends at y=455, the hands crop starts at y=540.
python3 manifesto_stream.py spec.json out.mp4 [--subs]
spec: {audio, dur, src, segs:[{t0,t1,s0,speed,face_s0?,face_speed?,blur?,warm?}], words:[[t0,t1,text,style]], cuts, flashes, end_lines}"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
WHITE = (255, 255, 255); INK = (14, 16, 26); RED = (232, 38, 64); COB = (36, 76, 232); PAPER = (250, 248, 242)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ebk(x, s=1.8): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill=WHITE, pad=10):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill); return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def box(im, bg, r=18, px=22, py=6, a=250):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (a,)); bx.alpha_composite(im, (px, py)); return bx
TXC = {}
STY = {'big': (lambda: AR(150), INK), 'red': (lambda: AR(150), RED), 'mid': (lambda: AR(104), INK), 'midr': (lambda: AR(104), RED),
       'en': (lambda: NUM(120), INK), 'sub': (lambda: TX(30), WHITE), 'h4': (lambda: AR(46), WHITE)}
def T(s, st, col=None):
    k = (s, st, col)
    if k not in TXC: f, c = STY[st]; TXC[k] = timg(s, f(), col or c)
    return TXC[k]
# ---------- geometry: tilted split ----------
TILT = -6
SEAM_Y = 820                          # centre of the seam band
SH = int(math.tan(math.radians(abs(TILT))) * W)   # vertical drop across the width
def poly_mask(pts):
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(pts, fill=255); return m
TOP_M = poly_mask([(0, 0), (W, 0), (W, SEAM_Y - 70 - SH // 2), (0, SEAM_Y - 70 + SH // 2)])
BOT_M = poly_mask([(0, SEAM_Y + 70 + SH // 2), (W, SEAM_Y + 70 - SH // 2), (W, H), (0, H)])
BAND_M = poly_mask([(0, SEAM_Y - 70 + SH // 2), (W, SEAM_Y - 70 - SH // 2), (W, SEAM_Y + 70 - SH // 2), (0, SEAM_Y + 70 + SH // 2)])
FACE_SZ = (W, 900); HAND_SZ = (W, 1110)
FCROP = (int(455 * W / 900), 455, (720 - int(455 * W / 900)) // 2, 0)
HCROP = (720, int(720 * HAND_SZ[1] / HAND_SZ[0]), 0, 540)
assert FCROP[1] + FCROP[3] <= 462 and HCROP[3] >= 532 and HCROP[1] + HCROP[3] <= 1280, (FCROP, HCROP)
SRC = spec['src']
def reader(s0, dur, speed, crop, size):
    cw, ch, cx, cy = crop
    vf = f"crop={cw}:{ch}:{cx}:{cy},setpts=PTS/{speed},scale={size[0]}:{size[1]},fps={FPS},eq=saturation=1.12:contrast=1.05"
    pr = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', str(s0), '-t', str(dur * speed + .6), '-i', SRC, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = size[0] * size[1] * 3; last = None
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes('RGB', size, b); yield last
    while True: yield last
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
COBALT = Image.new('RGBA', (W, H), COB + (255,))
BANDIMG = Image.new('RGBA', (W, H), PAPER + (255,))
SEGS = spec['segs']; WORDS = spec['words']; D = spec['dur']; NF = int(round(D * FPS))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
cur = -1; DARKF = Image.new('RGBA', (W, H), (10, 14, 40, 235)); WHITEF = Image.new('RGBA', (W, H), (255, 255, 255, 230))
for i in range(NF):
    t = i / FPS
    si = max([k for k, s in enumerate(SEGS) if t >= s['t0']] or [0]); s = SEGS[si]
    if si != cur:
        cur = si; dur = s['t1'] - s['t0']
        gh = reader(s['s0'], dur, s['speed'], HCROP, HAND_SZ)
        gf = reader(s.get('face_s0', s['s0']), dur, s.get('face_speed', s['speed']), FCROP, FACE_SZ)
    u = t - s['t0']; fh = next(gh).convert('RGBA'); ff = next(gf).convert('RGBA')
    push = 1 + s.get('push', .03) * eo(u / max(.1, s['t1'] - s['t0']))
    if push > 1.001:
        cw_, ch_ = fh.width / push, fh.height / push; fh = fh.resize(fh.size, Image.BICUBIC, box=((fh.width - cw_) / 2, (fh.height - ch_) / 2, (fh.width + cw_) / 2, (fh.height + ch_) / 2))
    if s.get('blur'): fh = fh.filter(ImageFilter.GaussianBlur(s['blur']))
    if s.get('face_blur'): ff = ff.filter(ImageFilter.GaussianBlur(s['face_blur']))
    if s.get('mono'): ff = ff.convert('L').convert('RGBA'); fh = fh.convert('L').convert('RGBA')
    fr = COBALT.copy()
    top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); top.paste(ff, (0, SEAM_Y - 70 + SH // 2 - FACE_SZ[1] + 40)); fr.paste(top, (0, 0), TOP_M)
    bot = Image.new('RGBA', (W, H), (0, 0, 0, 0)); bot.paste(fh, (0, SEAM_Y + 70 - SH // 2 - 20)); fr.paste(bot, (0, 0), BOT_M)
    ImageDraw.Draw(fr).rectangle((0, 0, 44, H), fill=COB + (255,)); ImageDraw.Draw(fr).rectangle((W - 45, 0, W, H), fill=COB + (255,))
    fr.paste(BANDIMG, (0, 0), BAND_M)
    # words in the seam band
    for (w0, w1, txt, st) in WORDS:
        if w0 <= t < w1:
            k = ebk((t - w0) / .22); out = cl((w1 - t) / .12); im_ = T(txt, st); fit = min(1.0, 930 / im_.width, 150 / im_.height)
            paste(fr, im_, 540, SEAM_Y + 4, fit * (0.6 + 0.4 * k), min(1, k * 1.5) * out, -TILT)
    if s.get('tag'): paste(fr, box(T(s['tag'], 'h4', WHITE), RED, 14, 18, 4), 820, SEAM_Y + 150, 1, 1, -TILT)
    if s.get('watch'):
        w0 = s['watch']; val = w0[0] + (w0[1] - w0[0]) * cl(u / (s['t1'] - s['t0']))
        paste(fr, box(T(f'x{val:.0f}', 'h4', WHITE), INK, 14, 18, 4), 200, SEAM_Y + 160, 1, 1, -TILT)
    if SUBS and s.get('sub_en'): paste(fr, box(T(s['sub_en'], 'sub', WHITE), INK, 14, 18, 4), 540, 1700)
    if s.get('end'):
        for j, (ln, col, y, d0) in enumerate(spec['end_lines']):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(ln, 'h4', WHITE), tuple(col)), 540, y + 14 * (1 - kk) + 5 * math.sin(u * 2.2 + j), 1, kk, -TILT / 2)
    z, rf = 1.0, .45
    for (ct, cz, cf) in spec.get('cuts', []):
        if ct <= t: z, rf = cz, cf
    if z > 1.001:
        cw2, ch2 = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw2) / 2, (H - ch2) * rf, (W - cw2) / 2 + cw2, (H - ch2) * rf + ch2))
    for fl in spec.get('flashes', []):
        if 0 <= t - fl < .2: fr.alpha_composite(DARKF)
    for fl in spec.get('wflashes', []):
        if 0 <= t - fl < .2: fr.alpha_composite(WHITEF)
    fr.alpha_composite(PILL, (40, 30))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
