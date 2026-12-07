# Motion layer for the song girl: beat-synced bounce/squash, sway, tremble, shake, float, pop-in per cut, animated bg.
import math, random
from PIL import Image, ImageDraw, ImageFilter
W, H = 720, 1280
R = "/home/claude/htr-videos/tools_songs/cut/"
STYLE = dict(jump="hop", point="hop", opening="bop", hug="bop", wrappers_box="bop", sheepish="tremble", kneel="tremble",
             wallet="tremble", angry="shake", bed="float", office="sway", night="sway", angel="float")
_c = {}
def girl(name):
    if name not in _c:
        im = Image.open(R + name + ".png").convert("RGBA")
        s = min(660 / im.width, 730 / im.height); _c[name] = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    return _c[name]
def ease_back(x):
    x = max(0.0, min(1.0, x)); c = 1.9; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

random.seed(7)
DOTS = [(random.random() * W, random.random() * H, random.choice([6, 9, 13, 18]), random.random(), random.choice([0, 1, 2])) for _ in range(26)]
def background(t, hype, flash_color=None):
    bg = Image.new("RGB", (W, H), (217, 204, 255)); d = ImageDraw.Draw(bg, "RGBA")
    for y in range(0, H, 16):                                   # soft vertical gradient
        a = int(40 * y / H); d.rectangle((0, y, W, y + 16), fill=(124, 77, 255, a // 2))
    if hype:                                                     # rotating burst on hook lines
        cx, cy = W / 2, 760
        for k in range(18):
            a0 = t * 0.6 + k * 2 * math.pi / 18
            d.polygon([(cx, cy), (cx + 1600 * math.cos(a0), cy + 1600 * math.sin(a0)), (cx + 1600 * math.cos(a0 + 0.12), cy + 1600 * math.sin(a0 + 0.12))],
                      fill=(255, 255, 255, 46) if k % 2 else (255, 59, 107, 28))
    for x, y, r, ph, kind in DOTS:                               # drifting sparkles / mini cards
        yy = (y - t * (20 + r * 2)) % (H + 60) - 30; xx = x + 12 * math.sin(t * 0.8 + ph * 6)
        col = [(255, 255, 255, 120), (124, 77, 255, 70), (255, 59, 107, 70)][kind]
        if kind == 1: d.rounded_rectangle((xx, yy, xx + r * 1.4, yy + r * 2), 3, fill=col)
        else:
            s = r * (0.7 + 0.3 * math.sin(t * 3 + ph * 9))
            d.polygon([(xx, yy - s), (xx + s * .3, yy - s * .3), (xx + s, yy), (xx + s * .3, yy + s * .3), (xx, yy + s), (xx - s * .3, yy + s * .3), (xx - s, yy), (xx - s * .3, yy - s * .3)], fill=col)
    if flash_color: bg = Image.blend(bg, Image.new("RGB", (W, H), flash_color), 0.25)
    return bg.convert("RGBA")

def place(fr, name, t, local, idx, beat0, bpm=120):
    g = girl(name); st = STYLE.get(name, "bop")
    bp = 60 / bpm; b = ((t - beat0) / bp) % 1 if t >= beat0 else (t / bp) % 1
    sx = sy = 1.0; dx = dy = rot = 0.0
    if st == "hop":
        h = abs(math.sin(math.pi * b)); dy = -34 * h
        sq = max(0, 1 - b / 0.15) if b < 0.15 else 0; sy -= 0.07 * sq; sx += 0.06 * sq; rot = 3 * math.sin(2 * math.pi * b / 2)
    elif st == "bop":
        dy = -14 * abs(math.sin(math.pi * b)); sy = 1 + 0.025 * math.cos(2 * math.pi * b); sx = 2 - sy; rot = 4 * math.sin(math.pi * t / bp)
    elif st == "tremble":
        dx = 3 * math.sin(t * 70); rot = 2.5 * math.sin(t * 2.2); sy = 1 + 0.02 * math.sin(2 * math.pi * b)
    elif st == "shake":
        dx = 7 * math.sin(t * 95); dy = 3 * math.sin(t * 61); sy = 1 + 0.03 * abs(math.sin(math.pi * b))
    elif st == "float":
        dy = -16 * math.sin(t * 2.4); rot = 2 * math.sin(t * 1.6)
    else:  # sway
        rot = 2.5 * math.sin(t * 2.0); dy = -6 * abs(math.sin(math.pi * b))
    e = ease_back(local / 0.32)                                  # pop + whip-in on every cut
    sc = 0.7 + 0.3 * e; dx += (1 - min(1, local / 0.32)) * (160 if idx % 2 else -160)
    gw, gh = max(1, int(g.width * sx * sc)), max(1, int(g.height * sy * sc))
    im = g.resize((gw, gh), Image.BILINEAR)
    if abs(rot) > 0.2: im = im.rotate(rot, expand=True, resample=Image.BICUBIC)
    x = W / 2 - im.width / 2 + dx; y = H - 90 - im.height + dy + (gh - g.height * sy * sc) * 0
    fr.alpha_composite(im, (int(x), int(y)))
