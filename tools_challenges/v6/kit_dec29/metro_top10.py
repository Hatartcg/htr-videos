"""metro_top10.py — «مترو HYPERIA CITY» top-10 (29 Dec 2026, for Thu 31 Dec 20:30). New look: a real underground line. Every rank is a station with its
own tiled wall, the card is the poster on the wall, the price is on the enamel station sign, and a paper line-map pans between stops.
The last stop stays covered: answer in the first comment. python3 metro_top10.py out.mp4 [prev=t1,t2,..]"""
import sys, json, math, subprocess
from kit import *
import vo
kw = dict(a.split('=', 1) for a in sys.argv[2:]); OUT = sys.argv[1]; HVF = REPO + '/fetch/'
INK = (22, 24, 34); PAPER = (247, 244, 238); LINE = (226, 38, 112); WH = (255, 255, 255); GR = (120, 126, 140)
ST = [(10, '722577', 'MERLIN', 'PROFOUNDLY CURIOUS', 92.74, (0, 128, 128)), (9, '722575', 'REMEMBER ME', 'ENCHANTED 225/204', 98.13, (190, 74, 52)),
      (8, '722588', 'MARIE', 'CAUGHT IN THE ACT', 134.94, (214, 120, 150)), (7, '722576', 'RAPUNZEL', 'OUTGOING ARTIST', 144.79, (112, 76, 176)),
      (6, '722573', 'AURORA', 'DELIGHTFUL MUSICIAN', 168.30, (44, 110, 176)), (5, '722579', 'MAX GOOF', 'KARAOKE STAR', 184.38, (34, 134, 84)),
      (4, '722580', 'BELLE', 'EXCEPTIONAL WRITER', 210.35, (40, 62, 150)), (3, '722586', 'ARIEL', 'COLLECTOR OF ODDITIES', 304.20, (0, 140, 168)),
      (2, '722592', 'CINDERELLA', 'UNINTENTIONAL ICON', 935.84, (64, 96, 190)), (1, None, '? ? ?', 'مين يكون؟', None, (96, 20, 62))]
IMG = lambda i: HVF + f'c1224_{i}.jpg'
# ---- voice (one take, cut at its own silences)
LN = [(0, 4.063, .14), (4.773, 6.457, .3), (11.511, 14.741, .3), (15.162, 18.517, .32), (18.893, 21.161, .32), (21.532, 24.056, .32), (24.416, 27.678, .32), (28.012, 32.332, 1.35), (32.717, 38.94, .2), (39.264, 42.42, 0)]
K = 1.05   # his take, 5% quicker (pitch kept)
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'metro_fix.wav', '-af', f'atempo={K}', 'metro_t.wav'], check=True); LN = [(a / K, b / K, g) for a, b, g in LN]
DUR, OFF, WORDS = vo.lay('metro_t.wav', LN, .75, 'metro_vo.wav', kw.get('words'), scale=K); A = lambda i, s: vo.at(OFF, i, s / K); S0 = [o[0] for o in OFF]
if kw.get('words'): json.dump(WORDS, open('metro_words.json', 'w'), ensure_ascii=False)
f3 = lambda x: round(x * 30) / 30
SEQ = [(0, 'close', 8, 'pre'), (.93, 'st', 8, 'hook'), (A(0, 3.24), 'close', 8, 0), (S0[1] - .06, 'map0', 0, 0)]
e = [S0[2] + .0 + i * (LN[2][1] - LN[2][0] + .1) / 5 for i in range(5)]
SEQ += [(e[i] - .04, 'st', i, 'fast') for i in range(5)]
for j, i in ((3, 5), (4, 6), (5, 7), (6, 8)): SEQ += [(S0[j] - .42, 'pan', i, 0), (S0[j] + .02, 'st', i, 'full')]
SEQ += [(S0[7] - .42, 'pan', 9, 0), (S0[7] + .02, 'st', 9, 'mys'), (A(7, 30.93), 'close', 9, 0), (S0[7] + 4.45 / K, 'lamps', 9, 0), (S0[8] - .05, 'ticket', 0, 0), (A(8, 35.2), 'line', 0, 0), (A(8, 38.16), 'follow', 0, 0), (S0[9] - .06, 'show', 0, 0), (A(9, 41.62), 'end', 0, 0)]
SEQ = [(f3(max(0, a)), b, c, d) for a, b, c, d in SEQ]
# ---- static layers
def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
@lru_cache(None)
def wall(col):
    im = Image.new('RGB', (W, H), shade(col, .8)); d = ImageDraw.Draw(im); rg = np.random.default_rng(sum(col))
    tw, th = 180, 88
    for r in range(0, 19):
        for q in range(-1, 7):
            x = q * tw + (tw // 2 if r % 2 else 0); y = r * th - 10; k = rg.uniform(.93, 1.07); d.rounded_rectangle((x + 3, y + 3, x + tw - 3, y + th - 3), 9, fill=shade(col, k)); d.line((x + 12, y + 9, x + tw - 14, y + 9), fill=shade(col, 1.22), width=3)
    yy, xx = np.mgrid[0:H, 0:W]; v = 1.08 - .5 * (((xx - 540) / 900) ** 2 + ((yy - 800) / 1250) ** 2); a = np.clip(np.asarray(im) * v[..., None], 0, 255).astype(np.uint8); im = Image.fromarray(a).convert('RGBA'); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 210), fill=INK + (255,)); d.rectangle((0, 210, W, 222), fill=LINE + (255,))
    d.rectangle((0, 1580, W, H), fill=(58, 60, 72, 255)); d.rectangle((0, 1580, W, 1596), fill=(214, 216, 224, 255))
    for x in range(20, W, 46): d.ellipse((x, 1606, x + 22, 1624), fill=(196, 199, 210, 255))
    return im
