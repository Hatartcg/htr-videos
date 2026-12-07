# Draft song montage: pose stills from song 1 + karaoke lyrics + real English pack photos. CPU only, 0 credits.
import json, re, sys, subprocess, difflib, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 720, 1280, 30
R = "/home/claude/htr-videos/"
POSES = dict(bed=0.5, office=2.5, kneel=38.6, angel=8.5, opening=11.2, wrappers_box=15.3, wallet=16.5,
             sheepish=22.5, hug=25.3, night=27.5, point=29.6, jump=34.5, angry=36.5)
FONT = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf", 50)
HI = (255, 59, 107); ACC = (124, 77, 255)

def pose_img(name, cache={}):
    if name in cache: return cache[name]
    p = f"/tmp/pose_{name}.png"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(POSES[name]),"-i",R+"videos/songs/HTR_girl_ineedapack_EN.mp4","-frames:v","1",p])
    im = Image.open(p).convert("RGB")
    row = im.crop((0, 312, W, 313))
    for y in range(0, 312): im.paste(row, (0, y))          # wipe song-1 caption band
    cache[name] = im; return im

def pack(f, h):
    im = Image.open(R + "fetch/" + f).convert("RGBA")
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    sh = Image.new("RGBA", (im.width + 24, im.height + 24), (0, 0, 0, 0))
    sh.paste((0, 0, 0, 90), (12, 16, 12 + im.width, 16 + im.height), im.split()[3])
    sh = sh.filter(ImageFilter.GaussianBlur(7)); sh.alpha_composite(im, (12, 8)); return sh
import props as PR
import motion as MO
LOGO = Image.open(R + "tools_songs/cut/logo.png").convert("RGBA")
PROPS = PR.build()
PROPS_S = {k: v for k, v in PROPS.items()}
PACKS = [pack("ep20_lcpack.jpg", 230), pack("eb05en_pb1.webp", 230), pack("digimon_bt27_box.png", 230)]
BOX = pack("eb05en_pb2.webp", 150)

def norm(w): return re.sub(r"[^a-z0-9]", "", w.lower())

def line_times(lines, words, dur):
    lw = [(i, norm(w)) for i, l in enumerate(lines) for w in l.split() if norm(w)]
    hw = [norm(w["w"]) for w in words]
    sm = difflib.SequenceMatcher(a=[x[1] for x in lw], b=hw, autojunk=False)
    wt = {}
    for a, b, n in sm.get_matching_blocks():
        for k in range(n): wt[a + k] = words[b + k]
    starts, wordspans = [], []
    for li in range(len(lines)):
        idx = [k for k, x in enumerate(lw) if x[0] == li]
        ts = [wt[k] for k in idx if k in wt]
        starts.append(ts[0]["s"] if ts else None)
        wordspans.append([(wt[k]["s"], wt[k]["e"]) if k in wt else None for k in idx])
    # fill gaps linearly
    for i in range(len(starts)):
        if starts[i] is None:
            prev = max([j for j in range(i) if starts[j] is not None], default=None)
            nxt = min([j for j in range(i + 1, len(starts)) if starts[j] is not None], default=None)
            a = starts[prev] if prev is not None else 0.0; b = starts[nxt] if nxt is not None else dur - 1
            pa = prev if prev is not None else -1; nb = nxt if nxt is not None else len(starts)
            starts[i] = a + (b - a) * (i - pa) / (nb - pa)
    cut = [max(0.0, s - 0.12) for s in starts]; cut[0] = 0.0
    for i in range(1, len(cut)): cut[i] = max(cut[i], cut[i - 1] + 0.6)
    return cut, wordspans

def wrap(words, maxw, d):
    rows, cur = [], []
    for i, w in enumerate(words):
        t = " ".join(x for _, x in cur + [(i, w)])
        if cur and d.textlength(t, font=FONT) > maxw: rows.append(cur); cur = []
        cur.append((i, w))
    if cur: rows.append(cur)
    return rows

def caption(img, text, spans, t):
    d = ImageDraw.Draw(img)
    words = text.split()
    rows = wrap(words, W - 60, d)
    y = 120 if len(rows) > 1 else 150
    for row in rows:
        full = " ".join(w for _, w in row); x = (W - d.textlength(full, font=FONT)) / 2
        for i, w in row:
            sp = spans[i] if i < len(spans) else None
            on = sp is not None and sp[0] <= t + 0.05
            col = HI if (sp and sp[0] <= t + 0.05 <= sp[1] + 0.25) else ((255, 255, 255) if on or sp is None else (225, 215, 255))
            d.text((x, y), w, font=FONT, fill=col, stroke_width=6, stroke_fill=(30, 18, 60))
            x += d.textlength(w + " ", font=FONT)
        y += 64

