"""bossa.py — procedural bossa-nova bed (zero credits). New for HTR on 30 Nov 2026 (ep37 news, Tue 1 Dec 10:00): differs from
afro-house / chiptune / DnB / dembow / true-crime / funk / pizzicato / trap / darbuka / taiko / piano / lofi / phonk / synth-pop /
cine / swing / house / UK-garage beds.
python3 bossa.py out.wav dur bpm seed [ticks=t,...] [hits=t,...] [whoosh=t,...] [duck=t0:t1,...] [drop=t]
Nylon-guitar plucked chords in the bossa clave rhythm (Dm9 / G13 / Cmaj9 / A7b9), rim clicks, brushed shaker, upright bass root-fifth."""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 48000
out, DUR, BPM, SEED = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
kw = {}
for a in sys.argv[5:]:
    k, v = a.split('=', 1); kw[k] = v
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
def pluck(m, d=.9):
    # Karplus-Strong nylon string
    f = mtof(m); p = int(SR / f); buf = rng.uniform(-1, 1, p); n = int(d * SR); o = np.zeros(n)
    for i in range(n):
        o[i] = buf[i % p]; buf[i % p] = .5 * (buf[i % p] + buf[(i + 1) % p]) * .996
    return lp(o, 3500) * np.minimum(1, np.arange(n) / 60)
def chord(ms, d=.8):
    s = sum(np.pad(pluck(m, d), (int(k * .012 * SR), 0))[:int(d * SR)] for k, m in enumerate(ms)); return s / len(ms)
def rim(): t = tt(.05); return bp(rng.standard_normal(len(t)), 1800, 5000) * np.exp(-t / .008) + .5 * np.sin(2 * np.pi * 1600 * t) * np.exp(-t / .01)
def shaker(): t = tt(.07); return bp(rng.standard_normal(len(t)), 3500, 10000) * np.sin(np.pi * np.minimum(1, t / .07)) ** 2
def bass(m, d):
    t = tt(d); f = mtof(m); s = np.sin(2 * np.pi * f * t) + .3 * np.sin(4 * np.pi * f * t)
    return lp(s, 900) * np.exp(-t / (d * .8)) * np.minimum(1, t / .006)
def kick(): t = tt(.25); f = 55 + 60 * np.exp(-t / .02); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .12)
CH = [[50, 57, 60, 64, 65], [43, 53, 57, 59, 64], [48, 55, 59, 62, 64], [45, 55, 58, 61, 64]]   # Dm9, G13, Cmaj9, A7b9
ROOT = [38, 43, 36, 33]
CHC = {}
duck = []
for seg in kw.get('duck', '').split(','):
    if seg: a, b = seg.split(':'); duck.append((float(a), float(b)))
drop = float(kw.get('drop', 0))
bar = 4 * B; nb = int(DUR / bar) + 1
CLAVE = (0, 1.5, 3, 4.5, 6)            # 3-2 bossa clave over 2 bars (in beats)
for b in range(nb):
    t0 = b * bar; c = b % 4; full = t0 >= drop
    if c not in CHC: CHC[c] = chord(CH[c], .7 * B * 2)
    for pos in (0, 1.5, 2.5, 3.5): add(mix, t0 + pos * B, CHC[c], .22 if pos == 0 else .15)
    for pos in CLAVE:
        if (b % 2 == 0 and pos < 4) or (b % 2 == 1 and pos >= 4): add(mix, t0 + (pos % 4) * B, rim(), .14)
    for s in range(8): add(mix, t0 + s * B / 2, shaker(), .05 + .03 * (s % 2))
    if full:
        add(mix, t0, bass(ROOT[c], 1.4 * B), .32); add(mix, t0 + 2 * B, bass(ROOT[c] + 7, 1.4 * B), .26)
        add(mix, t0, kick(), .22); add(mix, t0 + 1.5 * B, kick(), .14); add(mix, t0 + 2 * B, kick(), .22)
g = np.ones(N)
for a, b2 in duck:
    i0, i1 = int(a * SR), int(b2 * SR); g[i0:i1] = .45
g = np.convolve(g, np.ones(2400) / 2400, mode='same'); mix *= g
for t in [float(x) for x in kw.get('ticks', '').split(',') if x]:
    s = tt(.06); add(fx, t, np.sin(2 * np.pi * 1500 * s) * np.exp(-s / .015), .4)
for t in [float(x) for x in kw.get('hits', '').split(',') if x]:
    s = tt(.7); f = 60 + 90 * np.exp(-s / .04); boom = np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-s / .3)
    add(fx, t, boom * .7 + bp(rng.standard_normal(len(s)), 600, 6000) * np.exp(-s / .08) * .35, .7)
for t in [float(x) for x in kw.get('whoosh', '').split(',') if x]:
    s = tt(.4); x = s / .4; add(fx, t - .35, bp(rng.standard_normal(len(s)), 600, 7000) * np.sin(np.pi * x) ** 2, .2)
fade = np.ones(N); fade[:int(.02 * SR)] = np.linspace(0, 1, int(.02 * SR)); fo = int(.25 * SR); fade[-fo:] = np.linspace(1, .6, fo)
y = mix * fade + fx; y /= max(1e-6, np.abs(y).max()) / .9
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32))
