"""toybox.py — procedural toy-xylophone/ukulele bounce (zero credits). New 29 Dec 2026 for the puzzle-piece guess: xylophone hook in F, uke off-beats,
finger snaps, soft tuba oom-pah, wooden tile clicks on cue, rising 'ding' on a reveal. python3 toybox.py out.wav dur bpm seed [tile=t,..] [ding=t,..] [stop=t0:t1,..]"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 48000; out, DUR, BPM, SEED = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]); kw = dict(a.split('=', 1) for a in sys.argv[5:])
rng = np.random.default_rng(SEED); N = int(DUR * SR); B = 60 / BPM; mix = np.zeros(N); fx = np.zeros(N); tt = lambda d: np.arange(int(d * SR)) / SR
def bp(s, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, s)
def add(buf, t, s, g=1.0):
    i = int(t * SR)
    if 0 <= i < N: s = s[:N - i]; buf[i:i + len(s)] += s * g
f = lambda m: 440 * 2 ** ((m - 69) / 12)
def xy(m, d=.38): x = tt(d); return (np.sin(2 * np.pi * f(m) * x) * np.exp(-x * 9) + .45 * np.sin(2 * np.pi * f(m) * 3.93 * x) * np.exp(-x * 26) + .15 * np.sin(2 * np.pi * f(m) * 9.2 * x) * np.exp(-x * 60))
def uke(ms, d=.13):
    x = tt(d); y = np.zeros(len(x))
    for i, m in enumerate(ms): o = int(i * .006 * SR); q = sum(np.sin(2 * np.pi * f(m) * n * x) / n ** 1.4 for n in range(1, 6)) * np.exp(-x * 20); y[o:] += q[:len(x) - o]
    return y
def tuba(m, d=.24): x = tt(d); return np.tanh(1.6 * np.sin(2 * np.pi * f(m) * x) + .5 * np.sin(4 * np.pi * f(m) * x)) * np.minimum(1, x / .012) * np.exp(-x * 8)
sn = tt(.09); snap = bp(rng.normal(0, 1, len(sn)), 1500, 3800) * (np.exp(-sn * 70) + .5 * np.exp(-np.abs(sn - .012) * 400))
prog = [(41, (65, 69, 72)), (38, (65, 69, 74)), (46, (65, 70, 74)), (36, (64, 67, 72))]      # F Dm Bb C
mel = [(0, 81), (.5, 84), (1, 86), (1.5, 84), (2.5, 81), (3, 79), (3.5, 77)]; mel2 = [(0, 82), (.5, 81), (1, 79), (2, 84), (2.5, 82), (3, 79)]
t = 0; bar = 0
while t < DUR:
    r, ch = prog[bar % 4]
    add(mix, t, tuba(r), .55); add(mix, t + 2 * B, tuba(r + 7 if r < 44 else r - 5), .45)
    for i in range(4): add(mix, t + i * B + B / 2, uke(ch), .2)
    for i in (1, 3): add(mix, t + i * B, snap, .5)
    for q, m in (mel if bar % 2 == 0 else mel2): add(mix, t + q * B, xy(m if bar % 4 < 2 else m - 2 if m != 77 else 77), .3)
    t += 4 * B; bar += 1
for p in [x for x in kw.get('stop', '').split(',') if x]:
    a, b = map(float, p.split(':')); e = np.ones(N); e[int(a * SR):int(b * SR)] = .06; mix *= np.convolve(e, np.ones(960) / 960, 'same')
    q = a; i = 0
    while q < b - .1: add(fx, q, xy(72 + (i % 2) * 5, .12), .3); q += .25; i += 1               # tick-tock while they think
w = tt(.06); wood = bp(rng.normal(0, 1, len(w)), 700, 2400) * np.exp(-w * 75) + .5 * np.sin(2 * np.pi * 620 * w) * np.exp(-w * 60)
for q in [float(x) for x in kw.get('tile', '').split(',') if x]: add(fx, q, wood, .5)
for q in [float(x) for x in kw.get('ding', '').split(',') if x]:
    for i, m in enumerate((77, 81, 84, 89)): add(fx, q + i * .055, xy(m, .6), .34)
y = mix * .8 + fx; y /= np.abs(y).max() / .9; wavfile.write(out, SR, y.astype(np.float32))