CARD_IT = iter(range(10 ** 6)); _slot = {}
def resolve(name, i, j):
    if name == "dup":                                                  # the "seven of the same guy" joke: same card on purpose
        if ("dup",) not in _slot: _slot[("dup",)] = PR.POOL[next(CARD_IT) % len(PR.POOL)]
        return PR.card_prop("card", _slot[("dup",)])
    kind = name.split("_")[0]
    if kind in ("card", "sleeve", "toploader") or name.startswith("slab"):
        if name.startswith("slab"): kind = name; key = ("slab",)          # one graded card per song (the 9/10 story)
        else: key = (i, j)
        if key not in _slot: _slot[key] = PR.POOL[next(CARD_IT) % len(PR.POOL)]
        return PR.card_prop(kind, _slot[key])
    return PROPS_S[name]

def ease(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3

def main(name, mp3, lyrics, poses, out, title="", intro_pose="jump", line_props=None):
    _slot.clear()
    words = json.load(open(R + f"fetch/asr/{mp3}.json"))
    dur = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",R+"fetch/"+mp3],capture_output=True,text=True).stdout)
    cut, spans = line_times(lyrics, words, dur)
    first = min(w["s"] for w in words[:3]) if words else 0
    if first > 2.5:                       # long music intro: open on a title hook instead of a static first line
        lyrics = [title] + lyrics; poses = [intro_pose] + poses
        if line_props: line_props = [None] + line_props
        cut = [0.0] + [max(c, first - 0.12) if k == 0 else c for k, c in enumerate(cut)]
        spans = [[None] * len(title.split())] + spans
    end = min(dur, 40.0)
    beat0 = words[0]["s"] if words else 0.0
    ff = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
        "-i",R+"fetch/"+mp3,"-filter:a","loudnorm=I=-14:TP=-1.5:LRA=11,afade=t=out:st="+str(end-0.6)+":d=0.6",
        "-t",str(end),"-c:v","libx264","-preset","veryfast","-crf","19","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest",out],stdin=subprocess.PIPE)
    for f in range(int(end * FPS)):
        t = f / FPS
        i = max(k for k in range(len(cut)) if cut[k] <= t)
        nxt = cut[i + 1] if i + 1 < len(cut) else end
        local = t - cut[i]; span = nxt - cut[i]
        off = 1 if lyrics[0] == title else 0
        hype = i in (6 + off, 7 + off) or i >= len(lyrics) - 2 or (off and i == 0)
        fr = MO.background(t, hype)
        MO.place(fr, poses[i], t, local, i, beat0)
        L = lyrics[i].lower()
        pl = line_props[i] if line_props and i < len(line_props) else None
        tag = i >= len(lyrics) - 2
        if pl is None and (tag or "pack" in L or (i == 0 and L == title.lower())):
            pl = ["pack_pk", "pack_op", "pack_dg"]
        if pl:
            k0 = cut[len(lyrics) - 2] if tag else cut[i]
            slots = {1: [(W - 10, 290, 7)], 2: [(10, 280, -8), (W - 10, 300, 8)], 3: [(10, 270, -9), (W - 10, 290, 9), (10, 820, -6)]}[len(pl)]
            for j, name in enumerate(pl):
                pk = resolve(name, i, j); p = ease((t - k0 - 0.12 * j) / 0.3)
                if p <= 0: continue
                bob = 8 * math.sin(2 * math.pi * (t * 1.1 + j / 3))
                xr, y0, rot = slots[j]
                q = pk.rotate(rot, expand=True, resample=Image.BICUBIC)
                sc = 0.6 + 0.4 * p
                if sc < 1: q = q.resize((max(1, int(q.width * sc)), max(1, int(q.height * sc))), Image.BILINEAR)
                xs = xr - q.width / 2 if xr == W // 2 + 1 else (xr if xr < W / 2 else xr - q.width)
                fr.alpha_composite(q, (int(xs), int(y0 + (1 - p) * 120 + bob)))
        fr.alpha_composite(LOGO, (W - LOGO.width, H - LOGO.height))
        fr = fr.convert("RGB")
        if local < 2 / FPS and hype: fr = Image.blend(fr, Image.new("RGB", (W, H), "white"), 0.5)
        caption(fr, lyrics[i], spans[i], t)
        ff.stdin.write(fr.tobytes())
    ff.stdin.close(); ff.wait()
    return cut

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    for s in cfg:
        if len(sys.argv) > 2 and s["id"] not in sys.argv[2:]: continue
        c = main(s["id"], s["mp3"], s["lyrics"], s["poses"], R + "videos/songs/" + s["out"], s["title"], line_props=s.get("props"))
        print(s["id"], "cuts", [round(x, 2) for x in c])
