"""hud_stream.py — two new stream-reel looks (15 Dec 2026, content-maker), one renderer:
  theme "moba"  : «HTR · LOOT» game-HUD look — face cam in a champion-portrait frame (top), hands/cards in a «LOOT DROP»
                  window (bottom), light hextech panel (#EEF3F7) with teal/magenta trims, XP bar filling with the reel,
                  «RARE DROP» banner + glow ring on the hit, final 1/2 vote card.
  theme "pit"   : «HTR · PIT WALL» motorsport timing-screen look — white timing board, lap timer running in the corner,
                  pack-by-pack sector list (S1…S8) that fills as the speed-run passes, purple «FASTEST» row on the hit,
                  face cam as the driver on-board camera (top), hands as the track camera (bottom).
The old «@HATAR_ANIME» ticker (y≈466–528) is never shown: face crop ends at y=455, hand crop starts at y=540.
python3 hud_stream.py spec.json out.mp4 [--subs]
spec: {theme, audio, dur, src, segs:[{t0,t1,s0,speed,face_s0?,face_speed?,blur?,face_blur?,push?,sub_en?,hit?,end?,mode?}],
       words:[[t0,t1,text,style]], flashes:[t], wflashes:[t], cuts:[[t,zoom,yfrac]], sectors:[[t,label,time_str,best]], vote:[..]}"""
import sys, json, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
TH = spec['theme']
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ebk(x, s=1.7): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill, pad=10):
    kw = {'direction': 'rtl'} if any('\u0600' <= c <= '\u06ff' for c in s) and any('a' <= c.lower() <= 'z' for c in s) else {}
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f, **kw); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill, **kw); return im
def paste(base, im, cx, cy, s=1.0, a=1.0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def box(im, bg, r=16, px=22, py=6, a=245, outline=None):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); d = ImageDraw.Draw(bx)
    d.rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (a,), outline=outline, width=4 if outline else 0); bx.alpha_composite(im, (px, py)); return bx
TXC = {}
if TH == 'moba':
    BG = (238, 243, 247); INK = (16, 33, 63); ACC = (10, 165, 160); ACC2 = (214, 36, 110); GOLDLESS = (120, 92, 230)
else:
    BG = (246, 246, 244); INK = (20, 20, 24); ACC = (225, 30, 45); ACC2 = (128, 56, 220); GOLDLESS = (20, 160, 90)
STY = {'big': (lambda: AR(118), INK), 'acc': (lambda: AR(118), ACC2), 'mid': (lambda: AR(84), INK), 'mida': (lambda: AR(84), ACC2),
       'en': (lambda: NUM(96), INK), 'h4': (lambda: AR(44), (255, 255, 255)), 'sub': (lambda: TX(30), (255, 255, 255)),
       'lab': (lambda: NUM(34), (255, 255, 255)), 'labk': (lambda: NUM(34), INK), 'num': (lambda: NUM(64), INK), 'numw': (lambda: NUM(64), (255, 255, 255)),
       'tx': (lambda: TX(34), INK), 'txw': (lambda: TX(34), (255, 255, 255))}
def T(s, st, col=None):
    k = (s, st, col)
    if k not in TXC: f, c = STY[st]; TXC[k] = timg(s, f(), col or c)
    return TXC[k]
