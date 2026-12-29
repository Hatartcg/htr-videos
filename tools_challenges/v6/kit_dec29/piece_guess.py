"""piece_guess.py — «وش هالكرت؟» guess the CARD from one jigsaw piece (29 Dec 2026, for Fri 1 Jan 20:30). No prices at all: a bright paper table,
the card under a jigsaw, pieces fly off on cue, four levels, the last card is never shown (answer in the first comment).
python3 piece_guess.py out.mp4 [prev=t1,..] [words=asr.json]"""
import sys, json, math, subprocess
from kit import *
import vo
OUT = sys.argv[1]; kw = dict(a.split('=', 1) for a in sys.argv[2:]); HVF = REPO + '/fetch/'
INK = (34, 32, 66); WH = (255, 255, 255); MINT = (206, 240, 228); CREAM = (255, 247, 236); COR = (255, 98, 92); TEAL = (0, 160, 146); VIO = (122, 84, 210); BLU = (52, 120, 246); PNK = (240, 92, 160)
PAL = [COR, TEAL, VIO, BLU, PNK]
CD = [dict(img='im_517045.jpg', name='CHARIZARD ex', sub='Pokémon 151 · 199/165', lvl='سهل', col=TEAL, open=[(1, 2), (0, 1), (3, 1)]),
      dict(img='im_246733.jpg', name='RAYQUAZA VMAX', sub='Evolving Skies · 218/203', lvl='وسط', col=BLU, open=[(0, 1), (2, 2)]),
      dict(img='im_610510.jpg', name='ESPEON ex', sub='Prismatic Evolutions · 155/131', lvl='صعب', col=VIO, open=[(0, 2), (3, 1)]),
      dict(img='im_610516.jpg', name=None, sub='', lvl='مستحيل', col=COR, open=[(1, 1)])]
K = 1.05
LN = [(0, 4.276, .16), (4.865, 6.547, 1.55), (7.114, 9.093, .3), (9.653, 12.05, 1.45), (12.56, 13.257, .75), (13.824, 15.743, 1.9), (16.23, 16.853, .8), (17.373, 20.447, 1.7), (20.917, 27.99, .2), (28.391, 31.66, 0)]
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', '/home/claude/w/piece.mp3', '-af', f'atempo={K}', 'piece_t.wav'], check=True); LN = [(a / K, b / K, g) for a, b, g in LN]
DUR, OFF, WORDS = vo.lay('piece_t.wav', LN, .7, 'piece_vo.wav', kw.get('words'), scale=K); A = lambda i, s: vo.at(OFF, i, s / K); S0 = [o[0] for o in OFF]; E0 = [o[0] + o[2] - o[1] for o in OFF]
if kw.get('words'): json.dump(WORDS, open('piece_words.json', 'w'), ensure_ascii=False)
f3 = lambda x: round(x * 30) / 30
SEQ = [(0, 'hook0', 0), (.93, 'hook', 0), (A(0, 3.24), 'hook2', 0), (S0[1] - .1, 'ask', 0), (S0[2] - .04, 'show', 0), (S0[3] - .1, 'ask', 1), (S0[4] - .04, 'show', 1), (S0[5] - .1, 'ask', 2), (S0[6] - .04, 'show', 2), (S0[7] - .1, 'ask', 3), (E0[7] + .02, 'zoom', 3), (S0[8] - .06, 'cta', 0), (A(8, 24.02), 'save', 0), (A(8, 27.2), 'follow', 0), (S0[9] - .06, 'room', 0), (A(9, 30.86), 'room2', 0)]
SEQ = [(f3(max(0, a)), b, c) for a, b, c in SEQ]
OPEN = {}                                              # (round, tile) -> second it flies off
for r, (a, b) in enumerate(((1, 2), (3, 4), (5, 6), (7, 8))):
    t0 = S0[a] - .1; think0 = E0[a]
    for j, q in enumerate(CD[r]['open']): OPEN[(r, q)] = t0 + .28 if j == 0 else think0 + .15 + (j - 1) * .72
    if CD[r]['name']:
        for c in range(4):
            for w in range(5): OPEN.setdefault((r, (c, w)), S0[b] - .04 + .012 * ((c * 3 + w * 2) % 7))
