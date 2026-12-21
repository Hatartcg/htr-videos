"""OH Instagram stories (1080x1920 PNG) rendered with PIL.
python3 tools_oh/stories.py <spec.json> <outdir>
spec = [{"name": "s1_teaser", "kind": "teaser"|"versus"|"spotlight"|"poll", ...}]
 teaser:    img, top, big, sub            (product blurred + '??' -> curiosity)
 versus:    imgA, nameA, imgB, nameB, top, sub
 spotlight: img, game, title, top, sub
Palette: deep purple, pink #ff3d9a, violet #8b5cf6, cyan. No prices.
"""
import sys, json, os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1080, 1920
FD = '/home/claude/fonts/'
PINK = (255, 61, 154); VIOLET = (139, 92, 246); CYAN = (56, 225, 255); WHITE = (255, 255, 255); DEEP = (18, 8, 42)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def FL(s): return ImageFont.truetype(FD + 'font_lalezar.ttf', s)
def FA(s): return ImageFont.truetype(FD + 'font_anton.ttf', s)

def bg(seed=1):
    r = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    f = np.zeros((H, W, 3), np.float32); f[:] = DEEP
    f += (yy / H)[..., None] * np.array((30, 6, 50), np.float32)
    for (cx, cy, rad, col, k) in ((W * .1, H * .12, 700, PINK, .45), (W * .95, H * .55, 800, VIOLET, .55), (W * .3, H * .95, 700, CYAN, .25)):
        f += np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / rad ** 2)[..., None] * np.array(col, np.float32) * k
    # diagonal speed stripes
    st = (((xx + yy * .55) // 46) % 9 == 0) * .07
    f += st[..., None] * 255
    im = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
    d = ImageDraw.Draw(im)
    for _ in range(70):
        x, y, s = r.uniform(0, W), r.uniform(0, H), r.uniform(1.5, 4.5)
        d.ellipse((x - s, y - s, x + s, y + s), fill=(255, 255, 255, int(r.uniform(60, 200))))
    return im

def glow_text(im, xy, s, font, fill=WHITE, glow=PINK, r=16, anchor='mm', stroke=0):
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text(xy, s, font=font, fill=glow + (255,), anchor=anchor, stroke_width=stroke + 6, stroke_fill=glow + (255,))
    lay = lay.filter(ImageFilter.GaussianBlur(r)); im.alpha_composite(lay); im.alpha_composite(lay)
    d = ImageDraw.Draw(im); d.text((xy[0], xy[1] + 8), s, font=font, fill=(10, 0, 30, 180), anchor=anchor)
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=DEEP)

def fit_font(s, mk, maxw, start):
    sz = start
    while sz > 30:
        f = mk(sz); bb = ImageDraw.Draw(Image.new('RGB', (4, 4))).textbbox((0, 0), s, font=f)
        if bb[2] - bb[0] <= maxw: return f
        sz -= 4
    return mk(sz)

def card(path, w, blur=0, border=PINK, rot=0):
    p = Image.open(path).convert('RGB'); h = int(p.height * w / p.width); p = p.resize((w, h), Image.LANCZOS)
    if blur: p = p.resize((max(8, w // 28), max(8, h // 28)), Image.BILINEAR).resize((w, h), Image.NEAREST).filter(ImageFilter.GaussianBlur(blur))
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), 36, fill=255)
    pad = 60; c = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    g = Image.new('RGBA', c.size, border + (0,)); gm = Image.new('L', c.size, 0)
    ImageDraw.Draw(gm).rounded_rectangle((pad - 10, pad - 10, pad + w + 10, pad + h + 10), 44, fill=255)
    g.putalpha(gm.filter(ImageFilter.GaussianBlur(26))); c.alpha_composite(g)
    ImageDraw.Draw(c).rounded_rectangle((pad - 8, pad - 8, pad + w + 8, pad + h + 8), 44, fill=border + (255,))
    pr = p.convert('RGBA'); pr.putalpha(m); c.alpha_composite(pr, (pad, pad))
    return c.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else c

def paste_c(im, spr, cx, cy): im.alpha_composite(spr, (int(cx - spr.width / 2), int(cy - spr.height / 2)))

def pill(im, cx, cy, s, font, bgc=PINK, fg=WHITE):
    d = ImageDraw.Draw(im); bb = d.textbbox((0, 0), s, font=font); w, h = bb[2] - bb[0] + 90, bb[3] - bb[1] + 46
    lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).rounded_rectangle((cx - w / 2, cy - h / 2 + 8, cx + w / 2, cy + h / 2 + 8), h // 2, fill=(0, 0, 0, 120))
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im); d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), h // 2, fill=bgc, outline=WHITE, width=4)
    d.text((cx, cy), s, font=font, fill=fg, anchor='mm')

