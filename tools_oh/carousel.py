"""OH Instagram carousel slides (1080x1350 PNG) rendered with PIL. Reuses stories.py look (deep purple, pink/violet/cyan, no yellow, no prices).
python3 tools_oh/carousel.py <spec.json> <outdir>
spec = [{"name": "c1", "kind": "cover"|"info"|"cta", ...}]
 cover: kicker, title (list of lines), imgs [paths], sub
 info:  num, head, en (English label), lines [..], img (optional), foot
 cta:   title, lines, imgs
"""
import sys, json, os
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stories as S
S.W, S.H = 1080, 1350
W, H = 1080, 1350
from stories import glow_text, fit_font, card, paste_c, pill, FL, FA, PINK, VIOLET, CYAN, WHITE, DEEP

def logo(im, w=170, x=W - 130, y=95):
    l = Image.open(os.path.join(S.ROOT, 'fetch/bn_ohlogo.png')).convert('RGBA'); l = l.resize((w, int(l.height * w / l.width)), Image.LANCZOS)
    paste_c(im, l, x, y)

def dots(im, i, n):
    d = ImageDraw.Draw(im); x0 = W / 2 - (n - 1) * 18
    for k in range(n):
        r = 9 if k == i else 6; c = PINK if k == i else (200, 190, 230)
        d.ellipse((x0 + k * 36 - r, H - 50 - r, x0 + k * 36 + r, H - 50 + r), fill=c)

def slide(sp, i, n):
    im = S.bg(i * 7 + 3); logo(im); k = sp['kind']
    if k == 'cover':
        glow_text(im, (W / 2, 190), sp['kicker'], fit_font(sp['kicker'], FL, 760, 70), glow=VIOLET, r=10)
        for j, l in enumerate(sp['title']): glow_text(im, (W / 2, 330 + j * 140), l, fit_font(l, FL, 980, 130), glow=PINK)
        imgs = sp['imgs']
        for j, p in enumerate(imgs):
            x = W * (.3 + .4 * j) if len(imgs) == 2 else W / 2
            paste_c(im, card(p, 360, border=(PINK, CYAN)[j % 2], rot=(6, -6)[j % 2]), x, 880)
        if len(imgs) == 2:
            lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse((W / 2 - 80, 800, W / 2 + 80, 960), fill=DEEP + (255,), outline=WHITE, width=6)
            im.alpha_composite(lay); glow_text(im, (W / 2, 878), 'VS', FA(90), glow=VIOLET)
        if sp.get('sub'): pill(im, W / 2, 1200, sp['sub'], FL(50), bgc=PINK)
    elif k == 'info':
        lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse((70, 60, 200, 190), fill=PINK + (255,), outline=WHITE, width=6); im.alpha_composite(lay)
        ImageDraw.Draw(im).text((135, 128), str(sp['num']), font=FA(80), fill=WHITE, anchor='mm')
        glow_text(im, (W / 2, 280), sp['head'], fit_font(sp['head'], FL, 960, 104), glow=PINK)
        if sp.get('en'): glow_text(im, (W / 2, 395), sp['en'], fit_font(sp['en'], FA, 900, 68), glow=VIOLET, r=10)
        y = 500
        if sp.get('img'):
            paste_c(im, card(sp['img'], sp.get('imgw', 330), border=CYAN, rot=-4), W * .25, 700); x = W * .70; mw = 560
        else: x = W / 2; mw = 960
        for l in sp['lines']:
            f = fit_font(l, FL, mw, 64); d = ImageDraw.Draw(im)
            d.text((x, y), l, font=f, fill=WHITE, anchor='mm', stroke_width=3, stroke_fill=DEEP); y += 105
        if sp.get('foot'): pill(im, W / 2, 1180, sp['foot'], FL(50), bgc=VIOLET)
    else:
        glow_text(im, (W / 2, 260), sp['title'], fit_font(sp['title'], FL, 960, 120), glow=PINK)
        y = 430
        for l in sp['lines']: glow_text(im, (W / 2, y), l, fit_font(l, FL, 960, 76), glow=VIOLET, r=10); y += 115
        for j, p in enumerate(sp.get('imgs', [])): paste_c(im, card(p, 240, border=(PINK, CYAN, VIOLET)[j % 3], rot=(-6, 0, 6)[j % 3]), W * (.22 + .28 * j), 1000)
        pill(im, W / 2, 1210, 'otakkuhaveen.com', FA(60), bgc=PINK)
    dots(im, i, n)
    return im.convert('RGB')

if __name__ == '__main__':
    specs = json.load(open(sys.argv[1])); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
    for i, sp in enumerate(specs):
        p = os.path.join(out, sp['name'] + '.png'); slide(sp, i, len(specs)).save(p, optimize=True); print(p)
