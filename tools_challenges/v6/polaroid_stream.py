"""polaroid_stream.py — HTR stream-reel template «cork board + polaroids» (2 Dec 2026, content-maker). New look: a speed-run of a
whole box inside a pinned polaroid on a cork board; every good card gets «snapped» (shutter flash) into a mini polaroid that flies
to the board; a stopwatch shows the real stream time racing; the hit is revealed at real speed, then Hadi's face polaroid.
Source: Hadi's vertical stream 720x1280 (face cam top, OLD ticker y≈466–528 NEVER shown: only the face crop y<460 and the card
crop y>=560 are used). python3 polaroid_stream.py spec.json out.mp4"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
SW, SH = 720, 1280
CROPS = {'cards': (0, 560, 720, 1280), 'face': (60, 10, 660, 450), 'box': (40, 560, 680, 1200)}
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TXT = lambda s: F('font_readex.ttf', s)
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def eio(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def ebk(x, s=1.6): x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
INK = (34, 26, 22); PAPER = (250, 248, 242); RED = (214, 40, 57); TEAL = (0, 150, 160)
def text_img(s, f, fill=INK, pad=12):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill); return im
def label(s, f, bg=PAPER, fill=INK, tape=True):
    t = text_img(s, f, fill, pad=6); im = Image.new('RGBA', (t.width + 60, t.height + 34), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 8, im.width - 1, im.height - 9), fill=bg + (255,)); im.alpha_composite(t, (30, 17))
    if tape:
        for x0 in (8, im.width - 78):
            tp = Image.new('RGBA', (70, 26), (236, 226, 196, 205)); im.alpha_composite(tp, (x0, 0))
    return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
# ---------- cork board ----------
rg = np.random.default_rng(3)
base = np.array([178, 134, 92], float)
n1 = rg.standard_normal((H // 3, W // 3)).repeat(3, 0).repeat(3, 1) * 10
n2 = (rg.random((H, W)) > .985) * rg.uniform(-45, 25, (H, W))
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2)
cork = np.clip(base[None, None, :] + (n1 + n2)[..., None] * np.array([1, .85, .7]) - (r * 70)[..., None], 0, 255).astype(np.uint8)
CORK = Image.fromarray(cork).convert('RGBA')
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((220, 82), Image.LANCZOS)
PILL = Image.new('RGBA', (262, 112), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 261, 111), 26, fill=(255, 255, 255, 245)); PILL.alpha_composite(LOGO, (21, 15))
def pin(col=RED):
    im = Image.new('RGBA', (54, 54), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((6, 10, 50, 54), fill=(0, 0, 0, 70))
    d.ellipse((2, 2, 46, 46), fill=col + (255,)); d.ellipse((12, 9, 24, 21), fill=(255, 255, 255, 150)); return im
PIN = pin(); PIN2 = pin(TEAL)
def polaroid(photo, cap=None, capf=None, border=34, bottom=130):
    pw, ph = photo.size; im = Image.new('RGBA', (pw + 2 * border, ph + border + bottom), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((10, 14, im.width - 1, im.height - 1), fill=(0, 0, 0, 90))
    sh = sh.filter(ImageFilter.GaussianBlur(9)); out = Image.new('RGBA', (im.width + 30, im.height + 30), (0, 0, 0, 0)); out.alpha_composite(sh, (6, 8))
    card = Image.new('RGBA', im.size, PAPER + (255,)); card.paste(photo.convert('RGB'), (border, border))
    if cap:
        t = text_img(cap, capf or AR(64)); card.alpha_composite(t, ((card.width - t.width) // 2, ph + border + (bottom - t.height) // 2))
    out.alpha_composite(card, (0, 0)); return out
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
def grab(st):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(st), '-i', spec['src'], '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.frombytes('RGB', (SW, SH), b)
def crop(img, kind, z=1.0, fx=.5, fy=.5, size=(820, 820)):
    x0, y0, x1, y1 = CROPS[kind]; w, h = (x1 - x0) / z, (y1 - y0) / z
    cx = x0 + (x1 - x0) * fx; cy = y0 + (y1 - y0) * fy
    a = min(max(cx - w / 2, x0), x1 - w); b = min(max(cy - h / 2, y0), y1 - h)
    return img.resize(size, Image.BICUBIC, box=(a, b, a + w, b + h))
# ---------- main ----------
segs = spec['segments']; D = spec['dur']; NF = int(round(D * FPS)); snaps = spec['snaps']
for sn in snaps:
    sn['img'] = polaroid(crop(grab(sn['s']), 'cards', 1.15, .5, .45, (300, 300)), sn.get('cap'), AR(40), 16, 70)
SLOTS = spec['slots']
GRID = [sn['img'] for sn in snaps] + [polaroid(crop(grab(g['s']), 'cards', g.get('z', 1.15), .5, .45, (300, 300)), g.get('cap'), AR(40), 16, 70) for g in spec.get('grid_extra', [])]
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M',
                      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
readers, stills = {}, {}
SPEEDRUN = spec['speedrun']  # [o0, o1, s0, s1]
for i in range(NF):
    t = i / FPS
    sg = next((s for s in segs if s['o0'] <= t < s['o1']), segs[-1])
    u = (t - sg['o0']) / max(1e-6, sg['o1'] - sg['o0'])
    if sg['type'] == 'freeze':
        if sg['at'] not in stills: stills[sg['at']] = grab(sg['at'])
        src = stills[sg['at']]; st = sg['at']
    else:
        key = id(sg)
        if key not in readers: readers[key] = Reader(sg['s0'], sg['s1'], sg.get('rfps', 30))
        m = u if sg.get('map', 'lin') == 'lin' else (1 - (1 - u) ** 2.2 if sg['map'] == 'rampdown' else u)
        st = sg['s0'] + m * (sg['s1'] - sg['s0']); src = readers[key].at(st)
    z0, z1 = sg.get('z', [1, 1]); z = z0 + (z1 - z0) * (eio(u) if sg.get('ease') else u)
    fr = CORK.copy()
    if sg['type'] == 'grid':
        GP = spec['grid_pos']
        for k, gi in enumerate(GRID):
            gx, gy, gs = GP[k]; kk = eo((t - sg['o0'] - k * .08) / .3)
            if kk <= 0: continue
            paste(fr, gi, gx, gy, gs * (.6 + .4 * ebk(kk)), kk, 3 * math.sin(k * 1.7 + t * 1.1))
            bd = Image.new('RGBA', (110, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(bd); d.ellipse((0, 0, 109, 109), fill=RED + (255,), outline=(255, 255, 255, 255), width=6)
            n = text_img(str(k + 1), NUM(66), (255, 255, 255), 0); bd.alpha_composite(n, ((110 - n.width) // 2, (110 - n.height) // 2 - 4))
            paste(fr, bd, gx - gi.width * gs / 2 + 30, gy - gi.height * gs / 2 + 30, kk * (1 + .12 * max(0, 1 - ((t - sg['o0']) % (60 / 140 * 2)) / .2)))
    else:
        # board snaps already landed
        for k, sn in enumerate(snaps):
            if t >= sn['o'] + .55:
                sx, sy, sr = SLOTS[k]; SS = spec.get('slot_scale', .62); paste(fr, sn['img'], sx, sy, SS, 1, sr); paste(fr, PIN2 if k % 2 else PIN, sx, sy - 200 * SS, .7)
        # main polaroid
        mp = sg.get('main', spec['main']); kind = sg.get('crop', 'cards')
        photo = crop(src, kind, z, *sg.get('f', [.5, .5]), size=tuple(mp.get('size', [820, 820])))
        cap = sg.get('cap')
        pol = polaroid(photo, cap, AR(66))
        rot = mp.get('rot', -2) + .6 * math.sin(t * 1.3)
        paste(fr, pol, mp['x'], mp['y'], mp.get('s', 1), 1, rot); paste(fr, PIN, mp['x'], mp['y'] - pol.height * mp.get('s', 1) / 2 + 26, 1)
    # face polaroid overlay
    for fo in spec.get('face', []):
        if fo['o0'] <= t < fo['o1']:
            if 'r' not in fo: fo['r'] = Reader(fo['s0'], fo['s1'] + 1, 30)
            fimg = crop(fo['r'].at(fo['s0'] + (t - fo['o0'])), 'face', fo.get('z', 1.0), .5, .45, (520, 380))
            k = eo((t - fo['o0']) / .35)
            paste(fr, polaroid(fimg, fo.get('cap'), AR(50), 22, 92), fo['x'], fo['y'] + (1 - k) * 260, fo.get('s', 1), k, fo.get('rot', 4))
    # flying snaps
    for k, sn in enumerate(snaps):
        if sn['o'] <= t < sn['o'] + .55:
            v = eo((t - sn['o']) / .55); sx, sy, sr = SLOTS[k]
            SS = spec.get('slot_scale', .62); paste(fr, sn['img'], mp['x'] + (sx - mp['x']) * v, mp['y'] + (sy - mp['y']) * v, 1.25 - (1.25 - SS) * v, 1, sr * v)
    # stopwatch
    sw = spec['stopwatch']
    if sw['o0'] <= t < sw['o1']:
        o0, o1, s0, s1 = SPEEDRUN
        cur = s0 if t < o0 else (min(st, s1 + 30) if t < sw['freeze'] else sw['hold'])
        el = max(0, cur - s0); txt = f'{int(el // 60)}:{int(el % 60):02d}'
        bd = Image.new('RGBA', (300, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(bd); d.rounded_rectangle((0, 0, 299, 149), 28, fill=INK + (240,))
        tl = text_img(txt, NUM(96), (255, 255, 255), 0); bd.alpha_composite(tl, ((300 - tl.width) // 2, 10))
        sub = text_img('وقت البث', TXT(26), (255, 210, 200), 0); bd.alpha_composite(sub, ((300 - sub.width) // 2, 112))
        paste(fr, bd, sw['x'], sw['y'], 1 + (.06 if o0 <= t < o1 and (t * 2.33) % 1 < .12 else 0), 1, 3)
    # labels / text
    for o in spec['texts']:
        if o['s'] <= t < o['e']:
            k = (t - o['s']) / .25; a = min(1, max(0, k), max(0, (o['e'] - t) / .15)) if o.get('fade', True) else 1
            f = {'ar': AR, 'num': NUM, 'txt': TXT}[o.get('font', 'ar')](o['size'])
            im = label(o['t'], f, tuple(o.get('bg', PAPER)), tuple(o.get('fill', INK)), o.get('tape', True))
            sc = ebk(k) if o.get('pop', True) else 1
            paste(fr, im, o.get('x', W / 2), o['y'], max(.01, sc) * (1 + o.get('pulse', 0) * max(0, 1 - ((t - o['s']) % 1) / .3)), a, o.get('rot', 0))
    paste(fr, PILL, 160, 96)
    if SUBS:
        for c in spec.get('subs', []):
            if c['s'] <= t < c['e']:
                im = text_img(c['t'], TXT(38), (255, 255, 255), 12); bx = Image.new('RGBA', (im.width + 16, im.height + 4), INK + (225,)); bx.alpha_composite(im, (8, 2))
                if bx.width > W - 60: bx = bx.resize((W - 60, int(bx.height * (W - 60) / bx.width)), Image.LANCZOS)
                paste(fr, bx, W / 2, spec.get('sub_y', 1862))
    # flashes (shutter)
    for fl in spec['flashes']:
        if fl <= t < fl + .2:
            a = 1 - (t - fl) / .2; fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(235 * a))))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
