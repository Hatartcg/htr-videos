"""jerseyclub.py (2 Dec 2026, from breakbeat.py) — procedural breakbeat bed (zero credits). New for HTR on 1 Dec 2026 (differs from lo-fi/phonk/darbuka/afro-house/
piano/cinematic/synth-pop/chiptune/dnb/dembow/funk/pizzicato/true-crime/bossa/UK garage). ~132 bpm syncopated break
(kick-snare "think" pattern + ghost snares + open hats), reese-style detuned bass, minor stab chords.
Old-film section: everything through a low-pass + vinyl crackle until `open=t`, then the full band slams in.
python3 breakbeat.py out.wav dur bpm seed [open=t] [hits=t,..] [whoosh=t,..] [riser=t0:t1] [duck=t0:t1,..]"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 48000
out, DUR, BPM, SEED = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
kw = dict(a.split('=', 1) for a in sys.argv[5:])
rng = np.random.default_rng(SEED); N = int(DUR * SR); B = 60 / BPM
mix = np.zeros(N); fx = np.zeros(N)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(s, f): b, a = butter(2, f / (SR / 2), 'low'); return lfilter(b, a, s)
def hp(s, f): b, a = butter(2, f / (SR / 2), 'high'); return lfilter(b, a, s)
def bp(s, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, s)
def add(buf, t, s, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    s = s[:N - i]; buf[i:i + len(s)] += s * g
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def kick(): t = tt(.3); f = 140 * np.exp(-t / .03) + 48; return np.tanh(1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .2))
def snare(g=1): t = tt(.22); return (bp(rng.standard_normal(len(t)), 900, 9000) * .9 + np.sin(2 * np.pi * 190 * t) * .6) * np.exp(-t / .07) * g
def hat(o=False): t = tt(.25 if o else .05); return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t / (.08 if o else .012))
def reese(m, d):
    t = tt(d); f = mtof(m); s = sum(2 * ((t * f * k) % 1) - 1 for k in (1, 1.006, .994)) / 3
    return lp(s, 500) * np.minimum(1, t / .01) * np.minimum(1, (d - t) / .03)
def stab(ms, d):
    t = tt(d); s = sum(np.sign(np.sin(2 * np.pi * mtof(m) * t)) * .5 + np.sin(2 * np.pi * mtof(m) * t) for m in ms) / len(ms)
    return lp(s, 2400) * np.exp(-t / .18)
PROG = [(53, [65, 69, 72, 76]), (52, [64, 67, 71, 74]), (50, [62, 65, 69, 72]), (48, [60, 64, 67, 71])]  # Fmaj7 Em7 Dm7 Cmaj7
def pluck(ms, d):
    t = tt(d); s = sum(np.sin(2 * np.pi * mtof(m) * t) + .35 * np.sin(4 * np.pi * mtof(m) * t) for m in ms) / len(ms)
    return s * np.exp(-t / .09)
def chop(m, d):  # bright detuned square "chop" (stands in for the classic vocal chop)
    t = tt(d); f = mtof(m); s = sum(np.sign(np.sin(2 * np.pi * f * k * t)) for k in (1, 1.008)) / 2
    return bp(s, 500, 5000) * np.exp(-t / .07)
def clap():
    t = tt(.2); n = rng.standard_normal(len(t)); env = sum(np.exp(-np.maximum(0, t - o) / .012) * (t >= o) for o in (0, .011, .022)) * .6 + np.exp(-t / .09) * .4
    return bp(n, 900, 6000) * env
KP = [0, 3, 6, 8, 11, 12, 13, 14]   # jersey club bounce (16ths), last beat = triple kick
bar = 4 * B; st = B / 4; nb = int(DUR / bar) + 2
for b in range(nb):
    t0 = b * bar; root, ch = PROG[b % 4]
    for i in range(16):
        t = t0 + i * st
        if i in KP: add(mix, t, kick(), .62 if i < 12 else .48)
        if i in (4, 12): add(mix, t, clap(), .42)
        add(mix, t, hat(i % 4 == 2), .10 if i % 2 == 0 else .06)
    for k, i in enumerate((0, 3, 6, 10)):
        add(mix, t0 + i * st, pluck(ch, st * 2.5), .16)
    for i in (2, 7, 9, 15):
        add(mix, t0 + i * st, chop(ch[-1] + 12, st * .9), .08)
    add(mix, t0, reese(root - 12, bar * .45), .30); add(mix, t0 + bar * .5, reese(root - 12, bar * .4), .26)
OPEN = float(kw.get('open', 0)); io = int(OPEN * SR)
for s in kw.get('lpf', '').split(','):
    if s:
        a, b2 = map(float, s.split(':')); i0, i1 = int(a * SR), int(b2 * SR); mix[i0:i1] = lp(lp(mix[i0:i1], 700), 700) * 1.3
if io > 0:
    pre = lp(lp(mix[:io], 900), 900) * 1.2
    pre += hp(rng.standard_normal(io), 3000) * .012 + (rng.random(io) > .9995) * rng.standard_normal(io) * .25  # vinyl crackle
    mix[:io] = pre
g = np.ones(N)
for s in kw.get('duck', '').split(','):
    if s: a, b2 = map(float, s.split(':')); g[int(a * SR):int(b2 * SR)] *= .4
mix *= np.convolve(g, np.ones(1200) / 1200, mode='same')
for t in [float(x) for x in kw.get('hits', '').split(',') if x]:
    s = tt(1.4); add(fx, t, np.tanh(2 * np.sin(2 * np.pi * (40 + 60 * np.exp(-s / .05)) * s)) * np.exp(-s / .5) * .9 + hp(rng.standard_normal(len(s)), 2000) * np.exp(-s / .25) * .4, .7)
for t in [float(x) for x in kw.get('whoosh', '').split(',') if x]:
    s = tt(.4); x = s / .4; add(fx, t - .35, bp(rng.standard_normal(len(s)), 600, 9000) * np.sin(np.pi * x) ** 2, .2)
if kw.get('riser'):
    a, b2 = map(float, kw['riser'].split(':')); s = tt(b2 - a); x = s / (b2 - a)
    add(fx, a, (bp(rng.standard_normal(len(s)), 800, 8000) * .5 + np.sin(2 * np.pi * np.cumsum(200 + 1400 * x ** 2) / SR) * .3) * x ** 2, .45)
fade = np.ones(N); fade[:int(.02 * SR)] = np.linspace(0, 1, int(.02 * SR))
y = mix * fade + fx; y /= max(1e-6, np.abs(y).max()) / .9
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32))
