"""mythfact_news.py — HTR «أخبار وأسعار TCG» in a CLEAN MINIMAL WHITE «خرافة ولا حقيقة» template (new 30 Nov 2026, ep37, Tue 1 Dec 10:00).
White studio background with soft shadows, big Anton/Lalezar type, red ✗ MYTH and teal ✓ FACT stamps, price tags that drop in,
a calendar flip, smooth eased slides (one transition family: horizontal slide + stamp slam). No yellow. Fonts: Lalezar/Anton/Readex Pro.
python3 mythfact_news.py spec.json out.mp4 [--subs]   (video only; audio muxed afterwards)"""
import sys, json, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s); TR = lambda s: F('font_readex.ttf', s)
COL = {'bg': (250, 250, 252), 'ink': (18, 22, 40), 'red': (226, 45, 62), 'teal': (0, 158, 140), 'grey': (140, 144, 158), 'light': (234, 236, 242),
       'white': (255, 255, 255), 'violet': (96, 64, 220), 'rose': (255, 232, 236), 'mint': (222, 246, 241)}
def C(c): return tuple(c) if isinstance(c, list) else COL[c]
def cl(x): return min(max(x, 0.0), 1.0)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ebk(x, s=1.8): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill, pad=8):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f)
    im = Image.new('RGBA', (b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill); return im
def boxed(s, f, fill, bg, padx=34, pady=18, r=26):
    t = timg(s, f, fill); im = Image.new('RGBA', (t.width + 2 * padx, t.height + 2 * pady), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=bg); im.alpha_composite(t, (padx, pady)); return im
def fitw(im, mw):
    return im if im.width <= mw else im.resize((mw, int(im.height * mw / im.width)), Image.LANCZOS)
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= .01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
SH = {}
def shadow(im, blur=22, a=60, off=18):
    k = (id(im), blur, a)
    if k in SH: return SH[k]
    sh = Image.new('RGBA', (im.width + 120, im.height + 120), (0, 0, 0, 0)); m = im.getchannel('A').point(lambda v: int(v * a / 255))
    sh.paste((20, 24, 50, 255), (60, 60 + off), m); sh = sh.filter(ImageFilter.GaussianBlur(blur)); sh.alpha_composite(im, (60, 60)); SH[k] = sh; return sh
IMC = {}
def load(path, h=None, w=None):
    k = (path, h, w)
    if k not in IMC:
        im = Image.open(path).convert('RGBA')
        bb = Image.eval(im.convert('L'), lambda v: 255 if v < 246 else 0).getbbox()
        if bb: im = im.crop(bb)
        px = im.load()
        # white matte → transparent (product shots on white)
        g = im.convert('L'); mask = g.point(lambda v: 0 if v > 248 else 255).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1))
        im.putalpha(Image.composite(im.getchannel('A'), Image.new('L', im.size, 0), mask))
        if h and w:
            sc = min(h / im.height, w / im.width); im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
        elif h: im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
        elif w: im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
        IMC[k] = im
    return IMC[k]
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA'); LOGO = LOGO.resize((210, int(LOGO.height * 210 / LOGO.width)), Image.LANCZOS)
def bg():
    im = Image.new('RGBA', (W, H), C('bg') + (255,)); d = ImageDraw.Draw(im)
    for y in range(0, H, 6):  # very soft vertical light falloff
        v = int(6 * (y / H)); d.line((0, y, W, y), fill=(250 - v, 250 - v, 253 - v // 2, 255), width=6)
    return im
BG = bg()
def stamp(kind, size=1.0):
    col = C('red') if kind == 'myth' else C('teal'); word = 'خرافة' if kind == 'myth' else 'حقيقة'; en = 'MYTH' if kind == 'myth' else 'FACT'
    mark = '✗' if kind == 'myth' else '✓'
    t1 = timg(word, AR(int(120 * size)), col); t2 = timg(en, NUM(int(54 * size)), col)
    w = max(t1.width, t2.width) + int(80 * size); h = t1.height + t2.height + int(40 * size)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, w - 5, h - 5), int(30 * size), outline=col + (255,), width=int(10 * size), fill=(255, 255, 255, 235))
    im.alpha_composite(t1, ((w - t1.width) // 2, int(14 * size))); im.alpha_composite(t2, ((w - t2.width) // 2, int(14 * size) + t1.height - int(6 * size)))
    return im
def pricetag(txt, col, sub=None):
    t = timg(txt, NUM(120), C('white'))
    s = timg(sub, TX(40), C('white')) if sub else None
    w = t.width + 90; h = t.height + (s.height if s else 0) + 50
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 34, fill=C(col) + (255,))
    if s: im.alpha_composite(s, ((w - s.width) // 2, 16))
    im.alpha_composite(t, ((w - t.width) // 2, 16 + (s.height - 6 if s else 8)))
    return im
def calendar(day, dnum, col, cross=False, circle=0.0):
    im = Image.new('RGBA', (360, 400), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 359, 399), 40, fill=(255, 255, 255, 255), outline=C('light') + (255,), width=4)
    d.rounded_rectangle((0, 0, 359, 110), 40, fill=C(col) + (255,)); d.rectangle((0, 70, 359, 110), fill=C(col) + (255,))
    t = timg(day, NUM(70), C('white')); im.alpha_composite(t, ((360 - t.width) // 2, 18))
    n = timg(dnum, NUM(190), C('ink')); im.alpha_composite(n, ((360 - n.width) // 2, 130))
    if cross:
        d.line((40, 140, 320, 370), fill=C('red') + (255,), width=22); d.line((320, 140, 40, 370), fill=C('red') + (255,), width=22)
    if circle > 0:
        d.arc((-10, 100, 370, 420), -90, -90 + 360 * circle, fill=C('teal') + (255,), width=16)
    return im
FR = {}
def blob(col):
    m = Image.new('L', (800, 800), 0); ImageDraw.Draw(m).ellipse((200, 200, 600, 600), fill=200); m = m.filter(ImageFilter.GaussianBlur(80))
    c = tuple(max(0, v - 8) for v in C(col)); b = Image.new('RGBA', (800, 800), c + (255,)); b.putalpha(m); return b
BLOB = {c: blob(c) for c in ('mint', 'rose', 'light')}
def render(t):
    sc = None
    for s in spec['scenes']:
        if s['s'] <= t < s['e']: sc = s
    if sc is None: sc = spec['scenes'][-1]
    lt = t - sc['s']; dur = sc['e'] - sc['s']
    im = BG.copy()
    # soft drifting light blobs (keeps the white studio alive; no frozen seconds)
    for i, (bx, by, col) in enumerate(((180, 700, 'mint'), (900, 1250, 'rose'), (560, 1750, 'light'))):
        paste(im, BLOB[col], bx + 90 * math.sin(t * .55 + i * 2.1), by + 70 * math.cos(t * .43 + i * 1.3), 1 + .08 * math.sin(t * .7 + i))
    # slide-in of the whole scene (horizontal, eased) except the first
    slide = 0 if (sc is spec['scenes'][0] or sc.get('cut')) else int((1 - eo(lt / .35)) * 260)
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for el in sc['els']:
        a0 = el.get('at', 0); ea = el.get('until', 99)
        if lt < a0 or lt > ea: continue
        p = (lt - a0); k = el['k']; cx, cy = el.get('x', 540), el.get('y', 960)
        push = 1 + el.get('push', 0) * (lt / max(dur, .1))
        if k == 'img':
            m = load(el['src'], el.get('h'), el.get('w'))
            s = (ebk(p / .45) if el.get('pop', True) else 1) * push
            paste(layer, shadow(m), cx, cy + el.get('float', 10) * math.sin(t * 1.9 + cx * .01), s, eo(p / .2), el.get('rot', 0))
        elif k == 'text':
            f = {'ar': AR, 'num': NUM, 'tx': TX, 'tr': TR}[el.get('f', 'ar')](el['size'])
            m = boxed(el['t'], f, C(el.get('col', 'white')), C(el['box']) + (255,)) if el.get('box') else timg(el['t'], f, C(el.get('col', 'ink')))
            m = fitw(m, el.get('maxw', 980))
            yy = cy + (1 - eo(p / .3)) * 40
            pu = 1 + el.get('pulse', 0) * abs(math.sin(lt * 5))
            paste(layer, m, cx, yy, push * pu, eo(p / .22), el.get('rot', 0) + el.get('wob', 0) * math.sin(lt * 6))
        elif k == 'stamp':
            s = 2.2 - 1.2 * eo(p / .18)
            paste(layer, shadow(stamp(el['kind'], el.get('size', 1))), cx, cy, s * push, eo(p / .1), el.get('rot', -8))
        elif k == 'tag':
            m = pricetag(el['t'], el['col'], el.get('sub'))
            yy = cy - (1 - eo(p / .3)) * 160
            paste(layer, shadow(m, 16, 50, 12), cx, yy, push, eo(p / .15), el.get('rot', 0))
        elif k == 'strike':
            w = el['w'] * eo(p / .25); d = ImageDraw.Draw(layer)
            d.line((cx - el['w'] / 2, cy, cx - el['w'] / 2 + w, cy + el.get('dy', 0) * eo(p / .25)), fill=C('red') + (255,), width=18)
        elif k == 'cal':
            m = calendar(el['day'], el['n'], el['col'], el.get('cross', False) and p > .5, eo((p - .3) / .5) if el.get('circle') else 0)
            paste(layer, shadow(m), cx, cy, ebk(p / .4) if el.get('pop', True) else 1, eo(p / .2) if el.get('pop', True) else 1, el.get('rot', 0))
        elif k == 'bar':
            d = ImageDraw.Draw(layer); w = el['w'] * eo(p / .6)
            d.rounded_rectangle((cx - el['w'] / 2, cy - 30, cx - el['w'] / 2 + max(w, 60), cy + 30), 30, fill=C(el['col']) + (255,))
        elif k == 'line':
            d = ImageDraw.Draw(layer); w = el['w'] * eo(p / .4)
            d.rounded_rectangle((cx - w / 2, cy - 5, cx + w / 2, cy + 5), 5, fill=C(el.get('col', 'ink')) + (255,))
    if slide: im.alpha_composite(layer, (slide, 0))
    else: im.alpha_composite(layer)
    # logo pill top-right, always visible
    pill = Image.new('RGBA', (LOGO.width + 44, LOGO.height + 28), (0, 0, 0, 0)); ImageDraw.Draw(pill).rounded_rectangle((0, 0, pill.width - 1, pill.height - 1), 26, fill=(255, 255, 255, 250), outline=C('light') + (255,), width=3)
    pill.alpha_composite(LOGO, (22, 14)); paste(im, shadow(pill, 10, 40, 6), W - 60 - pill.width // 2, 120)
    # series chip top-left
    chip = boxed('أخبار وأسعار TCG', TX(34), C('white'), C('ink') + (255,), 26, 12, 22); paste(im, chip, 60 + chip.width // 2, 120)
    if SUBS:
        for sb in spec.get('subs', []):
            if sb['s'] <= t < sb['e']:
                m = fitw(boxed(sb['t'], TX(44), C('white'), (18, 22, 40, 225), 26, 12, 18), 960); paste(im, m, 540, 1560)
    return im.convert('RGB')
if __name__ == '__main__':
    T = spec['total']; n = int(T * FPS)
    if len(sys.argv) > 3 and sys.argv[3] == 'stills':
        for x in sys.argv[4:]: render(float(x)).save(f'{OUT}_{x}.jpg')
        sys.exit()
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
    for i in range(n): p.stdin.write(render(i / FPS).tobytes())
    p.stdin.close(); p.wait()