sweep = Image.new('L', (700, 1500), 0); _d = ImageDraw.Draw(sweep); _d.polygon([(260, 0), (520, 0), (300, 1500), (40, 1500)], fill=46); sweep = sweep.filter(ImageFilter.GaussianBlur(40)); SW = Image.new('RGBA', sweep.size, (255, 255, 255, 0)); SW.putalpha(sweep)
def header(im, right=True):
    paste(im, logo(210), 900, 106); paste(im, hcat([pill(T('10', 'num', 50), LINE, 20, 8), T('HYPERIA LINE', 'num', 64)], 18), 330, 88); paste(im, T('أغلى ١٠ كروت بالمجموعة', 'ar', 42, (190, 196, 212)), 330, 164)
FOOT = hcat([T('TCGPLAYER · 28 DEC 2026', 'num', 30, (206, 210, 222)), T('سعر السوق في', 'text', 26, (206, 210, 222))], 10)
def strip(im, i, t, y=1690):
    d = ImageDraw.Draw(im); X = [110 + q * 95.5 for q in range(10)]; d.line((X[0], y, X[9], y), fill=(150, 154, 168, 255), width=14)
    if i > 0: d.line((X[0], y, X[i], y), fill=LINE + (255,), width=14)
    for q, x in enumerate(X):
        r = 17 + (6 * abs(math.sin(t * 4)) if q == i else 0); d.ellipse((x - r, y - r, x + r, y + r), fill=(LINE if q <= i else (150, 154, 168)) + (255,)); d.ellipse((x - r + 7, y - r + 7, x + r - 7, y + r - 7), fill=WH + (255,))
def poster(im, i, t, w=560, cy=790, u=9):
    s = ST[i]; h = round(w * 1.4)
    fr = Image.new('RGBA', (w + 70, h + 70), (0, 0, 0, 0)); ImageDraw.Draw(fr).rounded_rectangle((0, 0, w + 69, h + 69), 20, fill=(236, 238, 244, 255), outline=(120, 124, 138, 255), width=8)
    if s[1]: fr.alpha_composite(card(IMG(s[1]), w, 22, 0), (35, 35))
    else:
        g = Image.new('RGBA', (w, h), (28, 30, 44, 255)); gd = ImageDraw.Draw(g)
        for q in range(-h, w, 64): gd.line((q + (t * 60) % 64, 0, q + h + (t * 60) % 64, h), fill=(44, 47, 68, 255), width=22)
        fr.alpha_composite(g, (35, 35)); paste(fr, T('?', 'num', 400), fr.width / 2, fr.height / 2 - 20, 1 + .06 * math.sin(t * 5))
    paste(im, fr, 540, cy + math.sin(t * 1.6) * 5, 1, 1, math.sin(t * 1.1) * .5)
