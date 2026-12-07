# Real-product props for the song montages: real English cards/packs/boxes + sleeve, toploader and graded-slab builds.
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = "/home/claude/htr-videos/"
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"

def load(f, h):
    im = Image.open(R + f).convert("RGBA")
    return im.resize((int(im.width * h / im.height), h), Image.LANCZOS)

def rr(size, r, fill):
    m = Image.new("RGBA", size, (0, 0, 0, 0)); ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=fill); return m

def sheen(im, a=70):
    s = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(s); w, h = im.size
    d.polygon([(int(w * .15), 0), (int(w * .38), 0), (int(w * .05), h), (-int(w * .18), h)], fill=(255, 255, 255, a))
    out = im.copy(); out.alpha_composite(Image.composite(s, Image.new("RGBA", im.size, (0, 0, 0, 0)), im.split()[3])); return out

def card(f, h=250):
    c = load(f, h); m = rr(c.size, int(h * .045), (255, 255, 255, 255))
    out = Image.new("RGBA", c.size, (0, 0, 0, 0)); out.paste(c, (0, 0), Image.composite(c.split()[3], Image.new("L", c.size, 0), m.split()[3])); return out

def sleeve(f, h=250):
    c = card(f, h); p = 8; o = Image.new("RGBA", (c.width + 2 * p, c.height + p + 4), (0, 0, 0, 0))
    o.alpha_composite(rr(o.size, 10, (235, 240, 255, 70)), (0, 0)); o.alpha_composite(c, (p, p))
    ImageDraw.Draw(o).rounded_rectangle((0, 0, o.width - 1, o.height - 1), 10, outline=(255, 255, 255, 170), width=2)
    return sheen(o, 55)

def toploader(f, h=250):
    c = card(f, h); p = 18; o = Image.new("RGBA", (c.width + 2 * p, c.height + 2 * p + 10), (0, 0, 0, 0))
    o.alpha_composite(rr(o.size, 14, (220, 232, 255, 95)), (0, 0)); o.alpha_composite(c, (p, p + 14))
    d = ImageDraw.Draw(o); d.rounded_rectangle((0, 0, o.width - 1, o.height - 1), 14, outline=(255, 255, 255, 220), width=4)
    d.rectangle((p, 6, o.width - p, 12), fill=(255, 255, 255, 120)); return sheen(o, 70)

def slab(f, grade, h=240):
    c = card(f, h); p = 16; lab = 70; o = Image.new("RGBA", (c.width + 2 * p, c.height + lab + 3 * p), (0, 0, 0, 0))
    o.alpha_composite(rr(o.size, 16, (225, 235, 250, 150)), (0, 0))
    o.alpha_composite(rr((o.width - 2 * p, lab), 8, (255, 255, 255, 255)), (p, p))
    d = ImageDraw.Draw(o); F = ImageFont.truetype(ANTON, 52); f2 = ImageFont.truetype(ANTON, 22)
    d.text((p + 14, p + 10), "MINT" if str(grade) == "9" else "GEM", font=f2, fill=(60, 60, 80)); d.text((p + 14, p + 34), "GRADED" if str(grade) == "9" else "MINT", font=f2, fill=(124, 77, 255))
    d.text((o.width - p - 16 - d.textlength(str(grade), font=F), p + 2), str(grade), font=F, fill=(230, 40, 80) if str(grade) == "9" else (20, 20, 30))
    o.alpha_composite(c, (p, lab + 2 * p)); d.rounded_rectangle((0, 0, o.width - 1, o.height - 1), 16, outline=(255, 255, 255, 230), width=4)
    return sheen(o, 60)

def shadow(im):
    s = Image.new("RGBA", (im.width + 30, im.height + 30), (0, 0, 0, 0))
    s.paste((0, 0, 0, 95), (15, 20, 15 + im.width, 20 + im.height), im.split()[3]); s = s.filter(ImageFilter.GaussianBlur(8))
    s.alpha_composite(im, (15, 10)); return s

CH, PK, PK2 = "fetch/pk_charizard_199.png", "fetch/pk_pikachu_ex.png", "fetch/mc_pika149.webp"
def build():
    P = dict(
        card_char=card(CH), card_pika=card(PK), card_pika2=card(PK2),
        sleeve=sleeve(PK), sleeve_char=sleeve(CH), toploader=toploader(CH), toploader_pika=toploader(PK2),
        slab9=slab(CH, 9), slab10=slab(CH, 10),
        sleeves_pack=load("fetch/acc_img_sleeves.png", 300), toploader_pack=load("fetch/acc_img_toploader.png", 280),
        pack_pk=load("fetch/ep20_lcpack.jpg", 240), pack_op=load("fetch/eb05en_pb1.webp", 240), pack_dg=load("fetch/digimon_bt27_box.png", 240),
        box_op=load("fetch/eb05en_pb2.webp", 330))
    for k in ("sleeves_pack", "toploader_pack", "box_op"):              # trim transparent margins
        P[k] = P[k].crop(P[k].getbbox())
    return {k: shadow(v) for k, v in P.items()}

import json, os
POOL = [f"fetch/cards/{c[0]}.png" for c in json.load(open(R + "tools_songs/card_pool.json")) if os.path.exists(R + f"fetch/cards/{c[0]}.png")]
_k = {}
def card_prop(kind, f):
    key = (kind, f)
    if key not in _k:
        b = {"card": card, "sleeve": sleeve, "toploader": toploader}.get(kind)
        im = b(f) if b else slab(f, 9 if kind == "slab9" else 10)
        _k[key] = shadow(im)
    return _k[key]
