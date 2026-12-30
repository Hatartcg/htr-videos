#!/usr/bin/env python3
"""STOP challenge «وقّف الفيديو على الـ ex» — VHS/glitch template on Hadi's real stream (cm1223d = 2026-05-19 21-20-46.mp4).
Stream audio muted (music under it). content-maker 30 Dec 2026 for Tue 5 Jan 2027 20:30.
usage (from repo root): render.py out.mp4 [--en]"""
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]; EN = "--en" in sys.argv
W, H, FPS = 1080, 1920, 30
B = os.path.dirname(os.path.abspath(__file__)); SEG = os.path.join(B, "seg2"); os.makedirs(SEG, exist_ok=True)
LZ = "fetch/font_lalezar.ttf"
AR, AR_M, AR_S, NUM = (ImageFont.truetype(LZ, s) for s in (96, 70, 56, 430))
LAT, LAT_B = ImageFont.truetype("fetch/font_anton.ttf", 40), ImageFont.truetype("fetch/font_anton.ttf", 46)
LOGO = Image.open("brand/brand_htr_logo_sig.png").convert("RGBA").resize((240, 90))
MAG, CYA, INK, WHT = (255, 46, 136), (46, 230, 255), (11, 11, 20), (245, 245, 250)
rng = np.random.default_rng(7)

def clip(name, src, t0, t1, sp):
    p = os.path.join(SEG, name + ".mp4")
    if not os.path.exists(p):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(t1 - t0), "-i", f"fetch/sw/{src}.mp4",
                        "-vf", f"setpts=PTS/{sp},fps={FPS}", "-an", "-c:v", "libx264", "-crf", "12", p], check=True)
    cap = cv2.VideoCapture(p); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    want = int(round((t1 - t0) / sp * FPS))
    while len(fr) < want: fr.append(fr[-1])
    return fr[:want]

def split(src):
    """whole stream frame x1.5: face top, table bottom; the old @HATAR_ANIME band (y 466-528 -> 699-792) is under our OSD bar."""
    return cv2.resize(src, (W, H), interpolation=cv2.INTER_CUBIC)

def close(src, zoom=1.0, cx=0.5, cy=0.5, spot=None):
    t = src[528:1280]
    if zoom > 1.0:
        h, w = t.shape[:2]; M = cv2.getRotationMatrix2D((cx * w, cy * h), 0, zoom)
        t = cv2.warpAffine(t, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    big = cv2.GaussianBlur(cv2.resize(t, (W, H)), (0, 0), 22); big = (big * 0.45).astype(np.uint8)
    fg = cv2.resize(t, (1080, 1128), interpolation=cv2.INTER_CUBIC)
    if spot is not None:
        yy, xx = np.mgrid[0:1128, 0:1080]; r = np.hypot(xx - spot[0], yy - spot[1])
        fg = (fg * np.clip(1.2 - r / spot[2], 0.4, 1.0)[..., None]).astype(np.uint8)
    big[400:1528] = fg; big[396:400] = MAG; big[1528:1532] = CYA
    return big

def vhs(img, t, amt=0.0):
    o = img
    if amt > 0:
        o = img.copy(); s = int(18 * amt)
        o[..., 0] = np.roll(img[..., 0], s, 1); o[..., 2] = np.roll(img[..., 2], -s, 1)
        for _ in range(int(14 * amt)):
            y = rng.integers(0, H - 40); hh = rng.integers(6, 40); o[y:y + hh] = np.roll(o[y:y + hh], rng.integers(-80, 80), 1)
    o = o.astype(np.int16)
    if t < 3.0 and amt == 0:  # calm, readable hook: no tracking band, no grain
        return np.clip(o, 0, 255).astype(np.uint8)
    yb = int((t * 520) % (H + 200)) - 100  # rolling tracking band
    o[max(0, yb):max(0, yb + 46)] += 22
    o[::3] -= 10
    o += rng.integers(-6, 7, o.shape[:2], dtype=np.int16)[..., None]
    if amt > 0: o += rng.integers(0, int(80 * amt) + 1, o.shape[:2], dtype=np.int16)[..., None]
    return np.clip(o, 0, 255).astype(np.uint8)

def txt(d, s, y, font, fill=WHT, sw=8, x=None):
    kw = dict(font=font)
    if font.path.endswith("lalezar.ttf"): kw.update(direction="rtl", language="ar")
    bb = d.textbbox((0, 0), s, stroke_width=sw, **kw)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0] if x is None else x, y), s, fill=fill, stroke_width=sw, stroke_fill=INK, **kw)

