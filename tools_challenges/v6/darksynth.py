"""darksynth.py — procedural darksynth / cyber bed (zero credits). New for HTR 3 Dec 2026 (content-maker), differs from every
earlier bed (lofi/phonk/darbuka/afrohouse/dnb/jersey/breakbeat/batucada/ukg/bossa/harpsichord/chiptune/pizzicato/piano).
python3 darksynth.py out.wav dur bpm seed [hits=t,..] [stutter=t,..] [duck=t0:t1,..] [drop=t] [stop=t0:t1,..] [riser=t,..]
16th saw bass in D minor, gated reverb snare, analog brass stab, square arp, tape-stop + stutter glitches on cue."""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 48000
out, DUR, BPM, SEED = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
kw = dict(a.split('=', 1) for a in sys.argv[5:])
rng = np.random.default_rng(SEED); N = int(DUR * SR); B = 60 / BPM
mix = np.zeros(N); fx = np.zeros(N)
def tt(d): return np.arange(int(d * SR)) / SR
def lp(s, fc): b, a = butter(2, min(fc, SR / 2.2) / (SR / 2)); return lfilter(b, a, s)
def hp(s, fc): b, a = butter(2, fc / (SR / 2), 'high'); return lfilter(b, a, s)
def bp(s, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, s)
def add(buf, t, s, g=1.0):
    i = int(t * SR)
    if i < 0 or i >= N: return
    s = s[:N - i]; buf[i:i + len(s)] += s * g
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def saw(f, t): ph = np.cumsum(np.full(len(t), f) if np.isscalar(f) else f) / SR; return 2 * (ph % 1) - 1
def kick():
    t = tt(.35); f = 45 + 140 * np.exp(-t / .025); return np.tanh(2.2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t / .18)
def snare():
    t = tt(.32); body = np.sin(2 * np.pi * 190 * t) * np.exp(-t / .05); n = bp(rng.standard_normal(len(t)), 1200, 8000)
    gate = (t < .24).astype(float); return (0.6 * body + n * np.exp(-t / .5)) * gate
def hat(): t = tt(.05); return hp(rng.standard_normal(len(t)), 8000) * np.exp(-t / .012)
def bass(m, d):
    t = tt(d); s = saw(mtof(m), t) + .5 * saw(mtof(m) * 1.007, t); env = np.exp(-t / (d * .9)) * np.minimum(1, t / .004)
    return np.tanh(1.4 * (lp(s, 1400) * np.exp(-t / .06) + lp(s, 520) * (1 - np.exp(-t / .06)))) * env
def stab(ms, d):
    t = tt(d); s = sum(saw(mtof(m), t) + saw(mtof(m) * 1.004, t) for m in ms) / len(ms)
    return lp(s, 2400) * np.exp(-t / (d * .6)) * np.minimum(1, t / .01)
def arp(m, d):
    t = tt(d); s = np.sign(np.sin(2 * np.pi * mtof(m) * t)); return lp(s, 3000) * np.exp(-t / .09) * np.minimum(1, t / .002)
PROG = [(50, [62, 65, 69]), (46, [62, 65, 70]), (48, [60, 64, 67]), (45, [61, 64, 69])]   # Dm Bb C A
ARP = [0, 2, 1, 2, 0, 2, 1, 2]
duck = [tuple(map(float, x.split(':'))) for x in kw.get('duck', '').split(',') if x]
stops = [tuple(map(float, x.split(':'))) for x in kw.get('stop', '').split(',') if x]
drop = float(kw.get('drop', 0))
bar = 4 * B; nb = int(DUR / bar) + 2
for b in range(nb):
    t0 = b * bar; root, ch = PROG[b % 4]; full = t0 >= drop
    for q in range(4):
        add(mix, t0 + q * B, kick(), .55 if full else .32)
        if q in (1, 3): add(mix, t0 + q * B, snare(), .3 if full else .16)
    for s in range(16):
        add(mix, t0 + s * B / 4, hat(), .05 + .04 * (s % 2))
        if full or s % 4 == 0: add(mix, t0 + s * B / 4, bass(root - 12 + (12 if s % 8 == 6 else 0), B / 4 * .95), .26)
        add(mix, t0 + s * B / 4, arp(ch[ARP[s % 8]] + 12, B / 4), .07 if full else .05)
    if b % 2 == 0: add(mix, t0, stab(ch, bar * .9), .12)
g = np.ones(N)
for a, b2 in duck: g[int(a * SR):int(b2 * SR)] = .35
for a, b2 in stops: g[int(a * SR):int(b2 * SR)] = 0.0
g = np.convolve(g, np.ones(1200) / 1200, mode='same'); mix *= g
for t in [float(x) for x in kw.get('stutter', '').split(',') if x]:   # glitch: repeat a 1/32 slice 6 times
    i = int(t * SR); L = int(B / 8 * SR)
    if i + L < N:
        sl = mix[i:i + L].copy() * np.hanning(L)
        for k in range(6):
            j = i + k * L
            if j + L < N: mix[j:j + L] = sl * (1 - k * .08)
for t in [float(x) for x in kw.get('hits', '').split(',') if x]:
    s = tt(1.1); f = 40 + 150 * np.exp(-s / .035); boom = np.tanh(3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-s / .5)
    add(fx, t, boom * .8 + hp(rng.standard_normal(len(s)), 2500) * np.exp(-s / .08) * .25, .8)
for t in [float(x) for x in kw.get('riser', '').split(',') if x]:
    s = tt(1.6); x = s / 1.6; f = 300 + 2400 * x ** 2
    add(fx, t - 1.6, (bp(rng.standard_normal(len(s)), 800, 9000) * .5 + .3 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * x ** 2, .22)
for t in [float(x) for x in kw.get('ticks', '').split(',') if x]:
    s = tt(.07); add(fx, t, np.sin(2 * np.pi * 2000 * s) * np.exp(-s / .012), .4)
fade = np.ones(N); fo = int(.3 * SR); fade[-fo:] = np.linspace(1, .5, fo)
y = mix * fade + fx; y /= max(1e-6, np.abs(y).max()) / .9
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32))
