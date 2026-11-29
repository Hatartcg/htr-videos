"""beds_1130.py — three new procedural music beds (zero credits), 29 Nov 2026 run (for Mon 30 Nov reels).
Styles never used before on HTR: funk (race top-5), pizz (comedy pizzicato stream reel), crime (true-crime pulse news).
python3 beds_1130.py STYLE out.wav dur bpm seed [hits=t,..] [whoosh=t,..] [duck=t0:t1,..] [tick=t0:t1:rate,..] [stop=t,..] [intro=t]"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 48000
STYLE, out, DUR, BPM, SEED = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
kw = dict(a.split('=', 1) for a in sys.argv[6:])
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
def env(t, a, d): return np.minimum(1, t / a) * np.exp(-t / d)
def kick(): t = tt(.25); f = 120 * np.exp(-t / .035) + 48; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .15)
def snare(): t = tt(.18); return (bp(rng.standard_normal(len(t)), 1500, 8000) * .8 + np.sin(2 * np.pi * 190 * t) * .5) * np.exp(-t / .06)
def hat(o=False): t = tt(.12 if o else .04); return hp(rng.standard_normal(len(t)), 7000) * np.exp(-t / (.05 if o else .012))
def ks(m, d, damp=.996):  # Karplus-Strong pluck
    f = mtof(m); n = int(SR / f); buf = rng.uniform(-1, 1, n); outp = np.zeros(int(d * SR))
    for i in range(len(outp)):
        outp[i] = buf[i % n]; buf[i % n] = damp * .5 * (buf[i % n] + buf[(i + 1) % n])
    return outp * np.minimum(1, (d - tt(d)) / .02)
bar = 4 * B; nb = int(DUR / bar) + 1
if STYLE == 'funk':
    PROG = [(52, 'm7'), (52, 'm7'), (57, '7'), (55, 'maj')]  # E-  E-  A7  G
    for b in range(nb):
        t0 = b * bar; r = PROG[b % 4][0]
        for q in range(4):
            add(mix, t0 + q * B, kick(), .75)
            if q % 2: add(mix, t0 + q * B, snare(), .5)
            for s in range(4): add(mix, t0 + q * B + s * B / 4, hat(s == 2), .12 if s % 2 else .08)
        for pos, iv in [(0, 0), (.75, 0), (1.5, 12), (2, 10), (2.5, 7), (3, 0), (3.5, 3)]:  # slap bass
            t = tt(B * .4); s = np.sign(np.sin(2 * np.pi * mtof(r - 24 + iv) * t)) * .5 + np.sin(2 * np.pi * mtof(r - 24 + iv) * t)
            add(mix, t0 + pos * B, lp(s, 900) * env(t, .002, .09), .32)
        for pos in (.5, 1.5, 2.25, 3.5):  # clav chops
            t = tt(B * .2); ch = sum(np.sign(np.sin(2 * np.pi * mtof(r + 12 + iv) * t)) for iv in (0, 3, 7, 10))
            add(mix, t0 + pos * B, bp(ch, 600, 4000) * env(t, .001, .03), .05)
        if b % 2 == 1:  # horn stab
            t = tt(B * .6); h = sum(lp(np.sign(np.sin(2 * np.pi * mtof(r + 12 + iv) * t)), 2500) for iv in (0, 4, 7))
            add(mix, t0 + 3.5 * B, h * env(t, .01, .2), .06)
elif STYLE == 'pizz':
    PROG = [60, 65, 67, 60]  # C F G C, bouncy major
    MEL = [(0, 7), (.5, 4), (1, 0), (1.5, 4), (2, 7), (2.5, 9), (3, 7), (3.5, 5)]
    for b in range(nb):
        t0 = b * bar; r = PROG[b % 4]
        for q in range(4):
            t = tt(.28); tuba = lp(np.sin(2 * np.pi * mtof(r - 24 + (7 if q % 2 else 0)) * t) + .3 * np.sin(4 * np.pi * mtof(r - 24) * t), 600) * env(t, .01, .15)
            add(mix, t0 + q * B, tuba, .35)
            t = tt(.06); wb = bp(rng.standard_normal(len(t)), 1800, 2600) * np.exp(-t / .01)
            add(mix, t0 + q * B + .5 * B, wb, .25)
        for pos, iv in MEL:
            add(mix, t0 + pos * B, ks(r + iv + 12, B * .45, .993), .22)
        if b % 4 == 3:
            t = tt(.4); add(mix, t0 + 3 * B, np.sin(2 * np.pi * mtof(r + 24) * t) * env(t, .005, .1), .08)  # little bell
elif STYLE == 'crime':
    PROG = [45, 45, 41, 43]  # A A F G minor pulse
    for b in range(nb):
        t0 = b * bar; r = PROG[b % 4]
        for e in range(8):  # 8th-note low string ostinato
            t = tt(B * .45); s = sum(2 * ((t * mtof(r + iv) * (1 + .002 * k)) % 1) - 1 for k, iv in enumerate((0, 12)))
            add(mix, t0 + e * B / 2, lp(s, 700 + 300 * (e % 2)) * env(t, .01, .12), .12)
        add(mix, t0, kick(), .55); add(mix, t0 + 2 * B, kick(), .4)
        for q in range(4):
            t = tt(.03); add(mix, t0 + q * B + .5 * B, bp(rng.standard_normal(len(t)), 3000, 6000) * np.exp(-t / .006), .1)  # clock tick
        if b % 2 == 0:
            t = tt(2.5); p = sum(np.sin(2 * np.pi * mtof(r + 12 + iv) * t) for iv in (0, 3, 7)) * env(t, .005, .8)
            add(mix, t0, p, .07)  # low piano
        t = tt(bar); pad = sum(np.sin(2 * np.pi * mtof(r + 24 + iv) * t) for iv in (0, 7)) * np.sin(np.pi * t / bar) ** 2
        add(mix, t0, pad, .025)
intro = float(kw.get('intro', 0)); g = np.ones(N); g[:int(intro * SR)] = .35
for s in kw.get('duck', '').split(','):
    if s: a, b2 = map(float, s.split(':')); g[int(a * SR):int(b2 * SR)] *= .4
for s in kw.get('stop', '').split(','):  # record-stop gap of 0.5 s
    if s: a = float(s); g[int(a * SR):int((a + .5) * SR)] *= .0
mix *= np.convolve(g, np.ones(960) / 960, mode='same')
for s in kw.get('tick', '').split(','):
    if not s: continue
    a, b2, rate = map(float, s.split(':')); t = a
    while t < b2: add(fx, t, np.sin(2 * np.pi * 1800 * tt(.02)) * np.exp(-tt(.02) / .006), .2); t += 1 / rate
for t in [float(x) for x in kw.get('hits', '').split(',') if x]:
    s = tt(.9); add(fx, t, sum(np.sin(2 * np.pi * mtof(m) * s) for m in (67, 71, 74, 79)) / 4 * np.exp(-s / .3) + np.sin(2 * np.pi * 50 * s) * np.exp(-s / .2), .5)
for t in [float(x) for x in kw.get('whoosh', '').split(',') if x]:
    s = tt(.45); x = s / .45; add(fx, t - .4, bp(rng.standard_normal(len(s)), 500, 8000) * np.sin(np.pi * x) ** 2, .22)
fade = np.ones(N); fade[:int(.02 * SR)] = np.linspace(0, 1, int(.02 * SR)); fade[-int(.6 * SR):] = np.linspace(1, .4, int(.6 * SR))
y = mix * fade + fx; y /= max(1e-6, np.abs(y).max()) / .9
wavfile.write(out, SR, np.stack([y, y], 1).astype(np.float32))
