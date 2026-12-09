"""rewind_stream.py — HTR stream reel «REWIND»: reaction FIRST, then the tape rewinds to the start of the pack (9 Dec 2026,
content-maker) for Thu 10 Dec 20:30. Idea: idea-bank 20261124-split-official (@dokhi.hino 72.7x / @xriiyadh): split screen, face
shocked on top + opening below, «رسمياً 🚨» from frame 1, start at the shock moment and go back to the beginning.
New template (differs from gallery/silentfilm/arena/wanted/scanner/polaroid/comic/film-counter/asmr/fakeshine): clean white
VIDEO-EDITOR look — two rounded "monitor" panels (face cam top, hands bottom), a real scrub bar with a playhead and the stream's own
timecode, transport chips (◀◀ ×13 / ▶ 1× / ▶▶ / ❚❚ / REPLAY 0.5×), a reversed rewind section with tracking lines.
The old @HATAR_ANIME ticker band (y 466–528) is never shown: every crop is above or below it.
python3 rewind_stream.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv; SRC = spec['src']
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
BG = (244, 246, 250); INK = (18, 21, 28); RED = (224, 38, 60); COB = (36, 87, 230); GREY = (196, 202, 214); WHITE = (255, 255, 255)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def timg(s, f, fill=INK, pad=8):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill); return im
TXC = {}
FONTS = {'h1': lambda: AR(100), 'h2': lambda: AR(74), 'h3': lambda: AR(56), 'body': lambda: TX(40), 'sub': lambda: TX(34),
         'en': lambda: NUM(64), 'en2': lambda: NUM(40), 'en3': lambda: NUM(30)}
def T(s, f, col=INK):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, FONTS[f](), col)
    return TXC[k]
def paste(base, im, cx, cy, s=1.0, a=1.0):
    if a <= 0: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def pill(lines, bg=WHITE, fg=None, r=26, padx=34, pady=14, outline=GREY):
    ims = [T(s, f, c) for s, f, c in lines]; ww = max(i.width for i in ims) + 2 * padx; hh = sum(i.height for i in ims) + 2 * pady
    pl = Image.new('RGBA', (ww + 14, hh + 16), (0, 0, 0, 0)); d = ImageDraw.Draw(pl)
    d.rounded_rectangle((6, 10, ww + 6, hh + 10), r, fill=(20, 30, 60, 40))
    d.rounded_rectangle((0, 0, ww, hh), r, fill=bg + (255,), outline=(outline + (255,)) if outline else None, width=2)
    y = pady
    for i in ims: pl.alpha_composite(i, ((ww - i.width) // 2, y)); y += i.height
    return pl
# background: clean white editor with faint grid
BG = tuple(spec.get('bg', BG))
def bgimg():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    a = np.ones((H, W, 3), np.float32) * np.array(BG, np.float32)
    grid = (((xx % 60) < 1.5) | ((yy % 60) < 1.5)).astype(np.float32) * -14
    a -= grid[..., None]; a -= (yy / H * 10)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
BGI = bgimg()
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250), outline=GREY + (255,), width=2); PILL.alpha_composite(LOGO, (19, 14))
def monitor(pic, w, h, col=COB, r=30, lines=0.0):
    iw, ih = w - 16, h - 16
    s = max(iw / pic.width, ih / pic.height); p = pic.resize((max(1, int(pic.width * s + .5)), max(1, int(pic.height * s + .5))), Image.BICUBIC)
    l, t = (p.width - iw) // 2, (p.height - ih) // 2; p = p.crop((l, t, l + iw, t + ih)).convert('RGBA')
    if lines > 0:  # VHS tracking lines during rewind
        d = ImageDraw.Draw(p)
        for k in range(5):
            y = int((k * 211 + lines * 900) % ih); d.rectangle((0, y, iw, y + 10 + k * 3), fill=(255, 255, 255, 90))
    m = Image.new('L', (iw, ih), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, iw - 1, ih - 1), r - 6, fill=255); p.putalpha(m)
    im = Image.new('RGBA', (w + 30, h + 36), (0, 0, 0, 0)); sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((14, 22, w + 14, h + 24), r, fill=(20, 30, 60, 70)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, w, h), r, fill=col + (255,)); d.rounded_rectangle((4, 4, w - 4, h - 4), r - 3, fill=WHITE + (255,))
    im.alpha_composite(p, (8, 8)); return im
# ---- source frames ----
def grab(s0, dur, speed, crop):
    x, y, w, h = crop
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(max(0, s0)), '-t', str(dur * speed + .2), '-i', SRC, '-vf', f'setpts=PTS/{speed},fps={FPS},crop={w}:{h}:{x}:{y}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout; n = len(raw) // (w * h * 3)
    return [Image.frombuffer('RGB', (w, h), raw[i * w * h * 3:(i + 1) * w * h * 3]) for i in range(n)]
CACHE = {}
def clip(key, s0, dur, speed, crop):
    if key not in CACHE:
        if len(CACHE) > 4: CACHE.pop(next(iter(CACHE)))
        CACHE[key] = grab(s0, dur, speed, crop)
    return CACHE[key]
def src_time(seg, which, u):
    c = seg[which]
    if c.get('freeze') is not None: return c['freeze']
    sp = c.get('speed', 1.0)
    if c.get('reverse'): return c['s0'] + (seg['o1'] - seg['o0']) * sp - u * sp
    return c['s0'] + u * sp
def frame_at(seg, which, u):
    c = seg[which]; sp = c.get('speed', 1.0); dur = seg['o1'] - seg['o0']
    if c.get('freeze') is not None: return clip((c['freeze'], 'f', tuple(c['crop'])), c['freeze'], .1, 1, c['crop'])[0]
    fr = clip((c['s0'], sp, tuple(c['crop']), dur), c['s0'], dur, sp, c['crop'])
    k = min(len(fr) - 1, int(u * FPS))
    if c.get('reverse'): k = len(fr) - 1 - k
    return fr[max(0, k)]
SEGS = spec['segments']; D = spec['dur']; NF = int(round(D * FPS)); TL = spec.get('timeline', [0, 40])
FLASH_D = [s['o0'] for s in SEGS if s.get('dark')]; FLASH_W = [s['o0'] for s in SEGS if s.get('white')]
DARKF = Image.new('RGBA', (W, H), (14, 18, 30, 235)); WHITEF = Image.new('RGBA', (W, H), (255, 255, 255, 235))
def scrub(fr, st, chip, t):
    d = ImageDraw.Draw(fr); y = spec.get('scrub_y', 1668); x0, x1 = 90, 990
    d.rounded_rectangle((x0, y - 7, x1, y + 7), 7, fill=GREY + (255,))
    k = cl((st - TL[0]) / (TL[1] - TL[0])); xp = x0 + k * (x1 - x0)
    d.rounded_rectangle((x0, y - 7, xp, y + 7), 7, fill=RED + (255,))
    for m in spec.get('marks', []):  # marker where the hit happens
        xm = x0 + cl((m - TL[0]) / (TL[1] - TL[0])) * (x1 - x0); d.polygon([(xm - 14, y - 34), (xm + 14, y - 34), (xm, y - 14)], fill=COB + (255,))
    d.ellipse((xp - 20, y - 20, xp + 20, y + 20), fill=WHITE + (255,), outline=RED + (255,), width=6)
    mm, ss = int(st // 60), st % 60
    paste(fr, T(f'{mm:02d}:{ss:05.2f}', 'en3', INK), 160, y + 46)
    if chip: paste(fr, pill([(chip, 'en2', WHITE)], bg=RED if ('◀' in chip or 'REC' in chip) else COB, outline=None), 860, y + 52)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
TOPC = spec['top_crop']; BOTC = spec['bot_crop']
for i in range(NF):
    t = i / FPS
    seg = next(s for s in SEGS if s['o0'] <= t < s['o1'] + 1e-6) if t < SEGS[-1]['o1'] else SEGS[-1]
    u = t - seg['o0']; m = seg['mode']
    fr = BGI.copy(); bob = 7 * math.sin(2 * math.pi * .4 * t); bob2 = 6 * math.sin(2 * math.pi * .37 * t + 1.3)
    lines = (u * 3) if seg.get('lines') else 0
    st = src_time(seg, 'bot' if 'bot' in seg else 'top', u)
    if m == 'split':
        top = frame_at(seg, 'top', u); bot = frame_at(seg, 'bot', u)
        if seg['bot'].get('blur'): bot = bot.filter(ImageFilter.GaussianBlur(seg['bot']['blur']))
        tw, th = seg.get('top_wh', (800, 640)); bw, bh = seg.get('bot_wh', (800, 790))
        paste(fr, monitor(top, tw, th, lines=lines), 540, seg.get('top_y', 520) + bob)
        paste(fr, monitor(bot, bw, bh, col=RED if seg.get('redbot') else COB, lines=lines), 540, seg.get('bot_y', 1230) + bob2)
    elif m == 'single':
        which = seg.get('which', 'top'); im = frame_at(seg, which, u)
        if seg[which].get('blur'): im = im.filter(ImageFilter.GaussianBlur(seg[which]['blur']))
        fw, fh = seg.get('wh', (900, 1150)); paste(fr, monitor(im, fw, fh, col=seg.get('col') and tuple(seg['col']) or COB, lines=lines), 540, seg.get('y', 880) + bob)
        if seg.get('pip'):  # small face picture-in-picture
            pc = seg['pip']; face = frame_at(seg, 'pipsrc', u); paste(fr, monitor(face, pc[0], pc[1], col=RED, r=24), pc[2], pc[3] + bob2)
    elif m == 'cta':
        card = frame_at(seg, 'card', u); face = frame_at(seg, 'top', u)
        lay = seg.get('layout', 'a')
        if lay == 'a':
            paste(fr, monitor(face, 480, 420, r=24), 295, 430 + bob); paste(fr, monitor(card, 480, 600, col=RED, r=24), 785, 480 + bob2)
        elif lay == 'b':
            paste(fr, monitor(card, 480, 600, col=RED, r=24), 295, 480 + bob); paste(fr, monitor(face, 480, 420, r=24), 785, 430 + bob2)
        else:
            paste(fr, monitor(card, 560, 700, col=RED, r=24), 540, 520 + bob); paste(fr, monitor(face, 300, 260, r=20), 860, 250 + bob2)
        k = eo((t - seg['base']) / .35)
        paste(fr, pill([(seg['l1'], 'h1', INK)], r=34), 540, 950 + 20 * (1 - k), 1, k)
        opts = seg['opts']
        for j, o in enumerate(opts):
            kk = eo((t - seg['base'] - .35 - .25 * j) / .3)
            on = (int((t - seg['base']) * 1.6) % len(opts)) == j
            paste(fr, pill([(o, 'h1', WHITE if on else INK)], bg=COB if on else WHITE, r=34), 780 - 480 * j, 1135 + 12 * (1 - kk), 1, kk)
        for s, f, c, y, d0 in seg.get('extra', []):
            kk = eo((t - seg['base'] - d0) / .3)
            if kk > 0: paste(fr, pill([(s, f, tuple(c))], r=24), 540, y + 14 * (1 - kk), 1, kk)
    if seg.get('q'): paste(fr, pill([(seg['q'], 'h1', WHITE)], bg=RED, outline=None, r=34), 540, seg.get('q_y', 1230) + bob2)
    if seg.get('cap'):
        ca = seg.get('cap_at', 0)
        kk = eo((u - ca) / .25) if u >= ca else 0
        if kk > 0: paste(fr, pill([(seg['cap'], 'h3', INK)]), 540, seg.get('cap_y', 1795), 1, kk)
    if m == 'hook':
        pass
    if seg.get('hook'):
        h1, h2 = spec['hook']
        paste(fr, pill([(h1, 'h1', WHITE)], bg=RED, outline=None, r=34), 540, spec.get('hook_y', 905) + bob)
        k2 = eo((u - seg.get('hook2_at', 1.2)) / .3)
        if k2 > 0: paste(fr, pill([(h2, 'h2', INK)], r=30), 540, spec.get('hook_y', 905) + 135 + bob + 14 * (1 - k2), 1, k2)
    if m != 'cta': scrub(fr, st, seg.get('chip'), t)
    # camera: gentle push + quiet reframes
    z = 1 + seg.get('push', .015) * min(1, u / max(.5, seg['o1'] - seg['o0']))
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
                im = T(sb['en'], 'sub', WHITE); bx = Image.new('RGBA', (im.width + 40, im.height + 14), INK + (235,)); bx.alpha_composite(im, (20, 7)); paste(fr, bx, 540, 1872)
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
