"""heist_music.py — numpy «heist noir» bed for heist_guess (30 Dec 2026): 104 bpm clock-tick hats, sub pulse, D minor pizzicato
ostinato, a riser into the options and a stop-hit on the power cut. Ducks under the voice. python3 heist_music.py vo.wav timing.json out.wav"""
import sys, json, numpy as np
from scipy.io import wavfile
SR = 48000
vo_sr, vo = wavfile.read(sys.argv[1]); vo = vo.astype(np.float32); vo = vo if vo.ndim == 1 else vo.mean(1)
TM = json.load(open(sys.argv[2])); N = int(TM['dur'] * SR); m = np.zeros(N, np.float32)
BPM = 104; b = 60 / BPM; t = np.arange(N) / SR
def env(n, a=.004, d=.25):
    x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x / d)
def add(sig, at, g=1.0):
    i = int(at * SR); n = min(len(sig), N - i)
    if n > 0 and i >= 0: m[i:i + n] += sig[:n] * g
def tone(f, dur, d=.2, h=(1, .5, .25)):
    x = np.arange(int(dur * SR)) / SR; return sum(a * np.sin(2 * np.pi * f * (k + 1) * x) for k, a in enumerate(h)) * env(len(x), .003, d)
rng = np.random.default_rng(7)
def tick(): n = int(.04 * SR); return rng.standard_normal(n) * env(n, .0005, .008)
D = [146.83, 174.61, 220.0, 174.61, 146.83, 220.0, 196.0, 164.81]
k = 0; beat = 0.0
while beat < TM['dur'] - .3:
    stop = TM['power'] <= beat < TM['power'] + .9 or beat >= TM['room']
    if not stop:
        add(tick(), beat, .10); add(tick(), beat + b / 2, .05)
        if k % 2 == 0: add(tone(55 if (k // 8) % 2 == 0 else 49, .5, .3, (1, .2)), beat, .5)
        add(tone(D[k % 8] * 2, .25, .09, (1, .3, .1)), beat + b / 2, .16)
    k += 1; beat += b
hit = tone(73.4, 1.2, .5, (1, .6, .4, .2)) + rng.standard_normal(int(1.2 * SR)) * env(int(1.2 * SR), .001, .08) * .3
add(hit, TM['power'], .7); add(hit, TM['fail'], .5); add(hit, TM['police'], .4)
r0, r1 = TM['l5'] - 1.6, TM['l5']; x = np.arange(int((r1 - r0) * SR)) / SR; add(rng.standard_normal(len(x)) * (x / x[-1]) ** 2 * .12, r0)
for c in (TM['ob'], TM['oc']): add(tone(440, .3, .12), c, .2)
for i in range(3): add(tone(880, .15, .05, (1,)), TM['l6'] + i, .25)
ch = [293.66, 349.23, 440.0]; add(sum(tone(f, 3, 1.2, (1, .3)) for f in ch), TM['room'], .18)
# duck under voice
vo = vo[:N] if len(vo) >= N else np.pad(vo, (0, N - len(vo)))
e = np.convolve(np.abs(vo), np.ones(2400) / 2400, 'same'); duck = 1 - .6 * np.clip(e / (e.max() * .15 + 1e-9), 0, 1)
m = m / (np.abs(m).max() + 1e-9) * .5 * duck
out = vo / (np.abs(vo).max() + 1e-9) * .92 + m * .55
out = out / max(1.0, np.abs(out).max() / .97)
wavfile.write(sys.argv[3], SR, out.astype(np.float32))