def logo(im, w=230, y=150):
    l = Image.open(os.path.join(ROOT, 'fetch/bn_ohlogo.png')).convert('RGBA'); l = l.resize((w, int(l.height * w / l.width)), Image.LANCZOS)
    paste_c(im, l, W / 2, y)

def story(spec):
    im = bg(hash(spec['name']) % 1000); logo(im)
    k = spec['kind']
    if spec.get('top'): glow_text(im, (W / 2, 390), spec['top'], fit_font(spec['top'], FL, 960, 104), glow=PINK)
    if k == 'teaser':
        paste_c(im, card(spec['img'], 640, blur=6, border=VIOLET, rot=-4), W / 2, 1010)
        glow_text(im, (W / 2, 1000), '?', FA(420), glow=PINK, r=30)
        glow_text(im, (W / 2, 1530), spec['big'], fit_font(spec['big'], FL, 980, 120), glow=VIOLET)
        if spec.get('sub'): pill(im, W / 2, 1720, spec['sub'], FL(60), bgc=PINK)
    elif k == 'versus':
        paste_c(im, card(spec['imgA'], 440, border=PINK, rot=5), W * .27, 960)
        paste_c(im, card(spec['imgB'], 440, border=CYAN, rot=-5), W * .73, 960)
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse((W / 2 - 115, 845, W / 2 + 115, 1075), fill=DEEP + (255,), outline=WHITE, width=8)
        im.alpha_composite(lay); glow_text(im, (W / 2, 958), 'VS', FA(130), glow=VIOLET)
        glow_text(im, (W * .27, 1300), spec['nameA'], fit_font(spec['nameA'], FA, 460, 76), glow=PINK, r=10)
        glow_text(im, (W * .73, 1300), spec['nameB'], fit_font(spec['nameB'], FA, 460, 76), glow=CYAN, r=10)
        glow_text(im, (W / 2, 1490), spec.get('big', 'هذا ولا هذا؟'), fit_font(spec.get('big', 'هذا ولا هذا؟'), FL, 980, 130), glow=VIOLET)
        if spec.get('sub'): pill(im, W / 2, 1700, spec['sub'], FL(58), bgc=PINK)
    elif k == 'spotlight':
        paste_c(im, card(spec['img'], spec.get('w', 700), border=CYAN), W / 2, 1000)
        glow_text(im, (W / 2, 1440), spec['game'], fit_font(spec['game'], FA, 960, 70), glow=VIOLET, r=10)
        glow_text(im, (W / 2, 1535), spec['title'], fit_font(spec['title'], FA, 960, 96), glow=PINK, r=12)
        pill(im, W / 2, 1700, spec.get('sub', 'otakkuhaveen.com'), FA(62) if spec.get('sub', 'otakkuhaveen.com').isascii() else FL(60), bgc=PINK)
    return im.convert('RGB')

if __name__ == '__main__':
    specs = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    for s in specs:
        story(s).save(os.path.join(out, s['name'] + '.png'), optimize=True); print(os.path.join(out, s['name'] + '.png'))