def osd(img, t, mode, layout, top=None, sub=None, en=None):
    im = Image.fromarray(img); d = ImageDraw.Draw(im)
    if layout == "split":  # covers the old ticker band completely
        d.rectangle((0, 676, W, 816), fill=INK); d.rectangle((0, 676, W, 684), fill=MAG); d.rectangle((0, 808, W, 816), fill=CYA)
        if int(t * 2) % 2 == 0: d.ellipse((70, 728, 100, 758), fill=MAG)
        d.text((118, 716), "REC  STOP CHALLENGE", font=LAT_B, fill=WHT)
        d.text((680, 716), "%s %05.2f" % (mode, t), font=LAT_B, fill=CYA)
    else:
        if int(t * 2) % 2 == 0: d.ellipse((760, 72, 786, 98), fill=MAG)
        d.text((800, 62), mode, font=LAT, fill=WHT)
    d.rectangle((0, 0, W - 1, H - 1), outline=INK, width=26)
    d.rectangle((60, 1745, W - 60, 1775), fill=INK, outline=WHT, width=3)  # tape counter: how far into the challenge
    d.rectangle((64, 1749, 64 + int((W - 128) * min(1, t / 25.3)), 1771), fill=MAG)  # TV bezel keeps footage off the frame edge
    im.paste(LOGO, (60, 54), LOGO)
    if top: txt(d, top, 232 if layout == "close" else 300, AR_M if len(top) > 16 else AR)
    if sub: txt(d, sub, 1560 if layout == "close" else 1430, AR_S, fill=CYA)
    if EN and en: txt(d, en, 1650 if layout == "close" else 1520, LAT, sw=5)
    return np.array(im)

P = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-i", os.path.join(B, "music.wav"), "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                      "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
T = [0.0]; FIRST = []; LAST = [None]
def emit(a):
    if not FIRST: FIRST.append(a.copy())
    LAST[0] = a; P.stdin.write(np.ascontiguousarray(a).tobytes()); T[0] += 1 / FPS

# A 0-2.2 hook (split, calm, readable)
for i, f in enumerate(clip("a2", "cm1223d_00", 43.0, 44.8, 0.6)):
    fr = split(f)
    if i < 20:  # 0-0.66 s: tape switches on (bars sweep away), then the shot holds still and readable
        k = int(H * (1 - i / 20)); fr = fr.copy(); fr[H - k:] = (fr[H - k:] * 0.25).astype(np.uint8)
        fr[max(0, H - k - 10):H - k + 10] = MAG
    emit(vhs(osd(fr, T[0], "PLAY", "split", top="تحدّي: وقّف الفيديو على الـ ex", sub="من أول محاولة؟" if i >= 12 else None,
                 en="Challenge: pause the video on the ex card"), T[0]))
# B 2.2-4.4 countdown 3-2-1 (close)
fb = clip("b2", "cm1223d_00", 44.8, 51.4, 3.0)
for i, f in enumerate(fb):
    k = 3 - int(i / len(fb) * 3); im = Image.fromarray(close(f)); d = ImageDraw.Draw(im)
    txt(d, "٣٢١"[3 - k], 640, NUM, fill=CYA if k % 2 else MAG, sw=14)
    emit(vhs(osd(np.array(im), T[0], "READY", "close", top="جاهز؟ يدك على الشاشة", en="Ready? Finger on the screen"), T[0]))
# C 4.4-7.0 run (split) · D 7.0-10.44 run (close) · E 10.44-11.24 the ex at real speed (split)
for f in clip("c", "cm1223d_00", 55.0, 61.5, 2.5):
    emit(vhs(osd(split(f), T[0], "PLAY x2.5", "split", top="الحين! لا ترمش", en="Now! Don't blink"), T[0]))
