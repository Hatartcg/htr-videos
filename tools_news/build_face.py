#!/usr/bin/env python3
"""Full-frame news builder (ep46+): every cut changes the whole frame.
Shots: face (stream face cam over blurred fill), hands (full-bleed table cam), img (card over blurred fill),
cover (crop box of a still, full bleed). Smoothstep push-in per shot (3-8%), gentle bob, PIL raqm captions.
Usage: python3 tools_news/build_face.py tools_news/epNN/episode.json out.mp4
Audio (mix.wav) is made by the episode's music.py first. Renders with nice from the caller."""
import json, sys, subprocess, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
FONTS = "/home/claude/fonts"
F = {"lalezar": f"{FONTS}/font_lalezar.ttf", "anton": f"{FONTS}/font_anton.ttf",
     "readex": f"{FONTS}/font_readex.ttf", "readexb": f"{FONTS}/font_readex_b.ttf"}
ep = json.load(open(sys.argv[1])); OUT = sys.argv[2]
ROOT = os.path.dirname(os.path.abspath(__file__)) + "/.."
P = lambda p: p if p.startswith("/") else os.path.join(ROOT, p)
pal = {k: tuple(int(v[i:i + 2], 16) for i in (1, 3, 5)) for k, v in ep["pal"].items()}

def font(name, size): return ImageFont.truetype(F[name], size, layout_engine=ImageFont.Layout.RAQM)

