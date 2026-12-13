"""stairs_top5.py — «HTR TOP 5 · STAIRWAY» weekly price-jump countdown (13 Dec 2026, content-maker) for Mon 14 Dec 18:30.
Mid-tone periwinkle→lilac backdrop with a soft spotlight, a 5-step staircase drawn in perspective at the bottom: each rank's card
lands on its own step (5 = lowest … 1 = top), a big Anton rank number, a green «+$X» jump chip and WAS→NOW line; Hadi's real
face cam (muted stream) in a rounded window at the top the whole video. #1 card stays blurred in the hook (only «+$1,000»).
python3 stairs_top5.py spec.json out.mp4 [--subs]
spec: {audio, dur, src, face:{s0, crop:[w,h,x,y]}, window, cards:{k:{img,was,now,delta,name}}, order:[k5..k1],
       sections:[{t0, kind:hook|rank|cta|end, rank?, card?, sub_en?}], flashes:[t], cuts:[[t,zoom,yfrac]], end_lines}"""
import sys, json, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
FD = '/home/claude/fonts/'
spec = json.load(open(sys.argv[1])); OUT = sys.argv[2]; SUBS = '--subs' in sys.argv
def F(n, s): return ImageFont.truetype(FD + n, s)
AR = lambda s: F('font_lalezar.ttf', s); NUM = lambda s: F('font_anton.ttf', s); TX = lambda s: F('font_readex_b.ttf', s)
WHITE = (255, 255, 255); INK = (22, 24, 58); GREEN = (18, 168, 96); RED = (226, 44, 74); VIO = (92, 70, 210); CREAM = (250, 246, 238)
def cl(x): return min(max(x, 0), 1)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def ebk(x, s=1.5): x = cl(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def timg(s, f, fill=WHITE, pad=10):
    d = ImageDraw.Draw(Image.new('RGBA', (8, 8))); b = d.textbbox((0, 0), s, font=f); w, h = b[2] - b[0], b[3] - b[1]
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); ImageDraw.Draw(im).text((pad - b[0], pad - b[1]), s, font=f, fill=fill); return im
def paste(base, im, cx, cy, s=1.0, a=1.0, rot=0):
    if a <= 0 or s <= 0.01: return
    if s != 1: im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    if rot: im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    base.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))
def box(im, bg, r=18, px=22, py=6):
    bx = Image.new('RGBA', (im.width + 2 * px, im.height + 2 * py), (0, 0, 0, 0)); ImageDraw.Draw(bx).rounded_rectangle((0, 0, bx.width - 1, bx.height - 1), r, fill=bg + (250,)); bx.alpha_composite(im, (px, py)); return bx
TXC = {}
SZ = {'h1': lambda: AR(96), 'h2': lambda: AR(70), 'h3': lambda: AR(52), 'h4': lambda: AR(42), 'sub': lambda: TX(30), 'rank': lambda: NUM(260),
      'big': lambda: NUM(120), 'en': lambda: NUM(60), 'en2': lambda: NUM(40), 'lab': lambda: NUM(30)}
def T(s, f, col=WHITE):
    k = (s, f, col)
    if k not in TXC: TXC[k] = timg(s, SZ[f](), col)
    return TXC[k]
# ---------- backdrop ----------
yy, xx = np.mgrid[0:H, 0:W]
C1, C2 = np.array([132, 150, 226]), np.array([196, 172, 236])
def bg(shift):
    k = np.clip(yy / H * .9 + .1 * np.sin(xx / W * 2.4 + shift), 0, 1)[..., None]
    a = C1 * (1 - k) + C2 * k
    spot = np.exp(-(((xx - 540) / 520) ** 2 + ((yy - 1180) / 620) ** 2))[..., None] * 34
    return Image.fromarray(np.clip(a + spot, 0, 255).astype(np.uint8)).convert('RGBA')
