"""drumline.py — procedural stadium drumline / sports-broadcast bed (zero credits). New 6 Dec 2026 (content-maker)
for the «HTR ARENA» stream reel: marching snare (flams + rolls), bass-drum quads, crash cymbals, brass-stab anthem
(I–IV–V), crowd-noise swell on cue. python3 drumline.py out.wav dur bpm seed [hits=t,..] [stop=t0:t1,..] [crowd=t,..]"""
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
def snare(): t = tt(.18); return (bp(rng.standard_normal(len(t)), 1800, 8000) * np.exp(-t / .045) + .5 * np.sin(2 * np.pi * 220 * t) * np.exp(-t / .03))
def bass(f=60): t = tt(.35); return np.sin(2 * np.pi * np.cumsum(f + 40 * np.exp(-t / .02)) / SR) * np.exp(-t / .18)
def crash(): t = tt(1.4); return hp(rng.standard_normal(len(t)), 5000) * np.exp(-t / .45)
def brass(ms, d):
    t = tt(d); s = 0
    for m in ms:
        f = mtof(m); ph = 2 * np.pi * f * t; s = s + sum(np.sin(k * ph) / k ** 1.2 for k in range(1, 8))
    env = np.minimum(1, t / .03) * np.exp(-t / (d * .9)); return lp(s / len(ms) * env, 2600)
def crowd(d=2.5): t = tt(d); return bp(rng.standard_normal(len(t)), 300, 2500) * np.sin(np.pi * t / d) ** 2
stops = [tuple(map(float, x.split(':'))) for x in kw.get('stop', '').split(',') if x]
CH = [[60, 64, 67], [65, 69, 72], [67, 71, 74], [60, 64, 67]]
bar = 4 * B
for b in range(int(DUR / bar) + 2):
    t0 = b * bar
    for q in range(16):  # 16ths
        tq = t0 + q * B / 4
        if any(a <= tq < z for a, z in stops): continue
        if q % 4 == 0: add(mix, tq, bass(55 if q % 8 == 0 else 70), .55)
        if q in (4, 12): add(mix, tq, snare(), .5)
        elif q in (2, 6, 10, 13, 14, 15): add(mix, tq, snare(), .16 + .05 * rng.random())
    if not any(a <= t0 < z for a, z in stops):
        add(mix, t0, brass(CH[b % 4], B * 1.5), .22); add(mix, t0 + 2.5 * B, brass(CH[b % 4], B * .5), .16)
        if b % 2 == 0: add(mix, t0, crash(), .12)
for t in [float(x) for x in kw.get('hits', '').split(',') if x]:
    add(fx, t, crash(), .35); add(fx, t, bass(45), .6)
for t in [float(x) for x in kw.get('crowd', '').split(',') if x]: add(fx, t, crowd(), .25)
y = np.tanh(mix * 1.1) * .8 + fx; y /= max(1e-6, np.abs(y).max() / .9)
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32))
