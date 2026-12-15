#!/usr/bin/env python3
# HTR news builder "n49 look" (ep49-51): real stream face cam + card layouts, brand fonts via raqm,
# smoothstep push-in (<=5%), gentle bob, word-by-word captions. Usage:
#   python3 nbuild.py spec.json out.mp4 [t0 t1]      (render)
#   python3 nbuild.py spec.json --stills sheet.jpg t1 t2 ...
import json, sys, math, subprocess, os
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, int(os.environ.get('FPS', 30))
FD = os.environ.get('FONTS', '/home/claude/fonts')
RQ = ImageFont.Layout.RAQM
def F(name, size): return ImageFont.truetype(f'{FD}/{name}', size, layout_engine=RQ)
LAL = lambda s: F('font_lalezar.ttf', s)
ANT = lambda s: F('font_anton.ttf', s)
RXB = lambda s: F('font_readex_b.ttf', s)

spec = json.load(open(sys.argv[1]))
BASE = os.path.dirname(os.path.abspath(sys.argv[1]))
P = lambda p: p if os.path.isabs(p) else os.path.join(BASE, p)
PAL = {k: tuple(v) for k, v in spec['palette'].items()}
T = spec['total']

def ss(x):  # smoothstep
    x = min(1, max(0, x)); return x * x * (3 - 2 * x)

def is_latin(s): return any('a' <= c.lower() <= 'z' or c.isdigit() for c in s) and not any('؀' <= c <= 'ۿ' for c in s)

def font_for(word, size, kind='rx'):
    if is_latin(word): return ANT(int(size * 1.02))
    return LAL(size) if kind == 'lal' else RXB(size)

def text_img(s, size, color, kind='lal', stroke=0, sc=(0, 0, 0), maxw=940):
    # one line, mixed scripts handled by raqm per run; shrink to fit maxw
    while True:
        f = ANT(size) if is_latin(s) else (LAL(size) if kind == 'lal' else RXB(size))
        bb = f.getbbox(s, direction=None if is_latin(s) else 'rtl', stroke_width=stroke)
        w = bb[2] - bb[0]
        if w <= maxw or size < 30: break
        size = int(size * 0.92)
    im = Image.new('RGBA', (w + 20 + 2 * stroke, bb[3] - bb[1] + 20 + 2 * stroke), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((10 + stroke - bb[0], 10 + stroke - bb[1]), s, font=f, fill=color,
           direction=None if is_latin(s) else 'rtl', stroke_width=stroke, stroke_fill=sc)
    return im

def grad(c1, c2, w=W, h=H):
    y = np.linspace(0, 1, h)[:, None, None]
    a = np.array(c1)[None, None, :] * (1 - y) + np.array(c2)[None, None, :] * y
    return np.repeat(a, w, axis=1).astype(np.uint8)

def rounded(im, r):
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], r, fill=255)
    im = im.convert('RGBA'); im.putalpha(m); return im

