# Cut the girl out of the song-1 pose frames (flat lavender bg + white sticker border) so she can be animated.
import subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageChops
R = "/home/claude/htr-videos/"
def frame(t):
    p = f"/tmp/f_{t}.png"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i",R+"videos/songs/HTR_girl_ineedapack_EN.mp4","-frames:v","1",p]); return Image.open(p).convert("RGB")
def cut(t):
    im = frame(t); W, H = im.size
    work = im.copy(); d = ImageDraw.Draw(work)
    d.rectangle((0, 0, W, 300), fill=im.getpixel((10, 305)))            # old caption band -> bg
    d.rectangle((W - 150, H - 110, W, H), fill=im.getpixel((W - 160, H - 60)))  # old HTR logo -> bg
    key = (255, 0, 255)
    for x, y in [(2, 2), (W - 3, 2), (2, H - 3), (W - 3, H - 3), (W // 2, 2), (2, H // 2), (W - 3, H // 2), (W // 2, H - 3)]:
        if work.getpixel((x, y)) != key: ImageDraw.floodfill(work, (x, y), key, thresh=38)
    m = Image.new("L", (W, H), 0)
    m.putdata([0 if p == key else 255 for p in work.getdata()])
    ImageDraw.Draw(m).rectangle((0, H - 14, W, H), fill=0)
    m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    out = im.convert("RGBA"); out.putalpha(m)
    return out.crop(m.getbbox())
def logo():
    im = frame(0.5); W, H = im.size
    return im.crop((W - 150, H - 110, W, H))
