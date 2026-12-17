# ep48 music: "dojo" — taiko pattern + low brass stabs, C minor, 92 bpm (Flowing Fists = fighting set)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mix_common import *
here = os.path.dirname(os.path.abspath(__file__))
v = load_voice(os.path.join(here, "../../fetch/n48_voice_v3.mp3"))
N = len(v); T = N / SR; m = np.zeros(N + SR * 4); rng = np.random.default_rng(48)
def add(x, at, g):
    i = int(at * SR); x = x[:len(m) - i]; m[i:i + len(x)] += g * x
b = 60 / 92
def taiko(f0, d=.45):
    n = int(d * SR); x = np.arange(n) / SR
    return (np.sin(2 * np.pi * (f0 + 50 * np.exp(-x * 25)) * x) + .25 * rng.standard_normal(n) * np.exp(-x * 60)) * env(n, .002, 7)
def brass(fs, d):
    n = int(d * SR); x = np.arange(n) / SR
    s = sum(osc(f, n, "saw") for f in fs) / len(fs); s = np.convolve(s, np.ones(12) / 12, "same")
    return s * np.minimum(1, x / .03) * np.exp(-x * 3)
pat = [(0, 70, .30), (.75, 90, .14), (1, 70, .22), (1.5, 120, .12), (2, 70, .30), (2.5, 90, .16), (3, 70, .2), (3.5, 140, .12), (3.75, 140, .1)]
roots = [[130.81, 155.56, 196.0], [103.83, 130.81, 155.56], [116.54, 146.83, 174.61], [98.0, 123.47, 146.83]]  # Cm Ab Bb G
bar = 0
while bar * 4 * b < T + 1:
    t0 = bar * 4 * b
    for p, f, g in pat: add(taiko(f), t0 + p * b, g)
    add(brass(roots[bar % 4], b * 1.2), t0, .05); add(brass(roots[bar % 4], b * .5), t0 + 2.5 * b, .035)
    for k in range(8): n = int(.03 * SR); add(rng.standard_normal(n) * env(n, .001, 120), t0 + k * b / 2 + b / 4, .02)
    bar += 1
finish(v, m, os.path.join(here, "mix_v3.wav"), music_gain=1.4)
print(T)
