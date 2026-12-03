"""wanted_stream.py — HTR stream-reel template «WANTED: CHARIZARD» (3 Dec 2026, content-maker). New look vs every earlier
stream reel: western saloon wall, a parchment WANTED poster with the target card, the real stream footage toned sepia inside
wooden frames (face top / cards bottom), «ATTEMPT #n» counter over a speed-run, red «NOT HIM» stamps, «STILL WANTED» ending
with a number-guess. Source: Hadi's vertical stream 720x1280 — the OLD ticker band y≈466–528 is NEVER shown (face crop y<455,
cards crop y>=545). python3 wanted_stream.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
SW, SH = 720, 1280
CROPS = {'cards': (0, 545, 720, 1280), 'face': (40, 0, 680, 455)}
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
PARCH = (233, 220, 195); INK = (52, 34, 22); RED = (178, 34, 34); WHITE = (255, 255, 255); TEAL = (0, 128, 120)
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def eio(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def ebk(x, s=1.7): x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill=INK, pad=8):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill); return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def box(im, bg, r=14, px=22, py=6, a=240):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (a,)); bx.alpha_composite(im, (px, py)); return bx
# ---------- saloon wall ----------
rg = np.random.default_rng(21); yy, xx = np.mgrid[0:H, 0:W]
plank = (xx // 135) % 2; grain = np.sin(yy / 7 + np.sin(xx / 50) * 3) * 7 + rg.normal(0, 4, (H, W))
wall = np.array([214, 200, 176])[None, None, :] + (plank * 12 + grain)[..., None] - ((xx % 135) < 4)[..., None] * 40
r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2); wall -= (r * 40)[..., None]
WALL = Image.fromarray(np.clip(wall, 0, 255).astype(np.uint8)).convert('RGBA')
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
def poster(top, mid, bottom, w=760, h=980):
    im = Image.new('RGBA', (w, h), PARCH + (255,)); a = np.array(im).astype(np.float32)
    yy2, xx2 = np.mgrid[0:h, 0:w]; edge = np.minimum(np.minimum(xx2, w - xx2), np.minimum(yy2, h - yy2)); a[..., :3] -= (np.clip(40 - edge, 0, 40) * 1.6)[..., None]
    a[..., :3] += rg.normal(0, 5, (h, w, 1)); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    t = timg(top, NUM(150), INK); im.alpha_composite(t, ((w - t.width) // 2, 20))
    c = Image.open(spec['target_img']).convert('RGB'); c = c.resize((int(c.width * 470 / c.height), 470), Image.LANCZOS)
    sep = np.array(c).astype(np.float32) @ np.array([[.393, .349, .272], [.769, .686, .534], [.189, .168, .131]]); c = Image.fromarray(np.clip(sep, 0, 255).astype(np.uint8))
    im.paste(c, ((w - c.width) // 2, 210)); d.rectangle(((w - c.width) // 2 - 6, 204, (w + c.width) // 2 + 6, 686), outline=INK + (255,), width=6)
    t = timg(mid, NUM(96), INK); im.alpha_composite(t, ((w - t.width) // 2, 700))
    t = timg(bottom, NUM(64), RED); im.alpha_composite(t, ((w - t.width) // 2, 840))
    for (x, y) in [(30, 30), (w - 30, 30), (30, h - 30), (w - 30, h - 30)]: d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(90, 90, 96, 255))
    return im
POSTER = poster('WANTED', 'CHARIZARD', 'REWARD: ???')
POSTER2 = poster('STILL WANTED', 'CHARIZARD', 'HOW MANY PACKS?')
def stamp(s):
    t = timg(s, NUM(96), RED, 6); im = Image.new('RGBA', (t.width + 50, t.height + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, im.width - 5, im.height - 5), 14, outline=RED + (255,), width=9); im.alpha_composite(t, (25, 15)); return im
NOTHIM = stamp('NOT HIM')
SEP = np.array([[.393, .349, .272], [.769, .686, .534], [.189, .168, .131]])
def sepia(img, k=.85):
    a = np.array(img).astype(np.float32); s = a @ SEP; return Image.fromarray(np.clip(a * (1 - k) + s * k, 0, 255).astype(np.uint8))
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
def crop(img, kind, z=1.0, fx=.5, fy=.5, size=(900, 600)):
    x0, y0, x1, y1 = CROPS[kind]; tw, th = size; ar = tw / th; w = (x1 - x0) / z; h = w / ar
    if h > (y1 - y0) / z: h = (y1 - y0) / z; w = h * ar
    cx = x0 + (x1 - x0) * fx; cy = y0 + (y1 - y0) * fy; a = min(max(cx - w / 2, x0), x1 - w); b = min(max(cy - h / 2, y0), y1 - h)
    return img.resize(size, Image.BICUBIC, box=(a, b, a + w, b + h))
def wood_frame(im, th=22):
    out = Image.new('RGBA', (im.width + 2 * th, im.height + 2 * th), (88, 54, 32, 255)); d = ImageDraw.Draw(out)
    d.rectangle((4, 4, out.width - 5, out.height - 5), outline=(60, 36, 20, 255), width=6); out.paste(im, (th, th)); return out
TXC = {}
def T(s, f, col=WHITE):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, {'h1': AR(100), 'h2': AR(76), 'h3': AR(58), 'sub': TX(36), 'en': NUM(70)}[f], col, 10)
    return TXC[k]
segs = spec['segments']; D = spec['dur']; NF = int(round(D * FPS)); texts = spec['texts']
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M',
                      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
readers = {}
dust = rg.random((60, 3))
for i in range(NF):
    t = i / FPS; fr = WALL.copy()
    sg = next((s for s in segs if s['o0'] <= t < s['o1']), segs[-1]); u = (t - sg['o0']) / max(1e-6, sg['o1'] - sg['o0'])
    src = None
    if 's0' in sg:
        key = id(sg)
        if key not in readers: readers[key] = Reader(sg['s0'], sg['s1'], sg.get('rfps', 30))
        src = readers[key].at(sg['s0'] + u * (sg['s1'] - sg['s0']))
    z0, z1 = sg.get('z', [1, 1]); z = z0 + (z1 - z0) * eio(u); lay = sg['layout']
    if lay in ('poster', 'poster2'):
        P = POSTER if lay == 'poster' else POSTER2
        paste(fr, P, 540, sg.get('py', 760), sg.get('ps', .92) * (1 + .02 * u), 1, sg.get('prot', -2))
        if src is not None:
            fc = wood_frame(sepia(crop(src, 'face', 1.15, .5, .42, (600, 400)))); paste(fr, fc, 540, 1620, 1, 1, 2)
    elif lay == 'split':
        fa = wood_frame(sepia(crop(src, 'face', z, .5, .45, (880, 560)))); fr.alpha_composite(fa, ((W - fa.width) // 2, 230))
        ca = wood_frame(sepia(crop(src, 'cards', z, *sg.get('f', [.5, .5]), size=(880, 760)))); fr.alpha_composite(ca, ((W - ca.width) // 2, 860))
    elif lay == 'cards':
        ca = wood_frame(sepia(crop(src, 'cards', z, *sg.get('f', [.5, .5]), size=(900, 1100)), .7)); fr.alpha_composite(ca, ((W - ca.width) // 2, 330))
        if sg.get('hud'):
            n = int(sg['hud'][0] + (sg['hud'][1] - sg['hud'][0]) * u); paste(fr, box(T(f'ATTEMPT #{n}', 'en', WHITE), RED, 12, 24, 4), 540, 1580)
    elif lay == 'face':
        fa = wood_frame(sepia(crop(src, 'face', z, .5, .45, (900, 1000)))); fr.alpha_composite(fa, ((W - fa.width) // 2, 330))
    for (ts, x, y, rot) in spec.get('stamps', []):
        if t >= ts and t < sg['o1'] and ts >= sg['o0']:
            k = eo((t - ts) / .18); paste(fr, NOTHIM, x, y, 1.7 - .7 * k, k, rot)
    for tx in texts:
        if tx['t0'] <= t < tx['t1']:
            if tx.get('en') and not SUBS: continue
            kk = eo((t - tx['t0']) / .25); im = T(tx['s'], tx.get('k', 'h2'), tuple(tx.get('col', WHITE)))
            if tx.get('box'): im = box(im, tuple(tx['box']))
            paste(fr, im, tx.get('x', 540), tx['y'] + 24 * (1 - kk), 1, min(kk, (tx['t1'] - t) / .15))
    # drifting dust + film flicker
    d = ImageDraw.Draw(fr)
    for (a, b, c) in dust:
        x = (a * W + t * 30 * (c - .5)) % W; y = (b * H + t * 18) % H; d.ellipse((x, y, x + 3 + 3 * c, y + 3 + 3 * c), fill=(255, 240, 210, 90))
    for fl in spec.get('flash', []):
        if 0 <= t - fl < 2 / FPS: fr.alpha_composite(Image.new('RGBA', (W, H), (255, 236, 210, 190)))
    fr.alpha_composite(PILL, (40, 30))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
