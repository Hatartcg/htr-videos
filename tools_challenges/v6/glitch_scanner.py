"""glitch_scanner.py — HTR stream-reel template «HTR SCANNER / glitch» (3 Dec 2026, content-maker). New look vs every earlier
stream reel (lastpack/zardhunt/fakeshine/reaction/asmr/dua comic/filmcount B&W/polaroid cork): dark cyber scanner UI, corner
brackets + moving scan line over the real footage, RGB-split slice glitches on every cut, a scan HUD (pack counter, signal bar),
split-screen «HIT 1 vs HIT 2» bookends. Source: Hadi's vertical stream 720x1280 — the OLD ticker band y≈466–528 is NEVER shown
(face crop y<455, card crop y>=545). python3 glitch_scanner.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
SW, SH = 720, 1280
CROPS = {'cards': (0, 545, 720, 1280), 'face': (40, 0, 680, 455)}
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
NAVY = (9, 14, 34); CYAN = (24, 225, 255); MAG = (255, 46, 136); WHITE = (255, 255, 255); DIM = (90, 110, 160)
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def eio(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def ebk(x, s=1.7): x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill=WHITE, pad=10, glow=None, stroke=0):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f, stroke_width=stroke); w, h = b[2] - b[0], b[3] - b[1]; p = pad + (24 if glow else 0)
    im = Image.new('RGBA', (w + 2 * p, h + 2 * p), (0, 0, 0, 0))
    if glow:
        g = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).text((p - b[0], p - b[1]), s, font=f, fill=glow + (255,), stroke_width=stroke + 3, stroke_fill=glow + (255,))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(14)))
    ImageDraw.Draw(im).text((p - b[0], p - b[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=NAVY); return im
def paste(base, im, cx, cy, s=1.0, a=1.0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
# ---------- background: navy + perspective grid + vignette ----------
yy, xx = np.mgrid[0:H, 0:W]
bg = np.zeros((H, W, 3)) + np.array(NAVY)
grid = ((xx % 60 < 2) | (yy % 60 < 2)).astype(float) * 22
r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
bg = bg + grid[..., None] * np.array([.3, .7, 1.0]) - (r * 40)[..., None]
BG = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
SCAN = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(SCAN)
for y in range(0, H, 4): d.line((0, y, W, y), fill=(0, 0, 0, 34))
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((210, 79), Image.LANCZOS)
PILL = Image.new('RGBA', (250, 110), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 249, 109), 24, fill=(255, 255, 255, 245)); PILL.alpha_composite(LOGO, (20, 15))
# ---------- source ----------
class Reader:
    def __init__(s, s0, s1, fps):
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(s0), '-t', str(s1 - s0 + .5), '-i', spec['src'], '-vf', f'fps={fps}',
                                '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); s.i = -1; s.cur = None; s.fps = fps; s.s0 = s0
    def at(s, st):
        want = max(0, int(round((st - s.s0) * s.fps)))
        while s.i < want:
            b = s.p.stdout.read(SW * SH * 3)
            if len(b) < SW * SH * 3: break
            s.cur = b; s.i += 1
        return Image.frombytes('RGB', (SW, SH), s.cur)
_g = {}
def grab(st):
    if st not in _g:
        b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(st), '-i', spec['src'], '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        _g[st] = Image.frombytes('RGB', (SW, SH), b)
    return _g[st]
def crop(img, kind, z=1.0, fx=.5, fy=.5, size=(900, 900)):
    x0, y0, x1, y1 = CROPS[kind]; tw, th = size; ar = tw / th
    w = (x1 - x0) / z; h = w / ar
    if h > (y1 - y0) / z: h = (y1 - y0) / z; w = h * ar
    cx = x0 + (x1 - x0) * fx; cy = y0 + (y1 - y0) * fy
    a = min(max(cx - w / 2, x0), x1 - w); b = min(max(cy - h / 2, y0), y1 - h)
    return img.resize(size, Image.BICUBIC, box=(a, b, a + w, b + h))
def frame_ui(im, col=CYAN, th=8, L=70):
    im = im.convert('RGBA'); d = ImageDraw.Draw(im); w, h = im.size
    for (x, y, dx, dy) in [(0, 0, 1, 1), (w - 1, 0, -1, 1), (0, h - 1, 1, -1), (w - 1, h - 1, -1, -1)]:
        d.line((x, y + dy * th // 2, x + dx * L, y + dy * th // 2), fill=col + (255,), width=th); d.line((x + dx * th // 2, y, x + dx * th // 2, y + dy * L), fill=col + (255,), width=th)
    return im
def glitch(fr, k, seed):
    """k 0..1 strength: RGB split + horizontal slice displacement"""
    if k <= 0: return fr
    a = np.array(fr.convert('RGB')); rg = np.random.default_rng(seed); o = int(26 * k)
    out = a.copy(); out[..., 0] = np.roll(a[..., 0], o, 1); out[..., 2] = np.roll(a[..., 2], -o, 1)
    for _ in range(int(9 * k) + 1):
        y0 = rg.integers(0, H - 80); hh = rg.integers(12, 90); out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], int(rg.integers(-90, 90) * k), 1)
    return Image.fromarray(out).convert('RGBA')
# ---------- spec ----------
segs = spec['segments']; D = spec['dur']; NF = int(round(D * FPS)); texts = spec['texts']; cuts = [s['o0'] for s in segs[1:]]
VS = spec['versus']  # {a:t, b:t, fa:[fx,fy,z], fb:[...]}
VSA = crop(grab(VS['a']), 'cards', VS['fa'][2], VS['fa'][0], VS['fa'][1], (470, 640)); VSB = crop(grab(VS['b']), 'cards', VS['fb'][2], VS['fb'][0], VS['fb'][1], (470, 640))
def vs_panel(blur):
    out = []
    for im in (VSA, VSB):
        x = im.filter(ImageFilter.GaussianBlur(blur)) if blur > .3 else im
        out.append(frame_ui(x, CYAN if not out else MAG))
    return out
BADGE = {}
def badge(n, col):
    if (n, col) not in BADGE:
        im = Image.new('RGBA', (120, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((4, 4, 115, 115), fill=col + (255,), outline=WHITE + (255,), width=6)
        t = timg(str(n), NUM(70), NAVY, 0); im.alpha_composite(t, ((120 - t.width) // 2, (120 - t.height) // 2 - 3)); BADGE[(n, col)] = im
    return BADGE[(n, col)]
TXC = {}
def T(s, kind, col=WHITE, glow=None):
    k = (s, kind, col, glow)
    if k not in TXC:
        f = {'h1': AR(104), 'h2': AR(78), 'h3': AR(60), 'en': NUM(64), 'en2': NUM(44), 'sub': TX(40), 'tiny': TX(30)}[kind]
        TXC[k] = timg(s, f, col, glow=glow, stroke=0)
    return TXC[k]
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M',
                      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
readers = {}
for i in range(NF):
    t = i / FPS
    sg = next((s for s in segs if s['o0'] <= t < s['o1']), segs[-1]); u = (t - sg['o0']) / max(1e-6, sg['o1'] - sg['o0'])
    fr = BG.copy(); typ = sg['type']
    if typ in ('clip', 'freeze'):
        if typ == 'freeze': src = grab(sg['at'])
        else:
            key = id(sg)
            if key not in readers: readers[key] = Reader(sg['s0'], sg['s1'], sg.get('rfps', 30))
            m = u if sg.get('map', 'lin') == 'lin' else 1 - (1 - u) ** 2.2
            src = readers[key].at(sg['s0'] + m * (sg['s1'] - sg['s0']))
        z0, z1 = sg.get('z', [1, 1]); z = z0 + (z1 - z0) * eio(u)
        lay = sg.get('layout', 'cards')
        if lay == 'cards':      # big scanner window on the cards, face bubble top-right
            win = frame_ui(crop(src, 'cards', z, *sg.get('f', [.5, .5]), size=(940, 1000)), sg.get('col') and tuple(sg['col']) or CYAN)
            fr.alpha_composite(win, (70, 560))
            if sg.get('face', True):
                fc = crop(src, 'face', 1.25, .5, .42, (330, 330)); m_ = Image.new('L', (330, 330), 0); ImageDraw.Draw(m_).ellipse((0, 0, 329, 329), fill=255)
                fc = fc.convert('RGBA'); fc.putalpha(m_); ring = Image.new('RGBA', (350, 350), (0, 0, 0, 0)); ImageDraw.Draw(ring).ellipse((0, 0, 349, 349), outline=MAG + (255,), width=8)
                ring.alpha_composite(fc, (10, 10)); fr.alpha_composite(ring, (W - 380, 210))
            # moving scan line
            sy = 560 + int((t * 520) % 1000); ImageDraw.Draw(fr).rectangle((70, sy, 1010, sy + 5), fill=CYAN + (150,))
        elif lay == 'split':    # face top / cards bottom (split-screen reaction)
            fa = frame_ui(crop(src, 'face', z, .5, .45, (940, 620)), MAG); fr.alpha_composite(fa, (70, 330))
            ca = frame_ui(crop(src, 'cards', z, *sg.get('f', [.5, .5]), size=(940, 760)), CYAN); fr.alpha_composite(ca, (70, 990))
        if sg.get('hud'):       # pack counter + signal bar during speed-runs
            n = int(sg['hud'][0] + (sg['hud'][1] - sg['hud'][0]) * u)
            paste(fr, T(f'PACK {n:02d}', 'en', CYAN, CYAN), 210, 470)
            d = ImageDraw.Draw(fr); d.rounded_rectangle((350, 452, 680, 492), 10, outline=CYAN + (255,), width=4)
            d.rounded_rectangle((356, 458, 356 + int(318 * u), 486), 7, fill=MAG + (255,))
    elif typ == 'versus':
        blur = sg.get('blur', [0, 0]); bl = blur[0] + (blur[1] - blur[0]) * eio(u)
        A, Bm = vs_panel(bl); k = 1.0 if sg.get('noslide') else eo(u * 4)
        dz = 1 + sg.get('drift', .05) * u; bob = 10 * math.sin(t * 2.4)
        xa, xb = (785, 295) if sg.get('swap') else (295, 785)
        dz *= sg.get('scale', 1.0)
        paste(fr, A, int(xa - 400 * (1 - k)), 1040 + bob, dz); paste(fr, Bm, int(xb + 400 * (1 - k)), 1040 - bob, dz)
        sx = 60 + int((t * 700) % 960); ImageDraw.Draw(fr).rectangle((sx, 700, sx + 6, 1380), fill=CYAN + (130,))
        bx1, bx2 = (920, 160) if sg.get('swap') else (160, 920); paste(fr, badge(1, CYAN), bx1, 735, k); paste(fr, badge(2, MAG), bx2, 735, k)
        vsk = 1 + .1 * max(0, 1 - (t % (60 / spec['bpm'])) / .15)
        paste(fr, T('VS', 'en', WHITE, MAG), 540, 1040, k * vsk * 1.6)
    # texts
    for tx in texts:
        if tx['t0'] <= t < tx['t1']:
            if tx.get('en') and not SUBS: continue
            kk = eo((t - tx['t0']) / .25); out = min(1, (tx['t1'] - t) / .15)
            col = tuple(tx.get('col', WHITE)); glow = tuple(tx['glow']) if tx.get('glow') else None
            im = T(tx['s'], tx.get('k', 'h2'), col, glow)
            if tx.get('box'):
                bx = Image.new('RGBA', (im.width + 30, im.height + 6), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), 18, fill=tuple(tx['box']) + (235,)); bx.alpha_composite(im, (15, 3)); im = bx
            paste(fr, im, tx.get('x', 540), tx['y'] + 30 * (1 - kk), .9 + .1 * ebk(kk), min(kk, out))
    fr.alpha_composite(PILL, (40, 60))
    fr.alpha_composite(SCAN)
    gk = 0
    for c in cuts:
        if 0 <= t - c < .2: gk = max(gk, 1 - (t - c) / .2)
        if 0 <= c - t < .07: gk = max(gk, .5)
    for g0 in spec.get('glitch', []):
        if 0 <= t - g0 < .25: gk = max(gk, 1 - (t - g0) / .25)
    if gk > 0: fr = glitch(fr, gk, i)
    for fl in spec.get('flash', []):   # 2-frame impact flash on motivated cuts (reveal / reframe)
        if 0 <= t - fl < 2 / FPS:
            ov = Image.new('RGBA', (W, H), (CYAN if int(fl * 10) % 2 else MAG) + (200,)); fr.alpha_composite(ov)
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
