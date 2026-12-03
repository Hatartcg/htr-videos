"""exam_guess.py — HTR «خمّن السعر» as a POP QUIZ / exam sheet (3 Dec 2026, content-maker). Keeps the original test format
(3 cards, English A/B/C, a real 3-second countdown, NO answer in the video — answers in the first comment) in a new look:
ruled exam paper with a red margin, «HTR PRICE EXAM» header, each question on its own sheet (card paper-clipped on the page),
bubble-sheet A/B/C, a pencil hovering between bubbles, stopwatch countdown, page-turn between questions, «GRADE ?/3» end.
python3 exam_guess.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s); TXL = lambda s: F('font_readex.ttf', s)
PAPER = (248, 245, 236); RULE = (188, 211, 240); MARGIN = (229, 72, 77); INK = (27, 42, 74); RED = (214, 40, 57); PINK = (255, 92, 138); GRAY = (120, 126, 140); WHITE = (255, 255, 255)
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
# ---------- paper ----------
rg = np.random.default_rng(5)
pap = np.zeros((H, W, 3)) + np.array(PAPER) + rg.normal(0, 2.2, (H, W))[..., None]
PAPER_IM = Image.fromarray(np.clip(pap, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(PAPER_IM)
for y in range(330, H, 64): d.line((0, y, W, y), fill=RULE + (255,), width=2)
d.line((118, 0, 118, H), fill=MARGIN + (255,), width=3); d.line((126, 0, 126, H), fill=MARGIN + (150,), width=2)
for y in (520, 1000, 1480): d.ellipse((34, y, 74, y + 40), fill=(225, 222, 212, 255))  # binder holes
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 255), outline=INK + (255,), width=3); PILL.alpha_composite(LOGO, (19, 14))
def header(im, qlabel):
    d = ImageDraw.Draw(im); d.rectangle((0, 0, W, 300), fill=INK + (255,))
    im.alpha_composite(timg('HTR PRICE EXAM', NUM(78), WHITE), (300, 34)); im.alpha_composite(timg('اختبار الأسعار', AR(58), (190, 205, 255)), (310, 140))
    t = timg(qlabel, NUM(56), INK); bx = Image.new('RGBA', (t.width + 40, t.height + 10), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), 16, fill=WHITE + (255,)); bx.alpha_composite(t, (20, 5))
    im.alpha_composite(bx, (W - bx.width - 110, 200))
    im.alpha_composite(timg('NAME: ____________', TXL(34), GRAY), (160, 340))
def card_img(path, h):
    im = Image.open(path).convert('RGB'); bb = Image.eval(im.convert('L'), lambda v: 255 if v < 245 else 0).getbbox()
    if bb: im = im.crop(bb)
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 22, fill=255); im.putalpha(m)
    sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((34, 40, im.width + 26, im.height + 32), 24, fill=(0, 0, 0, 80))
    sh = sh.filter(ImageFilter.GaussianBlur(12)); sh.alpha_composite(im, (30, 30))
    clip = Image.new('RGBA', (60, 150), (0, 0, 0, 0)); dc = ImageDraw.Draw(clip)  # paperclip
    dc.rounded_rectangle((8, 0, 52, 140), 22, outline=(150, 156, 168, 255), width=7); dc.rounded_rectangle((20, 20, 42, 120), 12, outline=(170, 176, 188, 255), width=6)
    sh.alpha_composite(clip, (sh.width // 2 - 30, 0)); return sh
def bubble(letter, filled=0.0, hl=False):
    im = Image.new('RGBA', (130, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((8, 8, 121, 121), outline=(PINK if hl else INK) + (255,), width=7, fill=(255, 255, 255, 255))
    t = timg(letter, NUM(64), PINK if hl else INK); im.alpha_composite(t, ((130 - t.width) // 2, (130 - t.height) // 2 - 4)); return im
def pencil():
    im = Image.new('RGBA', (90, 520), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(45, 520), (20, 440), (70, 440)], fill=(236, 200, 160, 255)); d.polygon([(45, 520), (37, 492), (53, 492)], fill=(50, 50, 60, 255))
    d.rectangle((20, 80, 70, 440), fill=(74, 108, 214, 255)); d.rectangle((20, 80, 33, 440), fill=(96, 132, 236, 255))
    d.rectangle((18, 40, 72, 80), fill=(190, 194, 204, 255)); d.rounded_rectangle((20, 0, 70, 44), 12, fill=PINK + (255,)); return im
PENCIL = pencil()
def stopwatch(n, k):
    im = Image.new('RGBA', (230, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((95, 0, 135, 30), fill=INK + (255,)); d.ellipse((5, 30, 225, 250), fill=WHITE + (255,), outline=INK + (255,), width=10)
    d.pieslice((25, 50, 205, 230), -90, -90 + 360 * k, fill=(PINK if n == 1 else (255, 214, 224)) + (255,))
    t = timg(str(n), NUM(110), INK); im.alpha_composite(t, ((230 - t.width) // 2, 140 - t.height // 2)); return im
def stamp(s, col=RED, f=None):
    t = timg(s, f or AR(96), col, 6); im = Image.new('RGBA', (t.width + 50, t.height + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, im.width - 5, im.height - 5), 18, outline=col + (255,), width=8); im.alpha_composite(t, (25, 15)); return im
# ---------- pages ----------
Q = spec['rounds']; TM = spec['timing']
def make_page(i):
    pg = PAPER_IM.copy(); header(pg, f'Q{i + 1}/3'); r = Q[i]
    pg.alpha_composite(timg(r['game'], AR(56), RED), (160, 410))
    paste(pg, card_img(r['img'], 640), 380, 830, 1, 1, r.get('rot', -3))
    nm = timg(r['name'], NUM(58), INK); pg.alpha_composite(nm, (700 - 0 if nm.width < 360 else 690, 560))
    y = 580
    for ln in r['name_lines']:
        t = timg(ln, NUM(54), INK); pg.alpha_composite(t, (680, y)); y += 70
    for ln in r['set_lines']:
        t = timg(ln, TX(32), GRAY); pg.alpha_composite(t, (680, y + 6)); y += 46
    return pg
PAGES = []
for i in range(3):
    pg = PAPER_IM.copy(); header(pg, f'Q{i + 1}/3'); r = Q[i]
    pg.alpha_composite(timg(r['game'], AR(56), RED), (160, 400))
    paste(pg, card_img(r['img'], 620), 395, 820, 1, 1, r.get('rot', -3))
    y = 560
    for ln in r['name_lines']:
        t = timg(ln, NUM(46), INK); pg.alpha_composite(t, (670, y)); y += 60
    y += 10
    for ln in r['set_lines']:
        t = timg(ln, TX(28), GRAY); pg.alpha_composite(t, (670, y)); y += 42
    PAGES.append(pg)
SRC = timg(spec['source'], TXL(28), GRAY)
OPT_Y = [1290, 1440, 1590]
def options_layer(fr, i, t_in, t, hl=None):
    for j, (L, val) in enumerate(zip('ABC', Q[i]['options'])):
        k = eo((t - t_in - j * .18) / .3)
        if k <= 0: continue
        b = bubble(L, hl=(hl == j)); paste(fr, b, 250, OPT_Y[j], .8 + .2 * ebk(k), k)
        v = timg(val, NUM(92), INK); fr.alpha_composite(v.rotate(0), (340, int(OPT_Y[j] - v.height / 2 + 20 * (1 - k)))) if k >= 1 else paste(fr, v, 340 + v.width / 2, OPT_Y[j], 1, k)
TXC = {}
def T(s, f, col):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, {'h1': AR(110), 'h2': AR(78), 'h3': AR(60), 'sub': TX(38), 'en': NUM(60)}[f], col, 10)
    return TXC[k]
def label_box(im, bg):
    bx = Image.new('RGBA', (im.width + 36, im.height + 8), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), 18, fill=bg + (240,)); bx.alpha_composite(im, (18, 4)); return bx
# ---------- timeline ----------
D = spec['dur']; NF = int(round(D * FPS)); QS = TM['q']  # [{in, opts, cd}] per question
END = TM['end']
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
INTRO = PAPER_IM.copy(); header(INTRO, 'POP QUIZ')
PUNCH = []   # hard reframes (motivated: option reveal, name, every countdown tick, grade flips); reset on each page
for q in QS:
    PUNCH += [(q['in'], 1.0, .45), (q['in'] + 0.9, 1.04, .35), (q['opts'], 1.05, .62), (q['opts'] + 1.5, 1.0, .45), (q['cd'] - 1.0, 1.04, .7)]
    PUNCH += [(q['cd'], 1.05, .72), (q['cd'] + 1, 1.08, .74), (q['cd'] + 2, 1.11, .76)]
PUNCH += [(END, 1.0, .45)] + [(END + 1.2 + k * 1.35, (1.05, 1.0, 1.07, 1.02, 1.08, 1.0, 1.05)[k % 7], (.5, .45, .55, .45, .5, .45, .52)[k % 7]) for k in range(9)]
PUNCH += [(x, 1.06, .5) for x in spec.get('extra_punch', [])]; PUNCH.sort()
thumbs = [card_img(r['img'], 330).filter(ImageFilter.GaussianBlur(9)) for r in Q]
for i in range(NF):
    t = i / FPS
    if t < QS[0]['in']:                                   # HOOK: calm exam sheet, stamp slam once, blurred cards
        fr = INTRO.copy()
        for j, th in enumerate(thumbs): paste(fr, th, 250 + j * 300, 1180, 1, 1, (-6, 2, 7)[j])
        paste(fr, T('POV: اختبار أسعار مفاجئ', 'h2', INK), 560, 520)
        paste(fr, T('ولا ذاكرت!', 'h2', RED), 560, 630, 1, 1.0 if t >= 1.2 else 0)
        k = eo((t - .05) / .18); paste(fr, stamp('اختبار مفاجئ!'), 560, 1560, 1.3 - .3 * k, k, -6)
        paste(fr, T('٣ كروت · ٣ أسعار · ٣ ثواني', 'sub', GRAY), 560, 1760)
        if SUBS: paste(fr, label_box(T('POV: surprise price exam!', 'sub', WHITE), INK), 540, 1850)
    elif t < END:
        qi = max(j for j in range(3) if t >= QS[j]['in']); q = QS[qi]
        fr = PAGES[qi].copy()
        if t - q['in'] < .45 and qi > 0:                  # page turn: old page slides up and off
            u = eio((t - q['in']) / .45); old = PAGES[qi - 1]; fr.alpha_composite(old, (0, int(-H * u)))
            sh = Image.new('RGBA', (W, 60), (0, 0, 0, 70)); fr.alpha_composite(sh, (0, max(0, int(H - H * u))))
        options_layer(fr, qi, q['opts'], t)
        if t >= q['cd']:                                   # 3-s countdown, pencil hovers, no answer
            u = t - q['cd']
            if u < 3.0:
                n = 3 - int(u); k = u % 1
                paste(fr, stopwatch(n, 1 - k), 830, 1440, 1 + .08 * max(0, 1 - k / .15))
                j = int(u * 2.2) % 3; px = 170 + 30 * math.sin(u * 7); py = OPT_Y[j] - 270 + 18 * math.sin(u * 11)
                paste(fr, PENCIL, px + 60, py, .9, 1, 28)
                paste(fr, label_box(T('ثبّت حرفك!', 'h3', WHITE), RED), 820, 1720, 1, min(1, u / .2))
            else:
                paste(fr, label_box(T('✓ ثبّتها', 'h3', WHITE), INK), 820, 1720, 1, 1) if False else None
        fr.alpha_composite(SRC, ((W - SRC.width) // 2, H - 150))
        if SUBS and q.get('en'): paste(fr, label_box(T(q['en'], 'sub', WHITE), INK), 540, 1850)
    else:                                                  # END: grade circle + CTA
        fr = PAPER_IM.copy(); header(fr, 'RESULTS'); u = t - END
        k = eo(u / .3); paste(fr, T('كم درجتك؟', 'h1', INK), 560, 520, .9 + .1 * k, k)
        circ = Image.new('RGBA', (520, 520), (0, 0, 0, 0)); dc = ImageDraw.Draw(circ)
        dc.arc((10, 10, 510, 510), -90, -90 + 360 * eo(u / .7), fill=RED + (255,), width=16)
        gl = ['? / 3', '0 / 3', '1 / 3', '2 / 3', '3 / 3'][int(u / .45) % 5] if u > 1.2 else '? / 3'
        g = timg(gl, NUM(170), RED); circ.alpha_composite(g, ((520 - g.width) // 2, (520 - g.height) // 2 - 10)); paste(fr, circ, 560, 900, 1, min(1, u / .2), -4)
        for j, (s, col, y, d0) in enumerate(spec['end_lines']):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, label_box(T(s, 'h3', WHITE), tuple(col)), 560, y + 20 * (1 - kk), 1, kk)
        if SUBS: paste(fr, label_box(T(spec['end_en'], 'sub', WHITE), INK), 540, 1850)
    # slow push-in on every page (motion in calm stretches), logo pinned on top
    if t < QS[0]['in']: z = 1 + .025 * t / QS[0]['in']
    elif t >= END: z = 1 + .05 * min(1, (t - END) / (D - END))
    else: z = 1 + .06 * min(1, (t - q['in']) / max(.1, q['cd'] - q['in']))
    pz, pfy = 1.0, .45
    for (pt, zz, fy) in PUNCH:
        if pt <= t: pz, pfy = zz, fy
    z *= pz
    if z > 1.001:
        cw, ch = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) * pfy, (W - cw) / 2 + cw, (H - ch) * pfy + ch))
    fr.alpha_composite(PILL, (40, 30))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
