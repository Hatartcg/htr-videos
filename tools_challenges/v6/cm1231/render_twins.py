#!/usr/bin/env python3
"""TWINS «لقيت الفرق؟» — spot-the-difference puzzle-page template on Hadi's real stream
(cm1222c = 2026-03-16 23-28-25.mp4, segment 150.0-177.0 s). content-maker 31 Dec 2026 for Wed 6 Jan 2027 20:30.
usage (from repo root): render_twins.py SRC.mp4 out.mp4 [--en]   -> prints the timeline for the music."""
import sys, os, subprocess, numpy as np, cv2, json
from PIL import Image, ImageDraw, ImageFont

SRC, OUT = sys.argv[1], sys.argv[2]; EN = "--en" in sys.argv
W, H, FPS = 1080, 1920, 30
B = os.path.dirname(os.path.abspath(__file__)); SEG = os.path.join(B, "seg"); os.makedirs(SEG, exist_ok=True)
LZ = "fetch/font_lalezar.ttf" if os.path.exists("fetch/font_lalezar.ttf") else os.path.join(B, "font_lalezar.ttf")
RX = os.path.join(B, "readex_ar_700.ttf"); RXL = os.path.join(B, "readex_lat_700.ttf")
F = lambda p, s: ImageFont.truetype(p, s)
T_BIG, T_MID, T_SM, STAMP = F(LZ, 104), F(LZ, 78), F(LZ, 60), F(LZ, 150)
BODY, BODY_S = F(RX, 44), F(RX, 36)
LAT, LAT_S = F(RXL, 40), F(RXL, 32)
ANT = F(os.path.join(B, "font_anton.ttf"), 64)
LOGO = Image.open("brand/brand_htr_logo_sig.png").convert("RGBA").resize((230, 86))
INK, PAPER, GRID, LAV, PUR, RED, WHT = (20, 18, 40), (250, 249, 255), (226, 220, 248), (217, 204, 255), (112, 64, 230), (255, 46, 91), (255, 255, 255)

def clip(name, t0, t1, sp):
    p = os.path.join(SEG, name + ".mp4")
    if not os.path.exists(p):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t0), "-t", str(t1 - t0), "-i", SRC,
                        "-vf", f"setpts=PTS/{sp},fps={FPS}", "-an", "-c:v", "libx264", "-crf", "12", p], check=True)
    cap = cv2.VideoCapture(p); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
    want = int(round((t1 - t0) / sp * FPS))
    while len(fr) < want: fr.append(fr[-1])
    return fr[:want]

FACE = lambda s: s[0:466]          # face cam (the old @HATAR_ANIME band 466-528 is never used)
TABLE = lambda s: s[528:1280]

def tx(d, s, y, font, fill=INK, sw=0, sf=WHT, x=None, anchor_center=True):
    kw = dict(font=font)
    if not s.isascii(): kw.update(direction="rtl", language="ar")
    bb = d.textbbox((0, 0), s, stroke_width=sw, **kw); w = bb[2] - bb[0]
    xx = (W - w) / 2 - bb[0] if x is None else x
    d.text((xx, y), s, fill=fill, stroke_width=sw, stroke_fill=sf, **kw)
    return w

def chrome(im, t):
    d = ImageDraw.Draw(im); im.paste(LOGO, (W - 230 - 40, 40), LOGO)
    return d

def split(src, cap_ar=None, cap_en=None, top=None):
    """real stream: face top (1080x699), our caption bar 699-800, table bottom (1080x1120)."""
    o = np.zeros((H, W, 3), np.uint8)
    o[0:699] = cv2.resize(FACE(src), (W, 699), interpolation=cv2.INTER_CUBIC)
    tb = cv2.resize(TABLE(src), (W, 1128), interpolation=cv2.INTER_CUBIC)
    o[800:1920] = tb[8:1128]
    im = Image.fromarray(o); d = ImageDraw.Draw(im)
    d.rectangle((0, 699, W, 800), fill=PAPER); d.rectangle((0, 699, W, 705), fill=PUR); d.rectangle((0, 794, W, 800), fill=PUR)
    if cap_ar: tx(d, cap_ar, 708, T_MID if len(cap_ar) < 22 else T_SM)
    if top:
        tx(d, top, 560, T_MID, fill=WHT, sw=8, sf=INK)
    if EN and cap_en: tx(d, cap_en, 1830, LAT, fill=WHT, sw=5, sf=INK)
    chrome(im, 0)
    return im

