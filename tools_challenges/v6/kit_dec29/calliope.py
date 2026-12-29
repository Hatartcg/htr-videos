"""calliope.py — procedural fairground waltz (zero credits). New 29 Dec 2026 for the price roller-coaster: 3/4 calliope whistles in G, tuba oom + chord pah-pah,
snare brush, chain-lift clicks while a round is open, rising / falling slide whistle on a reveal, wind on the fog.
python3 calliope.py out.wav dur bpm seed [chain=t0:t1,..] [up=t,..] [down=t,..] [fog=t0:t1] [bell=t,..]"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 48000; out, DUR, BPM, SEED = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]); kw = dict(a.split('=', 1) for a in sys.argv[5:])
rng = np.random.default_rng(SEED); N = int(DUR * SR); B = 60 / BPM; mix = np.zeros(N); fx = np.zeros(N); tt = lambda d: np.arange(int(d * SR)) / SR
def flt(s, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, s)
def add(buf, t, s, g=1.0):
    i = int(t * SR)
    if 0 <= i < N: s = s[:N - i]; buf[i:i + len(s)] += s * g
f = lambda m: 440 * 2 ** ((m - 69) / 12)
def whistle(m, d):
    x = tt(d); vib = 1 + .006 * np.sin(2 * np.pi * 6.2 * x) * np.minimum(1, x / .12); ph = 2 * np.pi * np.cumsum(f(m) * vib) / SR; e = np.minimum(1, x / .018) * np.minimum(1, (d - x) / .05); air = flt(rng.normal(0, 1, len(x)), 1800, 6000) * .05
    return (np.sin(ph) + .32 * np.sin(2 * ph) + .2 * np.sin(3 * ph) + .06 * np.sin(5 * ph) + air) * e
def tuba(m, d=.26): x = tt(d); return np.tanh(1.7 * (np.sin(2 * np.pi * f(m) * x) + .4 * np.sin(4 * np.pi * f(m) * x))) * np.minimum(1, x / .012) * np.exp(-x * 7)
def reed(ms, d=.13): x = tt(d); return sum(np.sin(2 * np.pi * f(m) * x) + .45 * np.sin(4 * np.pi * f(m) * x) + .3 * np.sin(6 * np.pi * f(m) * x) for m in ms) * np.minimum(1, x / .008) * np.exp(-x * 14)
s = tt(.1); brush = flt(rng.normal(0, 1, len(s)), 2500, 9000) * np.exp(-s * 34)
ch = [(43, (59, 62, 67)), (43, (59, 62, 67)), (38, (57, 60, 66)), (38, (57, 60, 66)), (38, (57, 60, 66)), (42, (57, 60, 66)), (43, (59, 62, 67)), (43, (59, 62, 67)), (48, (60, 64, 67)), (48, (60, 64, 67)), (43, (59, 62, 67)), (40, (59, 64, 67)), (45, (57, 61, 67)), (38, (57, 60, 66)), (43, (59, 62, 67)), (38, (57, 60, 66))]
mel = [(79, 1), (78, 1), (79, 1), (83, 2), (79, 1), (81, 1), (80, 1), (81, 1), (84, 2), (81, 1), (78, 1), (79, 1), (81, 1), (86, 1), (84, 1), (81, 1), (83, 1), (81, 1), (79, 1), (74, 3), (76, 1), (79, 1), (84, 1), (88, 2), (84, 1), (83, 1), (86, 1), (83, 1), (79, 2), (76, 1), (81, 1), (85, 1), (81, 1), (84, 1), (81, 1), (78, 1), (79, 1), (83, 1), (86, 1), (91, 1), (90, 1), (86, 1)]
t = 0; bar = 0
while t < DUR:
    r, c = ch[bar % 16]; add(mix, t, tuba(r), .5); add(mix, t, brush, .1)
    for q in (1, 2): add(mix, t + q * B, reed(c), .085); add(mix, t + q * B, brush, .17)
    t += 3 * B; bar += 1
t = 0; i = 0
while t < DUR:
    m, d = mel[i % len(mel)]; add(mix, t, whistle(m, d * B * .92), .2 if (i // len(mel)) % 2 == 0 else .17)
    if i >= len(mel): add(mix, t, whistle(m - 12, d * B * .92), .07)
    t += d * B; i += 1
sp = lambda k: [tuple(map(float, p.split(':'))) for p in kw.get(k, '').split(',') if p]
pt = lambda k: [float(p) for p in kw.get(k, '').split(',') if p]
clk = tt(.05); click = (flt(rng.normal(0, 1, len(clk)), 900, 3800) + .6 * np.sin(2 * np.pi * 420 * clk)) * np.exp(-clk * 95)
for a, b in sp('chain'):
    e = np.ones(N); e[int(a * SR):int(b * SR)] = .16; mix *= np.convolve(e, np.ones(1400) / 1400, 'same'); q = a
    while q < b: add(fx, q, click, .34); q += .115
def slide(a, b, d): x = tt(d); fr = a * (b / a) ** ((x / d) ** .8); ph = 2 * np.pi * np.cumsum(fr * (1 + .012 * np.sin(2 * np.pi * 9 * x))) / SR; return (np.sin(ph) + .2 * np.sin(2 * ph)) * np.minimum(1, x / .03) * np.minimum(1, (d - x) / .1)
wx = tt(.9); wh = flt(rng.normal(0, 1, len(wx)), 300, 2600) * np.sin(np.pi * wx / .9) ** 2
for q in pt('up'): add(fx, q, slide(420, 1500, .62), .24); add(fx, q, wh, .3)
for q in pt('down'): add(fx, q, slide(1500, 330, .72), .24); add(fx, q, wh, .38)
for a, b in sp('fog'): x = tt(b - a); add(fx, a, flt(rng.normal(0, 1, len(x)), 200, 900) * (.5 + .5 * np.sin(2 * np.pi * .8 * x)) * np.minimum(1, np.minimum(x / .3, (b - a - x) / .3)), .16)
for q in pt('bell'): x = tt(.8); add(fx, q, (np.sin(2 * np.pi * 1568 * x) + .5 * np.sin(2 * np.pi * 3950 * x)) * np.exp(-x * 7), .16)
y = mix * .8 + fx; y /= np.abs(y).max() / .9; wavfile.write(out, SR, y.astype(np.float32))
