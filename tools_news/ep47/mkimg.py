# side-by-side composites for ep47 (written to fetch/, not committed)
from PIL import Image
import os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../fetch/")
def pair(a, b, out, gap=40, bg=(0, 0, 0, 0)):
    A = Image.open(R + a).convert("RGBA"); B = Image.open(R + b).convert("RGBA")
    A = A.crop(A.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox()); B = B.crop(B.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox())
    h = max(A.height, B.height); B = B.resize((int(B.width * h / B.height), h)); A = A.resize((int(A.width * h / A.height), h))
    im = Image.new("RGBA", (A.width + B.width + gap, h), bg); im.paste(A, (0, 0), A); im.paste(B, (A.width + gap, 0), B)
    im.save(R + out)
pair("n47_st37_box.webp", "n47_st38_box.webp", "n47_gen_boxes.png")
pair("n47_st37_001p.webp", "n47_st38_001p.webp", "n47_gen_leaders.png")
