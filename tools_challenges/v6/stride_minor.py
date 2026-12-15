"""stride_minor.py — ragtime variant (15 Dec 2026, challenge builder): A-minor stride, new melody, walking bass fills, page-flip SFX for the binder top10.
«exam sheet» guess reel: oom-pah stride left hand (bass note / chord), syncopated right-hand melody in C major, light brushed
snare. The band drops out during each countdown (only a clock tick), comes back on the next page.
python3 ragtime.py out.wav dur bpm seed [stop=t0:t1,..] [ticks=t,..] [hits=t,..] [duck=t0:t1,..] [page=t,..]"""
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
def hp(s, fc): b, a = butter(2, fc / (SR / 2), 'high'); return lfilter(b, a, s)
def add(buf, t, s, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    s = s[:N - i]; buf[i:i + len(s)] += s * g
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def piano(m, d=.5, v=1.0):
    t = tt(d + .3); f = mtof(m); s = np.zeros(len(t))
    for k, a in [(1, 1), (2, .45), (3, .22), (4, .12), (5, .06)]: s += a * np.sin(2 * np.pi * f * k * t * (1 + .0007 * k)) * np.exp(-t * (2.2 + k * 1.3))
    env = np.minimum(1, t / .003) * np.where(t < d, 1, np.exp(-(t - d) / .08)); return s * env * v
def chord(ms, d=.3, v=.6): return sum(piano(m, d, v / len(ms) * 1.6) for m in ms)
def brush(): t = tt(.12); return bp(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t / .04)
PROG = [(45, [60, 64, 69]), (40, [62, 68, 71]), (45, [60, 64, 69]), (41, [60, 65, 69]), (38, [62, 65, 69]), (45, [60, 64, 69]), (40, [62, 68, 71]), (45, [64, 69, 72])]
MEL = [(0, 81), (.75, 79), (1, 76), (1.5, 77), (2, 76), (2.75, 72), (3, 74), (3.5, 76)]
stops = [tuple(map(float, x.split(':'))) for x in kw.get('stop', '').split(',') if x]
duck = [tuple(map(float, x.split(':'))) for x in kw.get('duck', '').split(',') if x]
bar = 4 * B
for b in range(int(DUR / bar) + 2):
    t0 = b * bar; root, ch = PROG[b % 8]
    for q in range(4):
        if q % 2 == 0: add(mix, t0 + q * B, piano(root - (0 if q == 0 else 5) + (12 if q == 2 else 0) - 12 + 12, B * .8, .55))
        else: add(mix, t0 + q * B, chord(ch, B * .5), .5)
        add(mix, t0 + q * B + B / 2, brush(), .05)
        if q in (1, 3): add(mix, t0 + q * B, brush(), .09)
    for pos, m in MEL: add(mix, t0 + pos * B, piano(m + (2 if b % 4 == 2 else 0), B * .45, .42))
g = np.ones(N)
for a, b2 in stops: g[int(a * SR):int(b2 * SR)] = 0.0
for a, b2 in duck: g[int(a * SR):int(b2 * SR)] = np.minimum(g[int(a * SR):int(b2 * SR)], .5)
g = np.convolve(g, np.ones(1600) / 1600, mode='same'); mix *= g
for t in [float(x) for x in kw.get('ticks', '').split(',') if x]:
    s = tt(.08); add(fx, t, np.sin(2 * np.pi * 1800 * s) * np.exp(-s / .01) + .5 * brush()[:len(s)], .5)
for t in [float(x) for x in kw.get('hits', '').split(',') if x]: add(fx, t, chord([48, 55, 60, 64, 67, 72], .9, 1.3), .8)
for t in [float(x) for x in kw.get('page', '').split(',') if x]:
    s = tt(.4); x = s / .4; add(fx, t - .1, bp(rng.standard_normal(len(s)), 900, 6000) * np.sin(np.pi * x) ** 2, .25)
fade = np.ones(N); fo = int(.3 * SR); fade[-fo:] = np.linspace(1, .4, fo)
y = mix * fade + fx; y /= max(1e-6, np.abs(y).max()) / .9
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32))