CW, CHH = 720, 1000; TW, TH = 180, 200; BX, BY = 180, 372; KN = 27
@lru_cache(None)
def face(i): return Image.open(HVF + CD[i]['img']).convert('RGBA').resize((CW, CHH), Image.LANCZOS)
@lru_cache(None)
def tmask(c, r, S=2):
    """jigsaw outline: tabs to the right and down, sockets from the left and top"""
    m = Image.new('L', ((TW + 80) * S, (TH + 80) * S), 0); d = ImageDraw.Draw(m); o = 40 * S; d.rectangle((o, o, o + TW * S - 1, o + TH * S - 1), fill=255); k = KN * S
    def dot(x, y, v): d.ellipse((x - k, y - k, x + k, y + k), fill=v)
    if c < 3: dot(o + TW * S + k * .55, o + TH * S / 2, 255)
    if r < 4: dot(o + TW * S / 2, o + TH * S + k * .55, 255)
    if c > 0: dot(o + k * .55, o + TH * S / 2, 0)
    if r > 0: dot(o + TW * S / 2, o + k * .55, 0)
    return m.resize((TW + 80, TH + 80), Image.LANCZOS)
@lru_cache(None)
def tile(c, r, seed):
    m = tmask(c, r); col = PAL[(c * 2 + r * 3 + seed) % 5]; im = Image.new('RGBA', m.size, col + (0,)); im.putalpha(m); e = m.filter(ImageFilter.GaussianBlur(5)); a = np.asarray(im).astype(np.float32).copy(); g = np.asarray(e).astype(np.float32)
    gy, gx = np.gradient(g); l = np.clip((gx + gy) * 1.5, -46, 60); a[..., :3] = np.clip(a[..., :3] + l[..., None], 0, 255); im = Image.fromarray(a.astype(np.uint8)); ed = Image.fromarray(np.clip((np.asarray(m).astype(int) - np.asarray(m.filter(ImageFilter.MinFilter(5))).astype(int)), 0, 255).astype(np.uint8)); w = Image.new('RGBA', m.size, (255, 255, 255, 0)); w.putalpha(ed.point(lambda v: int(v * .55))); im.alpha_composite(w); return im
@lru_cache(None)
def artpiece(i, c, r, z):
    """the jigsaw piece cut from the card art itself, z times bigger, white rim + shadow"""
    m = tmask(c, r); pad = Image.new('RGBA', (CW + 80, CHH + 80), (0, 0, 0, 0)); pad.alpha_composite(face(i), (40, 40)); a = pad.crop((c * TW, r * TH, c * TW + TW + 80, r * TH + TH + 80)); a.putalpha(m); s = (round(a.width * z), round(a.height * z)); a = a.resize(s, Image.LANCZOS); mm = m.resize(s, Image.LANCZOS)
    rim = mm.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(1)); o = Image.new('RGBA', (s[0] + 120, s[1] + 120), (0, 0, 0, 0)); sh = Image.new('RGBA', o.size, INK + (0,)); sm = Image.new('L', o.size, 0); sm.paste(rim, (60, 82)); sh.putalpha(sm.filter(ImageFilter.GaussianBlur(22)).point(lambda v: int(v * .5))); o.alpha_composite(sh); w = Image.new('RGBA', s, WH + (0,)); w.putalpha(rim); o.alpha_composite(w, (60, 60)); o.alpha_composite(a, (60, 60)); return o
