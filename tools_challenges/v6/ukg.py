"""ukg.py — procedural UK-garage 2-step bed (zero credits). New for HTR on 30 Nov 2026 (differs from afro-house, chiptune,
DnB, dembow, funk, pizzicato, trap, darbuka, taiko, piano, lofi, phonk, synth-pop, cine, swing, house beds).
python3 ukg.py out.wav dur bpm seed [ticks=t,...] [hits=t,...] [whoosh=t,...] [duck=t0:t1,...] [drop=t] [stop=t0:t1,...]
Shuffled 2-step kick (beats 1 and the 'and' of 3), snare/clap on 2 and 4, swung 16th hats, reese-ish sub bass,
chopped organ stabs (F minor 7th chords). stop=a:b mutes the beat (countdown) leaving only the pad."""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 48000
out, DUR, BPM, SEED = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
kw = {}
for a in sys.argv[5:]:
    k, v = a.split('=', 1); kw[k] = v
rng = np.random.default_rng(SEED); N = int(DUR * SR); B = 60 / BPM; SW = .17 * B / 4   # 16th swing offset
beat = np.zeros(N); pad = np.zeros(N); fx = np.zeros(N)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(s, fc): b, a = butter(2, fc / (SR / 2)); return lfilter(b, a, s)
def hp(s, fc): b, a = butter(2, fc / (SR / 2), 'high'); return lfilter(b, a, s)
def bp(s, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, s)
def add(buf, t, s, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    s = s[:N - i]; buf[i:i + len(s)] += s * g
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def kick():
    t = tt(.35); f = 50 + 120 * np.exp(-t / .025); return np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t / .18)
def clap():
    t = tt(.25); n = bp(rng.standard_normal(len(t)), 900, 6000)
    env = sum(np.exp(-np.maximum(0, t - d) / .012) * (t >= d) for d in (0, .011, .022)) / 2 + .5 * np.exp(-t / .09)
    return n * env
def hat(o=False): t = tt(.16 if o else .04); return hp(rng.standard_normal(len(t)), 8000) * np.exp(-t / (.05 if o else .012))
def sub(m, d):
    t = tt(d); f = mtof(m); s = np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.006 * t + 1) + .3 * np.sign(np.sin(2 * np.pi * f * .5 * t))
    return lp(np.tanh(1.2 * s), 220) * np.minimum(1, t / .005) * np.exp(-t / (d * 1.5))
def organ(ms, d=.22):
    t = tt(d); s = sum(np.sin(2 * np.pi * mtof(m) * t) + .5 * np.sin(4 * np.pi * mtof(m) * t) + .25 * np.sin(6 * np.pi * mtof(m) * t) for m in ms)
    return lp(s / len(ms), 3500) * np.exp(-t / .09) * np.minimum(1, t / .003)
def padc(ms, d):
    t = tt(d); s = sum(np.sin(2 * np.pi * mtof(m) * t + .3 * np.sin(2 * np.pi * .4 * t)) for m in ms) / len(ms)
    return lp(s, 1800) * np.minimum(1, t / .4) * np.minimum(1, (d - t) / .4)
CH = [[53, 56, 60, 63], [49, 53, 56, 60], [51, 55, 58, 62], [48, 51, 55, 58]]   # Fm7 Dbmaj7 Eb7 Cm7
BASS = [41, 37, 39, 36]
duck = [tuple(map(float, s.split(':'))) for s in kw.get('duck', '').split(',') if s]
stops = [tuple(map(float, s.split(':'))) for s in kw.get('stop', '').split(',') if s]
drop = float(kw.get('drop', 0))
bar = 4 * B; nb = int(DUR / bar) + 1
for b in range(nb):
    t0 = b * bar; c = b % 4; full = t0 >= drop
    add(pad, t0, padc(CH[c], bar + .3), .16)
    for pos in (0, 2.5):
        add(beat, t0 + pos * B, kick(), .6 if full else .35)
    for pos in (1, 3): add(beat, t0 + pos * B, clap(), .32)
    for s in range(16):
        add(beat, t0 + s * B / 4 + (SW if s % 2 else 0), hat(s % 4 == 2), .07 + .04 * (s % 4 == 2))
    if full:
        for pos, d in ((0, 1.2), (1.75, .5), (2.5, 1.0), (3.5, .4)): add(beat, t0 + pos * B, sub(BASS[c], d * B), .42)
    for pos in (.75, 1.5 + SW / B, 3.25):
        add(beat, t0 + pos * B, organ([m + 12 for m in CH[c]]), .17)
g = np.ones(N)
for a, b2 in duck: g[int(a * SR):int(b2 * SR)] = .45
gb = g.copy()
for a, b2 in stops: gb[int(a * SR):int(b2 * SR)] = 0.0
k = np.ones(1200) / 1200; g = np.convolve(g, k, 'same'); gb = np.convolve(gb, k, 'same')
mix = beat * gb + pad * g * 1.6
for t in [float(x) for x in kw.get('ticks', '').split(',') if x]:
    s = tt(.08); add(fx, t, np.sin(2 * np.pi * 1500 * s) * np.exp(-s / .02) + .4 * hat()[:len(s)] if len(hat()) >= len(s) else np.sin(2 * np.pi * 1500 * s) * np.exp(-s / .02), .5)
for t in [float(x) for x in kw.get('hits', '').split(',') if x]:
    s = tt(.9); f = 44 + 140 * np.exp(-s / .04); boom = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-s / .4)
    add(fx, t, boom * .8 + bp(rng.standard_normal(len(s)), 400, 7000) * np.exp(-s / .1) * .3, .8)
for t in [float(x) for x in kw.get('whoosh', '').split(',') if x]:
    s = tt(.45); x = s / .45; add(fx, t - .4, bp(rng.standard_normal(len(s)), 600, 8000) * np.sin(np.pi * x) ** 2, .22)
fade = np.ones(N); fo = int(.3 * SR); fade[-fo:] = np.linspace(1, .6, fo); fade[:960] = np.linspace(0, 1, 960)
y = mix * fade + fx; y /= max(1e-6, np.abs(y).max()) / .9
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32))
