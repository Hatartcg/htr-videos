"""stompclap.py — procedural stomp-clap folk-pop bed (100 bpm): floor stomps on 1 & 3, hand claps on 2 & 4, a plucked
"banjo/mandolin" arpeggio (Karplus-Strong), upright-bass root notes, tambourine 1/8 — zero credits. New 9 Dec 2026 (content-maker)
for the top-5 HEAT CHECK reel; differs from every bed used so far (afro-house, piano house, funk, city-pop, swing, tango...).
python3 stompclap.py out.wav dur bpm seed [hits=t,...] [ticks=t,...] [stop=t0:t1,...] [whoosh=t,...]"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 48000
out, DUR, BPM, SEED = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
kw = dict(a.split('=', 1) for a in sys.argv[5:])
L = lambda k: [float(x) for x in kw.get(k, '').split(',') if x]
P = lambda k: [[float(y) for y in x.split(':')] for x in kw.get(k, '').split(',') if x]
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
def stomp():
    t = tt(.4); f = 55 + 60 * np.exp(-t / .025); body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .16)
    wood = lp(rng.standard_normal(len(t)), 900) * np.exp(-t / .03) * .6
    return np.tanh(1.6 * (body + wood))
def clap():
    t = tt(.3); n = bp(rng.standard_normal(len(t)), 900, 5000); e = np.zeros(len(t))
    for k, d in enumerate((0, .011, .022, .034)): e += (t >= d) * np.exp(-np.maximum(0, t - d) / (.008 if k < 3 else .07))
    return n * e * .7
def tamb(): t = tt(.12); return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t / .03) * (1 + .5 * np.sin(2 * np.pi * 60 * t))
def pluck(m, d=.9):
    f = mtof(m); n = int(SR / f); buf = rng.uniform(-1, 1, n); outp = np.zeros(int(d * SR))
    for i in range(len(outp)):
        v = buf[i % n]; outp[i] = v; buf[i % n] = .5 * (v + buf[(i + 1) % n]) * .996
    return outp * np.minimum(1, tt(d) / .002)
def ubass(m, d):
    t = tt(d); f = mtof(m); s = np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t); return lp(s, 600) * np.exp(-t / .5)
# G – D – Em – C (I V vi IV), arps on the plucked string
prog = [(43, [67, 71, 74, 79]), (38, [66, 69, 74, 78]), (40, [64, 67, 71, 76]), (36, [64, 67, 72, 76])]
bar = 4 * B; nb = int(DUR / bar) + 1
PL = {}
for b in range(nb):
    t0 = b * bar; root, ch = prog[b % 4]
    add(mix, t0, stomp(), .8); add(mix, t0 + 2 * B, stomp(), .75); add(mix, t0 + 3.5 * B, stomp(), .35)
    add(mix, t0 + B, clap(), .55); add(mix, t0 + 3 * B, clap(), .55)
    for s8 in range(8): add(mix, t0 + s8 * B / 2, tamb(), .07 if s8 % 2 else .04)
    add(mix, t0, ubass(root, 2 * B), .45); add(mix, t0 + 2 * B, ubass(root + 7, 2 * B), .35)
    for k in range(8):
        m = ch[[0, 1, 2, 3, 2, 1, 2, 3][k]]
        if m not in PL: PL[m] = pluck(m)
        add(mix, t0 + k * B / 2, PL[m], .22 if k % 2 == 0 else .16)
g = np.ones(N)
for a0, a1 in P('stop'): g[int(a0 * SR):int(a1 * SR)] = 0.12
mix *= np.convolve(g, np.ones(1200) / 1200, mode='same')
for t in L('hits'):
    add(fx, t, stomp(), 1.0); add(fx, t + .01, clap(), .7)
    for m in (67, 71, 74, 79): add(fx, t, PL.get(m, pluck(m)), .25)
for t in L('ticks'):
    s = tt(.06); add(fx, t, bp(rng.standard_normal(len(s)), 2500, 6000) * np.exp(-s / .01), .5)
for t in L('whoosh'):
    s = tt(.35); x = s / .35; add(fx, t - .3, bp(rng.standard_normal(len(s)), 700, 7000) * np.sin(np.pi * x) ** 2, .2)
y = mix + fx; y /= max(1e-6, np.abs(y).max()) / .9
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32)); print('ok', out)
