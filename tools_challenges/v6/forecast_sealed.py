"""forecast_sealed.py — «HTR SEALED FORECAST» (17 Dec 2026, content-maker) for Sat 26 Dec 20:30 (weekly sealed-boxes slot, new look).
A TV weather-forecast set for sealed product: each box gets a «forecast card» — price 1 year ago (16 Dec 2025) vs today
(16 Dec 2026, TCGplayer market) — with a drawn weather icon (coral sun = up, grey cloud + rain = down), sky backdrop that turns
sunny or stormy, a LIVE channel bug, a ticker band and a sliding «weather map» wipe between boxes. Ends with a two-choice vote
(١ أفتحه / ٢ أخليه مسكّر) and the CTA card. HTR logo pill visible the whole video. No yellow anywhere (sun = coral).
python3 forecast_sealed.py spec.json out.mp4 [t1,t2,..  -> preview PNGs only]
spec: {audio, dur, lang: ar|en, boxes:[{img,name,then,now}], sections:[{t0,kind:hook|box|vote|cta,box?}], caps:[[t0,t1,ar,en]],
       ticker, date_then, date_now}"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]
PREV = [float(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else None
LANG = spec.get('lang', 'ar')
RAQM = ImageFont.Layout.RAQM
def F(n, s): return ImageFont.truetype(FD + n, s, layout_engine=RAQM)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
NAVY = (16, 34, 74); INK = (12, 20, 40); WHITE = (255, 255, 255); CORAL = (255, 112, 74); TEALG = (10, 158, 128); RED = (226, 50, 62)
SKYB = (96, 178, 236); SKYW = (226, 243, 255); STORM0 = (92, 108, 132); STORM1 = (196, 206, 220); GREY = (120, 132, 150)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ss(x): x = cl(x); return x * x * (3 - 2 * x)
def ebk(x, s=1.5): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def is_ar(s): return any('\u0600' <= c <= '\u06ff' for c in s)
def timg(s, f, fill=WHITE, pad=10):
    kw = {'direction': 'rtl'} if is_ar(s) else {}
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f, **kw); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill, **kw); return im
TXC = {}
SZ = {'h1': lambda: AR(104), 'h2': lambda: AR(76), 'h3': lambda: AR(58), 'cap': lambda: TX(44), 'capen': lambda: TX(40), 'sub': lambda: TX(32),
      'mega': lambda: NUM(190), 'big': lambda: NUM(128), 'mid': lambda: NUM(76), 'en': lambda: NUM(52), 'lab': lambda: NUM(34), 'tiny': lambda: NUM(26), 'cnt': lambda: NUM(240)}
def T(s, f, col=WHITE):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, SZ[f](), col)
    return TXC[k]
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(round(cx - im.width / 2)), int(round(cy - im.height / 2))))
def pill(im, bg, r=22, px=24, py=8, alpha=250, outline=None):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0))
    ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (alpha,), outline=outline, width=4 if outline else 0)
    bx.alpha_composite(im, (px, py)); return bx
def shadow(im, r=26, a=110, dy=22):
    g = Image.new('RGBA', (im.width + 4 * r, im.height + 4 * r + dy), (0, 0, 0, 0)); m = im.getchannel('A').point(lambda v: int(v * a / 255))
    c = Image.new('RGBA', im.size, (10, 20, 40, 255)); c.putalpha(m); g.alpha_composite(c, (2 * r, 2 * r + dy)); g = g.filter(ImageFilter.GaussianBlur(r))
    g.alpha_composite(im, (2 * r, 2 * r)); return g
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def sky(c0, c1, sun):
    g = (yy / H)[..., None] ** .9; a = np.array(c0, np.float32) * (1 - g) + np.array(c1, np.float32) * g
    if sun:
        glow = np.exp(-(((xx - 900) / 330) ** 2 + ((yy - 330) / 330) ** 2)); a += np.array([60, 30, 10], np.float32) * glow[..., None]
    a += np.random.default_rng(3).standard_normal((H, W)).astype(np.float32)[..., None] * 2.2
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')
BG_SUN = sky(SKYB, SKYW, True); BG_FLAT = sky((150, 166, 188), (228, 234, 242), False); BG_RAIN = sky(STORM0, STORM1, False); BG_HOOK = sky((255, 140, 104), (255, 226, 210), False); BG_NIGHT = sky((10, 22, 56), (40, 70, 130), False)
def cloud(w, col, a=255):
    im = Image.new('RGBA', (w, int(w * .62)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); h = im.height
    for cx, cy, r in ((.30, .62, .22), (.52, .45, .30), (.74, .60, .21), (.5, .7, .2)):
        d.ellipse(((cx - r) * w, cy * h - r * w, (cx + r) * w, cy * h + r * w), fill=col + (a,))
    d.rounded_rectangle((.1 * w, .62 * h, .9 * w, .92 * h), int(.15 * h), fill=col + (a,)); return im.filter(ImageFilter.GaussianBlur(1))
def sun(R, t):
    s = Image.new('RGBA', (4 * R, 4 * R), (0, 0, 0, 0)); d = ImageDraw.Draw(s); c = 2 * R
    for k in range(12):
        an = t * .5 + k * math.pi / 6; r0, r1 = R * 1.25, R * 1.75
        d.line((c + r0 * math.cos(an), c + r0 * math.sin(an), c + r1 * math.cos(an), c + r1 * math.sin(an)), fill=CORAL + (255,), width=max(6, R // 6))
    d.ellipse((c - R, c - R, c + R, c + R), fill=CORAL + (255,))
    g = s.filter(ImageFilter.GaussianBlur(14)); g.alpha_composite(s); return g
CL_W = cloud(330, WHITE); CL_G = cloud(330, (226, 232, 240)); CL_S = cloud(220, (240, 245, 250), 230)
def rain_layer(t, n=70, a=110):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); rg = np.random.default_rng(11)
    for i in range(n):
        x0 = rg.uniform(0, W); y0 = (rg.uniform(0, H) + t * 1500) % (H + 200) - 100; L = rg.uniform(30, 60)
        d.line((x0, y0, x0 - L * .25, y0 + L), fill=(230, 240, 255, a), width=3)
    return im
def boximg(path, h):
    c = Image.open(path).convert('RGBA'); a = np.array(c)
    from scipy import ndimage
    wh = (a[..., :3].min(axis=2) > 236); lab, _ = ndimage.label(wh)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    al = np.where(np.isin(lab, list(edge)), 0, 255).astype(np.uint8)
    al = np.array(Image.fromarray(al).filter(ImageFilter.GaussianBlur(1.1))); a[..., 3] = al; c = Image.fromarray(a)
    bb = c.getchannel('A').getbbox(); c = c.crop(bb) if bb else c; w = int(h * c.width / c.height)
    if w > 760: w = 760; h = int(w * c.height / c.width)
    return c.resize((w, h), Image.LANCZOS)
BOX = spec['boxes']; BI = [shadow(boximg(b['img'], 560)) for b in BOX]; BSM = [boximg(b['img'], 210) for b in BOX]
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA'); LOGO.thumbnail((200, 80)); LOGOP = pill(LOGO, WHITE, 20, 16, 10, 250)
def money(v): return f"${v:,.0f}"
def pct(b): return (b['now'] - b['then']) / b['then'] * 100
def bug(t):
    im = Image.new('RGBA', (560, 92), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 559, 91), 22, fill=NAVY + (240,))
    on = (int(t * 2) % 2 == 0); d.ellipse((24, 32, 52, 60), fill=(RED if on else (120, 40, 50)) + (255,))
    im.alpha_composite(T('LIVE', 'lab', WHITE), (62, 16)); im.alpha_composite(T('SEALED FORECAST', 'lab', (170, 210, 255)), (168, 16)); return im
TICK = spec.get('ticker', 'HTR SEALED FORECAST  •  TCGPLAYER MARKET PRICE  •  ')
TICKIM = T(TICK * 3, 'tiny', WHITE)
TMASK = Image.new('L', (W - 120, 58), 255); _a = np.array(TMASK, np.float32); _r = np.linspace(0, 1, 90)
_a[:, :90] *= _r[None, :]; _a[:, -90:] *= _r[::-1][None, :]; TMASK = Image.fromarray(_a.astype(np.uint8))
def ticker(t):
    band = Image.new('RGBA', (W, 58), (0, 0, 0, 0)); ImageDraw.Draw(band).rounded_rectangle((40, 0, W - 41, 57), 22, fill=NAVY + (235,))
    txt = Image.new('RGBA', (W - 120, 58), (0, 0, 0, 0)); x = -int((t * 140) % (TICKIM.width / 3)); txt.alpha_composite(TICKIM, (x, 6))
    txt.putalpha(Image.fromarray((np.array(txt.getchannel('A'), np.float32) * np.array(TMASK, np.float32) / 255).astype(np.uint8))); band.alpha_composite(txt, (60, 0)); return band
def caption(s, en=False):
    im = T(s, 'capen' if en else 'cap', INK); return pill(im, WHITE, 26, 26, 8, 240)
FACE = spec.get('face'); FW, FH = 290, 330
FMASK = Image.new('L', (FW, FH), 0); ImageDraw.Draw(FMASK).rounded_rectangle((0, 0, FW - 1, FH - 1), 16, fill=255)
def face_reader(src, s0, dur):
    vf = f"crop={FACE.get('crop','iw:ih*0.36:0:0')},scale={FW}:{FH}:force_original_aspect_ratio=increase,crop={FW}:{FH},fps={FPS}"
    pr = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', str(s0), '-t', str(dur + 1), '-i', src, '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = FW * FH * 3; last = Image.new('RGB', (FW, FH), NAVY)
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes('RGB', (FW, FH), b); yield last
    while True: yield last
SEC = spec['sections']; D = spec['dur']; NF = int(round(D * FPS)); CAPS = spec['caps']
def sec_at(t):
    cur = SEC[0]
    for s in SEC:
        if t >= s['t0']: cur = s
    return cur
def next_t0(s):
    i = SEC.index(s); return SEC[i + 1]['t0'] if i + 1 < len(SEC) else D
def forecast_card(b, u, lang):
    """u = 0..1 progress of the count-up"""
    p_ = pct(b); up = p_ >= 0; im = Image.new('RGBA', (980, 330), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 979, 329), 34, fill=WHITE + (246,)); d.rounded_rectangle((0, 0, 979, 70), 34, fill=NAVY + (255,)); d.rectangle((0, 40, 979, 70), fill=NAVY + (255,))
    im.alpha_composite(T(spec['date_then'], 'lab', (170, 210, 255)), (40, 12)); lbn = T(spec['date_now'], 'lab', WHITE); im.alpha_composite(lbn, (940 - lbn.width, 12))
    paste(im, T(money(b['then']), 'mid', GREY), 220, 165)
    d.line((120, 168, 320, 162), fill=GREY + (200,), width=5)
    ax = 470; col = (GREY if abs(p_) < 3 else (TEALG if up else RED))
    d.polygon([(ax - 40, 150), (ax + 10, 150), (ax + 10, 128), (ax + 52, 165), (ax + 10, 202), (ax + 10, 180), (ax - 40, 180)], fill=col + (255,))
    v = b['then'] + (b['now'] - b['then']) * eo(u); paste(im, T(money(v), 'big', NAVY), 730, 165)
    p = pct(b); ptxt = f"{'+' if p >= 0 else ''}{p:.0f}%" if abs(p) >= 3 else f"{p:+.1f}%"; pi = pill(T(ptxt, 'en', WHITE), col, 22, 22, 4, 255)
    if u > .85: paste(im, pi, 730, 285, ebk((u - .85) / .15) * 1.0)
    paste(im, T('TCGplayer', 'tiny', GREY), 190, 285); return im
def frame(t):
    s = sec_at(t); k = s['kind']; t0 = s['t0']; lt = t - t0; t1 = next_t0(s)
    alt = 'cut' in s and t >= s['cut']; la = t - s.get('cut', t0)
    if k in ('hook', 'box'):
        b = BOX[s['box']]; p_ = pct(b); up = p_ >= 3; flat = abs(p_) < 3
        fr = (BG_HOOK if k == 'hook' else (BG_SUN if up else (BG_FLAT if flat else BG_RAIN))).copy()
        if flat:
            paste(fr, CL_G, 820 + 20 * math.sin(t * .4), 330); paste(fr, CL_W, 260 + 25 * math.sin(t * .3), 430, .9); paste(fr, CL_S, 600 + 30 * math.sin(t * .35), 560, .8, .9)
        elif up:
            paste(fr, sun(70, t), 905, 330, 1.0, 1)
            paste(fr, CL_S, 200 + 30 * math.sin(t * .4), 360); paste(fr, CL_S, 760 + 20 * math.sin(t * .5 + 1), 520, .8, .85)
        else:
            paste(fr, CL_G, 820 + 20 * math.sin(t * .4), 330); paste(fr, CL_G, 260 + 25 * math.sin(t * .3), 430, .9)
            fr.alpha_composite(rain_layer(t, 60, 90))
        # box enters with a slide-from-right (weather-map wipe) except the hook's very first frames
        ent = 1.0 if (k == 'hook') else eo(lt / .35); bx = 540 + (1 - ent) * 900
        z = 1.0 + .03 * ss(lt / max(.1, (t1 - t0)))
        by = 900 if (k == 'hook' and lt < 3.2) else 820
        hc = (k == "hook" and 0.85 <= lt < 3.2)
        if alt: by = 1060
        paste(fr, BI[s['box']], bx, by + (170 if hc else 0) + 6 * math.sin(t * 2.0), z * (.92 if by == 900 else (.82 if alt else 1)) * (1.55 if hc else 1))
        nm = pill(T(b['name'], 'en', WHITE), NAVY, 18, 22, 2, 235); paste(fr, nm, bx, 1175 if not alt else 1345)
        if k == 'hook' and lt < 3.2:
            paste(fr, pill(T(money(b['now']), 'mega', WHITE), RED, 30, 34, 0, 245), 540, 470 if not hc else 440, 1.0 if not hc else 1.08)
            paste(fr, pill(T(spec['hook_ar'] if LANG == 'ar' else spec['hook_en'], 'h3' if LANG == 'ar' else 'mid', NAVY), WHITE, 26, 28, 4, 245), 540, 300)
        u = cl((lt - .35) / 1.6) if k == 'box' else cl((lt - 2.0) / 1.4)
        if alt: paste(fr, forecast_card(b, 1.0, LANG), 540, 560, 1.0 + .04 * eo(la / .3))
        elif k == 'box': paste(fr, forecast_card(b, u, LANG), 540, 1430, ebk(cl(lt / .3)))
    elif k == 'intro':
        fr = BG_SUN.copy(); paste(fr, sun(60, t), 905, 330); paste(fr, CL_S, 220 + 20 * math.sin(t * .4), 400)
        ttl = T(spec['intro_ar'] if LANG == 'ar' else spec['intro_en'], 'h1' if LANG == 'ar' else 'big', NAVY)
        paste(fr, pill(ttl, WHITE, 30, 34, 8, 245), 540, 560, ebk(cl(lt / .3)))
        paste(fr, pill(T(f"{spec['date_then']}  VS  {spec['date_now']}", 'mid', WHITE), NAVY, 24, 30, 4, 245), 540, 730, ebk(cl((lt - .2) / .3)))
        for i, im in enumerate(BSM):
            paste(fr, shadow(im, 14, 90, 10), 540 + (i - (len(BSM) - 1) / 2) * 300, 1060 + 8 * math.sin(t * 2 + i), ebk(cl((lt - .4 - .12 * i) / .3)))
        icons = []
        for i, b in enumerate(BOX):
            p_ = pct(b); x = 540 + (i - (len(BOX) - 1) / 2) * 300
            if cl((lt - 1.2 - .25 * i) / .3) > 0:
                sc = ebk(cl((lt - 1.2 - .25 * i) / .3))
                if p_ >= 3: paste(fr, sun(34, t), x, 1290, sc)
                else: paste(fr, CL_G, x, 1290, .45 * sc)
    elif k == 'vote':
        fr = (BG_NIGHT if alt else BG_SUN).copy()
        if not alt: paste(fr, sun(60, t), 905, 330); paste(fr, CL_S, 220, 380)
        for i, im in enumerate(BSM if not alt else []):
            paste(fr, shadow(im, 14, 90, 10), 540 + (i - (len(BSM) - 1) / 2) * 310, 730 + 8 * math.sin(t * 2 + i), 1.15 * ebk(cl((lt - .08 * i) / .3)))
        q = T(spec['vote_q_ar'] if LANG == 'ar' else spec['vote_q_en'], 'h2' if LANG == 'ar' else 'mid', NAVY)
        paste(fr, pill(q, WHITE, 26, 28, 6, 245), 540, 900 if not alt else 560, ebk(cl(lt / .3)) * (1.2 if alt else 1))
        b1 = pill(T(spec['opt1'] if LANG == 'ar' else spec['opt1_en'], 'h2' if LANG == 'ar' else 'mid', WHITE), CORAL, 30, 40, 10, 255)
        b2 = pill(T(spec['opt2'] if LANG == 'ar' else spec['opt2_en'], 'h2' if LANG == 'ar' else 'mid', WHITE), TEALG, 30, 40, 10, 255)
        pulse = 1 + .04 * math.sin(t * 6)
        sc = 1.5 if alt else 1.0; yb = -60 if alt else 0
        paste(fr, b1, 540, 1110 + yb if not alt else 960, sc * ebk(cl((lt - .25) / .3)) * (pulse if lt > 1 else 1)); paste(fr, b2, 540, 1290 + 2 * yb if not alt else 1230, sc * ebk(cl((lt - .4) / .3)) * (pulse if lt > 1 else 1))
        cnt = spec.get('vote_count')
        if cnt and cnt[0] <= t < cnt[0] + 3:
            n = 3 - int(t - cnt[0]); ring = Image.new('RGBA', (220, 220), (0, 0, 0, 0)); dd = ImageDraw.Draw(ring)
            dd.ellipse((10, 10, 210, 210), fill=NAVY + (240,)); fu = (t - cnt[0]) % 1
            dd.arc((10, 10, 210, 210), -90, -90 + 360 * (1 - fu), fill=CORAL + (255,), width=14); paste(ring, T(str(n), 'big', WHITE), 110, 110)
            paste(fr, ring, 540, 1490)
    elif k == 'show' and alt:
        fr = BG_HOOK.copy(); big = LOGO.copy(); big = big.resize((big.width * 3, big.height * 3), Image.LANCZOS)
        paste(fr, pill(big, WHITE, 40, 40, 24, 255), 540, 900, ebk(cl(la / .25)))
        paste(fr, pill(T('htrtcg.com', 'mid', WHITE), NAVY, 24, 30, 4, 250), 540, 1180, ebk(cl((la - .15) / .25)))
    elif k == 'show':
        fr = BG_SUN.copy(); paste(fr, sun(60, t), 905, 330); paste(fr, CL_S, 200 + 20 * math.sin(t * .5), 380)
        paste(fr, pill(T(spec['show_ar'][0] if LANG == 'ar' else spec['show_en'][0], 'h1' if LANG == 'ar' else 'big', WHITE), NAVY, 30, 36, 8, 250), 540, 1130, ebk(cl(lt / .3)))
        paste(fr, pill(T(spec['show_ar'][1] if LANG == 'ar' else spec['show_en'][1], 'h3' if LANG == 'ar' else 'en', NAVY), WHITE, 26, 28, 6, 245), 540, 1290, ebk(cl((lt - .25) / .3)))
        paste(fr, pill(T('htrtcg.com', 'mid', WHITE), CORAL, 24, 30, 4, 250), 540, 1420, ebk(cl((lt - .5) / .3)))
    elif k == 'cta' and alt:
        fr = BG_HOOK.copy()
        paste(fr, pill(T(spec['follow_ar'] if LANG == 'ar' else spec['follow_en'], 'h1' if LANG == 'ar' else 'big', WHITE), NAVY, 30, 40, 10, 250), 540, 860, ebk(cl(la / .3)))
        paste(fr, pill(T('@hatar_tcg', 'mid', NAVY), WHITE, 24, 30, 4, 250), 540, 1060, ebk(cl((la - .2) / .3)))
    else:  # cta
        fr = BG_SUN.copy(); paste(fr, sun(60, t), 905, 330)
        for i, ln in enumerate(spec['cta_ar'] if LANG == 'ar' else spec['cta_en']):
            paste(fr, pill(T(ln, 'h3' if LANG == 'ar' else 'en', NAVY), WHITE, 26, 26, 6, 245), 540, 720 + i * 150, ebk(cl((lt - .15 * i) / .3)))
        paste(fr, pill(T('htrtcg.com', 'mid', WHITE), NAVY, 24, 30, 4, 245), 540, 720 + len(spec['cta_ar']) * 150 + 40, ebk(cl((lt - .6) / .3)))
        for i, im in enumerate(BSM):
            paste(fr, shadow(im, 14, 90, 10), 540 + (i - (len(BSM) - 1) / 2) * 300, 1370 + 8 * math.sin(t * 2 + i), .85 * ebk(cl((lt - .8 - .1 * i) / .3)))
    if FACE is not None and k in ('box', 'vote', 'show') and not (k in ('show', 'vote') and alt):
        fimg = next(FACEG); win = Image.new('RGBA', (FW + 20, FH + 64), (0, 0, 0, 0)); dw = ImageDraw.Draw(win)
        dw.rounded_rectangle((0, 0, win.width - 1, win.height - 1), 22, fill=NAVY + (250,))
        fi = fimg.convert('RGBA'); fi.putalpha(FMASK); win.alpha_composite(fi, (10, 10))
        win.alpha_composite(T('HTR WEATHER', 'tiny', (170, 210, 255)), (18, FH + 18))
        paste(fr, shadow(win, 14, 80, 8), (190 if k != 'show' else 540) if not (alt and k == 'box') else 890, (430 if k != 'show' else 760) if not (alt and k == 'box') else 1040)
    elif FACE is not None: next(FACEG)
    # chrome: logo (whole video), bug, ticker, caption
    paste(fr, LOGOP, 150, 120); paste(fr, bug(t), 760, 120)
    fr.alpha_composite(ticker(t), (0, H - 250))
    for a, b_, ar, en in CAPS:
        if a <= t < b_:
            c = caption(ar if LANG == 'ar' else en, LANG != 'ar'); paste(fr, c, 540, 1790, 1.0, cl((t - a) / .12)); break
    return fr.convert('RGB')
FACEG = face_reader(FACE['src'], FACE['s0'], spec['dur']) if FACE else None
if PREV is not None:
    for t in PREV: frame(t).save(f'{OUT}_{t:05.2f}.png')
    sys.exit()
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-ac', '1', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(NF): p.stdin.write(frame(i / FPS).tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
