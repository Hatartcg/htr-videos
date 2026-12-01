"""harpsichord.py — procedural baroque-pop bed (zero credits). New for HTR on 2 Dec 2026: plucked harpsichord arpeggios
(bright, many partials, fast decay) over a light pizz bass + brushed kit + page-turn ticks; ~112 bpm, D major/B minor.
python3 harpsichord.py out.wav dur bpm seed [hits=..] [flips=..] [duck=t0:t1,..]"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 48000
out, DUR, BPM, SEED = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
kw = dict(a.split('=', 1) for a in sys.argv[5:])
rng = np.random.default_rng(SEED); N = int(DUR * SR); B = 60 / BPM
mix = np.zeros(N); fx = np.zeros(N)
def tt(d): return np.arange(int(d * SR)) / SR
def bp(s, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, s)
def add(buf, t, s, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    s = s[:N - i]; buf[i:i + len(s)] += s * g
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def harp(m, d=.6):
    t = tt(d); f = mtof(m); s = sum((1 / k) * np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3 + k * 1.3)) for k in range(1, 12))
    return s * (1 - np.exp(-t / .002))
def pizz(m): t = tt(.5); f = mtof(m); return (np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)) * np.exp(-t / .16)
def brush(g): t = tt(.18); return bp(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t / .05) * g
def kick(): t = tt(.25); f = 110 * np.exp(-t / .03) + 50; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .15)
def flip(): t = tt(.35); return bp(rng.standard_normal(len(t)), 1200, 7000) * np.sin(np.pi * t / .35) ** 2 * .8
PROG = [(62, [62, 66, 69, 74]), (59, [59, 62, 66, 71]), (55, [55, 59, 62, 67]), (57, [57, 61, 64, 69])]  # D Bm G A
ARP = [0, 1, 2, 3, 2, 1, 2, 3]
bar = 4 * B; st = B / 2; nb = int(DUR / bar) + 2
for b in range(nb):
    t0 = b * bar; root, ch = PROG[b % 4]
    for i in range(8):
        add(mix, t0 + i * st, harp(ch[ARP[i]] + 12), .16)
        if i % 2 == 0: add(mix, t0 + i * st, brush(.6 if i % 4 == 2 else .3), .2)
    add(mix, t0, harp(ch[0], 1.2) + harp(ch[2], 1.2), .12)
    for i, o in enumerate((0, 1.5, 2, 3)): add(mix, t0 + o * B, pizz(root - 12 + (7 if i == 2 else 0)), .32)
    add(mix, t0, kick(), .45); add(mix, t0 + 2 * B, kick(), .35)
for t in [float(x) for x in kw.get('flips', '').split(',') if x]: add(fx, t - .15, flip(), .35)
for t in [float(x) for x in kw.get('hits', '').split(',') if x]:
    s = tt(1.2); add(fx, t, (harp(74, 1.2) + harp(78, 1.2) + harp(81, 1.2)) * .6 + np.sin(2 * np.pi * 55 * s) * np.exp(-s / .3) * .6, .5)
g = np.ones(N)
for s in kw.get('duck', '').split(','):
    if s: a, b2 = map(float, s.split(':')); g[int(a * SR):int(b2 * SR)] *= .45
mix *= np.convolve(g, np.ones(1200) / 1200, mode='same')
y = mix + fx; y /= max(1e-6, np.abs(y).max()) / .9
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32))
