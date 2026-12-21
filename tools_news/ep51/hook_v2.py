#!/usr/bin/env python3
"""ep51 v2: hook upgrade on the finished reel (no re-render of the rest).
0-1.86 s: face + booster pack on screen from frame 0; 1.86-3.27 s: hard cut to the booster box («في سيت Dragon Ball الجديد»).
usage: hook_v2.py in.mp4 mix.wav out.mp4"""
import sys, math, subprocess, numpy as np, cv2, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'fetch')
W, H, FPS = 1080, 1920, 30
def cut(p):
    im = cv2.imread(p); h, w = im.shape[:2]; f = im.copy(); m = np.zeros((h + 2, w + 2), np.uint8)
    for s in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)): cv2.floodFill(f, m, s, (0, 0, 0), (9,) * 3, (9,) * 3, cv2.FLOODFILL_FIXED_RANGE | cv2.FLOODFILL_MASK_ONLY | (255 << 8) | 4)
    a = 255 - m[1:-1, 1:-1]; a[a < 255] = 0
    a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8)), (3, 3), 0)
    ys, xs = np.where(a > 40); b = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
    return im[b].astype(np.float32), a[b].astype(np.float32) / 255
def put(fr, spr, cx, cy, w, ang=0):
    im, a = spr; s = w / im.shape[1]
    M = cv2.getRotationMatrix2D((im.shape[1] / 2, im.shape[0] / 2), ang, s); M[0, 2] += cx - im.shape[1] / 2; M[1, 2] += cy - im.shape[0] / 2
    fl = cv2.INTER_AREA if s < .7 else cv2.INTER_CUBIC
    al = cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR)
    pm = cv2.warpAffine(im * a[..., None], M, (W, H), flags=cv2.INTER_CUBIC)
    sh = cv2.GaussianBlur(np.roll(al, 22, 0), (0, 0), 22)[..., None] * .55
    fr = fr * (1 - sh); return np.clip(fr * (1 - al[..., None]) + pm, 0, 255)
ss = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1, max(0, x)))
pack, box = cut(f'{R}/ep51_pack_tcg.jpg'), cut(f'{R}/ep51_box_tcg.jpg')
bg = cv2.imread(f'{R}/fb12_hero.jpg'); s = H / bg.shape[0]; bg = cv2.resize(bg, None, fx=s, fy=s)[:, 850:850 + W]
bg = cv2.GaussianBlur(bg, (0, 0), 45).astype(np.float32); bg = bg * .55 + np.array([210, 70, 120], np.float32) * .45
purple = np.array([130, 30, 60], np.float32)
rd = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
wr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', sys.argv[2], '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '44100', '-shortest', '-movflags', '+faststart', sys.argv[3]], stdin=subprocess.PIPE)
def pills(o):  # find the two pink tags on frame 0
    k = (np.abs(o.astype(int) - np.array([170, 90, 235])).max(2) < 28).astype(np.uint8); k[260:] = 0; k[:100] = 0
    k = cv2.morphologyEx(k, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); out = []
    for a, b in ((0, 400), (600, W)):
        ys, xs = np.where(k[:, a:b]); out.append((a + xs.min(), ys.min(), a + xs.max() + 1, ys.max() + 1))
    print(out); return out
def pill(w, h, r=17):
    m = np.zeros((h, w), np.uint8); cv2.rectangle(m, (r, 0), (w - r - 1, h - 1), 1, -1); cv2.rectangle(m, (0, r), (w - 1, h - r - 1), 1, -1)
    for x in (r, w - r - 1):
        for y in (r, h - r - 1): cv2.circle(m, (x, y), r, 1, -1)
    return m
C1 = 1.86; END = 98  # first frame of the next original shot
n = 0; prev = None
while True:
    b = rd.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    o = np.frombuffer(b, np.uint8).reshape(H, W, 3); t = n / FPS
    if n == 0: PILLS = pills(o)
    if n < END:
        f = o.astype(np.float32)
        if t < C1:
            k = ss(t / .35); bob = 6 * math.sin(2 * math.pi * t / 2.2)
            f = put(f, pack, 878, 850 + bob, 300 * (1.10 - .10 * k), 6 - 2 * k)
            g = f
        else:
            u = (t - C1) / (END / FPS - C1)
            r = np.clip((np.arange(H) - 1090) / 70, 0, 1)[:, None, None].astype(np.float32)
            top = bg * (1 - r) + purple * r
            f2 = put(top.copy(), box, 540, 670, 800 * (1 + .06 * ss(u)), 0)
            g = f2 * (1 - r) + purple * r
            m = np.zeros((H, W), np.uint8)  # keep: lower panel, the white number with its stroke, and the HTR / TCG NEWS pills
            m[1240:] = 1
            num = (o[1150:1240].min(2) > 200).astype(np.uint8); m[1150:1240] = cv2.dilate(num, np.ones((15, 15), np.uint8))
            for q in PILLS: m[q[1]:q[3], q[0]:q[2]] = np.maximum(m[q[1]:q[3], q[0]:q[2]], pill(q[2] - q[0], q[3] - q[1]))
            g = np.where(m[..., None] > 0, f, g)
        o = np.clip(g, 0, 255).astype(np.uint8)
    wr.stdin.write(o.tobytes()); n += 1
wr.stdin.close(); wr.wait(); print(n)
