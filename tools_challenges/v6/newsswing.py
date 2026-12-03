"""newsswing.py — procedural newsroom swing bed (zero credits). New for HTR 3 Dec 2026 (content-maker) for the «HTR TIMES»
sealed then-vs-now reel: swung ride cymbal, walking upright bass, brushed snare, muted-trumpet stabs, typewriter + press
SFX on cue. python3 newsswing.py out.wav dur bpm seed [spin=t,..] [hits=t,..] [type=t0:t1,..] [duck=t0:t1,..]"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 48000
out, DUR, BPM, SEED = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
kw = dict(a.split('=', 1) for a in sys.argv[5:])
rng = np.random.default_rng(SEED); N = int(DUR * SR); B = 60 / BPM
mix = np.zeros(N); fx = np.zeros(N)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(s, fc): b, a = butter(2, fc / (SR / 2)); return lfilter(b, a, s)
def hp(s, fc): b, a = butter(2, fc / (SR / 2), 'high'); return lfilter(b, a, s)
def bp(s, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, s)
def add(buf, t, s, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    s = s[:N - i]; buf[i:i + len(s)] += s * g
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def ride(): t = tt(.5); return hp(rng.standard_normal(len(t)), 6000) * np.exp(-t / .18) * .6 + np.sin(2 * np.pi * 5200 * t) * np.exp(-t / .3) * .1
def brush(): t = tt(.15); return bp(rng.standard_normal(len(t)), 1500, 7000) * np.exp(-t / .06)
def ubass(m, d):
    t = tt(d); f = mtof(m); s = np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t) * np.exp(-t / .08)
    return s * np.exp(-t / (d * .9)) * np.minimum(1, t / .006)
def trumpet(ms, d):
    t = tt(d); s = sum(np.tanh(2.5 * np.sin(2 * np.pi * mtof(m) * t * (1 + .004 * np.sin(2 * np.pi * 5.5 * t)))) for m in ms) / len(ms)
    return bp(s, 500, 3500) * np.minimum(1, t / .02) * np.exp(-t / (d * .5))
PROG = [(43, [65, 69, 72, 76]), (48, [64, 67, 70, 74]), (41, [64, 69, 72, 76]), (38, [65, 69, 72, 77])]  # G9 C7 F6 Dm7
WALK = [0, 4, 7, 9]
duck = [tuple(map(float, x.split(':'))) for x in kw.get('duck', '').split(',') if x]
bar = 4 * B
for b in range(int(DUR / bar) + 2):
    t0 = b * bar; root, ch = PROG[b % 4]
    for q in range(4):
        add(mix, t0 + q * B, ubass(root + WALK[q] - 12, B * .95), .42)
        add(mix, t0 + q * B, ride(), .07)
        if q in (1, 3): add(mix, t0 + q * B + B * 2 / 3, ride(), .05); add(mix, t0 + q * B, brush(), .1)
    if b % 2 == 1: add(mix, t0 + 3.66 * B, trumpet(ch[1:], B * .9), .12)
g = np.ones(N)
for a, b2 in duck: g[int(a * SR):int(b2 * SR)] = .5
g = np.convolve(g, np.ones(1600) / 1600, mode='same'); mix *= g
for t in [float(x) for x in kw.get('spin', '').split(',') if x]:   # newspaper spin whoosh + press thump
    s = tt(.6); x = s / .6; add(fx, t - .55, bp(rng.standard_normal(len(s)), 400, 5000) * np.sin(np.pi * x) ** 2, .3)
    s2 = tt(.4); add(fx, t, np.sin(2 * np.pi * 60 * s2) * np.exp(-s2 / .08), .7)
for t in [float(x) for x in kw.get('hits', '').split(',') if x]: add(fx, t, trumpet([67, 71, 74, 77], .8), .6)
for seg in [x for x in kw.get('type', '').split(',') if x]:
    a, b2 = map(float, seg.split(':')); t = a
    while t < b2:
        s = tt(.04); add(fx, t, bp(rng.standard_normal(len(s)), 2000, 8000) * np.exp(-s / .008), .25); t += .07 + rng.random() * .05
fade = np.ones(N); fo = int(.3 * SR); fade[-fo:] = np.linspace(1, .5, fo)
y = mix * fade + fx; y /= max(1e-6, np.abs(y).max()) / .9
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32))
