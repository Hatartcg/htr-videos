"""calendar_news.py — «أخبار وأسعار TCG» template «tear-off desk calendar countdown» (2 Dec 2026, content-maker). New look:
a paper desk calendar (red header, big day number) on a green desk that changes shade every item; each item tears the top page
off (it curls up and flies away) to reveal the next date; real product photos slide in beside the page with a #4→#1 rank badge;
fact chips stamp in. python3 calendar_news.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TXT = lambda s: F('font_readex.ttf', s)
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def eio(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def ebk(x, s=1.6): x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
INK = (30, 34, 40); WHITE = (255, 255, 255); RED = (226, 59, 59); PAPER = (252, 250, 245)
def text_img(s, f, fill=INK, pad=10):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill); return im
def chip(s, f, bg, fill=WHITE, r=22, px=26, py=10):
    t = text_img(s, f, fill, 4); im = Image.new('RGBA', (t.width + 2 * px, t.height + 2 * py), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=bg + (255,)); im.alpha_composite(t, (px, py)); return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def desk(c):
    rg = np.random.default_rng(5); a = np.zeros((H, W, 3)) + np.array(c)[None, None, :]
    yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * .45) / H) ** 2)
    a += (rg.standard_normal((H // 4, W // 4)).repeat(4, 0).repeat(4, 1) * 4)[..., None] - (r * 60)[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
BGS = {k: desk(v) for k, v in spec['bgs'].items()}
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((220, 82), Image.LANCZOS)
PILL = Image.new('RGBA', (262, 112), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 261, 111), 26, fill=(255, 255, 255, 245)); PILL.alpha_composite(LOGO, (21, 15))
PW, PH = 470, 560
def page(month, day, wd):
    im = Image.new('RGBA', (PW + 30, PH + 40), (0, 0, 0, 0)); sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((14, 22, PW + 14, PH + 22), 26, fill=(0, 0, 0, 90)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    p = Image.new('RGBA', (PW, PH), (0, 0, 0, 0)); d = ImageDraw.Draw(p); d.rounded_rectangle((0, 0, PW - 1, PH - 1), 26, fill=PAPER + (255,))
    d.rounded_rectangle((0, 0, PW - 1, 150), 26, fill=RED + (255,)); d.rectangle((0, 120, PW - 1, 150), fill=RED + (255,))
    for x in range(70, PW - 40, 66): d.ellipse((x, -14, x + 26, 12), fill=(60, 60, 70, 255))
    m = text_img(month, NUM(78), WHITE, 0); p.alpha_composite(m, ((PW - m.width) // 2, 36))
    dd = text_img(day, NUM(250), INK, 0); p.alpha_composite(dd, ((PW - dd.width) // 2, 175))
    w = text_img(wd, AR(66), RED, 0); p.alpha_composite(w, ((PW - w.width) // 2, PH - 120))
    im.alpha_composite(p, (0, 0)); return im
def prod(path, w):
    im = Image.open(path).convert('RGBA'); bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
    a = np.array(im.convert('RGB')).astype(int); mask = (np.abs(a - 255).sum(2) > 24).astype(np.uint8) * 255
    im.putalpha(Image.fromarray(mask).filter(ImageFilter.MaxFilter(3)))
    bb = im.getbbox(); im = im.crop(bb); h = int(w * im.height / im.width); im = im.resize((w, h), Image.LANCZOS)
    out = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); sh = Image.new('RGBA', out.size, (0, 0, 0, 0)); sh.paste((0, 0, 0, 110), (18, 26), im.getchannel('A'))
    out.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); out.alpha_composite(im, (10, 10)); return out
PAGES = {k: page(*v) for k, v in spec['pages'].items()}
PRODS = {k: prod(v[0], v[1]) for k, v in spec['prods'].items()}
def badge(n, s=150):
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse((0, 0, s - 1, s - 1), fill=INK + (255,), outline=WHITE + (255,), width=8)
    t = text_img('#' + n, NUM(int(s * .46)), WHITE, 0); im.alpha_composite(t, ((s - t.width) // 2, (s - t.height) // 2 - 4)); return im
D = spec['dur']; NF = int(round(D * FPS))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M',
                      '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(NF):
    t = i / FPS
    sc = next((s for s in spec['scenes'] if s['o0'] <= t < s['o1']), spec['scenes'][-1]); u = t - sc['o0']; dur = sc['o1'] - sc['o0']
    fr = BGS[sc['bg']].copy()
    z = 1 + sc.get('push', 0) * eio(u / dur)
    px, py = sc.get('page_xy', [540, 820])
    # page under (next) + tearing page on top
    if sc.get('page'):
        paste(fr, PAGES[sc['page']], px, py + 6 * math.sin(t * 1.7), z, 1, sc.get('page_rot', -3) + 1.2 * math.sin(t * 1.1))
    if sc.get('tear') and u < .55:
        k = eo(u / .55); paste(fr, PAGES[sc['tear']], px + 380 * k, py - 900 * k * k, z * (1 - .25 * k), 1 - k * .6, -3 - 70 * k)
    for j, it in enumerate(sc.get('prods', [])):
        k = eo((u - it.get('d', .15)) / .45)
        if k <= 0: continue
        x, y, s_ = it['xy'][0], it['xy'][1], it.get('s', 1)
        paste(fr, PRODS[it['k']], x + (1 - k) * it.get('from', 600), y + 10 * math.sin(t * 2 + j), s_ * z * (1 + .03 * math.sin(t * 2.6 + j)), k, it.get('rot', 0) + 2 * math.sin(t * 1.4 + j))
    if sc.get('rank'):
        k = ebk((u - .2) / .35); paste(fr, badge(sc['rank']), sc.get('rank_xy', [200, 470])[0], sc.get('rank_xy', [200, 470])[1], max(.01, k) * (1 + .08 * max(0, 1 - (u % (60 / 112 * 2)) / .2)), 1 if k > 0 else 0)
    dz = 1.05 + .02 * math.sin(t * 1.9); dx = 14 * math.sin(t * 1.3); dy = 10 * math.cos(t * 1.1)
    w_, h_ = W / dz, H / dz; x0 = (W - w_) / 2 + dx; y0 = (H - h_) / 2 + dy
    fr = fr.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w_, y0 + h_))
    for o in spec['texts']:
        if o['s'] <= t < o['e']:
            k = (t - o['s']) / .22; a = min(1, max(0, k), max(0, (o['e'] - t) / .15)) if o.get('fade', True) else 1
            f = {'ar': AR, 'num': NUM, 'txt': TXT}[o.get('font', 'ar')](o['size'])
            im = chip(o['t'], f, tuple(o.get('bg', INK)), tuple(o.get('fill', WHITE)), 24, 28, 10) if o.get('bg', 1) else text_img(o['t'], f, tuple(o.get('fill', WHITE)))
            sc_ = (1.6 - .6 * eo(k)) if o.get('stamp') else (ebk(k) if o.get('pop', True) else 1)
            paste(fr, im, o.get('x', W / 2), o['y'], max(.01, sc_), a, o.get('rot', 0))
    paste(fr, PILL, 160, 96)
    if SUBS:
        for c in spec.get('subs', []):
            if c['s'] <= t < c['e']:
                im = text_img(c['t'], TXT(38), WHITE, 12); bx = Image.new('RGBA', (im.width + 16, im.height + 4), INK + (225,)); bx.alpha_composite(im, (8, 2))
                if bx.width > W - 60: bx = bx.resize((W - 60, int(bx.height * (W - 60) / bx.width)), Image.LANCZOS)
                paste(fr, bx, W / 2, spec.get('sub_y', 1880))
    for fl in spec.get('flashes', []):
        if fl <= t < fl + .22:
            a = 1 - (t - fl) / .22; fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(220 * a))))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
