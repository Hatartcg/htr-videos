#!/usr/bin/env python3
# data cards for news ep49-51 (brand fonts via raqm; no yellow)
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FD = os.environ.get('FONTS', '/home/claude/fonts'); RQ = ImageFont.Layout.RAQM
F = lambda n, s: ImageFont.truetype(f'{FD}/{n}', s, layout_engine=RQ)
LAL = lambda s: F('font_lalezar.ttf', s); ANT = lambda s: F('font_anton.ttf', s); RXB = lambda s: F('font_readex_b.ttf', s); RX = lambda s: F('font_readex.ttf', s)
LOGO = os.environ.get('LOGO', '/home/claude/htr-videos/brand/htr_holo_sig.png')

def base(c1, c2, w=1000, h=1000):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        a = y / h; d.line([(0, y), (w, y)], fill=tuple(int(c1[i] * (1 - a) + c2[i] * a) for i in range(3)))
    return im

def ctext(d, cx, y, s, f, fill, rtl=False, stroke=0, sc=(0, 0, 0), maxw=900):
    kw = {'direction': 'rtl'} if rtl else {}
    bb = d.textbbox((0, 0), s, font=f, stroke_width=stroke, **kw)
    while bb[2] - bb[0] > maxw and f.size > 20:
        f = f.font_variant(size=int(f.size * 0.92)); bb = d.textbbox((0, 0), s, font=f, stroke_width=stroke, **kw)
    d.text((cx - (bb[2] + bb[0]) / 2, y - bb[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sc, **kw)
    return bb[3] - bb[1]

def stat(out, big, en, ar, c1, c2, acc, img=None, note=None):
    im = base(c1, c2); d = ImageDraw.Draw(im)
    y = 70
    if img:
        p = Image.open(img).convert('RGBA'); sc = min(420 / p.width, 380 / p.height); p = p.resize((int(p.width * sc), int(p.height * sc)), Image.LANCZOS)
        im.paste(p, ((1000 - p.width) // 2, 50), p); y = 50 + p.height + 30
        bigf = ANT(230)
    else:
        bigf = ANT(330); y = 120
    if note is None: y += 40
    h = ctext(d, 500, y, big, bigf, acc, stroke=6, sc=(0, 0, 0)); y += h + 40
    h = ctext(d, 500, y, en, ANT(70), (255, 255, 255)); y += h + 34
    if ar: h = ctext(d, 500, y, ar, LAL(84), (255, 255, 255), rtl=True); y += h + 20
    if note: ctext(d, 500, 1000 - 70, note, RX(30), (215, 225, 235))
    im.save(out, quality=92)

def bars(out, rows, title, c1, c2, note, fmt=None):
    # rows: (label, pct, color)
    im = base(c1, c2); d = ImageDraw.Draw(im)
    ctext(d, 500, 60, title, ANT(64), (255, 255, 255))
    neg = any(r[1] < 0 for r in rows)
    mid = 470 if neg else 700; mx = max(abs(r[1]) for r in rows); bw = 300; top = 230 if neg else 420
    for k, (lab, pct, col) in enumerate(rows):
        x0 = 150 + k * 400; hpx = int(abs(pct) / mx * top)
        if pct >= 0: d.rounded_rectangle([x0, mid - hpx, x0 + bw, mid], 18, fill=col)
        else: d.rounded_rectangle([x0, mid, x0 + bw, mid + hpx], 18, fill=col)
        s = fmt(pct) if fmt else f"{'+' if pct > 0 else '−'}{abs(pct):.0f}%"
        ty = mid - hpx - 125 if pct >= 0 else mid + hpx + 18
        ctext(d, x0 + bw / 2, ty, s, ANT(96), (255, 255, 255), stroke=4, maxw=380)
        ctext(d, x0 + bw / 2, mid + 22 if pct >= 0 else mid - 84, lab, ANT(58), (255, 255, 255), maxw=380)
    d.line([(100, mid), (900, mid)], fill=(255, 255, 255), width=4)
    ctext(d, 500, 935, note, RX(30), (215, 225, 235))
    im.save(out, quality=92)

def showroom(out, c1, c2, acc):
    im = base(c1, c2); d = ImageDraw.Draw(im)
    lg = Image.open(LOGO).convert('RGBA'); sc = 700 / lg.width; lg = lg.resize((700, int(lg.height * sc)), Image.LANCZOS)
    im.paste(lg, (150, 110), lg)
    y = 110 + lg.height + 60
    y += ctext(d, 500, y, 'معرض HTR', LAL(110), (255, 255, 255), rtl=True) + 50
    d.rounded_rectangle([110, y, 890, y + 260], 34, fill=acc)
    ctext(d, 500, y + 40, 'Obhur Al-Janubiyah', ANT(78), (255, 255, 255))
    ctext(d, 500, y + 150, 'Al-Ulayya Square', ANT(78), (255, 255, 255))
    im.save(out, quality=92)

def tip(out, en, ar, c1, c2, acc, icon='!'):
    im = base(c1, c2); d = ImageDraw.Draw(im)
    d.ellipse([380, 90, 620, 330], fill=acc); ctext(d, 500, 120, icon, ANT(170), (255, 255, 255))
    y = 400; y += ctext(d, 500, y, 'TIP', ANT(90), acc) + 40
    for line in ar: y += ctext(d, 500, y, line, LAL(92), (255, 255, 255), rtl=True) + 26
    ctext(d, 500, 1000 - 120, en, ANT(54), (220, 230, 240))
    im.save(out, quality=92)

if __name__ == '__main__':
    ep = sys.argv[1]; od = sys.argv[2]; os.makedirs(od, exist_ok=True); fx = '/home/claude/htr-videos/fetch/'
    J = lambda n: os.path.join(od, n)
    if ep == '49':
        c1, c2, acc = (8, 40, 48), (6, 14, 40), (0, 190, 160)
        bars(J('bars.jpg'), [('POKÉMON', 51.7, (0, 190, 140)), ('RIFTBOUND', -61.3, (225, 60, 85))], 'MEDIAN CARD PRICE 2026', c1, c2,
             'TCGplayer data via TCGCSV, Jan 2 – Dec 5, 2026 (NerdSnack)')
        stat(J('p86.jpg'), '86%', 'OF POKÉMON CARDS ROSE', 'ارتفعت', c1, c2, acc, note='TCGplayer, Jan 2 – Dec 5, 2026')
        stat(J('ex.jpg'), '+119%', 'EX ERA 2003–2007', 'تضاعفت', c1, c2, acc, img=fx + 'n49_mewtwostar.png' if os.path.exists(fx + 'n49_mewtwostar.png') else None, note='Median change, TCGplayer 2026')
        stat(J('r22.jpg'), '22%', 'OF RIFTBOUND CARDS ROSE', 'بس', (48, 10, 22), (14, 6, 30), (235, 70, 95), note='TCGplayer, Jan 2 – Dec 5, 2026')
        stat(J('n62.jpg'), '62,464', 'CARDS TRACKED ON TCGPLAYER', 'كرت', c1, c2, (90, 170, 255), note='Cards $1+ on Jan 2, 2026 · no sealed (NerdSnack, Dec 5, 2026)')
        tip(J('tip.jpg'), 'CHECK THE 1-YEAR PRICE', ['شوف السعر', 'على سنة كاملة'], c1, c2, acc)
        stat(J('cta.jpg'), '?', 'WHICH GAME WON FOR YOU', 'اكتبها في التعليقات', c1, c2, acc)
        showroom(J('show.jpg'), c1, c2, acc)
    if ep == '50':
        c1, c2, acc = (52, 10, 14), (16, 8, 22), (230, 70, 50)
        stat(J('n159.jpg'), '159,156', 'COPIES OF ONE CARD', 'نسخة من نفس الكرت', c1, c2, acc, note='Guinness World Records, Dec 6, 2026 (ICv2, WBAY)')
        stat(J('gwr.jpg'), 'WORLD RECORD', 'LARGEST COLLECTION OF A SINGLE CARD', 'رقم قياسي عالمي', c1, c2, acc)
        stat(J('n138.jpg'), '138,639', '2 YEARS AGO  ·  +20,517 SINCE', 'قبل سنتين', (20, 18, 40), (10, 8, 22), (120, 140, 255), note='ICv2, Dec 7, 2026')
        tip(J('tip.jpg'), 'SLEEVE IT · BOX IT', ['حطه في سليف', 'وبوكس'], c1, c2, acc)
        stat(J('cta.jpg'), '?', 'WHAT CARD DO YOU COLLECT', 'قول لنا في كومنت', c1, c2, acc)
        showroom(J('show.jpg'), c1, c2, acc)
    if ep == '51':
        c1, c2, acc = (40, 10, 60), (12, 6, 30), (150, 80, 255)
        stat(J('p60.jpg'), '60,000', 'BEERUS · FB12-123 SCR', 'بقوة ستين ألف', c1, c2, acc, note='Dragon Ball Super Card Game Fusion World')
        stat(J('rel.jpg'), 'DEC 18', 'REACH THE GOD · FB12', 'طلع بالانجليزي', c1, c2, acc, note='English release, Dec 18, 2026 (Bandai, ICv2)')
        stat(J('c123.jpg'), '123', 'CARDS IN THE SET', 'كرت', c1, c2, acc)
        stat(J('lead.jpg'), '5', 'NEW LEADERS', 'ليدرز جدد', c1, c2, (230, 90, 150), note='Vegeta · Son Goku · Beerus · Whis · Sorbet')
        bars(J('scr.jpg'), [('VEGETA', 30, (150, 80, 255)), ('BEERUS', 60, (230, 90, 150))], 'SCR POWER', c1, c2, 'FB12-121 Vegeta 30,000 · FB12-122 Goku 40,000 · FB12-123 Beerus 60,000', fmt=lambda p: f'{int(p)},000')
        stat(J('goku.jpg'), '40,000', 'GOKU · FB12-122 SCR', 'بأربعين ألف', (20, 30, 70), (8, 8, 30), (90, 160, 255))
        tip(J('tip.jpg'), 'WAIT BEFORE BUYING SINGLES', ['لا تستعجل', 'تشتري Singles'], c1, c2, acc)
        stat(J('cta.jpg'), '?', 'WHICH LEADER WILL YOU PLAY', 'اكتبه في التعليقات', c1, c2, acc)
        showroom(J('show.jpg'), c1, c2, acc)
