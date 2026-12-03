"""citypop.py — procedural city-pop / nu-disco bed (zero credits). New for HTR 3 Dec 2026 (content-maker) for the receipt
top-10 reel: four-on-the-floor kick, octave-jumping disco bass, Rhodes 7th chords, muted funk guitar 16ths, receipt-printer
ticks on cue. python3 citypop.py out.wav dur bpm seed [ticks=t,..] [hits=t,..] [stop=t0:t1,..] [duck=t0:t1,..]"""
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
def kick(): t = tt(.3); f = 50 + 120 * np.exp(-t / .03); return np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t / .16)
def clap(): t = tt(.2); return bp(rng.standard_normal(len(t)), 900, 5000) * (np.exp(-t / .05) + .4 * np.exp(-np.abs(t - .012) / .004))
def hat(o=False): t = tt(.16 if o else .04); return hp(rng.standard_normal(len(t)), 8000) * np.exp(-t / (.06 if o else .01))
def bass(m, d):
    t = tt(d); f = mtof(m); s = np.sign(np.sin(2 * np.pi * f * t)) * .5 + np.sin(2 * np.pi * f * t)
    return lp(s, 900) * np.exp(-t / (d * .8)) * np.minimum(1, t / .003)
def rhodes(ms, d):
    t = tt(d + .2); s = sum(np.sin(2 * np.pi * mtof(m) * t) * (1 + .3 * np.sin(2 * np.pi * 5 * t)) + .3 * np.sin(4 * np.pi * mtof(m) * t) * np.exp(-t / .1) for m in ms)
    return s / len(ms) * np.exp(-t / (d * .9)) * np.minimum(1, t / .005)
def gtr(m): t = tt(.07); return bp(np.sign(np.sin(2 * np.pi * mtof(m) * t)) + .3 * rng.standard_normal(len(t)), 700, 3500) * np.exp(-t / .02)
PROG = [(41, [64, 67, 69, 72]), (40, [62, 64, 67, 71]), (38, [60, 64, 65, 69]), (43, [62, 65, 67, 71])]  # Fmaj7 Em7 Dm7 G7(sus)
stops = [tuple(map(float, x.split(':'))) for x in kw.get('stop', '').split(',') if x]
duck = [tuple(map(float, x.split(':'))) for x in kw.get('duck', '').split(',') if x]
bar = 4 * B
for b in range(int(DUR / bar) + 2):
    t0 = b * bar; root, ch = PROG[b % 4]
    for q in range(4):
        add(mix, t0 + q * B, kick(), .5)
        if q in (1, 3): add(mix, t0 + q * B, clap(), .22)
        add(mix, t0 + q * B + B / 2, hat(True), .07)
        for e in (0, .5): add(mix, t0 + q * B + e * B, bass(root - 12 + (12 if e else 0), B * .45), .3)
    for s in range(16):
        add(mix, t0 + s * B / 4, hat(), .035)
        if s % 4 in (1, 3): add(mix, t0 + s * B / 4, gtr(ch[s % 3] + 12), .05)
    add(mix, t0, rhodes(ch, B * 1.6), .14); add(mix, t0 + 2.5 * B, rhodes(ch, B * 1.2), .1)
g = np.ones(N)
for a, b2 in stops: g[int(a * SR):int(b2 * SR)] = 0.0
for a, b2 in duck: g[int(a * SR):int(b2 * SR)] = np.minimum(g[int(a * SR):int(b2 * SR)], .45)
g = np.convolve(g, np.ones(1600) / 1600, mode='same'); mix *= g
for t in [float(x) for x in kw.get('ticks', '').split(',') if x]:   # receipt printer burst
    s = tt(.3); add(fx, t, bp(rng.standard_normal(len(s)), 2500, 7000) * (np.sin(2 * np.pi * 60 * s) > 0) * np.exp(-s / .2), .18)
for t in [float(x) for x in kw.get('hits', '').split(',') if x]: add(fx, t, rhodes([48, 55, 64, 67, 71], .9), .7)
for t in [float(x) for x in kw.get('clock', '').split(',') if x]:
    s = tt(.08); add(fx, t, np.sin(2 * np.pi * 1600 * s) * np.exp(-s / .012), .45)
fade = np.ones(N); fo = int(.3 * SR); fade[-fo:] = np.linspace(1, .5, fo)
y = mix * fade + fx; y /= max(1e-6, np.abs(y).max()) / .9
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32))