def shadow(size, r, blur=28, alpha=150):
    pad = blur * 2
    s = Image.new('RGBA', (size[0] + 2 * pad, size[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle([pad, pad, pad + size[0], pad + size[1]], r, fill=(0, 0, 0, alpha))
    return s.filter(ImageFilter.GaussianBlur(blur)), pad

# ---------- face clip reader (pre-cropped mp4, 1080 wide) ----------
class Face:
    def __init__(self, path):
        self.path = path
        pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
        self.w, self.h = int(pr[0]), int(pr[1]); self.p = None; self.i = -1; self.cur = None
    def start(self, t0):
        self.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', f'{t0:.3f}', '-i', self.path, '-r', str(FPS), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    def next(self):
        b = self.p.stdout.read(self.w * self.h * 3)
        if len(b) == self.w * self.h * 3: self.cur = np.frombuffer(b, np.uint8).reshape(self.h, self.w, 3)
        return self.cur

# ---------- per-segment static layers ----------
SEGS = spec['segs']
cache = {}
def seg_layers(i):
    if i in cache: return cache[i]
    sg = SEGS[i]; L = {}
    acc = PAL['accent']
    if sg['layout'] == 'card':
        img = Image.open(P(sg['img'])).convert('RGB')
        bg = img.resize((W, int(W * img.height / img.width)) if img.width / img.height < W / H else (int(H * img.width / img.height), H))
        bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H)).filter(ImageFilter.GaussianBlur(40))
        g = Image.fromarray(grad(PAL['bg1'], PAL['bg2']))
        L['bg'] = np.array(Image.blend(bg, g, 0.62))
        bw, bh = sg.get('box', [900, 940])
        sc = min(bw / img.width, bh / img.height)
        card = img.resize((int(img.width * sc), int(img.height * sc)), Image.LANCZOS)
        L['card'] = rounded(card, 26)
        L['shadow'] = shadow(card.size, 26)
    else:
        L['bg'] = grad(PAL['bg2'], PAL['bg1'])
    if sg.get('head'):
        L['head'] = text_img(sg['head'], sg.get('hsize', 120), PAL.get('head', (255, 255, 255)), sg.get('hfont', 'lal'), stroke=6, sc=PAL.get('hstroke', PAL['bg2']), maxw=940)
    if sg.get('chip'):
        ci = text_img(sg['chip'], 46, (255, 255, 255), 'rx', maxw=700)
        chip = Image.new('RGBA', (ci.width + 40, ci.height + 10), acc + (255,))
        chip = rounded(chip, 22); chip.alpha_composite(ci, (20, 5)); L['chip'] = chip
    if sg.get('sub'):
        L['sub'] = text_img(sg['sub'], sg.get('ssize', 62), PAL.get('sub', PAL['accent2']), 'rx', stroke=4, sc=PAL.get('sstroke', (0, 0, 0)), maxw=900)
    cache[i] = L
    return L

# ---------- captions ----------
WORDS = spec.get('words', [])
def chunks(words):
    out, cur = [], []
    for w in words:
        cur.append(w)
        end = any(p in w['w'] for p in '.!?؟،,:…') or len(cur) >= 4
        if end: out.append(cur); cur = []
    if cur: out.append(cur)
    return out
CH = chunks(WORDS)
capcache = {}
def caption(t):
    for ci, c in enumerate(CH):
        nxt = CH[ci + 1][0]['s'] if ci + 1 < len(CH) else c[-1]['e'] + 0.4
        if c[0]['s'] - 0.05 <= t < min(nxt, c[-1]['e'] + 0.6):
            cur = max([k for k, w in enumerate(c) if w['s'] - 0.05 <= t] or [0])
            key = (ci, cur)
            if key in capcache: return capcache[key]
            # merge runs of consecutive Latin words so they keep left-to-right order inside RTL captions
            groups = []
            for k, w in enumerate(c):
                tx = w['w'].strip('.,،!؟?:…"')
                lat = is_latin(tx)
                if groups and lat and groups[-1]['lat']:
                    groups[-1]['t'] += ' ' + tx; groups[-1]['ks'].append(k)
                else:
                    groups.append({'t': tx, 'lat': lat, 'ks': [k]})
            size = 66; gap = 14
            while True:
                parts = [text_img(g['t'], size, PAL['accent2'] if cur in g['ks'] else (255, 255, 255), 'rx', stroke=5, sc=(10, 10, 20), maxw=2000) for g in groups]
                tw = sum(p.width for p in parts) + gap * (len(parts) - 1)
                if tw <= 940 or size <= 40: break
                size -= 6
            hh = max(p.height for p in parts)
            im = Image.new('RGBA', (tw + 50, hh + 24), (0, 0, 0, 0))
            ImageDraw.Draw(im).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 24, fill=(8, 8, 18, 150))
            x = im.width - 25  # right-to-left word order
            for k, p in enumerate(parts):
                x -= p.width; im.alpha_composite(p, (x, 12 + (hh - p.height) // 2)); x -= gap
            capcache[key] = im; return im
    return None

# ---------- brand tag ----------
TAG = text_img('HTR', 58, (255, 255, 255), stroke=0)
tagbox = Image.new('RGBA', (TAG.width + 30, TAG.height + 6), PAL['accent'] + (235,)); tagbox = rounded(tagbox, 16); tagbox.alpha_composite(TAG, (15, 3))
DATE = text_img(spec.get('date_label', ''), 40, (255, 255, 255), 'rx') if spec.get('date_label') else None

FACE_TOP_H = 1240
FLIP = spec.get('flip', False)
def frame(t, face_rgb):
    i = max(k for k, s in enumerate(SEGS) if s['s'] <= t + 1e-6)
    sg = SEGS[i]; L = seg_layers(i)
    u = (t - sg['s']) / max(0.01, sg['e'] - sg['s'])
    z = 1 + spec.get('smooth_zoom', 0.05) * ss(u)
    bob = 7 * math.sin(2 * math.pi * t / 2.4)
    if sg['layout'] == 'face':
        fr = L['bg'].copy()
        fh, fw = face_rgb.shape[:2]
        # fill 1080 x FACE_TOP_H from face clip with push-in
        sc = max(W / fw, FACE_TOP_H / fh) * z
        rs = cv2.resize(face_rgb, (int(fw * sc), int(fh * sc)), interpolation=cv2.INTER_LINEAR)
        cy = sg.get('fcy', 0.45)
        x0 = (rs.shape[1] - W) // 2; y0 = int(min(max(0, rs.shape[0] * cy - FACE_TOP_H / 2), rs.shape[0] - FACE_TOP_H))
        ramp = np.linspace(0, 1, 160)[:, None, None]
        if not FLIP:
            fr[:FACE_TOP_H] = rs[y0:y0 + FACE_TOP_H, x0:x0 + W]
            fr[FACE_TOP_H - 160:FACE_TOP_H] = (fr[FACE_TOP_H - 160:FACE_TOP_H] * (1 - ramp) + np.array(PAL['bg2'])[None, None, :] * ramp).astype(np.uint8)
            ty0 = 1150
        else:
            fr[H - FACE_TOP_H:] = rs[y0:y0 + FACE_TOP_H, x0:x0 + W]
            r2 = ramp[::-1]
            fr[H - FACE_TOP_H:H - FACE_TOP_H + 160] = (fr[H - FACE_TOP_H:H - FACE_TOP_H + 160] * (1 - r2) + np.array(PAL['bg1'])[None, None, :] * r2).astype(np.uint8)
            ty0 = 300
        sf = int(spec.get('side_fade', 0))
        if sf:  # fade the face band's left/right edges into the palette colour (framed look)
            band = slice(0, FACE_TOP_H) if not FLIP else slice(H - FACE_TOP_H, H)
            rr = np.linspace(1, 0, sf)[None, :, None] ** 1.5; col = np.array(PAL['bg2'])[None, None, :]
            fr[band, :sf] = (fr[band, :sf] * (1 - rr) + col * rr).astype(np.uint8)
            fr[band, W - sf:] = (fr[band, W - sf:] * (1 - rr[:, ::-1]) + col * rr[:, ::-1]).astype(np.uint8)
        im = Image.fromarray(fr).convert('RGBA')
        if 'head' in L:
            h = L['head']; im.alpha_composite(h, ((W - h.width) // 2, int(ty0 + bob * 0.4)))
        if 'sub' in L:
            s = L['sub']; hy = ty0 + (L['head'].height if 'head' in L else 0) + 8
            im.alpha_composite(s, ((W - s.width) // 2, max(ty0 + 180, hy)))
    else:
        bg = L['bg']
        if z > 1.0:
            sc = 1 + (z - 1) * 0.6
            rs = cv2.resize(bg, (int(W * sc), int(H * sc))); x0 = (rs.shape[1] - W) // 2; y0 = (rs.shape[0] - H) // 2
            bg = rs[y0:y0 + H, x0:x0 + W]
        im = Image.fromarray(bg).convert('RGBA')
        card = L['card']; cz = spec.get('card_zoom', 0.05); cs = 1.01 - cz + cz * ss(u)
        cw, chh = int(card.width * cs), int(card.height * cs)
        c2 = card.resize((cw, chh), Image.BILINEAR)
        cx = (W - cw) // 2; cyy = int(sg.get('cy', 1010 if FLIP else 710) - chh / 2 + bob)
        if FLIP: cyy = min(cyy, 1640 - chh - (L['head'].height + 30 if 'head' in L else 0))
        shd, pad = L['shadow']; im.alpha_composite(shd.resize((cw + 2 * pad, chh + 2 * pad)), (cx - pad, cyy - pad + 14))
        im.alpha_composite(c2, (cx, cyy))
        if 'head' in L:
            h = L['head']; im.alpha_composite(h, ((W - h.width) // 2, int(cyy + chh + 24)))
        if 'sub' in L:
            s = L['sub']; im.alpha_composite(s, ((W - s.width) // 2, int(cyy + chh + 24 + (L['head'].height if 'head' in L else 0) + 6)))
        # face PIP (real footage throughout)
        if face_rgb is not None and sg.get('pip', True):
            fh, fw = face_rgb.shape[:2]; pw, ph = 250, 280
            sc = max(pw / fw, ph / fh) * 1.25
            rs = cv2.resize(face_rgb, (int(fw * sc), int(fh * sc)))
            x0 = (rs.shape[1] - pw) // 2; y0 = int(min(max(0, rs.shape[0] * sg.get('fcy', 0.45) - ph / 2), rs.shape[0] - ph))
            pip = rounded(Image.fromarray(rs[y0:y0 + ph, x0:x0 + pw]), 30)
            px, py = (90, 1330) if sg.get('pipside', 'l') == 'l' else (W - 90 - pw, 1330)
            if FLIP: py = 250
            ring = Image.new('RGBA', (pw + 12, ph + 12), PAL['accent'] + (255,)); ring = rounded(ring, 34)
            im.alpha_composite(ring, (px - 6, py - 6)); im.alpha_composite(pip, (px, py))
    if 'chip' in L:
        c = L['chip']; im.alpha_composite(c, (W - 90 - c.width, 150))
    im.alpha_composite(tagbox, (90, 150))
    cap = caption(t)
    if cap is not None:
        cy = 1800 - cap.height if sg['layout'] == 'face' else 1800 - cap.height
        im.alpha_composite(cap, ((W - cap.width) // 2, cy))
    return np.array(im.convert('RGB'))

def render(out, t0=0, t1=None):
    t1 = T if t1 is None else t1
    face = Face(P(spec['face'])); face.start(spec.get('face_t0', 0) + t0)
    n = int(round((t1 - t0) * FPS))
    args = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-']
    if t0 == 0 and spec.get('mix'):
        args += ['-i', P(spec['mix']), '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '192k', '-ac', '1', '-shortest']
    args += ['-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-threads', '2', out]
    p = subprocess.Popen(args, stdin=subprocess.PIPE)
    for k in range(n):
        t = t0 + k / FPS
        f = face.next()
        p.stdin.write(frame(t, f).tobytes())
    p.stdin.close(); p.wait(); face.p.kill()

if __name__ == '__main__':
    if sys.argv[2] == '--stills':
        out = sys.argv[3]; ts = [float(x) for x in sys.argv[4:]]
        ims = []
        for t in ts:
            face = Face(P(spec['face'])); face.start(spec.get('face_t0', 0) + t); f = face.next(); face.p.kill()
            ims.append(Image.fromarray(frame(t, f)).resize((360, 640)))
        sheet = Image.new('RGB', (360 * len(ims), 640))
        for k, im in enumerate(ims): sheet.paste(im, (360 * k, 0))
        sheet.save(out, quality=88)
    else:
        a = sys.argv[3:]
        render(sys.argv[2], float(a[0]) if a else 0, float(a[1]) if len(a) > 1 else None)
