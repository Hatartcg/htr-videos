"""motorik.py — procedural motorik/train-groove bed (zero credits). New 29 Dec 2026 for the METRO top-10 (differs from every bed so far):
steady 4/4 motorik kit, 8th-note muted-string pulse bass, wheel clack-clack (da-dum) on the rails, two-note station chime on cue, door hiss on cue.
python3 motorik.py out.wav dur bpm seed [chime=t,..] [hiss=t,..] [stop=t0:t1,..]"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 48000; out, DUR, BPM, SEED = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]); kw = dict(a.split('=', 1) for a in sys.argv[5:])
rng = np.random.default_rng(SEED); N = int(DUR * SR); B = 60 / BPM; mix = np.zeros(N); fx = np.zeros(N)
tt = lambda d: np.arange(int(d * SR)) / SR
def flt(s, lo=None, hi=None):
    if lo and hi: b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band')
    elif lo: b, a = butter(2, lo / (SR / 2), 'high')
    else: b, a = butter(2, hi / (SR / 2))
    return lfilter(b, a, s)
def add(buf, t, s, g=1.0):
    i = int(t * SR)
    if 0 <= i < N: s = s[:N - i]; buf[i:i + len(s)] += s * g
f = lambda m: 440 * 2 ** ((m - 69) / 12)
k = tt(.16); kick = np.sin(2 * np.pi * (48 * k + 60 * (1 - np.exp(-k * 38)) / 38)) * np.exp(-k * 18)
s = tt(.14); snr = flt(rng.normal(0, 1, len(s)), 1200, 7000) * np.exp(-s * 26) + .5 * np.sin(2 * np.pi * 190 * s) * np.exp(-s * 30)
h = tt(.05); hat = flt(rng.normal(0, 1, len(h)), 7500) * np.exp(-h * 85)
c = tt(.07); clk = flt(rng.normal(0, 1, len(c)), 500, 1900) * np.exp(-c * 60)
def pluck(m, d=.2, br=5):
    x = tt(d); return sum(np.sin(2 * np.pi * f(m) * n * x) / n * np.exp(-x * (9 + br * n)) for n in range(1, 7))
def pad(ms, d):
    x = tt(d); y = sum(np.sin(2 * np.pi * f(m) * x + p) + .4 * np.sin(2 * np.pi * f(m) * 2.003 * x) for m, p in zip(ms, (0, 1, 2, 3))); e = np.minimum(1, np.minimum(x / .3, (d - x) / .3)); return flt(y * e, None, 1500)
prog = [(33, (57, 60, 64, 67)), (36, (55, 60, 64, 67)), (31, (55, 59, 62, 67)), (29, (57, 60, 65, 69))]   # Am7 C G F
bar = 0; t = 0
while t < DUR:
    root, ch = prog[(bar // 2) % 4]
    for i in range(8):
        tb = t + i * B / 2
        add(mix, tb, pluck(root + (12 if i in (3, 6) else 0)), .34); add(mix, tb, hat, .16 if i % 2 else .26)
        if i % 2 == 0 and i in (0, 4): add(mix, tb, kick, .85)
        if i in (3,): add(mix, tb, kick, .55)
        if i in (2, 6): add(mix, tb, snr, .3)
    for j in (0, 2): add(mix, t + j * B + .02, clk, .5); add(mix, t + j * B + .13, clk, .38)
    if bar >= 2:
        for i, q in enumerate((0, 1, 2, 3, 2, 1, 3, 2)): add(mix, t + i * B / 2 + B / 4, pluck(ch[q] + 12, .16, 9), .13)
    if bar % 2 == 0: add(mix, t, pad(ch, min(8 * B, DUR - t + .01)), .045)
    t += 4 * B; bar += 1
for p in [x for x in kw.get('stop', '').split(',') if x]:
    a, b = map(float, p.split(':')); e = np.ones(N); e[int(a * SR):int(b * SR)] = .12; mix *= np.convolve(e, np.ones(960) / 960, 'same')
def bell(m, d=.9): x = tt(d); return (np.sin(2 * np.pi * f(m) * x) + .35 * np.sin(2 * np.pi * f(m) * 2.76 * x) * np.exp(-x * 6)) * np.exp(-x * 4.2)
for q in [float(x) for x in kw.get('chime', '').split(',') if x]: add(fx, q, bell(76), .3); add(fx, q + .17, bell(72), .3)
hs = tt(.34); hiss = flt(rng.normal(0, 1, len(hs)), 2500, 9000) * np.minimum(1, hs / .04) * np.exp(-hs * 9)
for q in [float(x) for x in kw.get('hiss', '').split(',') if x]: add(fx, q, hiss, .34)
y = mix * .8 + fx; y /= np.abs(y).max() / .9; wavfile.write(out, SR, y.astype(np.float32))