# ---- geometry
FACE_BOX = (60, 190, 1020, 700)      # 960x510
HAND_BOX = (60, 980, 1020, 1780)     # 960x800
FW, FH_ = FACE_BOX[2] - FACE_BOX[0], FACE_BOX[3] - FACE_BOX[1]
HW, HH = HAND_BOX[2] - HAND_BOX[0], HAND_BOX[3] - HAND_BOX[1]
# face: source 720 wide, height kept <= 455 → crop 720x405 at y=30 (16:9 → 960x540)
FCROP = (720, 383, 0, 40)
# hands: source y 540..1280 → aspect 960:860 → crop 720x645 at y=560
HCROP = (720, 600, 0, 600)
assert FCROP[1] + FCROP[3] <= 455 and HCROP[3] >= 540 and HCROP[1] + HCROP[3] <= 1280
SRC = spec['src']
def reader(s0, dur, speed, crop, size):
    cw, ch, cx, cy = crop
    vf = f"crop={cw}:{ch}:{cx}:{cy},setpts=PTS/{speed},scale={size[0]}:{size[1]},fps={FPS},eq=saturation=1.1:contrast=1.04"
    pr = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', str(s0), '-t', str(dur * speed + .6), '-i', SRC, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = size[0] * size[1] * 3; last = None
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes('RGB', size, b); yield last
    while True: yield last
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250), outline=INK, width=3); PILL.alpha_composite(LOGO, (19, 14))
def rmask(w, h, r):
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255); return m
FM = rmask(FW, FH_, 34); HM = rmask(HW, HH, 34)
# ---- static background per theme
BGI = Image.new('RGBA', (W, H), BG + (255,)); d = ImageDraw.Draw(BGI)
if TH == 'moba':
    for k in range(-H, W, 90): d.line((k, 0, k + H, H), fill=(226, 234, 240), width=2)
    for (x0, y0, x1, y1) in (FACE_BOX, HAND_BOX):
        d.rounded_rectangle((x0 - 14, y0 - 14, x1 + 14, y1 + 14), 44, outline=ACC, width=8)
        d.rounded_rectangle((x0 - 24, y0 - 24, x1 + 24, y1 + 24), 52, outline=INK, width=3)
    paste(BGI, box(T('CHAMPION · HADI', 'lab'), INK, 12, 18, 2), 300, FACE_BOX[3] + 14)
    paste(BGI, box(T('LOOT DROP', 'lab'), ACC, 12, 18, 2), 220, HAND_BOX[1] - 12)
else:
    for y in range(0, H, 48): d.line((0, y, W, y), fill=(236, 236, 232), width=1)
    d.rectangle((0, 0, W, 16), fill=ACC); d.rectangle((0, H - 16, W, H), fill=ACC)
    for (x0, y0, x1, y1) in (FACE_BOX, HAND_BOX):
        d.rounded_rectangle((x0 - 10, y0 - 10, x1 + 10, y1 + 10), 40, fill=INK)
    paste(BGI, box(T('ON-BOARD · HADI', 'lab'), ACC, 8, 16, 2), 270, FACE_BOX[3] + 12)
    paste(BGI, box(T('TRACK CAM', 'lab'), INK, 8, 16, 2), 200, HAND_BOX[1] - 10)
