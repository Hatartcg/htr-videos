"""receipt_top10.py — HTR «توب ١٠ أغلى كروت في السيت الجديد» as a STORE RECEIPT (3 Dec 2026, content-maker). New look:
warm shop counter, an HTR thermal receipt printing line by line (#10 → #2) while each real card pops into a spotlight above it
with a price tag; #1 stays hidden (card back + «؟؟؟» line), 3-second countdown, answer in the first comment, barcode + CTA.
python3 receipt_top10.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s); TXL = lambda s: F('font_readex.ttf', s)
PAPERC = (251, 251, 246); INK = (30, 30, 34); BLUE = (40, 70, 200); RED = (214, 44, 60); TEAL = (0, 150, 140); WOOD = (120, 78, 52); WHITE = (255, 255, 255)
def eo(x): x = min(max(x, 0), 1); return 1 - (1 - x) ** 3
def eio(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def ebk(x, s=1.7): x = min(max(x, 0), 1) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill=INK, pad=8):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill); return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def box(im, bg, r=18, px=24, py=6, a=240):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (a,)); bx.alpha_composite(im, (px, py)); return bx
# ---------- counter background (wood grain + warm light) ----------
rg = np.random.default_rng(11); yy, xx = np.mgrid[0:H, 0:W]
grain = np.sin(xx / 9 + 3 * np.sin(yy / 140) + rg.normal(0, .2, (H, W))) * 10 + np.sin(xx / 2.7) * 3
light = np.exp(-(((xx - W / 2) / (W * .55)) ** 2 + ((yy - 620) / (H * .5)) ** 2)) * 70
bg = np.array(WOOD)[None, None, :] + grain[..., None] + light[..., None] * np.array([1, .85, .6])
BG = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8)).convert('RGBA')
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
def card_img(path, h):
    im = Image.open(path).convert('RGB'); bb = Image.eval(im.convert('L'), lambda v: 255 if v < 245 else 0).getbbox()
    if bb: im = im.crop(bb)
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 20, fill=255); im.putalpha(m)
    sh = Image.new('RGBA', (im.width + 70, im.height + 70), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((40, 48, im.width + 30, im.height + 38), 24, fill=(0, 0, 0, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(im, (35, 35)); return sh
def card_back(h):
    w = int(h * .716); im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 22, fill=(28, 34, 60, 255), outline=(240, 240, 250, 255), width=10)
    for k in range(0, h, 26): d.line((14, k, w - 14, k + 40), fill=(44, 52, 90, 255), width=3)
    q = timg('?', NUM(int(h * .45)), WHITE); im.alpha_composite(q, ((w - q.width) // 2, (h - q.height) // 2)); return im
ITEMS = spec['items']   # rank 10..2 (+ rank 1 hidden): {rank, name, sub, price, img, t}
for it in ITEMS:
    it['big'] = card_img(it['img'], 600) if it.get('img') else None
BACK = card_back(600)
# ---------- receipt ----------
RW = 860; RX = (W - RW) // 2; LINE_H = 74
def receipt_line(it, hidden=False):
    im = Image.new('RGBA', (RW, LINE_H), PAPERC + (255,)); d = ImageDraw.Draw(im)
    rk = timg(f"#{it['rank']}", NUM(46), RED if it['rank'] <= 3 else INK); im.alpha_composite(rk, (18, (LINE_H - rk.height) // 2))
    nm = timg('?????????' if hidden else it['name'], TX(34) if not hidden else NUM(40), INK); im.alpha_composite(nm, (120, (LINE_H - nm.height) // 2 - 2))
    pr = timg('$???.??' if hidden else it['price'], NUM(46), BLUE if not hidden else RED); im.alpha_composite(pr, (RW - pr.width - 18, (LINE_H - pr.height) // 2))
    for x in range(120 + nm.width + 10, RW - pr.width - 30, 16): d.line((x, LINE_H // 2 + 14, x + 6, LINE_H // 2 + 14), fill=(170, 170, 170, 255), width=2)
    return im
def receipt_head():
    im = Image.new('RGBA', (RW, 300), PAPERC + (255,)); d = ImageDraw.Draw(im)
    im.alpha_composite(LOGO.resize((240, 90)), ((RW - 240) // 2, 16))
    t = timg(spec['set_en'], NUM(50), INK); im.alpha_composite(t, ((RW - t.width) // 2, 112))
    t = timg(spec['title_ar'], AR(52), RED); im.alpha_composite(t, ((RW - t.width) // 2, 168))
    t = timg(spec['source'], TXL(26), (110, 110, 110)); im.alpha_composite(t, ((RW - t.width) // 2, 248))
    for x in range(0, RW, 22): d.line((x, 296, x + 11, 296), fill=(150, 150, 150, 255), width=3)
    return im
HEAD = receipt_head()
LINES = [receipt_line(it, it.get('hidden')) for it in ITEMS]
def barcode():
    im = Image.new('RGBA', (RW, 170), PAPERC + (255,)); d = ImageDraw.Draw(im); x = 120; r = np.random.default_rng(4)
    while x < RW - 120:
        w = int(r.integers(2, 8)); d.rectangle((x, 20, x + w, 120), fill=INK + (255,)); x += w + int(r.integers(3, 9))
    t = timg('THANK YOU · HTR TCG · ALOLYA SQUARE', TXL(24), (100, 100, 100)); im.alpha_composite(t, ((RW - t.width) // 2, 126)); return im
BAR = barcode()
def zigzag(im):   # torn bottom edge
    d = ImageDraw.Draw(im); w, h = im.size
    for x in range(0, w, 24): d.polygon([(x, h), (x + 12, h - 14), (x + 24, h)], fill=(0, 0, 0, 0))
    return im
# ---------- timeline ----------
D = spec['dur']; NF = int(round(D * FPS)); CD = spec['cd']; END = spec['end']
TXC = {}
def T(s, f, col):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, {'h1': AR(104), 'h2': AR(76), 'h3': AR(58), 'sub': TX(36), 'tag': NUM(64)}[f], col, 10)
    return TXC[k]
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
PUNCH = []
for k, it in enumerate(ITEMS): PUNCH.append((it['t'], (1.0, 1.05)[k % 2], (.35, .5)[k % 2]))
PUNCH += [(2.0, 1.05, .3), (ITEMS[-1]['t'] + 1.7, 1.06, .3), (CD, 1.0, .5), (CD + 1, 1.06, .3), (CD + 2, 1.0, .55), (END, 1.04, .4)] + [(END + 1.4 + j * 1.3, (1.05, 1.0, 1.06, 1.02)[j % 4], (.45, .4, .5, .42)[j % 4]) for j in range(6)]
PUNCH.sort(key=lambda x: -x[0])   # latest first
PRINTER = Image.new('RGBA', (RW + 120, 120), (0, 0, 0, 0)); dpr = ImageDraw.Draw(PRINTER)
dpr.rounded_rectangle((0, 0, RW + 119, 119), 30, fill=(40, 40, 46, 255)); dpr.rounded_rectangle((50, 78, RW + 70, 98), 8, fill=(12, 12, 14, 255))
dpr.ellipse((RW + 40, 26, RW + 70, 56), fill=(0, 220, 140, 255))
for i in range(NF):
    t = i / FPS; fr = BG.copy()
    n_done = sum(1 for it in ITEMS if t >= it['t'])
    cur = max([k for k, it in enumerate(ITEMS) if t >= it['t']], default=-1)
    # --- receipt (bottom half), grows as lines print, scrolls up ---
    lines = LINES[:n_done]
    if t >= END: lines = LINES
    body = Image.new('RGBA', (RW, HEAD.height + LINE_H * len(lines) + (BAR.height if t >= END else 0) + 20), PAPERC + (255,))
    body.alpha_composite(HEAD, (0, 0))
    for k, ln in enumerate(lines):
        if k == cur and t < END:
            u = eo((t - ITEMS[k]['t']) / .35); cut = int(LINE_H * u); part = ln.crop((0, 0, RW, max(1, cut)))
            body.alpha_composite(part, (0, HEAD.height + LINE_H * k))
        else: body.alpha_composite(ln, (0, HEAD.height + LINE_H * k))
        if ITEMS[k]['rank'] == 2 and t >= ITEMS[k]['t'] + .4:
            ImageDraw.Draw(body).rounded_rectangle((8, HEAD.height + LINE_H * k + 4, RW - 8, HEAD.height + LINE_H * (k + 1) - 4), 12, outline=RED + (255,), width=4)
    if t >= END: body.alpha_composite(BAR, (0, HEAD.height + LINE_H * len(lines) + 10))
    body = zigzag(body)
    view_top = 1080; view_h = H - view_top - 40
    off = max(0, body.height - view_h + 40)
    sh = Image.new('RGBA', (RW + 40, min(body.height, view_h + 400) + 40), (0, 0, 0, 0))
    fr.alpha_composite(body.crop((0, off, RW, min(body.height, off + view_h + 400))), (RX, view_top))
    fr.alpha_composite(PRINTER, (RX - 60, view_top - 90))
    # --- spotlight card (top half) ---
    if t < spec['hook_end']:
        paste(fr, T(spec['hook1'], 'h2', WHITE), 540, 300)
        paste(fr, box(T(spec['hook2'], 'h1', WHITE), RED), 540, 470)
        for j, it in enumerate([x for x in ITEMS if x.get('img')][:3]): paste(fr, it['big'].filter(ImageFilter.GaussianBlur(8)), 250 + j * 290, 820, .5, .9, (-7, 0, 7)[j])
    elif t < CD:
        it = ITEMS[cur] if cur >= 0 else None
        if it and it.get('img'):
            u = t - it['t']; k = eo(u / .3)
            paste(fr, it['big'], 540 + 10 * math.sin(t * 1.3), 640, (.86 + .14 * ebk(k)) * (1 + .015 * u), k, -3 + 2 * math.sin(t * .9))
            paste(fr, box(T(f"#{it['rank']}", 'tag', WHITE), RED if it['rank'] <= 3 else INK, 16, 20, 2), 225, 400, ebk(eo((u - .1) / .3)), min(1, u / .2), -8)
            tag = box(T(it['price'], 'tag', WHITE), BLUE, 16, 20, 2); paste(fr, tag, 860, 880, ebk(eo((u - .25) / .3)), min(1, max(0, (u - .2) / .2)), 6)
            if SUBS and it.get('en'): paste(fr, box(T(it['en'], 'sub', WHITE), INK), 540, 1010)
        elif it and it.get('hidden'):
            u = t - it['t']; k = eo(u / .3)
            paste(fr, BACK, 540, 640, .86 + .14 * ebk(k), k, -3 + 2 * math.sin(t * 1.4))
            paste(fr, box(T('#1', 'tag', WHITE), RED, 16, 20, 2), 225, 400, ebk(eo((u - .1) / .3)), min(1, u / .2), -8)
            paste(fr, box(T('والأول.. مين؟', 'h3', WHITE), RED), 540, 215, 1, min(1, u / .25))
    elif t < END:   # #1 hidden + real 3-s countdown
        u = t - CD; n = 3 - min(2, int(u))
        paste(fr, BACK, 540, 640, 1 + .04 * math.sin(u * 6), 1, -3)
        paste(fr, box(T('#1', 'tag', WHITE), RED, 16, 20, 2), 225, 400, 1, 1, -8)
        ring = Image.new('RGBA', (240, 240), (0, 0, 0, 0)); dr = ImageDraw.Draw(ring); dr.ellipse((0, 0, 239, 239), fill=WHITE + (255,))
        dr.pieslice((14, 14, 225, 225), -90, -90 + 360 * (1 - u % 1), fill=(255, 210, 216, 255)); q = timg(str(n), NUM(130), RED); ring.alpha_composite(q, ((240 - q.width) // 2, (240 - q.height) // 2 - 6))
        paste(fr, ring, 880, 860, 1 + .1 * max(0, 1 - (u % 1) / .15))
        paste(fr, box(T('مين الأول؟ اكتب اسمه!', 'h3', WHITE), RED), 540, 215)
    else:           # END: CTA over the finished receipt
        u = t - END
        paste(fr, BACK, 540, 600 + 8 * math.sin(u * 2), .66 + .02 * math.sin(u * 3), 1, -3)
        for j, (s, col, y, d0) in enumerate(spec['end_lines']):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(s, 'h3', WHITE), tuple(col)), 540, y + 20 * (1 - kk), 1, kk)
        if SUBS: paste(fr, box(T(spec['end_en'], 'sub', WHITE), INK), 540, 1010)
    # camera: slow continuous drift + hard reframes on each item / countdown tick / end beats (motivated cuts)
    z = 1.025 + .02 * math.sin(t * .9); fy = .45 + .05 * math.sin(t * .6)
    for (pt, zz, ff) in PUNCH:
        if pt <= t: z *= zz; fy = ff; break
    cw, ch = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) * fy, (W - cw) / 2 + cw, (H - ch) * fy + ch))
    fr.alpha_composite(PILL, (40, 30))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
