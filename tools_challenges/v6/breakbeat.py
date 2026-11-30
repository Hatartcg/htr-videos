"""breakbeat.py — procedural breakbeat bed (zero credits). New for HTR on 1 Dec 2026 (differs from lo-fi/phonk/darbuka/afro-house/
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
PROG = [(50, [62, 65, 69]), (46, [62, 65, 70]), (48, [60, 64, 67]), (45, [61, 64, 69])]  # Dm Bb C A
# 2-bar break pattern in 16ths: K kick, S snare, g ghost
PAT = "K.g.S..gK.K.S.g.K.g.S..g..K.S.gS"
bar = 4 * B; st = B / 4; nb = int(DUR / bar) + 2
for b in range(nb):
    t0 = b * bar; root, ch = PROG[b % 4]
    for i in range(16):
        c = PAT[(b % 2) * 16 + i]; t = t0 + i * st
        if c == 'K': add(mix, t, kick(), .75)
        elif c == 'S': add(mix, t, snare(), .5)
        elif c == 'g': add(mix, t, snare(.25), .5)
        add(mix, t, hat(i % 8 == 6), .14 if i % 2 == 0 else .08)
    add(mix, t0, reese(root - 12, bar * .55), .45); add(mix, t0 + bar * .625, reese(root - 12, bar * .3), .4)
    add(mix, t0 + 1.5 * B, stab(ch, B * .6), .16); add(mix, t0 + 3.5 * B, stab(ch, B * .6), .12)
OPEN = float(kw.get('open', 0)); io = int(OPEN * SR)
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
