import sys, subprocess, numpy as np, cv2
sys.path.insert(0, '/home/claude/htr-videos/tools_challenges')
from common import txt, FL, blit, W, H
src, dst, old, new = sys.argv[1:5]
DIM = (70, 110, 140)
def sprite(s):
    sp = txt(s, FL(34), DIM); h, w = sp.shape[:2]
    x0, y0 = int(round(540 - w / 2)), int(round(1700 - h / 2))
    m = np.zeros((H, W), np.float32); m[y0:y0 + h, x0:x0 + w] = sp[..., 3] / 255.
    return sp, m
spo, mo = sprite(old); spn, mn = sprite(new)
mask = (cv2.dilate((mo > 0.05).astype(np.uint8), np.ones((5, 5), np.uint8)) * 255)
core = mo > 0.95
ys, xs = np.where(mask > 0); y0, y1, x0, x1 = ys.min() - 12, ys.max() + 12, xs.min() - 12, xs.max() + 12
dimv = np.array(DIM[::-1], np.float32)  # BGR
dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-i', src,
                       '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
n = 0; al = []
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
    roi = f[y0:y1, x0:x1]; inp = cv2.inpaint(roi, mask[y0:y1, x0:x1], 5, cv2.INPAINT_TELEA)
    c = core[y0:y1, x0:x1]
    p = roi[c].astype(np.float32); q = inp[c].astype(np.float32)
    a = float(np.clip(np.median(((p - q) / np.maximum(dimv - q, 8))[:, 0]), 0, 1)) if c.any() else 0
    if a > 0.04:
        f[y0:y1, x0:x1] = inp
        blit(f, spn, 540, 1700, 1, a)
    al.append(round(a, 2))
    enc.stdin.write(f.tobytes()); n += 1
enc.stdin.close(); enc.wait()
print('frames', n, 'alpha>0.04 frames', sum(x > .04 for x in al), 'max', max(al))
