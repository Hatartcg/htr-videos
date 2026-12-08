"""gallery_stream.py — HTR stream reel as an ART GALLERY «HTR GALLERY» (8 Dec 2026, content-maker) for Wed 9 Dec 20:30.
New template (differs from wanted/arena/silentfilm/scanner/polaroid/comic/film-counter): warm-white gallery wall, two framed
"paintings" (walnut frame + cream mat) — Hadi's real face cam as the PORTRAIT on top, the real card opening as the STILL LIFE
below — museum placards for captions, spotlight that switches on at the reveal, museum label CTA «قيّم من ١ لـ ١٠».
Hook: mystery/blur reveal «أقوى هِت بالبث هو…» with his real smile live from frame 1. The old @HATAR_ANIME ticker band
(y 466–528) is never shown: every crop is above or below it.
python3 gallery_stream.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv; SRC = spec['src']
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s); TXL = lambda s: F('font_readex.ttf', s)
INK = (34, 28, 26); WAL = (74, 46, 31); MAT = (240, 233, 220); TEAL = (14, 94, 111); CRIM = (179, 38, 62); WHITE = (255, 255, 255)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def timg(s, f, fill=INK, pad=8):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill); return im
TXC = {}
def T(s, f, col=INK):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, {'h1': AR(96), 'h2': AR(72), 'h3': AR(54), 'body': TX(40), 'sub': TX(34), 'en': NUM(64), 'en2': NUM(40), 'tiny': TXL(26)}[f], col)
    return TXC[k]
def paste(base, im, cx, cy, s=1.0, a=1.0):
    if a <= 0: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def placard(lines, w=None, bg=(252, 250, 246)):
    ims = [T(s, f, c) for s, f, c in lines]; ww = w or max(i.width for i in ims) + 60; hh = sum(i.height for i in ims) + 40
    pl = Image.new('RGBA', (ww + 16, hh + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(pl)
    d.rectangle((10, 12, ww + 12, hh + 14), fill=(0, 0, 0, 40)); d.rectangle((0, 0, ww, hh), fill=bg + (255,), outline=(200, 192, 180, 255), width=2)
    y = 20
    for i in ims: pl.alpha_composite(i, ((ww - i.width) // 2, y)); y += i.height
    return pl
# ---- wall (warm white, vertical panels, soft spotlights) ----
def wall(lit=0.0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    base = np.array([244, 240, 233], np.float32)
    panel = ((xx % 270) < 3).astype(np.float32) * 6
    spot = np.exp(-(((xx - 540) / 520) ** 2 + ((yy - 900) / 900) ** 2)) * (10 + 14 * lit)
    floor = (yy > 1840).astype(np.float32) * 60
    a = base[None, None, :] + spot[..., None] - panel[..., None] - (yy / H * 16)[..., None] - floor[..., None] * np.array([.55, .7, .8])[None, None, :]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
WALL = wall(0); WALL_LIT = wall(1)
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250), outline=(200, 192, 180, 255), width=2); PILL.alpha_composite(LOGO, (19, 14))
def framed(pic, w, h, border=34, mat=26):
    """pic (PIL RGB) fitted (cover) into w x h, walnut frame + cream mat + drop shadow; returns RGBA"""
    iw, ih = w - 2 * (border + mat), h - 2 * (border + mat)
    s = max(iw / pic.width, ih / pic.height); p = pic.resize((max(1, int(pic.width * s + .5)), max(1, int(pic.height * s + .5))), Image.BICUBIC)
    l, t = (p.width - iw) // 2, (p.height - ih) // 2; p = p.crop((l, t, l + iw, t + ih))
    im = Image.new('RGBA', (w + 50, h + 60), (0, 0, 0, 0)); sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((22, 34, w + 26, h + 40), fill=(40, 25, 15, 120)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(im); d.rectangle((10, 10, w + 10, h + 10), fill=WAL + (255,))
    d.rectangle((16, 16, w + 4, h + 4), outline=(110, 74, 52, 255), width=3)
    d.rectangle((10 + border, 10 + border, w + 10 - border, h + 10 - border), fill=MAT + (255,))
    d.rectangle((10 + border + mat - 4, 10 + border + mat - 4, w + 10 - border - mat + 4, h + 10 - border - mat + 4), outline=(205, 196, 182, 255), width=2)
    im.paste(p, (10 + border + mat, 10 + border + mat)); return im
# ---- source frames ----
def grab(s0, dur, speed, crop):
    x, y, w, h = crop
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(s0), '-t', str(dur * speed + .2), '-i', SRC, '-vf', f'setpts=PTS/{speed},fps={FPS},crop={w}:{h}:{x}:{y}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout; n = len(raw) // (w * h * 3)
    fr = [Image.frombuffer('RGB', (w, h), raw[i * w * h * 3:(i + 1) * w * h * 3]) for i in range(n)]
    return fr
CACHE = {}
def clip(key, s0, dur, speed, crop):
    if key not in CACHE:
        if len(CACHE) > 3: CACHE.pop(next(iter(CACHE)))
        CACHE[key] = grab(s0, dur, speed, crop)
    return CACHE[key]
def frame_at(seg, which, u):
    c = seg[which]; s0 = c.get('s0'); sp = c.get('speed', 1.0); dur = seg['o1'] - seg['o0']
    if c.get('freeze') is not None: fr = clip((c['freeze'], 'f', tuple(c['crop'])), c['freeze'], .1, 1, c['crop']); return fr[0]
    fr = clip((s0, sp, tuple(c['crop']), dur), s0, dur, sp, c['crop'])
    return fr[min(len(fr) - 1, int(u * FPS))]
def blurred(im, r): return im.filter(ImageFilter.GaussianBlur(r))
SEGS = spec['segments']; D = spec['dur']; NF = int(round(D * FPS))
FLASH_D = [s['o0'] for s in SEGS if s.get('dark')]; FLASH_W = [s['o0'] for s in SEGS if s.get('white')]
DARKF = Image.new('RGBA', (W, H), (46, 30, 22, 235)); WHITEF = Image.new('RGBA', (W, H), (255, 255, 255, 235))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(NF):
    t = i / FPS
    seg = next(s for s in SEGS if s['o0'] <= t < s['o1'] + 1e-6) if t < SEGS[-1]['o1'] else SEGS[-1]
    u = t - seg['o0']; m = seg['mode']
    fr = (WALL_LIT if seg.get('lit') else WALL).copy()
    if m in ('split', 'hook'):
        top = frame_at(seg, 'top', u); bot = frame_at(seg, 'bot', u)
        if seg['bot'].get('blur'): bot = blurred(bot, seg['bot']['blur'])
        TW, TH = seg.get('top_wh', (700, 600)); BW, BH = seg.get('bot_wh', (820, 760))
        paste(fr, framed(top, TW, TH), 540, seg.get('top_y', 600)); paste(fr, framed(bot, BW, BH), 540, seg.get('bot_y', 1330))
        if seg.get('q'): paste(fr, placard([(seg['q'], 'h2', CRIM)]), 540, seg.get('bot_y', 1330))
    elif m == 'single':
        im = frame_at(seg, 'top', u); FW, FH = seg.get('wh', (900, 1100)); paste(fr, framed(im, FW, FH), 540, seg.get('y', 960))
    elif m == 'title':
        k = eo(u / .3); pl = placard([(seg['title'], 'h1', INK)] + ([(seg['sub'], 'body', TEAL)] if seg.get('sub') else []), w=820)
        paste(fr, pl, 540, 960 + 30 * (1 - k), 1, k)
    elif m == 'cta':
        card = frame_at(seg, 'card', u); face = frame_at(seg, 'top', u)
        swap = seg.get('swap', False)
        paste(fr, framed(face, 470, 420, 24, 18), 300 if not swap else 780, 470)
        paste(fr, framed(card, 470, 620, 24, 18), 780 if not swap else 300, 570)
        lines = [('EXHIBIT #1 · HTR GALLERY', 'en2', TEAL), (seg['l1'], 'h2', INK), (seg['l2'], 'body', CRIM)]
        pl = placard(lines, w=900); paste(fr, pl, 540, 1210)
        # score row 1..10 (museum rating)
        for j in range(10):
            cx = 540 + (j - 4.5) * 88; on = (int((t - seg['base']) * 3) % 10) == j
            d = ImageDraw.Draw(fr); d.ellipse((cx - 36, 1440 - 36, cx + 36, 1440 + 36), fill=(TEAL if on else WHITE) + (255,), outline=WAL + (255,), width=4)
            paste(fr, T(str(j + 1), 'en2', WHITE if on else INK), cx, 1440)
        for s, f, c, y, d0 in seg.get('extra', []):
            k = eo((t - seg['base'] - d0) / .3)
            if k > 0: paste(fr, placard([(s, f, tuple(c))]), 540, y + 16 * (1 - k), 1, k)
    if seg.get('chip'): paste(fr, placard([(seg['chip'], 'en2', WHITE)], bg=TEAL), 880, 200)
    if seg.get('cap'):
        kk = eo((u - seg.get('cap_at', 0)) / .25) if u >= seg.get('cap_at', 0) else 0
        if kk > 0: paste(fr, placard([(seg['cap'], 'h3', INK)]), 540, seg.get('cap_y', 1780), 1, kk)
    if m == 'hook':
        paste(fr, placard([(spec['hook'], 'h1', INK)], w=760), 600, 235)
    # camera: gentle push per segment + quiet reframes
    z = 1 + seg.get('push', .02) * min(1, u / max(.5, seg['o1'] - seg['o0']))
    for ct, cz in seg.get('reframe', []):
        if u >= ct: z *= cz
    if z > 1.001:
        cw, ch = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) * .45, (W - cw) / 2 + cw, (H - ch) * .45 + ch))
    for fl in FLASH_D:
        if 0 <= t - fl < .2: fr.alpha_composite(DARKF)
    for fl in FLASH_W:
        if 0 <= t - fl < .2: fr.alpha_composite(WHITEF)
    fr.alpha_composite(PILL, (40, 30))
    if SUBS:
        for sb in spec['subs']:
            if sb['s'] <= t < sb['e']:
                im = T(sb['en'], 'sub', WHITE); bx = Image.new('RGBA', (im.width + 40, im.height + 14), INK + (235,)); bx.alpha_composite(im, (20, 7)); paste(fr, bx, 540, 1868)
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
