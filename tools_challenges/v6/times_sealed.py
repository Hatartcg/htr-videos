"""times_sealed.py — HTR weekly sealed «then vs now» as a NEWSPAPER (3 Dec 2026, content-maker). New look: dark desk, a
classic spinning newspaper «THE HTR TIMES» for each product (old-movie spin-in), headline in Arabic, the real product photo,
THEN (release year + MSRP) vs NOW (TCGplayer market) columns, a red ×N stamp; ending «كمّل الجملة» with a blank line + pen.
python3 times_sealed.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s); TXL = lambda s: F('font_readex.ttf', s)
NEWS = (239, 236, 228); INK = (24, 24, 26); RED = (200, 30, 45); GRAY = (110, 108, 104); GREEN = (0, 140, 90); WHITE = (255, 255, 255)
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def eio(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def ebk(x, s=1.7): x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill=INK, pad=8):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill); return im
def fit(s, fn, size, maxw, fill=INK):
    while size > 20:
        im = timg(s, fn(size), fill)
        if im.width <= maxw: return im
        size -= 4
    return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def box(im, bg, r=16, px=22, py=6, a=245):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (a,)); bx.alpha_composite(im, (px, py)); return bx
# ---------- desk ----------
rg = np.random.default_rng(8); yy, xx = np.mgrid[0:H, 0:W]
desk = np.zeros((H, W, 3)) + np.array([34, 36, 44]) + rg.normal(0, 3, (H, W))[..., None]
desk += (np.exp(-(((xx - W / 2) / (W * .6)) ** 2 + ((yy - H * .45) / (H * .45)) ** 2)) * 40)[..., None]
DESK = Image.fromarray(np.clip(desk, 0, 255).astype(np.uint8)).convert('RGBA')
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
PW, PH = 980, 1500
def paper_base(edition):
    pg = Image.new('RGBA', (PW, PH), NEWS + (255,)); n = np.array(pg).astype(np.float32); n[..., :3] += rg.normal(0, 4, (PH, PW, 1)); pg = Image.fromarray(np.clip(n, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(pg)
    mh = fit('THE HTR TIMES', NUM, 132, PW - 80); pg.alpha_composite(mh, ((PW - mh.width) // 2, 24))
    d.line((40, 196, PW - 40, 196), fill=INK + (255,), width=5); d.line((40, 206, PW - 40, 206), fill=INK + (255,), width=2)
    e = timg(edition, TXL(26), GRAY); pg.alpha_composite(e, (44, 214)); a = timg('جريدة HTR', TX(28), GRAY); pg.alpha_composite(a, (PW - a.width - 44, 212))
    d.line((40, 262, PW - 40, 262), fill=INK + (255,), width=2)
    for y in range(1330, PH - 40, 34): d.line((60, y, PW - 60, y), fill=(200, 198, 190, 255), width=10)   # fake column text
    return pg
def product_photo(path, h):
    im = Image.open(path).convert('RGB'); im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    fr = Image.new('RGBA', (im.width + 24, im.height + 24), INK + (255,)); fr.paste(im, (12, 12)); return fr
def story_page(st, edition):
    pg = paper_base(edition); d = ImageDraw.Draw(pg)
    hl = fit(st['headline'], AR, 96, PW - 90); pg.alpha_composite(hl, ((PW - hl.width) // 2, 280))
    ph = product_photo(st['img'], 470); pg.alpha_composite(ph, ((PW - ph.width) // 2, 430))
    cap = fit(st['caption'], TXL, 30, PW - 120, GRAY); pg.alpha_composite(cap, ((PW - cap.width) // 2, 430 + ph.height + 10))
    return pg
STORIES = spec['stories']
for st in STORIES: st['page'] = story_page(st, spec['edition'])
def cols_layer(st, u_then, u_now):
    im = Image.new('RGBA', (PW, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line((PW // 2, 10, PW // 2, 370), fill=INK + (255,), width=3)
    if u_then > 0:
        a = timg(f"THEN · {st['year']}", NUM(48), GRAY); im.alpha_composite(a, (PW // 4 - a.width // 2, 20))
        b = timg(st['then'], NUM(120), INK); im.alpha_composite(b, (PW // 4 - b.width // 2, 100))
        c = fit(st['then_note'], TXL, 26, PW // 2 - 40, GRAY); im.alpha_composite(c, (PW // 4 - c.width // 2, 270))
    if u_now > 0:
        a = timg('NOW · 2026', NUM(48), RED); im.alpha_composite(a, (3 * PW // 4 - a.width // 2, 20))
        b = timg(st['now'], NUM(120), RED); im.alpha_composite(b, (3 * PW // 4 - b.width // 2, 100))
        c = fit(spec['source'], TXL, 26, PW // 2 - 40, GRAY); im.alpha_composite(c, (3 * PW // 4 - c.width // 2, 270))
    return im
def stamp(s):
    t = timg(s, NUM(110), RED, 6); im = Image.new('RGBA', (t.width + 50, t.height + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, im.width - 5, im.height - 5), 16, outline=RED + (255,), width=9); im.alpha_composite(t, (25, 15)); return im
END_PAGE = paper_base(spec['edition'])
dE = ImageDraw.Draw(END_PAGE)
q = fit('كمّل الجملة بالتعليقات:', AR, 92, PW - 80, RED); END_PAGE.alpha_composite(q, ((PW - q.width) // 2, 300))
q2 = fit('«لو رجع فيني الزمن كان اشتريت…»', AR, 84, PW - 80); END_PAGE.alpha_composite(q2, ((PW - q2.width) // 2, 450))
dE.line((120, 700, PW - 120, 700), fill=INK + (255,), width=4)
HOOK = paper_base(spec['edition'])
h1 = fit(spec['hook1'], AR, 100, PW - 80); HOOK.alpha_composite(h1, ((PW - h1.width) // 2, 300))
php = product_photo(spec['hook_img'], 520); HOOK.alpha_composite(php, ((PW - php.width) // 2, 450))
h2 = timg(spec['hook_price'], NUM(130), INK); HOOK.alpha_composite(h2, ((PW - h2.width) // 2, 1010))
h3 = timg('THEN · 2019', NUM(46), GRAY); HOOK.alpha_composite(h3, ((PW - h3.width) // 2, 1180))
TXC = {}
def T(s, f, col):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, {'h2': AR(74), 'h3': AR(58), 'sub': TX(36)}[f], col, 10)
    return TXC[k]
D = spec['dur']; NF = int(round(D * FPS)); END = spec['end']
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
PY = 980
for i in range(NF):
    t = i / FPS; fr = DESK.copy()
    if t < STORIES[0]['t']:
        pg = HOOK.copy(); u = t
        qm = timg('واليوم؟ ؟؟؟', AR(84), RED); k = 1.0 if t >= 1.6 else 0.0
        if k: paste(pg, box(qm, NEWS, 10, 10, 2), PW // 2, 1290)
        paste(fr, pg, 540, PY, .96 + .012 * t, 1, -1.5)
    elif t < END:
        si = max(j for j, st in enumerate(STORIES) if t >= st['t']); st = STORIES[si]; u = t - st['t']
        pg = st['page'].copy()
        cl = cols_layer(st, 1 if t >= st['t_then'] else 0, 1 if t >= st['t_now'] else 0); pg.alpha_composite(cl, (0, 950))
        if t >= st['t_now'] + .25:
            kk = eo((t - st['t_now'] - .25) / .2); paste(pg, stamp(st['mult']), PW - 190, 820, 1.6 - .6 * kk, kk, -12)
        if u < .6:   # classic spinning-newspaper entrance
            k = eio(u / .6); paste(fr, pg, 540, PY, .15 + .81 * k, 1, (1 - k) * 720 - 1.5)
        else:
            zz, yy = 1.0, PY
            if t >= st['t_then']: zz, yy = 1.06, PY - 60      # reframe on THEN (motivated: new number)
            if t >= st['t_now']: zz, yy = 1.0, PY + 10        # reframe back for the NOW reveal + stamp
            if t >= st['t_now'] + 2.2: zz, yy = 1.05, PY - 40
            paste(fr, pg, 540, yy, (.96 + .01 * (u - .6)) * zz, 1, -1.5 + .5 * math.sin(t))
        if SUBS and st.get('en'): paste(fr, box(T(st['en'], 'sub', WHITE), INK), 540, 1830)
    else:
        u = t - END; pg = END_PAGE.copy()
        n = int(min(len(spec['blank_cycle']), u / .5)) % len(spec['blank_cycle'])
        w = timg(spec['blank_cycle'][n], AR(70), (40, 70, 200)); pg.alpha_composite(w, ((PW - w.width) // 2, 600))
        for j, (s, col, y, d0) in enumerate(spec['end_lines']):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(pg, box(T(s, 'h3', WHITE), tuple(col)), PW // 2, y + 20 * (1 - kk), 1, kk)
        sp = max([x for x in [0.0] + spec.get('end_spins', []) if x <= u])   # re-spin on each new beat (motivated cut)
        uu = u - sp; zz = 1.0
        for (pt, z1) in spec.get('end_punch', []):
            if pt <= u: zz = z1
        if uu < .6: k = eio(uu / .6); paste(fr, pg, 540, PY, (.15 + .81 * k) * zz, 1, (1 - k) * 720 - 1.5)
        else: paste(fr, pg, 540, PY, (.96 + .012 * (uu - .6)) * zz, 1, -1.5)
        if SUBS: paste(fr, box(T(spec['end_en'], 'sub', WHITE), INK), 540, 1830)
    fr.alpha_composite(PILL, (40, 30))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
