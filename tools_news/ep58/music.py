# ep58 music: "haunted music box" — E minor music-box arpeggio (bell partials) + soft sine-glide "ghost" lead + brushed hat + soft kick, 100 bpm (new; ep57 heist D minor bass 96, ep56 press A minor 112)
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np, soundfile as sf
from mix_common import *
here = os.path.dirname(os.path.abspath(__file__))
v, _ = sf.read(os.path.join(here, "voice_full.wav"))
if v.ndim > 1: v = v.mean(1)
v = np.concatenate([v, np.zeros(int(.45 * SR))])
N = len(v); T = N / SR; m = np.zeros(N + SR * 4); rng = np.random.default_rng(58)
def add(x, at, g):
    i = int(at * SR); x = x[:len(m) - i]; m[i:i + len(x)] += g * x
bpm = 100; b = 60 / bpm
chords = [[329.63, 392.0, 493.88, 659.25], [261.63, 329.63, 392.0, 523.25], [293.66, 369.99, 440.0, 587.33], [246.94, 311.13, 369.99, 493.88]]  # Em C D B
bass = [82.41, 65.41, 73.42, 61.74]
order = [0, 1, 2, 3, 2, 1, 0, 2]
s = 0
while s * b / 2 < T + 1:
    at = s * b / 2; bar = (s // 8) % 4; f = chords[bar][order[s % 8] % 4] * (2 if s % 8 in (3, 4) else 1)
    n = int(.6 * SR); add((osc(f, n) + .35 * osc(f * 2.76, n) + .15 * osc(f * 5.4, n)) * env(n, .001, 7), at, .045)  # music box
    n = int(.04 * SR); add(rng.standard_normal(n) * env(n, .001, 90), at + b / 4, .012)  # brushed hat
    if s % 8 == 0:
        n = int(.3 * SR); t = np.arange(n) / SR
        add(np.sin(2 * np.pi * (70 * np.exp(-t * 12) + 42) * t) * env(n, .002, 10), at, .22)  # soft kick
        n = int(b * 4 * SR); add(lp(osc(bass[bar], n, "tri"), .06) * np.minimum(1, np.arange(n) / SR / .3), at, .09)
    if s % 16 == 4:  # ghost glide
        n = int(b * 3 * SR); t = np.arange(n) / SR; f0 = chords[bar][3]
        ph = 2 * np.pi * np.cumsum(f0 * (1 + .06 * np.sin(2 * np.pi * 5 * t)) * (1 - .25 * t / t[-1])) / SR
        add(np.sin(ph) * np.sin(np.pi * t / t[-1]) ** 2, at, .03)
    s += 1
finish(v, m, os.path.join(here, "mix.wav"), music_gain=1.6)
print(T)