BG2 = tuple(int(c * .80) for c in BG)
BGI2 = BGI.copy(); _m = Image.new('RGBA', (W, H), BG2 + (255,)); _bgmask = Image.new('L', (W, H), 0)
ImageDraw.Draw(_bgmask).rectangle((0, 0, W, H), fill=255)
for (x0, y0, x1, y1) in (FACE_BOX, HAND_BOX): ImageDraw.Draw(_bgmask).rounded_rectangle((x0 - 30, y0 - 30, x1 + 30, y1 + 30), 50, fill=0)
BGI2.paste(_m, (0, 0), _bgmask)
SEGS = spec['segs']; WORDS = spec['words']; D = spec['dur']; NF = int(round(D * FPS))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
cur = -1; DARKF = Image.new('RGBA', (W, H), INK + (235,)); WHITEF = Image.new('RGBA', (W, H), (255, 255, 255, 235))
HITS = [s['t0'] for s in SEGS if s.get('hit')]; CLK = [0.0]
def fmt_clock(x): return f"{int(x // 60):d}:{x % 60:05.2f}"
for i in range(NF):
    t = i / FPS
    si = max([k for k, s in enumerate(SEGS) if t >= s['t0']] or [0]); s = SEGS[si]
    if si != cur:
        cur = si; dur = s['t1'] - s['t0']
        gh = reader(s['s0'], dur, s['speed'], HCROP, (HW, HH))
        gf = reader(s.get('face_s0', s['s0']), dur, s.get('face_speed', s['speed']), FCROP, (FW, FH_))
    u = t - s['t0']; fh = next(gh).convert('RGBA'); ff = next(gf).convert('RGBA')
    push = 1 + s.get('push', .03) * eo(u / max(.1, s['t1'] - s['t0']))
    if push > 1.001:
        cw_, ch_ = fh.width / push, fh.height / push; fh = fh.resize(fh.size, Image.BICUBIC, box=((fh.width - cw_) / 2, (fh.height - ch_) / 2, (fh.width + cw_) / 2, (fh.height + ch_) / 2))
    if s.get('blur'): fh = fh.filter(ImageFilter.GaussianBlur(s['blur']))
    if s.get('face_blur'): ff = ff.filter(ImageFilter.GaussianBlur(s['face_blur']))
    fr = (BGI2 if any(a <= t < b for a, b in spec.get('altbg', [])) else BGI).copy()
    fr.paste(ff, FACE_BOX[:2], FM); fr.paste(fh, HAND_BOX[:2], HM)
    dd = ImageDraw.Draw(fr)
    # ---- theme HUD
    if TH == 'moba':
        # XP bar under the face
        x0, y0, x1 = 120, 772, 960; prog = cl(t / D)
        dd.rounded_rectangle((x0, y0, x1, y0 + 26), 13, fill=(214, 224, 232)); dd.rounded_rectangle((x0, y0, x0 + int((x1 - x0) * prog), y0 + 26), 13, fill=ACC)
        paste(fr, T('XP', 'labk'), 90, y0 + 13, .8)
        lvl = 1 + int(prog * 17.99)
        paste(fr, box(T(f'LV {lvl}', 'lab'), ACC2, 10, 12, 0), 1010, y0 + 13, .8)
        for h0 in HITS:
            k = t - h0
            if 0 <= k < 2.6:
                rr = 120 + 520 * eo(k / .9); aa = int(200 * (1 - cl(k / 2.6)))
                ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(ov).ellipse((540 - rr, 1380 - rr, 540 + rr, 1380 + rr), outline=ACC2 + (aa,), width=18); fr.alpha_composite(ov)
                paste(fr, box(T('RARE DROP!', 'en', (255, 255, 255)), ACC2, 18, 26, 0, outline=(255, 255, 255)), 540, 1080, ebk(k / .3) * .9, cl((2.6 - k) / .3))
    else:
        # lap timer + sector list
        ck = s.get('clock')
        if ck == 'src': CLK[0] = s['s0'] + u * s['speed']
        elif isinstance(ck, (int, float)): CLK[0] = ck
        clock = CLK[0]
        paste(fr, box(T(fmt_clock(clock), 'numw'), INK, 12, 22, 2), 860, 85)
        rows = [r for r in spec.get('sectors', []) if t >= r[0]]
        y = 1820
        if rows:
            cols = rows[-4:]
            for j, (rt, lab, tm, best) in enumerate(cols):
                k = eo((t - rt) / .25); bg = ACC2 if best else (GOLDLESS if j == len(cols) - 1 else (90, 90, 96))
                im = box(T(f'{lab}   {tm}', 'lab'), bg, 8, 16, 2)
                paste(fr, im, 160 + j * 250 + (1 - k) * 40, y + 6, .92, k)
        for h0 in HITS:
            k = t - h0
            if 0 <= k < 2.6:
                paste(fr, box(T('FASTEST LAP · HIT!', 'en', (255, 255, 255)), ACC2, 10, 26, 2), 540, 1080, ebk(k / .3) * .8, cl((2.6 - k) / .3))
    for (w0, w1, txt, st) in WORDS:
        if w0 <= t < w1:
            k = ebk((t - w0) / .22); out = cl((w1 - t) / .12); im_ = T(txt, st); fit = min(1.0, 960 / im_.width, 140 / im_.height)
            yy = spec.get('word_y', 878)
            bg = box(im_, (255, 255, 255), 22, 26, 4, 238, outline=INK)
            paste(fr, bg, 540, yy, fit * (0.7 + 0.3 * k), min(1, k * 1.5) * out)
    if s.get('vote'):
        for j, (ln, col, y, d0) in enumerate(spec['vote']):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(ln, 'h4'), tuple(col), 16, 26, 6), 540, y + 14 * (1 - kk), 1, kk)
    if SUBS and s.get('sub_en'): paste(fr, box(T(s['sub_en'], 'sub'), INK, 14, 18, 4), 540, 1840)
    z, rf = 1.0, .45
    for (ct, cz, cf) in spec.get('cuts', []):
        if ct <= t: z, rf = cz, cf
    if z > 1.001:
        cw2, ch2 = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw2) / 2, (H - ch2) * rf, (W - cw2) / 2 + cw2, (H - ch2) * rf + ch2))
    for fl in spec.get('flashes', []):
        if 0 <= t - fl < .2: fr.alpha_composite(DARKF)
    for fl in spec.get('wflashes', []):
        if 0 <= t - fl < .2: fr.alpha_composite(WHITEF)
    fr.alpha_composite(PILL, (40, 40))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
