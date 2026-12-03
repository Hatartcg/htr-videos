"""western.py — procedural spaghetti-western bed (zero credits). New for HTR 3 Dec 2026 (content-maker) for the «WANTED»
stream reel: galloping kick/rim (long-short-short), twangy tremolo guitar arpeggio in A minor, whistled melody, a bell hit on
cue and a whip crack for the «NOT HIM» stamps. python3 western.py out.wav dur bpm seed [hits=t,..] [whip=t,..] [duck=t0:t1,..]"""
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
def kick(): t = tt(.25); f = 55 + 80 * np.exp(-t / .03); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .12)
def rim(): t = tt(.05); return bp(rng.standard_normal(len(t)), 1500, 4500) * np.exp(-t / .01)
def twang(m, d=.6):
    t = tt(d); f = mtof(m); s = sum(np.sin(2 * np.pi * f * k * t) * np.exp(-t * (3 + k)) / k for k in range(1, 7))
    return s * (1 + .5 * np.sin(2 * np.pi * 7 * t)) * np.minimum(1, t / .002)
def whistle(m, d):
    t = tt(d); f = mtof(m) * (1 + .01 * np.sin(2 * np.pi * 5.5 * t)); s = np.sin(2 * np.pi * np.cumsum(np.full(len(t), 1.0) * f) / SR) + .03 * rng.standard_normal(len(t))
    return s * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .06 + .01)
def bell(): t = tt(1.5); return sum(np.sin(2 * np.pi * f * t) * np.exp(-t / dd) for f, dd in [(523, .9), (1310, .5), (2093, .3)]) / 3
def whip(): t = tt(.18); return hp(rng.standard_normal(len(t)), 2500) * np.exp(-t / .02) * 1.4
PROG = [(57, [57, 60, 64]), (55, [55, 59, 62]), (53, [53, 57, 60]), (52, [52, 56, 59])]   # Am G F E
MEL = [(0, 76, 1.5), (1.5, 81, .5), (2, 79, 1), (3, 76, 1)]
duck = [tuple(map(float, x.split(':'))) for x in kw.get('duck', '').split(',') if x]
bar = 4 * B
for b in range(int(DUR / bar) + 2):
    t0 = b * bar; root, ch = PROG[b % 4]
    for q in range(4):
        add(mix, t0 + q * B, kick(), .35); add(mix, t0 + q * B + B * .5, rim(), .08); add(mix, t0 + q * B + B * .75, rim(), .08)
    for k in range(8): add(mix, t0 + k * B / 2, twang(ch[k % 3] - 12 + (12 if k % 4 == 3 else 0), B * .9), .12)
    if b % 2 == 1:
        for pos, m, d in MEL: add(mix, t0 + pos * B, whistle(m - (2 if b % 4 == 3 else 0), d * B * .95), .07)
g = np.ones(N)
for a, b2 in duck: g[int(a * SR):int(b2 * SR)] = .4
g = np.convolve(g, np.ones(1600) / 1600, mode='same'); mix *= g
for t in [float(x) for x in kw.get('hits', '').split(',') if x]: add(fx, t, bell(), .5)
for t in [float(x) for x in kw.get('whip', '').split(',') if x]: add(fx, t, whip(), .6)
fade = np.ones(N); fo = int(.3 * SR); fade[-fo:] = np.linspace(1, .5, fo)
y = mix * fade + fx; y /= max(1e-6, np.abs(y).max()) / .9
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32))
