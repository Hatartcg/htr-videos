# ep47 music: "sea shanty" 6/8, A minor, dotted-quarter 92 bpm — squeezebox (vibrato saw, filtered) + stomp/clap + plucked bass
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from mix_common import *
here = os.path.dirname(os.path.abspath(__file__))
v = load_voice(os.path.join(here, "../../fetch/n47_voice.mp3"))
N = len(v); T = N / SR; m = np.zeros(N + SR * 4); rng = np.random.default_rng(47)
def add(x, at, g):
    i = int(at * SR); x = x[:len(m) - i]; m[i:i + len(x)] += g * x
e8 = 60 / 92 / 3  # eighth note
chords = [[220.0, 261.63, 329.63], [196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [164.81, 207.65, 246.94]]  # Am G F E
mel = [0, 2, 1, 0, 1, 2]
def box(f, d):
    n = int(d * SR); x = np.arange(n) / SR; vib = 1 + .004 * np.sin(2 * np.pi * 5.5 * x)
    s = (osc(f, n, "saw") * vib + .5 * osc(f * 1.005, n, "saw")) * np.minimum(1, x / .02) * np.minimum(1, (d - x) / .03)
    return np.convolve(s, np.ones(6) / 6, "same")
k = 0
while k * e8 < T + 1:
    at = k * e8; bar = k // 6; ch = chords[bar % 4]; pos = k % 6
    if pos in (0, 3):
        n = int(.18 * SR); x = np.arange(n) / SR
        add(np.sin(2 * np.pi * (60 + 40 * np.exp(-x * 30)) * x) * env(n, .002, 18), at, .30)  # stomp
        add(osc(ch[0] / 2, int(.3 * SR), "tri") * env(int(.3 * SR), .003, 9), at, .14)  # bass
    if pos in (3,):
        n = int(.06 * SR); add(rng.standard_normal(n) * env(n, .001, 70), at, .09)  # clap
    if pos in (1, 2, 4, 5):
        add(sum(box(f, e8 * .85) for f in ch[1:]) / 2, at, .022)  # squeezebox chord hits
    if bar % 2 == 1 and pos % 2 == 0:
        add(box(ch[mel[pos]] * 2, e8 * 1.8), at, .018)  # little tune
    k += 1
finish(v, m, os.path.join(here, "mix.wav"), music_gain=1.5)
print(T)
