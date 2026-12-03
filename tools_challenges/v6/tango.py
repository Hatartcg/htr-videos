"""tango.py — procedural tango bed (zero credits). New for HTR 3 Dec 2026 (content-maker) for the auction guess reel:
habanera bass (dotted 3+3+2), staccato string chords on the off-beats, bandoneon-like reed melody in D minor; the band stops on
each countdown (only gavel knocks), comes back on the next lot. python3 tango.py out.wav dur bpm seed [stop=t0:t1,..]
[knock=t,..] [hits=t,..] [duck=t0:t1,..]"""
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
def bp(s, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, s)
def add(buf, t, s, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    s = s[:N - i]; buf[i:i + len(s)] += s * g
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def saw(f, t): return 2 * ((f * t) % 1) - 1
def bass(m, d): t = tt(d); f = mtof(m); return (np.sin(2 * np.pi * f * t) + .3 * saw(f, t)) * np.exp(-t / (d * .7)) * np.minimum(1, t / .004)
def stab(ms, d=.12):
    t = tt(d); s = sum(saw(mtof(m), t) + saw(mtof(m) * 1.005, t) for m in ms) / len(ms); return lp(s, 3000) * np.exp(-t / .05) * np.minimum(1, t / .003)
def reed(m, d):
    t = tt(d); f = mtof(m) * (1 + .006 * np.sin(2 * np.pi * 6 * t)); s = saw(f, t) + .6 * saw(f * 2.003, t)
    return bp(s, 300, 4000) * np.minimum(1, t / .03) * np.minimum(1, (d - t) / .04 + .01)
def knock(): t = tt(.25); return (np.sin(2 * np.pi * 180 * t) * np.exp(-t / .03) + bp(rng.standard_normal(len(t)), 300, 3000) * np.exp(-t / .02)) * 1.0
PROG = [(38, [62, 65, 69]), (43, [62, 67, 70]), (45, [61, 64, 69]), (38, [62, 65, 69])]
MEL = [(0, 74, .75), (.75, 72, .25), (1, 70, .5), (1.5, 69, .5), (2, 67, 1), (3, 69, .5), (3.5, 70, .5)]
stops = [tuple(map(float, x.split(':'))) for x in kw.get('stop', '').split(',') if x]
duck = [tuple(map(float, x.split(':'))) for x in kw.get('duck', '').split(',') if x]
bar = 4 * B
for b in range(int(DUR / bar) + 2):
    t0 = b * bar; root, ch = PROG[b % 4]
    for pos in (0, 1.5, 2, 3): add(mix, t0 + pos * B, bass(root - 12 + (7 if pos == 2 else 0), B * .6), .42)
    for pos in (1, 2.5, 3.5): add(mix, t0 + pos * B, stab(ch), .2)
    if b % 2 == 0:
        for pos, m, d in MEL: add(mix, t0 + pos * B, reed(m - (12 if b % 4 == 2 else 0), d * B), .09)
g = np.ones(N)
for a, b2 in stops: g[int(a * SR):int(b2 * SR)] = 0.0
for a, b2 in duck: g[int(a * SR):int(b2 * SR)] = np.minimum(g[int(a * SR):int(b2 * SR)], .5)
g = np.convolve(g, np.ones(1600) / 1600, mode='same'); mix *= g
for t in [float(x) for x in kw.get('knock', '').split(',') if x]: add(fx, t, knock(), .7)
for t in [float(x) for x in kw.get('hits', '').split(',') if x]: add(fx, t, stab([50, 57, 62, 65, 69], .5), .6)
fade = np.ones(N); fo = int(.3 * SR); fade[-fo:] = np.linspace(1, .5, fo)
y = mix * fade + fx; y /= max(1e-6, np.abs(y).max()) / .9
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32))