for f in clip("d1", "cm1223d_00", 61.5, 66.6, 2.5) + clip("d2", "cm1223d_01", 0.0, 3.5, 2.5):
    emit(vhs(osd(close(f), T[0], "PLAY x2.5", "close", top="وقّف لما يطلع الـ ex", en="Pause on the ex"), T[0]))
fe = clip("e", "cm1223d_01", 3.5, 4.3, 1.0)
for f in fe:
    emit(vhs(osd(split(f), T[0], "PLAY", "split", top="وقّف لما يطلع الـ ex", en="Pause on the ex"), T[0]))
# F tape stop: glitch 0.4 s, then the question over a live, noisy paused frame 1.2 s
stop = split(fe[-1])
for i in range(12):
    emit(vhs(osd(stop, T[0], "STOP", "split"), T[0], 1.0 - i / 24))
dark = (stop * 0.4).astype(np.uint8)
for i in range(36):
    im = Image.fromarray(dark); d = ImageDraw.Draw(im)
    s = 1.0 + 0.08 * min(1, i / 6)
    txt(d, "وقفت عليه؟", 900, ImageFont.truetype(LZ, int(110 * s)))
    if i > 10: txt(d, "ولا فاتك؟", 1060, AR, fill=MAG)
    emit(vhs(osd(np.array(im), T[0], "PAUSE", "split", en="Did you catch it?"), T[0], 0.15))
# G slow replay (close) with a moving spotlight on Lucario ex
fg = clip("g", "cm1223d_01", 3.2, 5.0, 0.6)
for i, f in enumerate(fg):
    a = i / len(fg); z = 1.0 + 0.06 * a
    sp = (560 + 120 * a, 330 + 60 * a, 420 + 40 * np.sin(i / 3))
    emit(vhs(osd(close(f, z, 0.55, 0.32, sp), T[0], "REPLAY", "close", top="بالبطيء: هذا هو Lucario ex",
                 sub="كان قدامك أقل من ثانية", en="Slow replay: there's Lucario ex"), T[0]))
# H/I CTA (his approved voice lines play here, then the whole showroom line)
def cta(frames_, lay, lines, en):
    for i, f in enumerate(frames_):
        base = split(f) if lay == "split" else close(f)
        c = (cv2.GaussianBlur(base, (0, 0), 16) * 0.5).astype(np.uint8)
        im = Image.fromarray(c); d = ImageDraw.Draw(im)
        for (at, s, y, fnt, col) in lines:
            if i >= at * FPS: txt(d, s, y, fnt, fill=col)
        emit(vhs(osd(np.array(im), T[0], "PLAY", "close", en=en), T[0]))
cta(clip("h", "cm1223d_01", 6.6, 10.6, 1.0), "split",
    [(0, "كم محاولة احتجت؟", 600, AR, WHT), (0.2, "اكتب رقمك بالتعليقات", 740, AR_M, CYA),
     (2.0, "حط لايك واحفظه", 880, AR_S, WHT), (2.6, "وتحدّى خويك يوقفه", 960, AR_S, MAG)], "How many tries? Comment your number")
cta(clip("i1", "cm1223d_00", 30.0, 32.16, 1.0), "close",
    [(0, "تابع HTR", 600, AR, WHT), (0, "التحدي الجاي أصعب", 730, AR_M, CYA),
     (0.6, "معرضنا في أبحر الجنوبية", 900, AR_S, WHT)], "Follow HTR for the next one")
cta(clip("i2", "cm1223d_01", 12.0, 14.2, 1.0), "split",
    [(0, "معرضنا في أبحر الجنوبية", 640, AR_M, WHT), (0, "العليا سكوير", 760, AR, CYA),
     (0.3, "htrtcg.com", 900, LAT_B, WHT)], "HTR showroom · Al Olaya Square, Obhur")
# loop tail back into the first frame
endf = LAST[0].copy()
for i in range(10):
    a = i / 9; fr = vhs(((endf * (1 - a)) + FIRST[0] * a).astype(np.uint8), T[0], 1.0 - abs(a - 0.5) * 1.6)
    fr[:26] = INK; fr[-26:] = INK; fr[:, :26] = INK; fr[:, -26:] = INK; emit(fr)
print("dur", round(T[0], 2))
P.stdin.close(); P.wait()