BGS = [bg(k * .45) for k in range(8)]
BG_ALT = Image.fromarray(np.clip(np.array(BGS[0])[..., :3].astype(int) - 26, 0, 255).astype(np.uint8)).convert('RGBA')
# staircase: 5 steps rising to the right; step i (0 = rank 5) top surface centre
STEPS = []
def stairs():
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(5):
        x0 = 40 + i * 190; x1 = x0 + 190; top = 1800 - i * 110
        d.polygon([(x0, top), (x1, top), (x1 + 28, top - 34), (x0 + 28, top - 34)], fill=(236, 232, 252, 255))
        d.rectangle((x0, top, x1, 1920), fill=(70, 56, 168, 255) if i % 2 == 0 else (84, 68, 186, 255))
        d.line((x0, top, x1, top), fill=(255, 255, 255, 200), width=3)
        lab = T(str(5 - i), 'en2', (236, 232, 252)); im.alpha_composite(lab, (x0 + 96 - lab.width // 2, top + 22))
        STEPS.append((x0 + 110, top - 34))
    return im
STAIRS = stairs()
LOGO = Image.open('/home/claude/htr-videos/brand/brand_htr_logo_sig.png').convert('RGBA').resize((200, 75), Image.LANCZOS)
PILL = Image.new('RGBA', (238, 104), (0, 0, 0, 0)); ImageDraw.Draw(PILL).rounded_rectangle((0, 0, 237, 103), 22, fill=(255, 255, 255, 250)); PILL.alpha_composite(LOGO, (19, 14))
# face window
FW = (300, 40, 1040, 520)
FS = (FW[2] - FW[0], FW[3] - FW[1])
FM = Image.new('L', FS, 0); ImageDraw.Draw(FM).rounded_rectangle((0, 0, FS[0] - 1, FS[1] - 1), 34, fill=255)
FRAME = Image.new('RGBA', (FS[0] + 16, FS[1] + 16), (0, 0, 0, 0)); ImageDraw.Draw(FRAME).rounded_rectangle((0, 0, FS[0] + 15, FS[1] + 15), 40, fill=(255, 255, 255, 255))
cw, ch, cx, cy = spec['face']['crop']; assert cy + ch <= 462
def reader(s0, dur):
    vf = f"crop={cw}:{ch}:{cx}:{cy},scale={FS[0]}:{FS[1]},fps={FPS},eq=saturation=1.08:contrast=1.04"
    pr = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', str(s0), '-t', str(dur + 1), '-i', spec['src'], '-an', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    n = FS[0] * FS[1] * 3; last = None
    while True:
        b = pr.stdout.read(n)
        if len(b) < n: break
        last = Image.frombytes('RGB', FS, b); yield last
    while True: yield last
# cards
def card(path, h):
    im = Image.open(path).convert('RGBA'); s = min(h / im.height, h * .82 / im.width); im = im.resize((int(im.width * s), h), Image.LANCZOS)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 16, fill=255); im.putalpha(m)
    sh = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((30, 40, im.width + 30, im.height + 40), 18, fill=(20, 10, 60, 110))
    sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(im, (30, 30)); return sh
C = spec['cards']; ORDER = spec['order']
BIG = {k: card(v['img'], 640) for k, v in C.items()}
SMALL = {k: card(v['img'], 230) for k, v in C.items()}
BLUR1 = BIG[ORDER[4]].filter(ImageFilter.GaussianBlur(26))
SEC = spec['sections']; D = spec['dur']; NF = int(round(D * FPS))
def landed(t):  # cards already placed on stairs (rank index 0..4) before time t
    out = []
    for s in SEC:
        if s['kind'] == 'rank':
            nxt = min([x['t0'] for x in SEC if x['t0'] > s['t0']] or [D])
            if t >= nxt - .45: out.append(ORDER.index(s['card']))
    return out
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-i', spec['audio'], '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '21', '-maxrate', '9M', '-bufsize', '18M', '-pix_fmt', 'yuv420p',
                      '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
gf = reader(spec['face']['s0'], D); DARKF = Image.new('RGBA', (W, H), (30, 20, 80, 235))
for i in range(NF):
    t = i / FPS
    si = max([k for k, s in enumerate(SEC) if t >= s['t0']] or [0]); s = SEC[si]; u = t - s['t0']
    fr = (BG_ALT if (s['kind'] == 'hook' and spec.get('hook_cut', .95) <= t) else BGS[int(t * 1.5) % 8]).copy()
    ff = next(gf)
    fr.alpha_composite(FRAME, (FW[0] - 8, FW[1] - 8)); fr.paste(ff.convert('RGBA'), FW[:2], FM)
    live = box(T('HADI · LIVE', 'lab', WHITE), RED, 12, 14, 2); fr.alpha_composite(live, (FW[0] + 22, FW[3] - live.height - 18))
    fr.alpha_composite(STAIRS)
    for ri in landed(t):
        k = ORDER[ri]; x, y = STEPS[ri]; bob = 6 * math.sin(t * 2.0 + ri)
        paste(fr, SMALL[k], x, y - SMALL[k].height / 2 + 34 + bob)
    paste(fr, box(T(spec['window'], 'lab', WHITE), INK, 12, 16, 3), 160, 560)
    if s['kind'] == 'hook':
        bb = 10 * math.sin(t * 2.6); tl = 2.5 * math.sin(t * 1.9)
        paste(fr, BLUR1, 540 + bb, 1000, .78, 1, tl)
        paste(fr, T('TOP 5', 'big', WHITE), 540, 720 - bb)
        paste(fr, box(T(spec['hook_line'], 'h2', WHITE), VIO, 20, 26, 6), 540 - bb, 860)
        paste(fr, box(T(spec['hook_num'], 'big', WHITE), GREEN, 22, 26, 2), 540, 1010 + bb, 1, 1, -3 + tl)
        paste(fr, box(T('؟', 'h1', WHITE), INK, 20, 22, 2), 540, 1250 - bb)
    elif s['kind'] == 'rank':
        k = s['card']; c = C[k]; ri = ORDER.index(k); x, y = STEPS[ri]
        nxt = min([x['t0'] for x in SEC if x['t0'] > s['t0']] or [D]); fly = eo((u - (nxt - s['t0'] - .75)) / .3)  # the big card lands on its step at the end of its section
        ki = ebk(u / .35)
        cx_, cy_ = 610 + (x - 610) * fly, 1000 + (y - 70 - 1000) * fly; sc = (1 - fly) * 1.0 + fly * (230 / 640)
        drift = 1 + .025 * cl(u / 4)
        if fly < 1: paste(fr, BIG[k], cx_, cy_ + 40 * (1 - ki), sc * drift * max(.05, ki), 1, -3 * (1 - fly))
        paste(fr, T(f"#{s['rank']}", 'rank', (255, 255, 255)), 190, 760, 1, ki)
        paste(fr, box(T(f"+${c['delta']:,}", 'en', WHITE), GREEN, 18, 22, 2), 840, 680, 1, ki)
        paste(fr, box(T(f"{c['was']}  TO  {c['now']}", 'en2', INK), CREAM, 14, 18, 2), 840, 790, 1, ki)
        nm = box(T(c['name'], 'sub', WHITE), INK, 14, 18, 4)
        paste(fr, nm, 540, 1440 if fly > .5 else 1400, 1, ki)
    elif s['kind'] == 'cta':
        for j, (ln, col, y, d0) in enumerate(spec['cta_lines']):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(ln, 'h3', WHITE), tuple(col)), 540, y + 14 * (1 - kk) + 5 * math.sin(u * 2.2 + j), 1, kk)
    elif s['kind'] == 'end':
        for j, (ln, col, y, d0) in enumerate(spec['end_lines']):
            kk = eo((u - d0) / .3)
            if kk > 0: paste(fr, box(T(ln, 'h3', WHITE), tuple(col)), 540, y + 14 * (1 - kk) + 5 * math.sin(u * 2.2 + j), 1, kk)
    if SUBS and s.get('sub_en'): paste(fr, box(T(s['sub_en'], 'sub', WHITE), INK, 14, 18, 4), 540, 1530)
    z, rf = 1.0, .45
    for (ct, cz, cf) in spec.get('cuts', []):
        if ct <= t: z, rf = cz, cf
    if z > 1.001:
        cw2, ch2 = W / z, H / z; fr = fr.resize((W, H), Image.BICUBIC, box=((W - cw2) / 2, (H - ch2) * rf, (W - cw2) / 2 + cw2, (H - ch2) * rf + ch2))
    for fl in spec.get('flashes', []):
        if 0 <= t - fl < .2: fr.alpha_composite(DARKF)
    fr.alpha_composite(PILL, (40, 30))
    p.stdin.write(fr.convert('RGB').tobytes())
p.stdin.close(); p.wait(); print('done', OUT)
