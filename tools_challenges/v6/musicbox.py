"""musicbox.py — procedural music-box waltz + soft pizzicato strings + brushed kick (zero credits). New 15 Dec 2026 (builder sx)
for the «يوميات الستريم» diary stream reel (differs from every earlier bed: 3/4 time, celesta/music-box lead, felt bass, page-turn
swishes on cue). python3 musicbox.py out.wav dur bpm seed [swish=t,..] [chime=t,..] [lift=t]   (lift = where drums enter)"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 48000
out, DUR, BPM, SEED = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
kw = dict(a.split('=', 1) for a in sys.argv[5:])
rng = np.random.default_rng(SEED); N = int(DUR * SR); B = 60 / BPM
mix = np.zeros(N)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(s, fc): b, a = butter(2, fc / (SR / 2)); return lfilter(b, a, s)
def hp(s, fc): b, a = butter(2, fc / (SR / 2), 'high'); return lfilter(b, a, s)
def bp(s, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, s)
def add(t, s, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    s = s[:N - i]; mix[i:i + len(s)] += s * g
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def mbox(m, d=1.4):          # music-box tine: inharmonic partials, fast decay
    t = tt(d); f = mtof(m)
    s = np.sin(2 * np.pi * f * t) + .45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / .12) + .2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / .05)
    return s * np.exp(-t / .55) * np.minimum(1, t / .002)
def pizz(m): t = tt(.5); f = mtof(m); return lp(np.sign(np.sin(2 * np.pi * f * t)) * .4 + np.sin(2 * np.pi * f * t), 1600) * np.exp(-t / .12) * np.minimum(1, t / .004)
def fbass(m, d): t = tt(d); f = mtof(m); return (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)) * np.exp(-t / (d * .7)) * np.minimum(1, t / .01)
def kick(): t = tt(.25); f = 48 + 70 * np.exp(-t / .03); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .14)
def brush(): t = tt(.22); return bp(rng.standard_normal(len(t)), 2500, 9000) * np.exp(-t / .07) * np.minimum(1, t / .02)
def swish(): t = tt(.5); e = np.sin(np.pi * np.minimum(1, t / .5)) ** 2; return bp(rng.standard_normal(len(t)), 1200, 7000) * e
# progression in F major: F - Dm - Bb - C (one chord per bar of 3 beats)
prog = [(53, [65, 69, 72]), (50, [62, 65, 69]), (46, [58, 62, 65]), (48, [60, 64, 67])]
mel = [[77, 76, 74], [72, 74, 77], [74, 72, 70], [72, None, 76], [77, 79, 81], [79, 77, 74], [74, 72, 70], [72, 76, 79]]
lift = float(kw.get('lift', 6.0))
bar = 0; t = 0.0
while t < DUR:
    root, ch = prog[bar % 4]
    add(t, fbass(root - 12, 3 * B), .55)
    for b in (1, 2): add(t + b * B, pizz(ch[0]) + pizz(ch[1]) + pizz(ch[2]), .16)
    for j, m in enumerate(mel[bar % 8]):
        if m: add(t + j * B, mbox(m), .34); add(t + j * B + B * .5, mbox(m + 12, .6), .07)
    if t >= lift:
        add(t, kick(), .55)
        for b in range(3): add(t + b * B + B * .5, brush(), .12)
    bar += 1; t += 3 * B
for x in kw.get('swish', '').split(','):
    if x: add(float(x) - .25, swish(), .35)
for x in kw.get('chime', '').split(','):
    if x:
        for j, m in enumerate([84, 88, 91, 96]): add(float(x) + j * .06, mbox(m, 1.0), .18)
# soft room: short feedback delay
d = int(.19 * SR); wet = np.zeros(N); wet[d:] = mix[:-d] * .25; mix += lp(wet, 3000)
mix = np.tanh(mix * .9); mix *= .9 / max(1e-6, np.abs(mix).max())
fade = int(.4 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
wavfile.write(out, SR, mix.astype(np.float32)); print('musicbox', out, DUR, BPM)
