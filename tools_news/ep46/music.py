# ep46 music: "auction room" — celesta/music-box arpeggio F# minor 116 bpm + soft kick + brushed hat (new style; ep45 was pulse bass E minor 104, ep42 marimba 104)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mix_common import *
here = os.path.dirname(os.path.abspath(__file__))
v = load_voice(os.path.join(here, "../../fetch/n46_voice.mp3"))
N = len(v); T = N / SR; m = np.zeros(N + SR * 4); rng = np.random.default_rng(46)
def add(x, at, g):
    i = int(at * SR); x = x[:len(m) - i]; m[i:i + len(x)] += g * x
bpm = 116; b = 60 / bpm
prog = [[185.0, 220.0, 277.18], [146.83, 185.0, 220.0], [164.81, 207.65, 246.94], [138.59, 174.61, 207.65]]  # F#m D E C#
s = 0
while s * b < T + 1:
    at = s * b; ch = prog[(s // 8) % 4]
    for k in range(4):  # 16th arpeggio
        f = ch[(s * 4 + k) % 3] * (2 if k % 2 else 4)
        n = int(.35 * SR); add((osc(f, n) + .3 * osc(f * 2.01, n)) * env(n, .002, 11), at + k * b / 4, .045)
    if s % 2 == 0: n = int(.25 * SR); add(osc(55, n) * env(n, .003, 16) * (1 + 2 * np.exp(-np.arange(n) / SR * 60)), at, .22)
    n = int(.05 * SR); add(rng.standard_normal(n) * env(n, .001, 90), at + b / 2, .03)
    if s % 8 == 0:
        n = int(b * 8 * SR); x = sum(osc(f / 2, n, "tri") for f in ch) / 3
        add(x * np.minimum(1, np.arange(n) / SR / .5) * np.minimum(1, (b * 8 - np.arange(n) / SR) / .5), at, .035)
    s += 1
finish(v, m, os.path.join(here, "mix.wav"), music_gain=1.6)
print(T)
