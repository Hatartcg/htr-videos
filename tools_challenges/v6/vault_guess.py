"""vault_guess.py — HTR «خمّن السعر» as a BANK VAULT «HTR VAULT» (10 Dec 2026, content-maker) for Fri 11 Dec 18:30.
Same test rules (3 cards, English A/B/C, real 3-second countdown, NO answer in the video — answers in the first comment).
New look: brushed-steel mid-tone vault wall, Hadi's REAL face cam on a security monitor «CAM 01 · REC» (stream, muted),
round vault door with bolts holding the card in its window, three safe-deposit boxes A/B/C with green LCD price strips,
a combination dial that clicks on each 3-2-1 and a ring timer around the door. Hook: question to camera on frame 1.
python3 vault_guess.py spec.json out.mp4 [--subs]"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s); TXL = lambda s: F('font_readex.ttf', s)
WHITE = (255, 255, 255); INK = (23, 32, 51); ORANGE = (255, 106, 26); TEAL = (30, 140, 126); BLUE = (47, 91, 216)
STEEL = (157, 176, 169); DOOR = (201, 211, 207); RIM = (57, 68, 74); LCDBG = (14, 42, 34); LCDFG = (108, 255, 176)
BOXC = [TEAL, ORANGE, BLUE]
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def timg(s, f, fill=WHITE, pad=8, stroke=0, sfill=None):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f, stroke_width=stroke); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill); return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def box(im, bg, r=18, px=22, py=6, a=245):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (a,)); bx.alpha_composite(im, (px, py)); return bx
TXC = {}
def T(s, f, col=WHITE, stroke=0, sfill=None):
    k = (s, f, col, stroke)
    if k not in TXC: TXC[k] = timg(s, {'h1': AR(104), 'h2': AR(76), 'h3': AR(56), 'sub': TX(34), 'big': NUM(200), 'lcd': NUM(70), 'en': NUM(64), 'en2': NUM(46), 'tiny': TXL(28), 'lab': NUM(30)}[f], col, 10, stroke, sfill)
    return TXC[k]
# ---------- static layers ----------
rng = np.random.default_rng(7)
def wall(tint=0):
    yy, xx = np.mgrid[0:H, 0:W]
    brush = rng.normal(0, 1, (1, W)).repeat(H, 0) * 5 + rng.normal(0, 1, (H, W)) * 2
    base = np.array(STEEL, float)[None, None, :] + brush[..., None] - (yy / H * 18)[..., None] + tint
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA'); d = ImageDraw.Draw(im)
    for y in (110, 1330):    # panel seams + rivets
        d.line((0, y, W, y), fill=(120, 136, 130, 255), width=3)
        for x in range(30, W, 90): d.ellipse((x - 7, y + 14, x + 7, y + 28), fill=(186, 198, 194, 255), outline=(110, 124, 118, 255), width=2)
    return im
WALL = [wall(0), wall(-14)]
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
MON = (70, 150, 1010, 640)   # monitor box
def monitor_frame():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = MON
    d.rounded_rectangle((x0 - 26, y0 - 26, x1 + 26, y1 + 56), 30, fill=RIM + (255,))
    d.rounded_rectangle((x0 - 10, y0 - 10, x1 + 10, y1 + 10), 18, fill=(10, 14, 18, 255))
    return im
MONF = monitor_frame()
MON_HOLE = Image.new('L', (MON[2] - MON[0], MON[3] - MON[1]), 0); ImageDraw.Draw(MON_HOLE).rounded_rectangle((0, 0, MON_HOLE.width - 1, MON_HOLE.height - 1), 14, fill=255)
SCAN = Image.new('RGBA', MON_HOLE.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(SCAN)
for y in range(0, SCAN.height, 4): ds.line((0, y, SCAN.width, y), fill=(0, 0, 0, 26))
DC = (540, 1000); DR = 318
def door(rot=0.0, open_k=0.0, ring=None, ring_col=ORANGE):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = DC
    d.ellipse((cx - DR - 30 + 10, cy - DR - 30 + 16, cx + DR + 30 + 10, cy + DR + 30 + 16), fill=(0, 0, 0, 60))
    d.ellipse((cx - DR - 30, cy - DR - 30, cx + DR + 30, cy + DR + 30), fill=RIM + (255,))
    d.ellipse((cx - DR, cy - DR, cx + DR, cy + DR), fill=DOOR + (255,), outline=(150, 160, 156, 255), width=6)
    for k in range(14):    # locking bolts on the rim (retract when open_k > 0)
        a = rot + k * 2 * math.pi / 14; r0 = DR + 8 - 26 * open_k
        x, y = cx + r0 * math.cos(a), cy + r0 * math.sin(a)
        d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(232, 236, 234, 255), outline=RIM + (255,), width=4)
    d.ellipse((cx - DR + 46, cy - DR + 46, cx + DR - 46, cy + DR - 46), fill=(52, 62, 68, 255))   # glass window
    if ring is not None:
        d.arc((cx - DR - 18, cy - DR - 18, cx + DR + 18, cy + DR + 18), -90, -90 + 360 * ring, fill=ring_col + (255,), width=16)
    return im
def card_img(path, h):
    im = Image.open(path).convert('RGB'); bb = Image.eval(im.convert('L'), lambda v: 255 if v < 245 else 0).getbbox()
    if bb: im = im.crop(bb)
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS).convert('RGBA')
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 16, fill=255); im.putalpha(m)
    return im
def lockbox(letter, col, val, lit=1.0, jitter=0):
    im = Image.new('RGBA', (300, 250), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((6, 10, 299, 249), 20, fill=(0, 0, 0, 50))
    d.rounded_rectangle((0, 0, 292, 240), 20, fill=(214, 222, 219, 255), outline=RIM + (255,), width=5)
    d.rounded_rectangle((18, 16, 274, 82), 14, fill=col + (255,))
    L = T(letter, 'en2', WHITE); im.alpha_composite(L, (146 - L.width // 2, 49 - L.height // 2))
    d.rounded_rectangle((18, 98, 274, 186), 12, fill=LCDBG + (255,))
    if val:
        P = T(val, 'lcd', tuple(int(c * lit + 30 * (1 - lit)) for c in LCDFG)); im.alpha_composite(P, (146 - P.width // 2 + jitter, 142 - P.height // 2))
    d.rounded_rectangle((116, 200, 176, 222), 10, fill=(150, 160, 156, 255))   # handle
    return im
def dial(rot):
    im = Image.new('RGBA', (220, 220), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 8, 216, 220), fill=(0, 0, 0, 60)); d.ellipse((0, 0, 210, 210), fill=RIM + (255,)); d.ellipse((22, 22, 188, 188), fill=(230, 234, 232, 255))
    for k in range(40):
        a = rot + k * 2 * math.pi / 40; r1, r2 = 82, (70 if k % 5 else 60)
        d.line((105 + r1 * math.cos(a), 105 + r1 * math.sin(a), 105 + r2 * math.cos(a), 105 + r2 * math.sin(a)), fill=RIM + (255,), width=3)
    d.ellipse((80, 80, 130, 130), fill=ORANGE + (255,)); d.polygon([(105, 6), (95, 24), (115, 24)], fill=ORANGE + (255,))
    return im
Q = spec['rounds']; QS = spec['timing']['q']; END = spec['timing']['end']
CARDS = [card_img(r['img'], 440) for r in Q]
SRC = T(spec['source'], 'tiny', (32, 44, 52))
BOX_X = [205, 540, 875]; BOX_Y = 1500
# ---------- face cam (stream, muted) ----------
FW, FH = MON[2] - MON[0], MON[3] - MON[1]
fs = spec['face']; s_ar = FW / FH; ch = int(720 / s_ar)
face = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', str(fs['s0']), '-i', fs['src'], '-t', str(spec['dur'] + 1), '-an',
                         '-vf', f"crop=720:{ch}:0:{fs.get('y0', 20)},scale={FW}:{FH},fps={FPS},eq=saturation=1.08:contrast=1.04", '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
def next_face():
    b = face.stdout.read(FW * FH * 3)
    if len(b) < FW * FH * 3: return None
    return Image.frombytes('RGB', (FW, FH), b).convert('RGBA')
CUTS = [(0.0, 1.0, .40), (0.95, 1.06, .30), (3.25, 1.0, .40)]
for q in QS:
    CUTS += [(q['in'], 1.0, .40), (q['in'] + 2.1, 1.07, .55), (q['opts'], 1.0, .45), (q['cd'], 1.05, .75), (q['cd'] + 1.5, 1.08, .8), (q['cd'] + 3.0, 1.0, .45)]
CUTS += [(END + 2.2 * k, (1.0, 1.07)[k % 2], (.40, .30)[k % 2]) for k in range(9)]
CUTS.sort()
DARKF = Image.new('RGBA', (W, H), (12, 18, 24, 235))
D = spec['dur']; NF = int(round(D * FPS))
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
last_face = None
for i in range(NF):
    t = i / FPS
    fc = next_face(); last_face = fc or last_face
    fr = WALL[0].copy() if t < END else WALL[int((t - END) / 2.2) % 2].copy()
    fr.alpha_composite(MONF)
    if last_face is not None:
        mf = last_face.copy(); mf.alpha_composite(SCAN); fr.paste(mf, (MON[0], MON[1]), MON_HOLE)
    d = ImageDraw.Draw(fr)
    # monitor labels
    paste(fr, T('CAM 01 · HTR VAULT', 'lab', (210, 220, 216)), 250, MON[3] + 30)
    if int(t * 2) % 2 == 0: d.ellipse((MON[2] - 150, MON[3] + 18, MON[2] - 126, MON[3] + 42), fill=(230, 40, 50, 255))
    paste(fr, T('REC', 'lab', (230, 230, 230)), MON[2] - 86, MON[3] + 30)
    if t < QS[0]['in']:     # HOOK — question to camera, calm 1–3 s
        fr.alpha_composite(door(0.0))
        paste(fr, T('?', 'big', (200, 210, 206), 0), DC[0], DC[1])
        for j in range(3): paste(fr, lockbox('ABC'[j], BOXC[j], '????', .6), BOX_X[j], BOX_Y)
        paste(fr, box(T(spec['hook1'], 'h1', WHITE), INK, 26, 30, 4), 540, 960)
        paste(fr, box(T(spec['hook2'], 'h3', WHITE), ORANGE, 20, 24, 2), 540, 1100)
        paste(fr, dial(0.0), 540, 1770, .62)
        if SUBS: paste(fr, box(T(spec['hook_en'], 'sub', WHITE), INK), 540, 700)
        z = 1 + .02 * t / QS[0]['in']
    elif t < END:
        qi = max(j for j in range(3) if t >= QS[j]['in']); q = QS[qi]; r = Q[qi]; u = t - q['in']
        cd = q['cd'] <= t < q['cd'] + 3
        ring = None
        if cd: ring = 1 - (t - q['cd']) / 3
        rot = (0.25 * u) if not cd else (0.25 * u + 0.6 * int(t - q['cd']))
        fr.alpha_composite(door(rot * 0.2, 0, ring))
        k = eo(u / .45); paste(fr, CARDS[qi], DC[0], DC[1] - 90 * (1 - k), .96 + .04 * k, k)
        paste(fr, box(T(f'VAULT {qi + 1}/3', 'en2', WHITE), INK, 14, 18, 4), 250, 715, 1, min(1, u / .2))
        paste(fr, box(T(r['game'], 'h3', WHITE), TEAL, 14, 18, 2), 830, 715, 1, min(1, u / .2))
        paste(fr, box(T(r['label'], 'sub', WHITE), INK, 14, 18, 4), 540, 1360, 1, min(1, max(0, (u - .3) / .2)))
        for j in range(3):
            st = q['opts'] + j * .4
            if t < st: paste(fr, lockbox('ABC'[j], BOXC[j], '----', .5), BOX_X[j], BOX_Y)
            else:
                lit = .4 + .6 * cl((t - st) / .15) if int((t - st) * 20) % 2 or t - st > .3 else .3
                bounce = 1 + .07 * math.sin(cl((t - st) / .3) * math.pi)
                paste(fr, lockbox('ABC'[j], BOXC[j], r['options'][j], lit), BOX_X[j], BOX_Y, bounce)
        if t >= q['cd']:
            uu = t - q['cd']
            if uu < 3:
                n = 3 - int(uu); kk = uu % 1
                paste(fr, dial(-0.9 * int(uu) - 0.9 * eo(kk / .25)), 300, 1770, .62)
                paste(fr, T(str(n), 'big', ORANGE, 8, WHITE), 640, 1765, 0.75 + .3 * max(0, 1 - kk / .15))
            else:
                paste(fr, box(T('ثبّت حرفك!', 'h3', WHITE), (214, 40, 58)), 540, 1770)
        else:
            paste(fr, dial(0.3 * math.sin(u * .8)), 540, 1770, .62)
        fr.alpha_composite(SRC, ((W - SRC.width) // 2, H - 64))
        if SUBS and r.get('en'): paste(fr, box(T(r['en'], 'sub', WHITE), INK), 540, 1360 - 70)
        z = 1 + .025 * min(1, u / 5) + (.035 if cd and (t - q['cd']) % 1 < .12 else 0)
    else:                   # END — door swings open, CTA lines
        u = t - END; ok = eo(u / 1.2)
        fr.alpha_composite(door(u * .5, ok))
        for j, (s, col, y, d0) in enumerate(spec['end_lines']):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(s, 'h3', WHITE), tuple(col)), 540, y + 20 * (1 - kk) + 8 * math.sin(u * 2.4 + j), 1, kk)
        for j in range(3): paste(fr, lockbox('ABC'[j], BOXC[j], '?', 1.0), BOX_X[j], BOX_Y + 6 * math.sin(u * 2.6 + j))
        paste(fr, dial(u * 1.4), 540, 1770, .62)
        if SUBS: paste(fr, box(T(spec['end_en'], 'sub', WHITE), INK), 540, 700)
        z = 1 + .02 * min(1, u / 6) + .01 * math.sin(u * 3.1)
    rz, rf = 1.0, .4
    for (ct, cz, cf) in CUTS:
        if ct <= t: rz, rf = cz, cf
    z *= rz
    if z > 1.001:
        cw, chh = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - chh) * rf, (W - cw) / 2 + cw, (H - chh) * rf + chh))
    for fl in [q['in'] for q in QS] + [END]:
        if 0 <= t - fl < .2: fr.alpha_composite(DARKF)
    fr.alpha_composite(PILL, (40, 22))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); face.kill(); print('done', OUT)
