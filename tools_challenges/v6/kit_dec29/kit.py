"""kit.py — small shared drawing kit (29 Dec 2026): HTR fonts (Lalezar / Anton / Readex Pro), pills, soft shadows, logo, eased helpers, parallel render."""
import math, subprocess, sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from functools import lru_cache
W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.environ.get('HV', '/home/claude/htr-videos')
FD = os.environ.get('FONTS', '/home/claude/w/')
R = ImageFont.Layout.RAQM
@lru_cache(None)
def font(kind, s):
    if kind == 'ar': return ImageFont.truetype(FD + 'lalezar.ttf', s, layout_engine=R)
    if kind == 'num': return ImageFont.truetype(FD + 'anton.ttf', s, layout_engine=R)
    f = ImageFont.truetype(FD + 'readex.ttf', s, layout_engine=R); f.set_variation_by_axes([700, 0]); return f
cl = lambda x: min(max(x, 0), 1)
eo = lambda x: 1 - (1 - cl(x)) ** 3
ss = lambda x: cl(x) ** 2 * (3 - 2 * cl(x))
def ebk(x, s=1.5): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
isar = lambda s: any('\u0600' <= c <= '\u06ff' for c in s)
@lru_cache(None)
def T(s, kind, size, fill=(255, 255, 255)):
    kw = {'direction': 'rtl'} if isar(s) else {}
    f = font(kind, size); b = ImageDraw.Draw(Image.new('L', (8, 8))).textbbox((0, 0), s, font=f, **kw)
    im = Image.new('RGBA', (b[2] - b[0] + 12, b[3] - b[1] + 12), fill + (0,)); ImageDraw.Draw(im).text((6 - b[0], 6 - b[1]), s, font=f, fill=fill + (255,), **kw); return im
def hcat(ims, gap=14):
    o = Image.new('RGBA', (sum(i.width for i in ims) + gap * (len(ims) - 1), max(i.height for i in ims)), (0, 0, 0, 0)); x = 0
    for i in ims: o.alpha_composite(i, (x, (o.height - i.height) // 2)); x += i.width + gap
    return o
def pill(im, bg, px=28, py=12, r=None, border=None, bw=5):
    b = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); ImageDraw.Draw(b).rounded_rectangle((0, 0, b.width - 1, b.height - 1), r or b.height // 2, fill=bg + (255,), outline=border, width=bw if border else 0)
    b.alpha_composite(im, (px, py)); return b
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= .01 or s <= .01: return
    if abs(s - 1) > 1e-3: im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    x, y = round(cx - im.width / 2), round(cy - im.height / 2)
    if x < 0 or y < 0 or x + im.width > base.width or y + im.height > base.height:
        l, t = max(0, -x), max(0, -y); r_, b_ = min(im.width, base.width - x), min(im.height, base.height - y)
        if r_ <= l or b_ <= t: return
        im = im.crop((l, t, r_, b_)); x, y = x + l, y + t
    base.alpha_composite(im, (x, y))
@lru_cache(None)
def card(path, w, r=24, shadow=140):
    im = Image.open(path).convert('RGBA'); h = round(im.height * w / im.width); im = im.resize((w, h), Image.LANCZOS)
    m = Image.new('L', (w * 2, h * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, 2 * w - 1, 2 * h - 1), 2 * r, fill=255); im.putalpha(m.resize((w, h), Image.LANCZOS))
    if not shadow: return im
    o = Image.new('RGBA', (w + 80, h + 80), (0, 0, 0, 0)); ImageDraw.Draw(o).rounded_rectangle((40, 54, w + 40, h + 54), r, fill=(0, 0, 0, shadow)); o = o.filter(ImageFilter.GaussianBlur(16)); o.alpha_composite(im, (40, 40)); return o
@lru_cache(None)
def logo(w, px=18, py=12):
    l = Image.open(REPO + '/brand/brand_htr_logo_sig.png').convert('RGBA'); return pill(l.resize((w, round(l.height * w / l.width)), Image.LANCZOS), (255, 255, 255), px, py, r=round(w * .1))
def render(frame, dur, audio, out, n=4):
    """frame(t) -> RGB PIL image; renders in n processes, then joins + muxes."""
    N = int(round(dur * FPS)); cuts = [N * i // n for i in range(n + 1)]; ps = []
    for i in range(n):
        pid = os.fork()
        if pid == 0:
            p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-threads', '1', f'{out}.p{i}.mp4'], stdin=subprocess.PIPE)
            for k in range(cuts[i], cuts[i + 1]): p.stdin.write(frame(k / FPS).tobytes())
            p.stdin.close(); p.wait(); os._exit(0)
        ps.append(pid)
    for q in ps: os.waitpid(q, 0)
    open(out + '.txt', 'w').write(''.join(f"file '{os.path.abspath(out)}.p{i}.mp4'\n" for i in range(n)))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', out + '.txt', '-i', audio, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    for i in range(n): os.remove(f'{out}.p{i}.mp4')
    os.remove(out + '.txt'); print('ok', out, dur)
