"""wobble.py — procedural half-time "wobble bass" bed (dubstep-lite, 140 bpm feel 70) + tape-rewind SFX (zero credits).
New 9 Dec 2026 (content-maker) for the stream REWIND reel. Differs from darksynth/phonk/dnb: half-time snare on 3,
LFO-gated low-passed saw bass (1/8 and 1/16 wobbles), airy pad, rewind = fast reversed-pitch warble sweep.
python3 wobble.py out.wav dur bpm seed [hits=t,...] [ticks=t,...] [rewind=t0:t1,...] [stop=t0:t1,...] [riser=t,...]"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter, sosfilt
SR = 48000
out, DUR, BPM, SEED = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
kw = dict(a.split('=', 1) for a in sys.argv[5:])
L = lambda k: [float(x) for x in kw.get(k, '').split(',') if x]
P = lambda k: [[float(y) for y in x.split(':')] for x in kw.get(k, '').split(',') if x]
rng = np.random.default_rng(SEED); N = int(DUR * SR); B = 60 / BPM
mix = np.zeros(N); bass = np.zeros(N); fx = np.zeros(N)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(s, fc): b, a = butter(2, min(fc, SR / 2 - 100) / (SR / 2)); return lfilter(b, a, s)
def hp(s, fc): b, a = butter(2, fc / (SR / 2), 'high'); return lfilter(b, a, s)
def bp(s, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, s)
def add(buf, t, s, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    s = s[:N - i]; buf[i:i + len(s)] += s * g
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def kick(): t = tt(.35); f = 45 + 110 * np.exp(-t / .03); return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .2))
def snare():
    t = tt(.35); n = bp(rng.standard_normal(len(t)), 1200, 9000) * np.exp(-t / .09); b = np.sin(2 * np.pi * 190 * t) * np.exp(-t / .05)
    return n * .8 + b * .6
def hat(o=False): t = tt(.25 if o else .05); return hp(rng.standard_normal(len(t)), 7500) * np.exp(-t / (.08 if o else .012))
def saw(f, d):
    t = tt(d); ph = (f * t) % 1; return 2 * ph - 1
# bass: one note per bar, wobble LFO rate alternates 1/8 (2 per beat) and 1/16 every other bar
notes = [38, 38, 41, 36]  # D, D, F, C (low)
bar = 4 * B; nb = int(DUR / bar) + 1
for b in range(nb):
    t0 = b * bar; m = notes[b % 4]; d = bar
    t = tt(d); s = saw(mtof(m), d) + .6 * saw(mtof(m) * 1.007, d) + .5 * np.sin(2 * np.pi * mtof(m - 12) * t)
    rate = (2 if b % 2 == 0 else 4) / B
    lfo = .5 - .5 * np.cos(2 * np.pi * rate * t)
    # time-varying low-pass via block processing
    y = np.zeros_like(s); blk = 480
    for k in range(0, len(s), blk):
        fc = 120 + 1800 * lfo[k] ** 1.6
        bb, aa = butter(2, fc / (SR / 2)); y[k:k + blk] = lfilter(bb, aa, s[k:k + blk])
    env = np.minimum(1, t / .01) * np.minimum(1, (d - t) / .02)
    add(bass, t0, np.tanh(1.8 * y) * env, .55)
    # drums: half-time — kick on 1, snare on 3, hats 1/8
    add(mix, t0, kick(), .9); add(mix, t0 + 2.5 * B, kick(), .55)
    add(mix, t0 + 2 * B, snare(), .7)
    for s8 in range(8): add(mix, t0 + s8 * B / 2, hat(s8 % 4 == 3), .12 if s8 % 2 else .08)
    # airy pad (Dm add9) every bar
    pad = sum(np.sin(2 * np.pi * mtof(q) * tt(bar)) for q in (62, 65, 69, 76)) / 4
    add(mix, t0, lp(pad, 1800) * np.sin(np.pi * np.minimum(1, tt(bar) / bar)) ** .5, .09)
mix += bass
g = np.ones(N)
for a0, a1 in P('stop'): g[int(a0 * SR):int(a1 * SR)] = 0.0
for a0, a1 in P('rewind'): g[int(a0 * SR):int(a1 * SR)] = 0.18
mix *= np.convolve(g, np.ones(960) / 960, mode='same')
for a0, a1 in P('rewind'):  # tape rewind warble: fast chirps going down then up, + motor whirr
    d = a1 - a0; t = tt(d)
    f = 900 + 700 * np.sin(2 * np.pi * 9 * t) + 400 * (t / d)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * .35 + bp(rng.standard_normal(len(t)), 1500, 6000) * .25
    s *= np.minimum(1, t / .05) * np.minimum(1, (d - t) / .05)
    add(fx, a0, s, .55)
for t in L('hits'):
    s = tt(1.2); h = kick()[:len(s)] if False else None
    add(fx, t, kick(), .9); add(fx, t, snare(), .5)
    sub = np.sin(2 * np.pi * 45 * s) * np.exp(-s / .5); add(fx, t, sub, .5)
for t in L('ticks'):
    s = tt(.07); add(fx, t, np.sin(2 * np.pi * 1800 * s) * np.exp(-s / .012), .3)
for t in L('riser'):
    d = 1.2; s = tt(d); f = 300 + 2400 * (s / d) ** 2
    add(fx, t - d, bp(rng.standard_normal(len(s)), 500, 8000) * (s / d) ** 2 * .3 + np.sin(2 * np.pi * np.cumsum(f) / SR) * (s / d) ** 2 * .12, 1)
y = mix + fx; y /= max(1e-6, np.abs(y).max()) / .9
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32)); print('ok', out)
