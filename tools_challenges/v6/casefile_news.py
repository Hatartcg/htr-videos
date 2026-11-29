"""casefile_news.py — HTR «أخبار وأسعار TCG» in a CASE-FILE / documentary look (new template, 29 Nov 2026 run, Mon 30 Nov 10:00).
Light paper background with a faint grid, manila folder, rubber stamps, slow documentary push-ins, typewriter-style reveals.
Fonts: Lalezar / Anton / Readex Pro only. No yellow (manila is a pale peach, not yellow). Every scene = list of elements.
python3 casefile_news.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
FONTS = {'ar': lambda s: F('font_lalezar.ttf', s), 'num': lambda s: F('font_anton.ttf', s), 'tx': lambda s: F('font_readex_b.ttf', s), 'tr': lambda s: F('font_readex.ttf', s)}
COL = {'paper': (247, 243, 234), 'ink': (22, 30, 56), 'red': (215, 38, 61), 'teal': (20, 150, 130), 'blue': (40, 80, 200), 'grey': (120, 120, 132),
       'white': (255, 255, 255), 'manila': (240, 214, 186), 'dark': (22, 30, 56), 'rose': (252, 228, 228), 'mint': (220, 244, 238)}
def C(c): return tuple(c) if isinstance(c, list) else COL[c]
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ebk(x, s=1.7): x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill, pad=10, box=None, r=22, maxw=None):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    bx = 24 if box else 0
    im = Image.new('RGBA', (w + 2 * pad + 2 * bx, h + 2 * pad + bx), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    if box: dr.rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=box)
    dr.text((pad + bx - b[0], pad + bx // 2 - b[1]), s, font=f, fill=fill)
    if maxw and im.width > maxw: im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= .01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def shadow(im, off=10, blur=14, a=80):
    sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); m = im.getchannel('A').point(lambda v: int(v * a / 255))
    sh.paste((0, 0, 0, 255), (30 + off // 2, 30 + off), m); sh = sh.filter(ImageFilter.GaussianBlur(blur)); sh.alpha_composite(im, (30, 30)); return sh
IMC = {}
def load(path, h=None, w=None, trim=True):
    key = (path, h, w)
    if key not in IMC:
        im = Image.open(path).convert('RGBA')
        if trim:
            bb = Image.eval(im.convert('L'), lambda v: 255 if v < 244 else 0).getbbox()
            if bb: im = im.crop(bb)
        if h: im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
        elif w: im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
        IMC[key] = im
    return IMC[key]
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (240, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 239, 103), 28, fill=(255, 255, 255, 245)); PILL.alpha_composite(LOGO, (20, 14))
def paper(bg):
    im = Image.new('RGBA', (W, H), C(bg) + (255,)); d = ImageDraw.Draw(im)
    if bg in ('paper', 'rose', 'mint'):
        g = tuple(max(0, v - 14) for v in C(bg))
        for x in range(0, W, 60): d.line((x, 0, x, H), fill=g + (255,), width=1)
        for y in range(0, H, 60): d.line((0, y, W, y), fill=g + (255,), width=1)
    return im
BG = {}
def stamp(txt, col, size=90):
    im = timg(txt, FONTS['ar'](size), C(col), pad=18); fr = Image.new('RGBA', (im.width + 24, im.height + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(fr)
    d.rounded_rectangle((4, 4, fr.width - 5, fr.height - 5), 18, outline=C(col) + (255,), width=8); fr.alpha_composite(im, (12, 12)); return fr
def folder(w, h, label):
    im = Image.new('RGBA', (w, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im); m = C('manila')
    d.rounded_rectangle((0, 0, 360, 100), 24, fill=m + (255,)); d.rounded_rectangle((0, 50, w - 1, h + 59), 26, fill=m + (255,))
    l = timg(label, FONTS['tx'](40), C('ink'), pad=0); im.alpha_composite(l, (30, 22)); return im
def element(fr, e, t, s0):
    lt = t - s0 - e.get('t', 0)
    if lt < 0 or ('until' in e and t - s0 >= e['until']): return
    k = e['k']; x, y = e.get('x', W / 2), e['y']; a = min(1, lt / e.get('fade', .2)) if e.get('fade_in', True) else 1
    sc = ebk(lt * e.get('pop', 3.5)) if e.get('pop') else 1
    if e.get('push'): sc *= 1 + e['push'] * (t - s0)
    rot = e.get('rot', 0) + (1.6 * math.sin((t - s0) * 1.4 + e['y'] * .01) if k in ('img', 'folder') else 0)
    if k == 'text':
        im = timg(e['s'], FONTS[e.get('f', 'ar')](e['size']), C(e.get('c', 'ink')), pad=e.get('pad', 8), box=C(e['box']) + (245,) if e.get('box') else None, maxw=e.get('maxw', W - 90))
        if e.get('type'):  # typewriter reveal (left-to-right wipe for latin, right-to-left for arabic)
            fr_ = min(1, lt / e['type']); w = int(im.width * fr_); m = Image.new('L', im.size, 0)
            ImageDraw.Draw(m).rectangle((im.width - w, 0, im.width, im.height) if e.get('rtl', True) else (0, 0, w, im.height), fill=255)
            im = im.copy(); im.putalpha(Image.composite(im.getchannel('A'), Image.new('L', im.size, 0), m))
        paste(fr, im, x, y, sc, a, rot)
    elif k == 'img':
        im = load(e['p'], e.get('h'), e.get('w'))
        if e.get('blur'): im = im.filter(ImageFilter.GaussianBlur(e['blur']))
        paste(fr, shadow(im) if e.get('shadow', True) else im, x, y, sc, a, rot)
    elif k == 'stamp':
        paste(fr, stamp(e['s'], e.get('c', 'red'), e.get('size', 90)), x, y, max(.01, 1 + 1.2 * (1 - eo(lt * 6))), min(1, lt * 8), rot or -8)
    elif k == 'folder':
        paste(fr, shadow(folder(e['w'], e['h'], e['s'])), x, y, sc, a, rot)
    elif k == 'bar':  # horizontal value bar: {v, vmax, c, label}
        u = eo(lt * 1.6); bw = int((e.get('w', 760)) * e['v'] / e['vmax'] * u); d = ImageDraw.Draw(fr); x0 = int(x - e.get('w', 760) / 2)
        d.rounded_rectangle((x0, y - 40, x0 + e.get('w', 760), y + 40), 20, fill=(230, 226, 216, 255))
        if bw > 10: d.rounded_rectangle((x0, y - 40, x0 + bw, y + 40), 20, fill=C(e.get('c', 'red')) + (255,))
        l = timg(e['label'], FONTS['tx'](38), C('white') if bw > 400 else C('ink'), pad=0); fr.alpha_composite(l, (x0 + 24, y - l.height // 2))
    elif k == 'line':
        d = ImageDraw.Draw(fr); u = eo(lt * 2); d.line((e['x0'], y, e['x0'] + (e['x1'] - e['x0']) * u, y), fill=C(e.get('c', 'ink')) + (255,), width=e.get('wd', 6))
    elif k == 'check':  # checklist row with a tick that draws in
        d = ImageDraw.Draw(fr); bx = int(x); d.rounded_rectangle((bx - 40, y - 40, bx + 40, y + 40), 14, outline=C('ink') + (255,), width=6)
        u = eo(lt * 3)
        if u > 0: d.line([(bx - 22, y), (bx - 6, y + 20)][:2], fill=C('teal') + (255,), width=12)
        if u > .5: d.line([(bx - 6, y + 20), (bx - 6 + 34 * (u - .5) * 2, y + 20 - 44 * (u - .5) * 2)], fill=C('teal') + (255,), width=12)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', spec['audio'],
                      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
scenes = spec['scenes']; NF = int(round(spec['dur'] * FPS))
for fi in range(NF):
    t = fi / FPS; sc = next((s for s in scenes if s['s'] <= t < s['e']), scenes[-1]); ul = t - sc['s']
    bg = sc.get('bg', 'paper')
    if bg not in BG: BG[bg] = paper(bg)
    fr = BG[bg].copy()
    for e in sc['els']: element(fr, e, t, sc['s'])
    z = 1 + sc.get('zoom', spec.get('zoom', .03)) * ul + sum(pz[1] for pz in spec.get('punch', []) if pz[0] <= t < pz[0] + pz[2])
    if z > 1.0005:
        w, h = W / z, H / z; cy = sc.get('zy', H / 2); y0 = min(max(cy - h / 2, 0), H - h)
        fr = fr.resize((W, H), Image.BICUBIC, box=((W - w) / 2, y0, (W + w) / 2, y0 + h))
    fl = spec.get('flash', .22)
    if sc is not scenes[0] and ul < fl:
        col = C(sc.get('flash_c', 'dark')); fr = Image.alpha_composite(fr, Image.new('RGBA', (W, H), col + (int(240 * (1 - ul / fl)),)))
    fr.alpha_composite(PILL, (30, 30))
    if spec.get('chip'): paste(fr, timg(spec['chip'], FONTS['tx'](30), C('white'), pad=6, box=C('ink') + (235,), r=18), W - 210, 82)
    if SUBS:
        for c in spec.get('subs', []):
            if c['s'] <= t < c['e']:
                im = timg(c['t'], FONTS['tx'](36), C('white'), pad=8, box=C('ink') + (240,), r=20, maxw=W - 80); paste(fr, im, W / 2, 1850)
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('ok', OUT)