def sign(im, i, u, price, y=1400, cnt=True):
    s = ST[i]; b = Image.new('RGBA', (980, 310), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.rounded_rectangle((0, 0, 979, 309), 26, fill=INK + (255,), outline=(232, 234, 240, 255), width=8); d.rectangle((8, 246, 971, 266), fill=LINE + (255,))
    for x in (28, 952): d.ellipse((x - 9, 20, x + 9, 38), fill=(150, 154, 168, 255))
    d.ellipse((44, 56, 184, 196), fill=WH + (255,)); d.ellipse((58, 70, 170, 182), fill=LINE + (255,)); paste(b, T(str(s[0]), 'num', 78), 114, 124)
    n = T(s[2], 'num', 72); b.alpha_composite(n, (212, 52)); q = T(s[3], 'ar' if isar(s[3]) else 'num', 40, (176, 182, 200)); b.alpha_composite(q, (214, 156))
    p = T(price, 'num', 132 if len(price) < 6 else 112); b.alpha_composite(p, (948 - p.width, 122 - p.height // 2))
    paste(im, b, 540, y + (1 - ebk(u / .3)) * 60, 1, cl(u / .1))
def station(i, mode, t, u):
    s = ST[i]; im = wall(s[5]).copy(); x = (u * 620 + (200 if mode == 'hook' else 0)) % 1900 - 700; im.alpha_composite(SW.crop((max(0, -int(x)), 0, 700, 1340)), (max(0, int(x)), 226)) if -700 < x < W else None
    poster(im, i, t); header(im)
    if mode == 'hook':
        sign(im, i, 9, '$936'); paste(im, pill(T('مو رقم ١!', 'ar', 84), LINE, 34, 6), 800, 330, 1, 1, 7)
    elif mode == 'mys': sign(im, i, u, '$ ? ? ?')
    else:
        k = eo(u / (.12 if mode == 'fast' else .4)); lo = ST[i - 1][4] if i else 40; sign(im, i, u if mode != 'fast' else u + .12, f'${lo + (s[4] - lo) * k:,.0f}')
    strip(im, i, t); paste(im, FOOT, 540, 1766); return im
# ---- paper map
MW, MH = 2600, 3300
P = [(500, 3000), (500, 2650), (800, 2350), (1200, 2350), (1500, 2050), (1500, 1700), (1200, 1400), (1200, 1050), (1500, 750), (1950, 750)]
@lru_cache(None)
def bigmap():
    im = Image.new('RGB', (MW, MH), PAPER); d = ImageDraw.Draw(im)
    for x in range(0, MW, 100): d.line((x, 0, x, MH), fill=(236, 232, 224), width=2)
    for y in range(0, MH, 100): d.line((0, y, MW, y), fill=(236, 232, 224), width=2)
    d.polygon([(0, 1500), (420, 1500), (900, 1980), (900, 2200), (300, 2200), (0, 2500)], fill=(206, 228, 240))
    for c, pts in (((60, 160, 150), [(0, 2850), (700, 2850), (1400, 2150), (1400, 900), (2600, 900)]), ((90, 110, 210), [(300, 0), (300, 900), (1100, 1700), (2100, 1700), (2600, 2200)]), ((240, 130, 90), [(2000, 3300), (2000, 1200), (900, 1200), (0, 300)]), ((150, 100, 190), [(0, 2500), (1700, 2500), (2600, 1600)])):
        d.line(pts, fill=tuple(int(v * .55 + 255 * .45) for v in c), width=22, joint='curve')
        for a in pts[1:-1]: d.ellipse((a[0] - 11, a[1] - 11, a[0] + 11, a[1] + 11), fill=tuple(int(v * .55 + 255 * .45) for v in c))
    d.line(P, fill=LINE, width=44, joint='curve')
    for a in P: d.ellipse((a[0] - 22, a[1] - 22, a[0] + 22, a[1] + 22), fill=LINE)
    for q, (x, y) in enumerate(P):
        d.ellipse((x - 46, y - 46, x + 46, y + 46), fill=INK); d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=WH)
    im = im.convert('RGBA')
    for q, (x, y) in enumerate(P):
        paste(im, T(str(ST[q][0]), 'num', 44, INK), x, y); l = pill(T(ST[q][2], 'num', 46), INK, 22, 10, 14); paste(im, l, x + 80 + l.width / 2, y + (0 if q not in (2, 3, 8, 9) else 86))
    return im
def along(p):                      # p in 0..9 -> point on the line
    i = min(8, int(p)); k = p - i; return P[i][0] + (P[i + 1][0] - P[i][0]) * k, P[i][1] + (P[i + 1][1] - P[i][1]) * k, math.degrees(math.atan2(P[i][1] - P[i + 1][1], P[i + 1][0] - P[i][0]))
TR = Image.new('RGBA', (300, 96), (0, 0, 0, 0)); _t = ImageDraw.Draw(TR); _t.rounded_rectangle((0, 6, 299, 90), 40, fill=INK + (255,)); _t.rounded_rectangle((8, 14, 291, 82), 34, fill=WH + (255,)); _t.rectangle((8, 40, 291, 56), fill=LINE + (255,)); [_t.rounded_rectangle((34 + q * 58, 20, 74 + q * 58, 38), 5, fill=(110, 190, 230, 255)) for q in range(4)]; [_t.rounded_rectangle((34 + q * 58, 58, 74 + q * 58, 76), 5, fill=(110, 190, 230, 255)) for q in range(4)]
def mapview(p, z, dy=0, dx=0):
    x, y, an = along(p); w, h = W / z, H / z; cx, cy = x + 130 + dx, y + dy; x0 = cl((cx - w / 2) / (MW - w)) * (MW - w); y0 = cl((cy - h / 2) / (MH - h)) * (MH - h)
    im = bigmap().transform((W, H), Image.AFFINE, (1 / z, 0, x0, 0, 1 / z, y0), Image.BILINEAR); im.putalpha(255)
    paste(im, TR, (x - x0) * z, (y - y0) * z, z, 1, an); return im
def frame(t):
    c = [s for s in SEQ if s[0] <= t + 1e-6][-1]; n = SEQ.index(c); end = SEQ[n + 1][0] if n + 1 < len(SEQ) else DUR; t0, k, i, m = c; u = t - t0; D = end - t0
    if k == 'st': im = station(i, m, t, u)
    elif k == 'pan':
        im = mapview(i - 1 + ss(u / D), 1.05); header_bar(im)
    elif k == 'map0':
        im = mapview(.8 * ss(u / D), .6, -1100, 330); header_bar(im)
        b = pill(hcat([T('HYPERIA CITY', 'num', 104), T('مترو', 'ar', 118)], 26), INK, 46, 24, 30); paste(im, b, 540, 350, .9 + .1 * ebk(u / .3)); paste(im, pill(T('DISNEY LORCANA · TOP 10', 'num', 54), LINE, 30, 12, 20), 540, 492, 1, eo((u - .15) / .3))
    elif k == 'close':
        s = ST[i]; im = Image.new('RGBA', (W, H), shade(s[5], .55) + (255,))
        if s[1]:
            a = card(IMG(s[1]), 960, 34, 0); im = wall(s[5]).copy(); im.alpha_composite(a.crop((0, 0, 960, 1190)), (60, 262 - int(u * 14))); im.alpha_composite(Image.new('RGBA', (W, 460), INK + (255,)), (0, 1460)); im.alpha_composite(Image.new('RGBA', (W, 14), LINE + (255,)), (0, 1450))
            if m == 'pre': paste(im, T('$936', 'num', 250, (255, 150, 190)), 540, 1660)
            else: paste(im, T('وهي مو رقم ١!', 'ar', 150), 540, 1600, .9 + .1 * ebk(u / .25)); paste(im, T('$936', 'num', 96, (255, 150, 190)), 540, 1740 if m != 'pre' else 9999)
        else:
            im = wall(s[5]).copy(); poster(im, i, t, 640, 860); paste(im, pill(hcat([T('وبكم؟', 'ar', 130), T('مين؟', 'ar', 130)], 60), LINE, 60, 14), 540, 1500, .9 + .1 * ebk(u / .25)); strip(im, i, t)
        d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 210), fill=INK + (255,)); d.rectangle((0, 210, W, 222), fill=LINE + (255,)); header(im)
    elif k == 'lamps':
        im = wall(ST[9][5]).copy(); poster(im, 9, t, 560, 790); header(im); q = min(2, int(u / D * 3)); r = u / D * 3 - q
        b = Image.new('RGBA', (900, 250), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.rounded_rectangle((0, 0, 899, 249), 40, fill=INK + (255,), outline=(232, 234, 240, 255), width=8)
        for z in range(3): on = z >= q; d.ellipse((90 + z * 270, 35, 270 + z * 270, 215), fill=((LINE if on else (56, 58, 74)) + (255,))); paste(b, T(str(3 - z), 'num', 120, WH if on else (110, 114, 130)), 180 + z * 270, 125, 1 + (.18 * (1 - r) if z == q else 0))
        paste(im, b, 540, 1400); strip(im, 9, t); paste(im, FOOT, 540, 1766)
    elif k == 'ticket':
        im = mapview(7.4 + 1.6 * u / D, .95, 300); im.alpha_composite(Image.new('RGBA', (W, H), (247, 244, 238, 110))); header_bar(im)
        b = Image.new('RGBA', (940, 820), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.rounded_rectangle((0, 0, 939, 819), 44, fill=WH + (255,), outline=INK + (255,), width=8); d.rounded_rectangle((0, 0, 939, 170), 44, fill=LINE + (255,)); d.rectangle((0, 120, 939, 170), fill=LINE + (255,))
        paste(b, T('تذكرة المحطة الأخيرة', 'ar', 90), 470, 82)
        for x in range(60, 900, 40): d.ellipse((x, 560, x + 16, 576), fill=(200, 204, 214, 255))
        paste(b, T('رقم ١ مين؟ وبكم؟', 'ar', 100, INK), 470, 270); d.rounded_rectangle((150, 360, 790, 520), 26, outline=INK + (255,), width=7)
        g = '$' + ' ? ? ? ?'[:2 * (1 + int(u * 3.2) % 4) + 0]; paste(b, T(g, 'num', 104, LINE), 470, 440); paste(b, T('اكتب توقعك بالتعليقات', 'ar', 84, INK), 470, 640); paste(b, T('الجواب بأول تعليق', 'ar', 62, GR), 470, 745)
        paste(im, b, 540, 940, .94 + .06 * ebk(u / .3), 1, math.sin(t * 1.7) * 1.2)
        for x0, ph in ((210, 0), (870, 0)): y = 1500 + abs(math.sin(t * 5)) * 50; d = ImageDraw.Draw(im); d.rounded_rectangle((x0 - 16, y - 70, x0 + 16, y + 10), 10, fill=LINE + (255,)); d.polygon([(x0 - 52, y), (x0 + 52, y), (x0, y + 72)], fill=LINE + (255,))
    elif k == 'line':
        im = Image.new('RGBA', (W, H), PAPER + (255,)); header_bar(im); d = ImageDraw.Draw(im); q = eo(u / .9) * 9; Y = lambda z: 330 + z * 118; d.line((250, Y(0), 250, Y(0) + (Y(9) - Y(0)) * q / 9), fill=LINE + (255,), width=26)
        for z in range(10):
            a = eo((q - z + .6) / .8)
            if a <= 0: continue
            s = ST[z]; d.ellipse((222, Y(z) - 28, 278, Y(z) + 28), fill=INK + (255,)); d.ellipse((231, Y(z) - 19, 269, Y(z) + 19), fill=WH + (255,)); paste(im, T(str(s[0]), 'num', 58, INK), 150, Y(z), 1, a)
            if s[1]: paste(im, card(IMG(s[1]), 76, 6, 0), 360, Y(z), 1, a)
            else: paste(im, pill(T('?', 'num', 60), INK, 20, 6, 8), 360, Y(z), 1 + .08 * math.sin(t * 9), a)
            n = T(s[2], 'num', 52, INK); paste(im, n, 430 + n.width / 2, Y(z), 1, a); p_ = T(f'${s[4]:,.0f}' if s[4] else '$ ? ? ?', 'num', 56, LINE if not s[4] else INK); paste(im, p_, 1000 - p_.width / 2, Y(z), 1, a)
        paste(im, pill(hcat([T('أرسلها لخويك', 'ar', 72), T('احفظ الرحلة', 'ar', 72)], 70), INK, 50, 14), 540, 1580, 1 + .03 * math.sin(t * 8)); paste(im, T('TCGPLAYER · 28 DEC 2026', 'num', 30, GR), 540, 1700)
    elif k == 'follow':
        im = Image.new('RGBA', (W, H), LINE + (255,)); d = ImageDraw.Draw(im); o = (t * 420) % 160
        for x in range(-200, W + 200, 160): d.polygon([(x + o, 0), (x + o + 60, 0), (x + o - 340, H), (x + o - 400, H)], fill=(236, 66, 132, 255))
        paste(im, logo(640, 50, 34), 540, 780, .9 + .1 * ebk(u / .3)); paste(im, hcat([T('HTR', 'num', 130), T('تابع', 'ar', 150)], 30), 540, 1080); paste(im, pill(T('@hatar_tcg', 'num', 64), INK, 40, 14), 540, 1260)
    else:
        im = wall((0, 108, 128) if k == 'show' else (150, 30, 84)).copy(); x = (u * 620) % 1900 - 700; im.alpha_composite(SW.crop((max(0, -int(x)), 0, 700, 1340)), (max(0, int(x)), 226)) if -700 < x < W else None
        header(im); paste(im, logo(620, 50, 34), 540, 560, 1 + .015 * math.sin(t * 5))
        b = Image.new('RGBA', (980, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.rounded_rectangle((0, 0, 979, 559), 30, fill=INK + (255,), outline=(232, 234, 240, 255), width=8); d.rectangle((8, 400, 971, 424), fill=LINE + (255,)); paste(b, T('زورونا بالمعرض', 'ar', 120), 490, 90); paste(b, T('العليا سكوير', 'ar', 128, (130, 226, 240)), 490, 230); paste(b, T('أبحر الجنوبية · جدة', 'ar', 74), 490, 344); paste(b, T('htrtcg.com', 'num', 76), 490, 486)
        paste(im, b, 540, 1080, .94 + .06 * ebk(u / .3) if k == 'show' else 1 + .02 * math.sin(t * 9))
        tx = 1500 - (t - (S0[9] - .06)) * 620; tr = TR.resize((900, 288), Image.LANCZOS); [paste(im, tr, tx + q * 930, 1650) for q in range(4)]
    return im.convert('RGB')
def header_bar(im): d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 210), fill=INK + (255,)); d.rectangle((0, 210, W, 222), fill=LINE + (255,)); header(im)
if __name__ == '__main__':
    print('dur', DUR, [(round(a, 2), b, c) for a, b, c, d in SEQ])
    if 'prev' in kw:
        for x in kw['prev'].split(','): frame(float(x)).save(f'pv_{x}.jpg')
        sys.exit()
    ch = ','.join(f'{s[0]:.2f}' for s in SEQ if s[1] == 'st' and s[3] in ('full', 'mys')); hs = ','.join(f'{s[0]:.2f}' for s in SEQ if s[1] in ('pan', 'map0', 'ticket', 'show')); lp = [s[0] for s in SEQ if s[1] == 'lamps'][0]
    subprocess.run(['python3', 'motorik.py', 'metro_mu.wav', str(DUR), '126', '29', 'chime=' + ch, 'hiss=' + hs, f'stop={lp:.2f}:{S0[8]:.2f}'], check=True); subprocess.run(['python3', 'mixd.py', 'metro_vo.wav', 'metro_mu.wav', 'metro_mix.wav'], check=True); render(frame, DUR, 'metro_mix.wav', OUT)
