"""batucada.py — procedural samba-batucada bed (zero credits). New for HTR on 2 Dec 2026 (differs from every earlier bed:
lo-fi/phonk/darbuka/afro-house/piano/cinematic/synth-pop/chiptune/dnb/dembow/funk/pizzicato/true-crime/bossa/UKG/breakbeat/jersey club).
~104 bpm: surdo (low drum, accent on 2), caixa 16ths with accents, tamborim teleco-teco, agogô bells, apito (whistle) calls,
cavaquinho-style chord strums. `stops=t0:t1,..` = countdown breaks: only a clave tick per beat (the viewer thinks).
python3 batucada.py out.wav dur bpm seed [stops=..] [hits=..] [whistle=..] [duck=t0:t1,..]"""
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
def hp(s, f): b, a = butter(2, f / (SR / 2), 'high'); return lfilter(b, a, s)
def add(buf, t, s, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    s = s[:N - i]; buf[i:i + len(s)] += s * g
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def surdo(open_=True): t = tt(.6); f = 62 * np.exp(-t / .3) + 48; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (.35 if open_ else .08))
def caixa(g): t = tt(.09); return (bp(rng.standard_normal(len(t)), 1500, 9000) * .8 + np.sin(2 * np.pi * 330 * t) * .2) * np.exp(-t / .025) * g
def tamb(): t = tt(.07); return (np.sin(2 * np.pi * 1250 * t) + bp(rng.standard_normal(len(t)), 2000, 8000) * .5) * np.exp(-t / .018)
def agogo(hi): t = tt(.25); f = 1046 if hi else 784; return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.76 * t)) * np.exp(-t / .09)
def strum(ms, d):
    t = tt(d); s = np.zeros(len(t))
    for k, m in enumerate(ms):
        o = int(k * .012 * SR); f = mtof(m); v = ((t[:len(t) - o] * f) % 1 * 2 - 1); s[o:] += v * np.exp(-t[:len(t) - o] / .12)
    return bp(s / len(ms), 300, 4000)
def clave(): t = tt(.05); return np.sin(2 * np.pi * 2500 * t) * np.exp(-t / .01)
def whistle(d=.5):
    t = tt(d); f = 2900 + 120 * np.sin(2 * np.pi * 28 * t); return (np.sin(2 * np.pi * np.cumsum(f) / SR) + .3 * bp(rng.standard_normal(len(t)), 2500, 4000)) * np.minimum(1, t / .02) * np.minimum(1, (d - t) / .05)
PROG = [[62, 66, 69, 73], [64, 67, 71, 74], [66, 69, 73, 76], [64, 67, 71, 74]]  # D maj7 · Em7 · F#m7 · Em7
TAMB = "x.x.xx.x.x.xx.x."
stops = [tuple(map(float, s.split(':'))) for s in kw.get('stops', '').split(',') if s]
def stopped(t): return any(a <= t < b for a, b in stops)
bar = 4 * B; st = B / 4; nb = int(DUR / bar) + 2
for b in range(nb):
    t0 = b * bar
    for i in range(16):
        t = t0 + i * st
        if stopped(t): continue
        if i in (0, 8): add(mix, t, surdo(False), .35)
        if i in (4, 12): add(mix, t, surdo(True), .7)
        add(mix, t, caixa(1 if i % 4 == 0 else (.55 if i % 4 == 2 else .3)), .22)
        if TAMB[i] == 'x': add(mix, t, tamb(), .10)
        if i in (0, 3, 6, 10): add(mix, t, agogo(i in (0, 6)), .07)
        if i in (2, 6, 10, 14): add(mix, t, strum(PROG[b % 4], st * 1.5), .10)
for a, b2 in stops:
    k = a
    while k < b2 - .05: add(fx, k, clave(), .35); k += 1.0
    d = b2 - a; t = tt(d); env = np.minimum(1, t / .3) * np.minimum(1, (d - t) / .1)
    pad = sum(np.sin(2 * np.pi * mtof(m) * t + .3 * np.sin(2 * np.pi * 5 * t)) for m in (50, 57, 62, 69)) / 4 + bp(rng.standard_normal(len(t)), 5000, 9000) * .15 * (1 + np.sin(2 * np.pi * B * 2 * t))
    add(fx, a, pad * env * (0.5 + 0.5 * t / d), .22)
for t in [float(x) for x in kw.get('hits', '').split(',') if x]:
    s = tt(1.0); add(fx, t, np.sin(2 * np.pi * (45 + 70 * np.exp(-s / .04)) * s) * np.exp(-s / .4) + bp(rng.standard_normal(len(s)), 800, 7000) * np.exp(-s / .15) * .5, .75)
for t in [float(x) for x in kw.get('whistle', '').split(',') if x]: add(fx, t, whistle(.45), .18); add(fx, t + .55, whistle(.2), .14)
g = np.ones(N)
for s in kw.get('duck', '').split(','):
    if s: a, b2 = map(float, s.split(':')); g[int(a * SR):int(b2 * SR)] *= .45
mix *= np.convolve(g, np.ones(1200) / 1200, mode='same')
y = mix + fx; y /= max(1e-6, np.abs(y).max()) / .9
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32))