DRIFT = [(float(a), float(b), int(c), int(e)) for a, b, c, e in zip(np.random.default_rng(8).uniform(0, W, 26), np.random.default_rng(9).uniform(240, H, 26), np.random.default_rng(10).integers(22, 50, 26), np.random.default_rng(12).integers(0, 5, 26))]
def think_bg(col, t, on=True):
    im = Image.new('RGBA', (W, H), (col if on else CREAM) + (255,)); d = ImageDraw.Draw(im); lt = tuple(min(255, int(v * .82 + 255 * .18)) for v in col) if on else tuple(int(v * .3 + b * .7) for v, b in zip(col, CREAM)); dk = tuple(int(v * .78) for v in col) if on else col
    for x, y, k, e in DRIFT:
        yy = 240 + (y - 240 - t * (70 + e * 26)) % (H - 200); xx = x + math.sin(t * 1.3 + e) * 26; d.rounded_rectangle((xx, yy, xx + 2 * k, yy + 2 * k), 8, fill=lt + (255,)); d.ellipse((xx + 2 * k - k // 3, yy + k - k // 2, xx + 2 * k + k * 2 // 3, yy + k + k // 2), fill=lt + (255,))
    d.rectangle((0, 0, W, 232), fill=dk + (255,)); return im
@lru_cache(None)
def table(col):
    im = Image.new('RGB', (W, H), CREAM); d = ImageDraw.Draw(im); rg = np.random.default_rng(5)
    for _ in range(46):
        x, y, k = rg.integers(0, W), rg.integers(240, H), int(rg.integers(16, 44)); c = tuple(int(v * .22 + b * .78) for v, b in zip(PAL[int(rg.integers(0, 5))], CREAM)); d.rounded_rectangle((x, y, x + 2 * k, y + 2 * k), 6, fill=c); d.ellipse((x + 2 * k - k // 3, y + k - k // 2, x + 2 * k + k * 2 // 3, y + k + k // 2), fill=c)
    d.rectangle((0, 0, W, 232), fill=col); return im.convert('RGBA')
def head(im, lvl=None, col=INK):
    paste(im, logo(210), 900, 116); paste(im, T('وش هالكرت؟', 'ar', 128), 360, 112)
def slots(im, n, t, y=1535):
    for q in range(4):
        x = 540 + (1.5 - q) * 170; done = q < n
        if done and CD[q]['name']: paste(im, card(HVF + CD[q]['img'], 104, 10, 90), x, y)
        else:
            b = Image.new('RGBA', (112, 150), (0, 0, 0, 0)); ImageDraw.Draw(b).rounded_rectangle((3, 3, 108, 146), 14, fill=WH + (255,), outline=(CD[q]['col'] if q == n else (190, 190, 206)) + (255,), width=6); paste(b, T('?', 'num', 70, CD[q]['col'] if q == n else (190, 190, 206)), 56, 74); paste(im, b, x, y, 1 + (.05 * math.sin(t * 7) if q == n else 0))
def board(im, i, t, gone=False):
    sh = Image.new('RGBA', (CW + 120, CHH + 120), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((46, 56, CW + 74, CHH + 86), 30, fill=INK + (120,)); im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)), (BX - 60, BY - 60)); d = ImageDraw.Draw(im); d.rounded_rectangle((BX - 18, BY - 18, BX + CW + 18, BY + CHH + 18), 30, fill=WH + (255,)); im.alpha_composite(face(i), (BX, BY)); fly = []
    for r in range(5):
        for c in range(4):
            to = OPEN.get((i, (c, r)), 1e9); u = t - to
            if u < 0:
                w = math.sin((t - to) * 60) * 3 if -.25 < u else 0; im.alpha_composite(tile(c, r, i), (BX + c * TW - 40, BY + r * TH - 40)); im.alpha_composite(tile(c, r, i), (BX + c * TW - 40 + int(w), BY + r * TH - 40 + round(5 * math.sin(t * 5.2 - c * .9 - r * .7))))
            elif u < .7: fly.append((c, r, u))
    for c, r, u in fly:
        vx = (c - 1.5) * 420 + (60 if r % 2 else -60); x = BX + c * TW + TW / 2 + vx * u; y = BY + r * TH + TH / 2 - 620 * u + 2600 * u * u; paste(im, tile(c, r, i), x, y, 1, 1 - ss((u - .45) / .25), (c * 37 + r * 53) % 90 * u * (1 if c % 2 else -1) * 2.2)
def confetti(im, u, seed):
    rg = np.random.default_rng(seed); d = ImageDraw.Draw(im)
    for _ in range(54):
        a, v, k = rg.uniform(0, 6.28), rg.uniform(500, 1500), int(rg.integers(9, 20)); x = 540 + math.cos(a) * v * u * .8; y = 860 + math.sin(a) * v * u - 260 * u + 1500 * u * u; d.rounded_rectangle((x - k, y - k * .55, x + k, y + k * .55), 4, fill=PAL[int(rg.integers(0, 5))] + (255,))
def frame(t):
    c = [s for s in SEQ if s[0] <= t + 1e-6][-1]; n = SEQ.index(c); end = SEQ[n + 1][0] if n + 1 < len(SEQ) else DUR; t0, k, i = c; u = t - t0; D = end - t0
    if k == 'hook0':
        im = Image.new('RGBA', (W, H), VIO + (255,)); paste(im, artpiece(3, 1, 1, 5.2), 560, 960, 1 + .02 * u); d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 232), fill=VIO + (255,)); paste(im, logo(210), 900, 116); paste(im, pill(T('وش هالكرت؟', 'ar', 170), INK, 60, 16), 540, 1400)
    elif k == 'hook':
        im = table(VIO).copy(); head(im); paste(im, artpiece(3, 1, 1, 3.1), 540, 830 + math.sin(t * 1.8) * 9, 1, 1, math.sin(t * 1.2) * 2); paste(im, pill(T('تعرف كل كروت بوكيمون؟', 'ar', 96), INK, 44, 12), 540, 1370); paste(im, pill(T('أثبتها 👀'.replace(' 👀', ''), 'ar', 84), COR, 44, 6), 540, 1530, 1, eo((t - 2.0) / .3) if t > 2 else 0)
    elif k == 'hook2':
        im = Image.new('RGBA', (W, H), VIO + (255,)); d = ImageDraw.Draw(im)
        for q in range(14): a = math.radians(t * 22 + q * 360 / 14); b = a + .22; d.polygon([(540, 900), (540 + 2200 * math.cos(a), 900 + 2200 * math.sin(a)), (540 + 2200 * math.cos(b), 900 + 2200 * math.sin(b))], fill=(140, 104, 224, 255))
        paste(im, logo(210), 900, 116)
        for q in range(4): paste(im, artpiece(q, *CD[q]['open'][0], 1.25), 300 + (q % 2) * 480, 560 + (q // 2) * 470, .7 + .3 * ebk((u - q * .07) / .25), 1, math.sin(t * 2 + q) * 5)
        paste(im, T('من قطعة وحدة بس!', 'ar', 150), 540, 1400, .9 + .1 * ebk(u / .25))
    elif k in ('ask', 'show'):
        q = CD[i]; think = k == 'ask' and t >= E0[(1, 3, 5, 7)[i]]; im = think_bg(q['col'], t, think); head(im); board(im, i, t); slots(im, i + (k == 'show'), t)
        if k == 'ask':
            paste(im, pill(hcat([T(q['lvl'], 'ar', 74), T(f'{i + 1}/4', 'num', 58)], 26), INK, 40, 8), 540, 312, .9 + .1 * ebk(u / .25)); a = E0[(1, 3, 5, 7)[i]]; z = cl((t - a) / max(.1, end - a)); d = ImageDraw.Draw(im); d.rounded_rectangle((180, 1408, 900, 1434), 13, fill=(214, 212, 226, 255) if not think else tuple(int(v * .7) for v in q['col']) + (255,)); w = 720 * (1 - z); d.rounded_rectangle((180, 1408, 180 + max(26, w), 1434), 13, fill=((WH if think else q['col'])) + (255,))
        else:
            paste(im, pill(hcat([T(q['name'], 'num', 92)]), INK, 44, 16, 30), 540, 1330, .8 + .2 * ebk(u / .28)); paste(im, pill(T(q['sub'], 'text', 38, INK), WH, 26, 10), 540, 1424, 1, eo((u - .15) / .25)); confetti(im, u, i)
    elif k == 'zoom':
        im = Image.new('RGBA', (W, H), INK + (255,)); d = ImageDraw.Draw(im)
        for q in range(6): r = 260 + q * 170 + (t * 160) % 170; d.ellipse((540 - r, 830 - r, 540 + r, 830 + r), outline=(62, 58, 108, 255), width=10)
        paste(im, logo(210), 900, 116); paste(im, artpiece(3, 1, 1, 2.9), 540, 830, .92 + .08 * ebk(u / .25), 1, math.sin(t * 3) * 4); paste(im, T('مين هو؟', 'ar', 190), 540, 1390, 1 + .03 * math.sin(t * 9)); paste(im, pill(T('الجواب بأول تعليق', 'ar', 78), COR, 40, 8), 540, 1560, 1, eo((u - .3) / .3))
    elif k == 'cta':
        im = table(COR).copy(); head(im)
        for q in range(4):
            y = 400 + q * 232; x = 540; b = Image.new('RGBA', (920, 208), (0, 0, 0, 0)); dd = ImageDraw.Draw(b); dd.rounded_rectangle((0, 0, 919, 207), 30, fill=WH + (255,), outline=CD[q]['col'] + (255,), width=8)
            if CD[q]['name']: paste(b, card(HVF + CD[q]['img'], 122, 10, 0), 96, 104); m = T(CD[q]['name'], 'num', 72, INK); paste(b, m, 200 + m.width / 2, 104); dd.ellipse((800, 58, 892, 150), fill=TEAL + (255,)); dd.line([(822, 106), (840, 126), (872, 84)], fill=WH + (255,), width=13, joint='curve')
            else:
                paste(b, artpiece(3, 1, 1, .5), 104, 104); g = int(u * 3) % 4; paste(b, T('اكتب اسمه بالتعليقات' if g % 2 == 0 else 'اكتب اسمه بالتعليقات', 'ar', 76, COR), 510, 104, 1 + .035 * math.sin(t * 9))
            paste(im, b, x, y, 1, eo((u - q * .1) / .25))
        paste(im, pill(hcat([T('من ٤؟', 'ar', 100), T('كم جبت', 'ar', 100)], 22), INK, 50, 12), 540, 1410, 1, eo((u - 1.4) / .25)); y = 1530 + abs(math.sin(t * 5)) * 40; d = ImageDraw.Draw(im)
        for x0 in (380, 540, 700): d.polygon([(x0 - 46, y), (x0 + 46, y), (x0, y + 60)], fill=COR + (255,))
    elif k == 'save':
        im = Image.new('RGBA', (W, H), TEAL + (255,)); d = ImageDraw.Draw(im); o = (t * 200) % 180
        for y in range(-1, 12):
            for x in range(-1, 7): d.rounded_rectangle((x * 180 + o, y * 180 + o, x * 180 + o + 90, y * 180 + o + 90), 12, fill=(18, 172, 158, 255))
        paste(im, logo(210), 900, 116)
        for q in range(3): paste(im, card(HVF + CD[q]['img'], 300, 18), 250 + q * 290, 640 + abs(q - 1) * 40, .8 + .2 * ebk((u - q * .08) / .3), 1, (1 - q) * 9 + math.sin(t * 2 + q) * 2)
        paste(im, T('احفظ التحدي', 'ar', 150), 540, 1070, .9 + .1 * ebk(u / .3)); paste(im, pill(T('وأرسله لخويك الخبير', 'ar', 100, INK), WH, 44, 12), 540, 1250, 1, eo((u - .55) / .3)); paste(im, T('نشوف كم يجيب من ٤', 'ar', 76), 540, 1410, 1, eo((u - 1.1) / .3))
    elif k == 'follow':
        im = Image.new('RGBA', (W, H), BLU + (255,)); paste(im, logo(640, 50, 34), 540, 800, .9 + .1 * ebk(u / .28)); paste(im, hcat([T('HTR', 'num', 130), T('تابع', 'ar', 150)], 30), 540, 1110); paste(im, pill(T('@hatar_tcg', 'num', 64), INK, 40, 14), 540, 1290)
        for q in range(4): paste(im, artpiece(q, *CD[q]['open'][0], .8), (170, 910, 170, 910)[q], (420, 420, 1560, 1560)[q], 1, 1, t * 50 * (1 if q % 2 else -1) + q * 40)
    else:
        im = think_bg(PNK if k == 'room' else VIO, t, k != 'room'); paste(im, logo(210), 900, 116); paste(im, T('زورونا بالمعرض', 'ar', 120), 380, 112); b = Image.new('RGBA', (920, 860), (0, 0, 0, 0)); d = ImageDraw.Draw(b); d.rounded_rectangle((0, 0, 919, 859), 50, fill=WH + (255,), outline=INK + (255,), width=9)
        py = 150 + abs(math.sin(t * 4.2)) * -26; d.ellipse((370, py - 80, 550, py + 100), fill=PNK + (255,)); d.polygon([(388, py + 56), (532, py + 56), (460, py + 180)], fill=PNK + (255,)); d.ellipse((425, py - 25, 495, py + 45), fill=WH + (255,))
        paste(b, T('العليا سكوير', 'ar', 160, INK), 460, 460); paste(b, T('أبحر الجنوبية · جدة', 'ar', 96, PNK), 460, 610); paste(b, pill(T('htrtcg.com', 'num', 82), INK, 44, 14), 460, 750); paste(im, b, 540, 900 if k == 'room' else 880, .94 + .06 * ebk(u / .3) if k == 'room' else 1.05 + .015 * math.sin(t * 10)); paste(im, pill(T('مو بس أونلاين', 'ar', 80), TEAL, 40, 8), 540, 1470, 1 + .03 * math.sin(t * 7))
        for q in range(4): paste(im, artpiece(q, *CD[q]['open'][0], .62), (110, 970, 110, 970)[q], (380, 380, 1640, 1640)[q], 1, 1, t * 40 * (1 if q % 2 else -1) + q * 40)
    return im.convert('RGB')
if __name__ == '__main__':
    print('dur', DUR, [(round(a, 2), b, c) for a, b, c in SEQ])
    if 'prev' in kw:
        for x in kw['prev'].split(','): frame(float(x)).save(f'pp_{x}.jpg')
        sys.exit()
    tl = ','.join(f'{v:.2f}' for (r, q), v in OPEN.items() if q in CD[r]['open']); dg = ','.join(f'{s[0]:.2f}' for s in SEQ if s[1] == 'show'); st = ','.join(f'{E0[a]:.2f}:{S0[a + 1] - .06:.2f}' for a in (1, 3, 5, 7))
    subprocess.run(['python3', 'toybox.py', 'piece_mu.wav', str(DUR), '112', '11', 'tile=' + tl, 'ding=' + dg, 'stop=' + st], check=True); subprocess.run(['python3', 'mixd.py', 'piece_vo.wav', 'piece_mu.wav', 'piece_mix.wav'], check=True); render(frame, DUR, 'piece_mix.wav', OUT)
