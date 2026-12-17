"""smoothjazz.py — procedural «weather-channel» smooth jazz-funk bed (zero credits). New 17 Dec 2026 (content-maker) for the sealed
«HTR SEALED FORECAST» reel: Rhodes-style electric piano (Dmaj9-Bm11-Gmaj7-A13), round fingered bass with slides, soft kick on 1/3,
rim click on 2/4, 16th shaker, vibraphone sparkle on cue. Differs from every earlier bed (lounge, bossa, house, garage, funk-slap).
python3 smoothjazz.py out.wav dur bpm seed [stop=t0:t1,..] [ticks=t,..] [chime=t,..] [whoosh=t,..]"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter
SR = 48000
out, DUR, BPM, SEED = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4])
kw = dict(a.split('=', 1) for a in sys.argv[5:])
def lst(k): return [float(x) for x in kw[k].split(',')] if k in kw and kw[k] else []
stops = [tuple(map(float, s.split(':'))) for s in kw.get('stop', '').split(',') if s]
rng = np.random.default_rng(SEED); N = int(DUR * SR); B = 60 / BPM
band = np.zeros(N); drums = np.zeros(N); fx = np.zeros(N)
def tt(d): return np.arange(int(d * SR)) / SR
def add(buf, x, t):
    a = int(t * SR); 
    if a >= N: return
    b = min(N, a + len(x)); buf[a:b] += x[:b - a]
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def rhodes(m, d, v=.18):
    t = tt(d); f = hz(m); env = np.exp(-t * 2.2) * (1 - np.exp(-t * 300))
    x = np.sin(2 * np.pi * f * t + 1.2 * np.exp(-t * 6) * np.sin(2 * np.pi * f * 14 * t)) + .25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 4)
    trem = 1 + .12 * np.sin(2 * np.pi * 4.5 * t); return v * x * env * trem
def bass(m, d, v=.42, slide=0):
    t = tt(d); f = hz(m) * (1 + slide * np.exp(-t * 18)); ph = 2 * np.pi * np.cumsum(f) / SR
    env = np.minimum(1, t * 120) * np.exp(-t * 1.6); x = np.sin(ph) + .3 * np.sin(2 * ph) + .08 * np.sin(3 * ph); return v * x * env
def kick(v=.55):
    t = tt(.32); f = 48 + 90 * np.exp(-t * 28); return v * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
def rim(v=.16):
    t = tt(.06); n = rng.standard_normal(len(t)); return v * (np.sin(2 * np.pi * 1700 * t) * .6 + lfilter(*butter(2, 2500 / (SR / 2), 'high'), n) * .5) * np.exp(-t * 70)
def shaker(v=.05):
    t = tt(.07); n = lfilter(*butter(2, 6000 / (SR / 2), 'high'), rng.standard_normal(len(t))); return v * n * np.sin(np.pi * t / .07) ** 2
def vib(m, v=.14):
    t = tt(1.6); f = hz(m); return v * (np.sin(2 * np.pi * f * t) + .2 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t * 8)) * np.exp(-t * 2.4) * (1 + .3 * np.sin(2 * np.pi * 5.5 * t))
# chords (voicings in MIDI), 1 bar each: Dmaj9, Bm11, Gmaj7, A13
CH = [[62, 66, 69, 73, 76], [59, 62, 66, 69, 76], [55, 59, 62, 66, 69], [57, 61, 66, 67, 71]]
BS = [38, 35, 31, 33]
bar = 4 * B; nb = int(DUR / bar) + 2
for i in range(nb):
    t0 = i * bar; c = CH[i % 4]; r = BS[i % 4]
    for k, m in enumerate(c): add(band, rhodes(m, bar * .9, .11), t0 + k * .012)
    for k, m in enumerate(c[1:4]): add(band, rhodes(m + 12, B * .9, .05), t0 + 2.5 * B + k * .01)       # off-beat comp
    add(band, bass(r, B * 1.4, slide=.06 if i % 2 else 0), t0); add(band, bass(r + 7, B * .6), t0 + 1.5 * B)
    add(band, bass(r + 12, B * .5), t0 + 2.5 * B); add(band, bass(r + 10 if i % 4 == 3 else r + 7, B * .8), t0 + 3 * B)
    for q in range(4):
        tq = t0 + q * B
        if q in (0, 2): add(drums, kick(), tq)
        if q in (1, 3): add(drums, rim(), tq)
        for s in range(4): add(drums, shaker(.045 if s % 2 else .06), tq + s * B / 4 + (B / 4 * .12 if s % 2 else 0))
for t in lst('chime'):
    for k, m in enumerate([86, 90, 93]): add(fx, vib(m, .12), t + k * .07)
for t in lst('ticks'):
    tt_ = tt(.05); add(fx, .22 * np.sin(2 * np.pi * 2200 * tt_) * np.exp(-tt_ * 90), t)
for t in lst('whoosh'):
    d = .45; tt_ = tt(d); n = lfilter(*butter(2, [800 / (SR / 2), 5000 / (SR / 2)], 'band'), rng.standard_normal(len(tt_)))
    add(fx, .25 * n * np.sin(np.pi * tt_ / d) ** 2, t - d * .6)
env = np.ones(N)
for a, b in stops: env[int(a * SR):int(b * SR)] = 0
env = np.convolve(env, np.ones(1200) / 1200, 'same'); drums *= env; band *= (.35 + .65 * env)
mix = band + drums + fx; mix = lfilter(*butter(1, 60 / (SR / 2), 'high'), mix)
mix *= .9 / max(1e-6, np.abs(mix).max())
fo = int(.8 * SR); mix[-fo:] *= np.linspace(1, 0, fo)
wavfile.write(out, SR, mix.astype(np.float32))
print('ok', out, DUR, BPM)
