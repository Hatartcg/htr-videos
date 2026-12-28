# ep57 music: "heist" — plucked bass ostinato D minor 96 bpm + clock tick-tock + low tom on bars + soft string pad (new; ep56 press A minor arpeggio 112, ep46 celesta F# minor 116)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, soundfile as sf
from mix_common import *
here = os.path.dirname(os.path.abspath(__file__))
v, _ = sf.read(os.path.join(here, "voice_full.wav"))
if v.ndim > 1: v = v.mean(1)
v = np.concatenate([v, np.zeros(int(.45 * SR))])
N = len(v); T = N / SR; m = np.zeros(N + SR * 4); rng = np.random.default_rng(57)
def add(x, at, g):
    i = int(at * SR); x = x[:len(m) - i]; m[i:i + len(x)] += g * x
bpm = 96; b = 60 / bpm
roots = [73.42, 73.42, 58.27, 65.41]  # D D Bb C (bass)
pads = [[146.83, 174.61, 220.0], [146.83, 174.61, 220.0], [116.54, 146.83, 174.61], [130.81, 164.81, 196.0]]
patt = [1, 0, 1.5, 1, 0, 1, 2, 1.5]  # octave multipliers per 8th (0 = rest)
s = 0
while s * b / 2 < T + 1:
    at = s * b / 2; bar = (s // 8) % 4; r = roots[bar]; p = patt[s % 8]
    if p:
        n = int(.22 * SR); f = r * p
        add((osc(f, n, "tri") + .4 * osc(f * 2, n)) * env(n, .002, 14), at, .10)
    n = int(.03 * SR); add(rng.standard_normal(n) * env(n, .0005, 160) * (1 if s % 2 == 0 else .6), at, .035)  # tick / tock
    if s % 8 == 0:
        n = int(.35 * SR); t = np.arange(n) / SR
        add(np.sin(2 * np.pi * (90 * np.exp(-t * 8) + 45) * t) * env(n, .002, 9), at, .25)  # low tom
        n = int(b * 4 * SR); x = sum(osc(f, n, "tri") for f in pads[bar]) / 3
        add(lp(x, .08) * np.minimum(1, np.arange(n) / SR / .6) * np.minimum(1, (b * 4 - np.arange(n) / SR) / .6), at, .05)
    s += 1
finish(v, m, os.path.join(here, "mix.wav"), music_gain=1.6)
print(T)
