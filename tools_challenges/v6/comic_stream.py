"""comic_stream.py — HTR stream reel in a COMIC-BOOK PANEL look (new template, 29 Nov 2026 run, Mon 30 Nov 20:30).
Hadi's real stream footage sits inside tilted comic panels on cream halftone paper, his own words in speech bubbles,
caption boxes, panel slide-ins + white/ink flashes. The old «@HATAR_ANIME» ticker (source y≈466–528) is never shown:
panels only crop the face area (y<450) or the card area (y>540). Fonts: Lalezar / Anton / Readex Pro. No yellow.
python3 comic_stream.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
FONTS = {'ar': lambda s: F('font_lalezar.ttf', s), 'num': lambda s: F('font_anton.ttf', s), 'tx': lambda s: F('font_readex_b.ttf', s)}
CREAM = (255, 246, 233); INK = (20, 33, 61); RED = (230, 57, 70); SKY = (142, 202, 230); TEAL = (42, 157, 143); WHITE = (255, 255, 255)
COL = {'ink': INK, 'red': RED, 'sky': SKY, 'teal': TEAL, 'white': WHITE, 'cream': CREAM}
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def ebk(x, s=1.7): x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill, pad=10, box=None, r=20, maxw=None, outline=None):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    bx = 22 if box else 0
    im = Image.new('RGBA', (w + 2 * pad + 2 * bx, h + 2 * pad + bx), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    if box: dr.rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=box, outline=outline, width=6 if outline else 0)
    dr.text((pad + bx - b[0], pad + bx // 2 - b[1]), s, font=f, fill=fill)
    if maxw and im.width > maxw: im = im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
    return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= .01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def bubble(txt, size=64, tail='down', fill=WHITE, col=INK):
    l = timg(txt, FONTS['ar'](size), col, pad=0, maxw=860); w, h = l.width + 80, l.height + 60
    im = Image.new('RGBA', (w + 20, h + 70), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 6, w + 6, h + 6), 46, fill=fill + (255,), outline=INK + (255,), width=7)
    tx = w * .3 if tail == 'down' else w * .7
    d.polygon([(tx, h + 2), (tx + 60, h + 2), (tx + 10, h + 64)], fill=fill + (255,), outline=INK + (255,)); d.line((tx + 4, h + 3, tx + 56, h + 3), fill=fill + (255,), width=9)
    d.line((tx, h + 4, tx + 10, h + 64), fill=INK + (255,), width=7); d.line((tx + 60, h + 4, tx + 10, h + 64), fill=INK + (255,), width=7)
    im.alpha_composite(l, ((w + 12 - l.width) // 2, (h + 12 - l.height) // 2)); return im
def halftone():
    im = Image.new('RGBA', (W, H), CREAM + (255,)); d = ImageDraw.Draw(im)
    for y in range(0, H, 34):
        for x in range((y // 34 % 2) * 17, W, 34): d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(246, 222, 205, 255))
    return im
BG = halftone()
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (240, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 239, 103), 28, fill=(255, 255, 255, 245), outline=INK + (255,), width=5); PILL.alpha_composite(LOGO, (20, 14))
REG = {'face': (0, 0, 720, 450), 'cards': (0, 560, 720, 720), 'cardsT': (0, 540, 720, 740)}
class Reader:
    def __init__(s, s0, s1, fps):
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(s0), '-t', str(s1 - s0 + .3), '-i', spec['src'], '-vf', f'fps={fps}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                               stdout=subprocess.PIPE); s.fps = fps; s.s0 = s0; s.i = -1; s.cur = None
    def at(s, st):
        want = max(0, int(round((st - s.s0) * s.fps)))
        while s.i < want:
            b = s.p.stdout.read(720 * 1280 * 3)
            if len(b) < 720 * 1280 * 3: break
            s.cur = b; s.i += 1
        return Image.frombytes('RGB', (720, 1280), s.cur)
def grab(st):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(st), '-i', spec['src'], '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return Image.frombytes('RGB', (720, 1280), b)
def panel(src, reg, pw, ph, z=1.0, cx=.5, cy=.5, blur=0):
    x0, y0, w, h = reg
    ar = pw / ph; cw, ch = (w, w / ar) if w / h < ar else (h * ar, h)
    cw, ch = cw / z, ch / z; px = x0 + (w - cw) * cx; py = y0 + (h - ch) * cy
    im = src.resize((pw, ph), Image.BICUBIC, box=(px, py, px + cw, py + ch)).convert('RGBA')
    if blur: im = im.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new('RGBA', (pw + 24, ph + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(out); d.rectangle((0, 0, pw + 23, ph + 23), fill=INK + (255,)); out.alpha_composite(im, (12, 12)); return out
readers, stills = {}, {}
def frame_of(pn, u, key):
    if 'at' in pn:
        if pn['at'] not in stills: stills[pn['at']] = grab(pn['at'])
        return stills[pn['at']]
    k = (key, pn['s0'])
    if k not in readers:
        span = pn['s1'] - pn['s0']; readers[k] = Reader(pn['s0'], pn['s1'], min(30, max(6, math.ceil(span / max(.1, pn['_dur']) * 30))))
    return readers[k].at(pn['s0'] + (pn['s1'] - pn['s0']) * u)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', spec['audio'],
                      '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
segs = spec['segments']; NF = int(round(spec['dur'] * FPS))
for fi in range(NF):
    t = fi / FPS; sg = next((s for s in segs if s['o0'] <= t < s['o1']), segs[-1]); D = sg['o1'] - sg['o0']; ul = t - sg['o0']; u = ul / D
    fr = BG.copy()
    for j, pn in enumerate(sg['panels']):
        pn['_dur'] = D
        src = frame_of(pn, u, j)
        z0, z1 = pn.get('z', [1, 1]); z = z0 + (z1 - z0) * (eo(u) if pn.get('ease') else u)
        for pz in spec.get('punch', []):
            if pz[0] <= t < pz[0] + pz[2] and pz[3] == j: z *= 1 + pz[1]
        im = panel(src, REG[pn['reg']], pn['w'], pn['h'], z, pn.get('cx', .5), pn.get('cy', .5), pn.get('blur', 0))
        slide = 1 - eo(ul / .35) if pn.get('slide') else 0; dx = pn.get('slide', 0) * 1200 * slide
        shk = 0
        for sk in spec.get('shakes', []):
            if sk[0] <= t < sk[0] + sk[1] and sk[3] == j: shk = sk[2] * (1 - (t - sk[0]) / sk[1])
        paste(fr, im, pn['x'] + dx + shk * math.sin(t * 91), pn['y'] + shk * math.cos(t * 73), 1, 1, pn.get('rot', 0))
    for o in sg.get('texts', []):
        if not (o['s'] <= ul < o.get('e', 99)): continue
        lt = ul - o['s']; sc = ebk(lt * 4) if o.get('pop', True) else 1
        if o.get('kind') == 'bubble': im = bubble(o['t'], o.get('size', 64), o.get('tail', 'down'), COL[o.get('fill', 'white')], COL[o.get('col', 'ink')])
        else: im = timg(o['t'], FONTS[o.get('f', 'ar')](o.get('size', 64)), COL[o.get('col', 'white')], pad=6, box=COL[o.get('box', 'ink')] + (255,), outline=INK + (255,) if o.get('outline') else None, maxw=W - 80)
        pul = 1 + o.get('pulse', 0) * max(0, 1 - (lt % 1) / .3)
        paste(fr, im, o.get('x', W / 2), o['y'], sc * pul, 1, o.get('rot', 0))
    fl = spec.get('flash', .22)
    if sg is not segs[0] and ul < fl and sg.get('flash', True):
        col = INK if sg.get('dark_flash') else WHITE; fr = Image.alpha_composite(fr, Image.new('RGBA', (W, H), col + (int(240 * (1 - ul / fl)),)))
    fr.alpha_composite(PILL, (30, 30))
    if SUBS:
        for c in spec.get('subs', []):
            if c['s'] <= t < c['e']:
                im = timg(c['t'], FONTS['tx'](36), WHITE, pad=8, box=INK + (240,), r=18, maxw=W - 80); paste(fr, im, W / 2, 1860)
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('ok', OUT)