def paper():
    im = Image.new("RGB", (W, H), PAPER); d = ImageDraw.Draw(im)
    for x in range(0, W, 54): d.line((x, 0, x, H), fill=GRID, width=2)
    for y in range(0, H, 54): d.line((0, y, W, y), fill=GRID, width=2)
    d.rectangle((0, 0, W, 170), fill=INK)
    d.text((48, 48), "PUZZLE  No.06", font=ANT, fill=LAV)
    im.paste(LOGO, (W - 230 - 40, 42), LOGO)
    return im

def facewin(im, src, label="HADI · LIVE"):
    x0, y0, x1, y1 = FACEBOX; fa = cv2.resize(FACE(src), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
    d = ImageDraw.Draw(im); d.rectangle((x0 - 10, y0 - 10, x1 + 10, y1 + 10), fill=INK)
    im.paste(Image.fromarray(fa), (x0, y0)); d.rectangle((x0, y0, x0 + 250, y0 + 50), fill=PUR)
    d.text((x0 + 14, y0 + 6), label, font=LAT_S, fill=WHT)

PH = [(560, 430, 1030, 1030), (50, 430, 520, 1030)]   # A right / B left (RTL reading), 470x600 each
FACEBOX = (190, 1140, 890, 1600)
def photo_pair(src):
    t = TABLE(src)                         # 720x752, both cards side by side around the middle
    h, w = t.shape[:2]
    L = t[150:520, 95:385]; R = t[120:490, 345:655]
    return L, R

def place(im, arr, box, zoom=1.0, tilt=0):
    x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0
    a = arr
    if zoom != 1.0:
        hh, ww = a.shape[:2]; M = cv2.getRotationMatrix2D((ww / 2, hh / 2), 0, zoom)
        a = cv2.warpAffine(a, M, (ww, hh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    hh, ww = a.shape[:2]; s = max(bw / ww, bh / hh)
    r = cv2.resize(a, (int(ww * s) + 1, int(hh * s) + 1), interpolation=cv2.INTER_CUBIC)
    oy, ox = (r.shape[0] - bh) // 2, (r.shape[1] - bw) // 2
    p = Image.fromarray(r[oy:oy + bh, ox:ox + bw])
    d = ImageDraw.Draw(im); d.rectangle((x0 - 14, y0 - 14, x1 + 14, y1 + 14), fill=WHT, outline=INK, width=4)
    d.rectangle((x0 + 10, y1 + 16, x1 + 22, y1 + 26), fill=GRID)
    im.paste(p, (x0, y0))

def closeup(src, z=1.0, cap=None, cap_en=None, top=None):
    t = TABLE(src)[110:530, 60:680]              # both cards
    big = cv2.GaussianBlur(cv2.resize(TABLE(src), (W, H)), (0, 0), 24); big = (big * 0.5 + np.array(INK) * 0.5).astype(np.uint8)
    if z != 1.0:
        hh, ww = t.shape[:2]; M = cv2.getRotationMatrix2D((ww / 2, hh / 2), 0, z)
        t = cv2.warpAffine(t, M, (ww, hh), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    fw = W - 80; fg = cv2.resize(t, (fw, int(fw * t.shape[0] / t.shape[1])), interpolation=cv2.INTER_CUBIC)
    y0 = 560; big[y0:y0 + fg.shape[0], 40:40 + fw] = fg
    im = Image.fromarray(big); d = ImageDraw.Draw(im)
    d.rectangle((32, y0 - 8, W - 32, y0 + fg.shape[0] + 8), outline=PUR, width=8)
    if top: tx(d, top, 300, T_BIG, fill=WHT, sw=8, sf=INK)
    if cap: tx(d, cap, y0 + fg.shape[0] + 60, T_MID, fill=WHT, sw=8, sf=INK)
    if EN and cap_en: tx(d, cap_en, 1780, LAT, fill=WHT, sw=5, sf=INK)
    chrome(im, 0)
    return im

P = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT + ".v.mp4"],
                     stdin=subprocess.PIPE)
T = [0.0]; FIRST = []; LAST = [None]; EV = []
def emit(im):
    a = np.array(im.convert("RGB") if isinstance(im, Image.Image) else im)
    a[:22] = INK; a[-22:] = INK; a[:, :22] = INK; a[:, -22:] = INK      # bezel: nothing touches the frame edge
    if not FIRST: FIRST.append(a.copy())
    LAST[0] = a; P.stdin.write(np.ascontiguousarray(a).tobytes()); T[0] += 1 / FPS
def ev(k, extra=0.0): EV.append(f"{k}@{T[0] + extra:.2f}")

# A 0-4.16 cold open: his real line «How come this possible… how is possible» over the two identical cards (sync, 1x)
EV.append("clip:%s:166.18:170.40@0.00" % SRC)
fa = clip("a", 166.18, 167.08, 1.0) + clip("a2", 171.0, 174.26, 1.0)   # 0-0.9 synced face, then the steady twin shot (calm 1-3 s)
for i, f in enumerate(fa):
    t = i / FPS
    if t < 0.9:
        emit(split(f, cap_ar="كيف؟! كيف هذا ممكن؟", cap_en="How come?! How is this possible?"))
    else:
        emit(closeup(f, 1.0 + 0.03 * (t - 0.9), top="كيف؟! كيف هذا ممكن؟" if t < 2.6 else "نفس الكرت.. مرتين!",
                     cap="نسختين من نفس الكرت" if t >= 2.6 else None,
                     cap_en="How come?! How is this possible?" if t < 2.6 else "The SAME card… twice!"))

# B 4.16-10.16 puzzle page: find 3 differences, 5-second clock (live photos from the steady twin shot 171-177)
ev("whoosh", -0.25)
fb = clip("b", 171.0, 177.0, 1.0)
for i, f in enumerate(fb):
    t = i / FPS
    if i % FPS == 0 and t >= 1.0: ev("tick")
    if i % FPS == 15 and t >= 1.0: ev("tick")
    if 3.0 <= t < 4.3:   # cut: closer look, clock keeps running
        im = closeup(f, 1.0 + 0.1 * (t - 3.0), cap="ركّز زين.. باقي %d" % max(0, 5 - int(t - 1.0)), cap_en="Look closer…")
        emit(im); continue
    im = paper(); d = ImageDraw.Draw(im)
    tx(d, "لقيت الفرق؟", 196, T_BIG, fill=INK)
    tx(d, "دوّر ٣ فروق بين الكرتين", 330, T_SM, fill=PUR)
    facewin(im, f); d = ImageDraw.Draw(im)
    L, R = photo_pair(f)
    place(im, L, PH[0], 1.0 + 0.04 * t / 6); place(im, R, PH[1], 1.0 + 0.04 * t / 6)
    d.text((PH[0][0] + 10, PH[0][1] + 8), "A", font=ANT, fill=WHT, stroke_width=5, stroke_fill=INK)
    d.text((PH[1][0] + 10, PH[1][1] + 8), "B", font=ANT, fill=WHT, stroke_width=5, stroke_fill=INK)
    # magnifier wanders over the photos after the calm first second
    if t > 1.0:
        ang = (t - 1.0) * 1.3; cx = int(540 + 330 * np.sin(ang)); cy = int(730 + 220 * np.sin(ang * 1.7 + 0.6))
        base = np.asarray(im); r = 120; y0, y1, x0, x1 = max(0, cy - r), min(H, cy + r), max(0, cx - r), min(W, cx + r)
        crop = base[y0 + (y1 - y0) // 4: y1 - (y1 - y0) // 4, x0 + (x1 - x0) // 4: x1 - (x1 - x0) // 4]
        z = Image.fromarray(cv2.resize(crop, (x1 - x0, y1 - y0), interpolation=cv2.INTER_CUBIC))
        m = Image.new("L", z.size, 0); ImageDraw.Draw(m).ellipse((0, 0, z.size[0] - 1, z.size[1] - 1), fill=255)
        im.paste(z, (x0, y0), m); d = ImageDraw.Draw(im)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=INK, width=12)
        d.line((cx + int(r * 0.7), cy + int(r * 0.7), cx + int(r * 1.5), cy + int(r * 1.5)), fill=INK, width=26)
    # clock 5 -> 0 (starts at t=1.0)
    left = max(0, 5 - int(max(0, t - 1.0)))
    d.ellipse((860, 1650, 1010, 1800), fill=INK); d.pieslice((872, 1662, 998, 1788), -90, -90 + 360 * min(1, max(0, t - 1.0) / 5), fill=RED)
    tx(d, str(left), 1673, ANT, fill=WHT, x=912)
    tx(d, "كم فرق لقيت؟", 1675, T_SM, fill=INK, x=90)
    if EN: tx(d, "Spot 3 differences · 5 seconds", 1830, LAT_S, fill=PUR, x=90)
    emit(im)
LASTB = fb[-1]
fc = clip("c", 177.0, 179.2, 1.0)

# C 10.16-12.36 answer: zero differences -> stamp
ev("buzz")
for i, fcur in enumerate(fc):
    t = i / FPS
    if i == 33: ev("chime")
    if t >= 1.3:
        emit(closeup(fcur, 1.0 + 0.07 * (t - 1.3), top="ولا فرق!", cap="نفس الكرت.. طلع له مرتين!",
                     cap_en="No difference: he pulled the same card twice")); continue
    im = paper(); d = ImageDraw.Draw(im)
    tx(d, "الجواب:", 196, T_BIG, fill=INK)
    L, R = photo_pair(fcur); place(im, L, PH[0], 1.04 + 0.03 * t); place(im, R, PH[1], 1.04 + 0.03 * t)
    facewin(im, fcur); d = ImageDraw.Draw(im)
    d.text((PH[0][0] + 10, PH[0][1] + 8), "A", font=ANT, fill=WHT, stroke_width=5, stroke_fill=INK)
    d.text((PH[1][0] + 10, PH[1][1] + 8), "B", font=ANT, fill=WHT, stroke_width=5, stroke_fill=INK)
    tx(d, "عدد الفروق: صفر", 1675, T_SM, fill=RED, x=90)
    if t > 0.35:
        s = max(1.0, 1.6 - (t - 0.35) * 3); f = F(LZ, int(150 * s))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        tx(ld, "ولا فرق!", 640 - int(60 * (s - 1)), f, fill=RED + (235,), sw=10, sf=WHT)
        lay = lay.rotate(-8, center=(540, 730)); im.paste(lay, (0, 0), lay); d = ImageDraw.Draw(im)
        if i == 11: ev("stamp")
    emit(im)

# D 12.36-16.36 how it happened: rewind to the new pack (150.0-160.4 at x2.6), then the hit at real speed
ev("whoosh", -0.1)
for i, f in enumerate(clip("d1", 150.0, 160.4, 2.6)):
    emit(split(f, cap_ar="قبلها بثواني: باك جديد..", cap_en="Seconds before: a fresh pack…"))
# E 16.36-20.86 the second copy lands next to the first + his real «How come guys, how come, tell me» (161.04-165.74)
EV.append("clip:%s:161.00:164.86@%.2f" % (SRC, T[0] + 0.6))
for i, f in enumerate(clip("e", 160.4, 164.9, 1.0)):
    t = i / FPS
    if t < 2.6: emit(split(f, cap_ar="وطلع نفس الكرت اللي معه!", cap_en="…and out comes the card he already had!"))
    else: emit(closeup(f, 1.0 + 0.05 * (t - 2.6), cap="كيف؟! كيف؟", cap_en="How come guys? How come?", top="نسختين!"))

# F CTA in 3 shots of live footage: complete-the-sentence · follow/like/save + «هتر» · whole showroom line
ff = clip("f", 175.0, 185.4, 1.0)
fface = clip("fface", 167.4, 171.0, 1.0)   # lively face for the follow shot (muted)
# his approved CTA takes (0 credits): «كمّل الجملة بالتعليقات» + «وتابعنا ولايك واحفظ الفيديو» from fetch/st1208_ctafinal.mp3
EV.append("clip:fetch/st1208_ctafinal.mp3:0.00:1.69@%.2f" % (T[0] + 0.10))
EV.append("clip:fetch/st1208_ctafinal.mp3:4.55:7.34@%.2f" % (T[0] + 2.45))
EV.append("bank:voice_bank/htr_tagline.mp3@%.2f" % (T[0] + 6.05))
EV.append("clip:audio/ref_htr_word.mp3:0.10:3.03@%.2f" % (T[0] + 6.95))   # the whole sentence, without the stray syllable before it and the next word after it (lesson 18 Nov)
for i, f in enumerate(ff):
    t = i / FPS
    if t < 1.2 or 2.4 <= t < 0:
        u = t / 1.2; im = closeup(f, 1.0 + 0.22 * (u * u * (3 - 2 * u)), top="كمّل الجملة بالتعليقات"); d = ImageDraw.Draw(im)
        d.rounded_rectangle((70, 1330, 1010, 1560), radius=36, fill=WHT, outline=PUR, width=6)
        tx(d, "لو طلع لي نفس الكرت مرتين..", 1380, T_SM, fill=INK)
        if int(t * 2) % 2 == 0: d.rectangle((520, 1500, 560, 1510), fill=PUR)
        if EN: tx(d, "Finish the sentence in the comments", 1640, LAT_S, fill=WHT, sw=4, sf=INK)
    elif t < 2.4:
        im = split(f, cap_ar="كمّل الجملة بالتعليقات", cap_en="Finish the sentence in the comments"); d = ImageDraw.Draw(im)
        d.rounded_rectangle((70, 1560, 1010, 1790), radius=36, fill=WHT, outline=PUR, width=6)
        tx(d, "لو طلع لي نفس الكرت مرتين..", 1610, T_SM, fill=INK)
        if int(t * 2) % 2 == 0: d.rectangle((520, 1730, 560, 1740), fill=PUR)
    elif t < 6.0:
        im = paper(); d = ImageDraw.Draw(im)
        x0, y0, x1, y1 = 90, 260, 990, 842
        fa = cv2.resize(FACE(fface[min(len(fface) - 1, i - int(2.4 * FPS))]), (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA)
        d.rectangle((x0 - 12, y0 - 12, x1 + 12, y1 + 12), fill=INK); im.paste(Image.fromarray(fa), (x0, y0)); d = ImageDraw.Draw(im)
        tx(d, "تابع HTR", 920, T_BIG, fill=PUR)
        tx(d, "حط لايك · واحفظه", 1060, T_MID, fill=INK)
        tx(d, "وأرسله لخويك اللي يقول ما يصير", 1200, T_SM, fill=INK)
        if EN: tx(d, "Follow HTR · like · save · send it to a friend", 1330, LAT_S, fill=PUR)
    else:
        im = closeup(f, 1.0); d = ImageDraw.Draw(im)
        d.rectangle((0, 1290, W, 1720), fill=PAPER)
        tx(d, "معرضنا في أبحر الجنوبية", 1310, T_MID, fill=INK); tx(d, "العليا سكوير", 1420, T_BIG, fill=PUR)
        tx(d, "htrtcg.com", 1580, ANT, fill=INK)
        tx(d, "HTR", 300, F(os.path.join(B, "font_anton.ttf"), 150), fill=WHT)
        if EN: tx(d, "HTR showroom · Al Olaya Square, Obhur", 1770, LAT_S, fill=WHT, sw=4, sf=INK)
    emit(im)
# loop tail: dissolve back into the first frame
endf = LAST[0].copy()
pass  # hard loop: the last frame cuts straight back into the cold open
P.stdin.close(); P.wait()
json.dump({"dur": round(T[0], 2), "events": EV}, open(OUT + ".tl.json", "w"), ensure_ascii=False)
print("dur", round(T[0], 2)); print(" ".join(EV))