def ffraw(args, n):
    p = subprocess.run(["ffmpeg", "-v", "error"] + args + ["-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       stdout=subprocess.PIPE, check=True)
    a = np.frombuffer(p.stdout, np.uint8)
    k = a.size // (W * H * 3)
    fr = a[:k * W * H * 3].reshape(k, H, W, 3)
    if k < n: fr = np.concatenate([fr, np.repeat(fr[-1:], n - k, 0)])
    return fr

def tint(img, col, amt):
    return Image.blend(img, Image.new("RGB", img.size, col), amt)

def blur_fill(im):
    s = max(W / im.width, H / im.height)
    b = im.resize((int(im.width * s) + 2, int(im.height * s) + 2), Image.BILINEAR)
    b = b.crop(((b.width - W) // 2, (b.height - H) // 2, (b.width - W) // 2 + W, (b.height - H) // 2 + H))
    b = b.filter(ImageFilter.GaussianBlur(38))
    return tint(b, pal["bg"], 0.55)

def shot_frames(sh, n):
    k = sh["kind"]; src = P(sh["src"])
    if k == "face":
        fc = sh.get("fcrop", [0, 0, 720, 460]); x, y, w, h = fc
        fh = int(W * h / w)
        top = sh.get("y", 300)
        flt = (f"[0:v]fps={FPS},crop={w}:{h}:{x}:{y},split[a][b];"
               f"[a]scale=-2:{H},crop={W}:{H},boxblur=28:2,eq=brightness=-0.22:saturation=0.55[bg];"
               f"[b]scale={W}:{fh}:flags=lanczos,unsharp=5:5:0.7[fg];[bg][fg]overlay=0:{top}")
        fr = ffraw(["-ss", str(sh["ss"]), "-i", src, "-filter_complex", flt], n)
        # accent frame lines around the face window
        fr = fr.copy(); c = np.array(pal["acc"], np.uint8)
        fr[:, top - 8:top - 2, 60:W - 60] = c; fr[:, top + fh + 2:top + fh + 8, 60:W - 60] = c
        return fr
    if k == "hands":
        cx = sh.get("x", 146); cw = sh.get("w", 427); y0 = sh.get("y0", 520); ch = int(cw * 16 / 9)
        ch = min(ch, 1280 - y0); cw = int(ch * 9 / 16)
        flt = f"fps={FPS},crop={cw}:{ch}:{cx}:{y0},scale={W}:{H}:flags=lanczos,unsharp=5:5:0.8,eq=saturation=1.12:contrast=1.04"
        return ffraw(["-ss", str(sh["ss"]), "-i", src, "-vf", flt], n)
    im0 = Image.open(src)
    if im0.mode in ("RGBA", "LA", "P"):
        im0 = im0.convert("RGBA"); bb = im0.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()
        if bb: im0 = im0.crop(bb)
        flat = Image.new("RGB", im0.size, pal["bg"]); flat.paste(im0, (0, 0), im0); im = flat
    else: im = im0.convert("RGB")
    if k == "cover":
        x0, y0, x1, y1 = sh.get("crop", [0, 0, im.width, im.height])
        bw, bh = x1 - x0, y1 - y0
        if bw / bh > W / H:  # too wide: grow height to 9:16
            nh = bw * H / W; cym = (y0 + y1) / 2; y0, y1 = cym - nh / 2, cym + nh / 2
        else:  # too tall: grow width
            nw = bh * W / H; cxm = (x0 + x1) / 2; x0, x1 = cxm - nw / 2, cxm + nw / 2
        if x1 - x0 > im.width or y1 - y0 > im.height:  # shrink to fit image
            k = min(im.width / (x1 - x0), im.height / (y1 - y0)); cxm, cym = (x0 + x1) / 2, (y0 + y1) / 2
            x0, x1 = cxm - (x1 - x0) * k / 2, cxm + (x1 - x0) * k / 2; y0, y1 = cym - (y1 - y0) * k / 2, cym + (y1 - y0) * k / 2
        dx = max(0, -x0) - max(0, x1 - im.width); dy = max(0, -y0) - max(0, y1 - im.height)
        x0, x1, y0, y1 = x0 + dx, x1 + dx, y0 + dy, y1 + dy
        base = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x1, y1))
        if sh.get("tint"): base = tint(base, pal["bg"], sh["tint"])
    else:  # img: contained card over blurred fill
        base = blur_fill(im) if sh.get("fill", "blur") == "blur" else Image.new("RGB", (W, H), pal["bg"])
        bx, by = sh.get("box", [880, 1240]); cy = sh.get("cy", 820)
        s = min(bx / im.width, by / im.height); fg = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        px, py = (W - fg.width) // 2, cy - fg.height // 2
        sh_ = Image.new("L", (fg.width + 80, fg.height + 80), 0)
        ImageDraw.Draw(sh_).rectangle([40, 40, fg.width + 40, fg.height + 40], fill=170)
        sh_ = sh_.filter(ImageFilter.GaussianBlur(22))
        base.paste(Image.new("RGB", sh_.size, (0, 0, 0)), (px - 40 + 14, py - 40 + 22), sh_)
        if im0.mode == "RGBA": fgm = im0.resize(fg.size, Image.LANCZOS); base.paste(fgm, (px, py), fgm)
        else: base.paste(fg, (px, py))
    return np.repeat(np.asarray(base)[None], 1, 0)  # static, zoom gives motion

def smooth(u): u = min(max(u, 0), 1); return u * u * (3 - 2 * u)

# ---------- text layers ----------
def text_img(txt, fnt, size, fill, stroke=0, sfill=(0, 0, 0), rtl=True, pad=0, box=None):
    f = font(fnt, size)
    kw = {"direction": "rtl"} if rtl else {}
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    l, t, r, b = d0.textbbox((0, 0), txt, font=f, stroke_width=stroke, **kw)
    im = Image.new("RGBA", (r - l + 2 * pad, b - t + 2 * pad), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if box: d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=min(34, im.height // 2), fill=box)
    d.text((pad - l, pad - t), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sfill, **kw)
    return im

def is_ar(s): return any("؀" <= c <= "ۿ" for c in s)

words = json.load(open(P(ep["words"])))
for a, b in ep.get("merge", []):  # merge spoken tokens into one on-screen token
    seq = [x.strip("،.!؟?…:") for x in a.split()]
    i = 0
    while i <= len(words) - len(seq):
        if [w["word"].strip("،.!؟?…:") for w in words[i:i + len(seq)]] == seq:
            words[i:i + len(seq)] = [{"word": b, "start": words[i]["start"], "end": words[i + len(seq) - 1]["end"]}]
        i += 1
chunks, cur = [], []
for w in words:
    cur.append(w); txt = " ".join(x["word"] for x in cur)
    if len(cur) >= 3 or len(txt) >= 15 or w["word"][-1:] in "،.!؟?…:" or w["word"] in ep.get("breaks", []):
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
caps = []
def fitw(im, mw=W - 200):
    return im if im.width <= mw else im.resize((mw, int(im.height * mw / im.width)), Image.LANCZOS)
for i, c in enumerate(chunks):
    t0 = c[0]["start"] - 0.04; t1 = chunks[i + 1][0]["start"] - 0.04 if i + 1 < len(chunks) else c[-1]["end"] + 0.6
    txt = " ".join(x["word"] for x in c).replace("…", "").rstrip("،.:")
    caps.append((t0, t1, fitw(text_img(txt, ep.get("cap_font", "lalezar"), ep.get("cap_size", 92), (255, 255, 255), 7,
                                   pal["bg"], rtl=is_ar(txt), pad=34, box=pal["bg"] + (205,) if ep.get("cap_box", True) else None))))
tags = []
for tg in ep.get("tags", []):
    col = pal.get(tg.get("color", "acc"), (255, 255, 255))
    im = text_img(tg["text"], tg.get("font", "anton"), tg.get("size", 110), col, tg.get("stroke", 6), (0, 0, 0),
                  rtl=is_ar(tg["text"]), pad=tg.get("pad", 26), box=tuple(pal[tg["box"]]) + (225,) if tg.get("box") else None)
    if im.width > W - 180: im = im.resize((W - 180, int(im.height * (W - 180) / im.width)), Image.LANCZOS)
    tags.append((tg["t0"], tg["t1"], im, tg.get("y", 1180)))
brand = text_img(ep.get("brand", "HTR  NEWS"), "anton", 46, (255, 255, 255), 0, pad=18, rtl=False, box=pal["acc2"] + (235,))

dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", P(ep["mix"])],
                           capture_output=True, text=True).stdout)
NF = int(math.ceil(dur * FPS))
shots = ep["shots"]
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-i", P(ep["mix"]), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium",
                        "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-ac", "1", "-shortest",
                        "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
fi = 0
for si, sh in enumerate(shots):
    t0 = sh["t0"]; t1 = shots[si + 1]["t0"] if si + 1 < len(shots) else dur + 0.1
    f0, f1 = int(round(t0 * FPS)), min(NF, int(round(t1 * FPS)))
    n = f1 - f0
    if n <= 0: continue
    fr = shot_frames(sh, n)
    z = sh.get("zoom", 0.05); ox, oy = sh.get("focus", [0.5, 0.5])
    for j in range(n):
        t = (f0 + j) / FPS
        src = Image.fromarray(fr[min(j, len(fr) - 1)])
        s = 1 + z * smooth(j / max(1, n - 1))
        bw, bh = W / s, H / s
        bob = 3.0 * math.sin(2 * math.pi * t / 2.4)
        x0 = (W - bw) * ox; y0 = min(max((H - bh) * oy + bob, 0), H - bh)
        im = src.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + bw, y0 + bh)).convert("RGBA")
        for a, b, ti, y in tags:
            if a <= t < b:
                k = smooth((t - a) / 0.18)
                im.alpha_composite(ti, ((W - ti.width) // 2, int(y + (1 - k) * 40)))
        for a, b, ci in caps:
            if a <= t < b:
                k = smooth((t - a) / 0.10); cc = ci
                if k < 1: cc = ci.resize((max(1, int(ci.width * (0.9 + 0.1 * k))), max(1, int(ci.height * (0.9 + 0.1 * k)))), Image.BILINEAR)
                im.alpha_composite(cc, ((W - cc.width) // 2, ep.get("cap_y", 1470) - cc.height // 2))
                break
        im.alpha_composite(brand, (96, 1676))
        d = ImageDraw.Draw(im)
        fb = ep.get("frame", 18)  # side frame: keeps footage/card text off the very edge
        if fb:
            d.rectangle([0, 0, fb - 1, H], fill=pal["bg"] + (255,)); d.rectangle([W - fb, 0, W, H], fill=pal["bg"] + (255,))
            d.rectangle([fb, 0, fb + 2, H], fill=pal["acc"] + (255,)); d.rectangle([W - fb - 3, 0, W - fb - 1, H], fill=pal["acc"] + (255,))
        d.rounded_rectangle([96, 1782, 984, 1792], radius=5, fill=(255, 255, 255, 70))
        d.rounded_rectangle([96, 1782, 96 + int(888 * t / dur), 1792], radius=5, fill=pal["acc"] + (255,))
        enc.stdin.write(im.convert("RGB").tobytes()); fi += 1
    print(f"shot {si} {sh['kind']} {t0:.2f}-{t1:.2f} done", flush=True)
while fi < NF:
    enc.stdin.write(im.convert("RGB").tobytes()); fi += 1
enc.stdin.close(); enc.wait(); print("wrote", OUT, dur)
