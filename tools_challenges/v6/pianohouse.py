"""pianohouse.py — procedural 90s piano-house bed (zero credits). New 6 Dec 2026 (content-maker) for the split-flap top-5.
4/4 kick, offbeat open hats, M1-style organ-piano chord stabs (syncopated), walking sub bass, flap-clatter SFX on cue.
python3 pianohouse.py out.wav dur bpm seed [flaps=t,..] [hits=t,..] [stop=t0:t1,..]"""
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
def kick(): t = tt(.32); f = 45 + 110 * np.exp(-t / .025); return np.tanh(1.8 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t / .2)
def clap(): t = tt(.22); return bp(rng.standard_normal(len(t)), 1000, 6000) * (np.exp(-t / .06) + .5 * np.exp(-np.abs(t - .015) / .004))
def hat(o): t = tt(.18 if o else .05); return hp(rng.standard_normal(len(t)), 7500) * np.exp(-t / (.07 if o else .012))
def piano(ms, d=.32):
    t = tt(d + .25); s = 0
    for m in ms:
        f = mtof(m); s = s + (np.sin(2*np.pi*f*t) + .5*np.sin(4*np.pi*f*t)*np.exp(-t/.15) + .25*np.sin(6*np.pi*f*t)*np.exp(-t/.08) + .3*np.sin(2*np.pi*f*1.003*t))
    env = np.exp(-t / .35) * np.minimum(1, t / .002); return lp(s / len(ms) * env, 5000)
def bass(m, d): t = tt(d); f = mtof(m); return lp(np.sin(2*np.pi*f*t) + .4*np.sign(np.sin(2*np.pi*f*t)), 500) * np.minimum(1, t/.004) * np.exp(-t/(d*1.2))
def flap(): # split-flap clatter: 10 tiny clicks
    s = np.zeros(int(.35 * SR))
    for k in range(12):
        t0 = k * .026 + rng.uniform(0, .006); c = hp(rng.standard_normal(int(.008 * SR)), 2500) * np.exp(-np.arange(int(.008*SR)) / (SR*.0015))
        i = int(t0 * SR); s[i:i+len(c)] += c * (1 - k / 14)
    return s
def hit(): t = tt(1.2); return (np.sin(2*np.pi*55*t)*np.exp(-t/.5) + bp(rng.standard_normal(len(t)), 200, 3000)*np.exp(-t/.08)*.6)
# Am - F - C - G house progression, stabs on the off-16ths
PROG = [(45, [69, 72, 76, 79]), (41, [65, 69, 72, 76]), (48, [67, 72, 76, 79]), (43, [67, 71, 74, 79])]
stops = [tuple(map(float, x.split(':'))) for x in kw.get('stop', '').split(',') if x]
STAB = [0, 1.5, 2.5, 3.5]  # beats in the bar
bar = 4 * B
for b in range(int(DUR / bar) + 2):
    t0 = b * bar; root, ch = PROG[b % 4]
    for q in range(4):
        tq = t0 + q * B
        if any(a <= tq < z for a, z in stops): continue
        add(mix, tq, kick(), .55)
        if q in (1, 3): add(mix, tq, clap(), .2)
        add(mix, tq + B / 2, hat(True), .08); add(mix, tq + B / 4, hat(False), .03); add(mix, tq + 3 * B / 4, hat(False), .03)
        add(mix, tq + B / 2, bass(root - 12 + (7 if q == 3 else 0), B * .45), .32)
    for s in STAB:
        ts = t0 + s * B
        if not any(a <= ts < z for a, z in stops): add(mix, ts, piano(ch), .17)
for t in [float(x) for x in kw.get('flaps', '').split(',') if x]: add(fx, t, flap(), .35)
for t in [float(x) for x in kw.get('hits', '').split(',') if x]: add(fx, t, hit(), .45)
y = np.tanh(mix * 1.2) * .8 + fx; y /= max(1e-6, np.abs(y).max() / .9)
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32))
