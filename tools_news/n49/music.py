#!/usr/bin/env python3
# synthetic bed per episode (no samples), ducked under the voice; then ffmpeg loudnorm to -16 LUFS mono.
# usage: python3 music.py <style> voice.wav total_s out_mix.wav
import os, sys, subprocess, numpy as np, soundfile as sf
SR = 44100
style, vpath, total, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[4]
v, sr = sf.read(vpath)
if v.ndim > 1: v = v.mean(1)
assert sr == SR
N = int(total * SR); vv = np.zeros(N); vv[:min(N, len(v))] = v[:N]
t = np.arange(N) / SR; m = np.zeros(N + SR * 4)
def add(x, at, g):
    i = int(at * SR)
    if i >= len(m): return
    m[i:i + len(x)] += g * x[:len(m) - i]
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x * d)
def tone(f, dur, wave='sin', a=.005, d=6.0):
    n = int(dur * SR); x = np.arange(n) / SR
    if wave == 'saw': s = 2 * ((f * x) % 1) - 1
    elif wave == 'sq': s = np.sign(np.sin(2 * np.pi * f * x)) * .6
    elif wave == 'tri': s = 2 * np.abs(2 * ((f * x) % 1) - 1) - 1
    else: s = np.sin(2 * np.pi * f * x) + .3 * np.sin(4 * np.pi * f * x)
    return s * env(n, a, d)
def kick(): n = int(.25 * SR); x = np.arange(n) / SR; f = 50 + 90 * np.exp(-x * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 14)
def hat(rng, d=60): n = int(.06 * SR); return rng.standard_normal(n) * np.exp(-np.arange(n) / SR * d) * .5
def snare(rng): n = int(.18 * SR); x = np.arange(n) / SR; return (rng.standard_normal(n) * .7 + np.sin(2 * np.pi * 190 * x)) * np.exp(-x * 22)
def lp(x, k=8): return np.convolve(x, np.ones(k) / k, 'same')
if style == 'chart':      # ep49: bright 118 bpm synth-pop, D major arps, four-on-floor
    rng = np.random.default_rng(49); bpm = 118; b = 60 / bpm
    prog = [[146.83, 185.0, 220.0], [123.47, 146.83, 185.0], [98.0, 123.47, 146.83], [110.0, 138.59, 164.81]]
    s = 0
    while s * b < total + 1:
        c = prog[(s // 4) % 4]
        add(kick(), s * b, .45); add(hat(rng), s * b + b / 2, .10)
        for k in range(4): add(lp(tone(c[k % 3] * 2, b / 4, 'tri', d=10), 4), s * b + k * b / 4, .09)
        if s % 4 == 0: add(lp(tone(c[0] / 2, b * 4, 'saw', a=.02, d=.6), 30), s * b, .10)
        s += 1
elif style == 'record':   # ep50: 92 bpm minor piano-ish plucks + shaker + clap, A minor
    rng = np.random.default_rng(50); bpm = 92; b = 60 / bpm
    prog = [[220.0, 261.63, 329.63], [174.61, 220.0, 261.63], [196.0, 246.94, 293.66], [164.81, 207.65, 246.94]]
    s = 0
    while s * b < total + 1:
        c = prog[(s // 4) % 4]
        if s % 2 == 0: add(kick(), s * b, .40)
        else: add(snare(rng), s * b, .12)
        for k in range(2): add(hat(rng, 35), s * b + k * b / 2 + b / 4, .07)
        add(tone(c[s % 3], b * .9, 'sin', d=4.5), s * b, .12); add(tone(c[(s + 1) % 3] * 2, b * .5, 'sin', d=7), s * b + b / 2, .06)
        if s % 4 == 0: add(lp(tone(c[0] / 4, b * 4, 'sin', a=.03, d=.4), 10), s * b, .22)
        s += 1
elif style == 'battle':   # ep51: 144 bpm driving bass + taiko-ish toms, F# minor
    rng = np.random.default_rng(51); bpm = 144; b = 60 / bpm
    roots = [92.5, 73.42, 82.41, 69.3]
    s = 0
    while s * b < total + 1:
        r = roots[(s // 8) % 4]
        add(kick(), s * b, .42 if s % 2 == 0 else .25)
        if s % 4 == 2: add(snare(rng), s * b, .14)
        add(lp(tone(r, b * .45, 'sq', d=7), 12), s * b, .11); add(lp(tone(r * 2, b * .2, 'saw', d=12), 6), s * b + b / 2, .06)
        add(hat(rng, 80), s * b + b / 2, .06)
        if s % 8 == 0: add(lp(tone(r * 4, b * 8, 'saw', a=.3, d=.3), 40), s * b, .05)
        if s % 2 == 1: add(tone(r * 16, b * .35, 'sin', d=9), s * b, .05)
        add(hat(rng, 140), s * b + b / 4, .035); add(hat(rng, 140), s * b + 3 * b / 4, .035)
        s += 1
m = m[:N]
e = np.convolve(np.abs(vv), np.ones(int(.08 * SR)) / int(.08 * SR), 'same'); e = e / (e.max() + 1e-9)
duck = 1 - .70 * np.clip(e * 6, 0, 1); duck = np.convolve(duck, np.ones(int(.15 * SR)) / int(.15 * SR), 'same')
m = m * duck * np.minimum(1, t / .05) * np.minimum(1, (total - t) / .6)
m = m / (np.abs(m).max() + 1e-9) * float(os.environ.get('BED', '.30'))
mix = vv + m; mix /= max(1, np.abs(mix).max() / .97)
sf.write(out + '.raw.wav', mix, SR)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out + '.raw.wav', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ac', '1', '-ar', '44100', out], check=True)
import re
for _ in range(4):
    r = subprocess.run(['ffmpeg', '-nostats', '-i', out, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1])
    if abs(I + 16) < 0.3: break
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-af', f'volume={-16 - I:.2f}dB,alimiter=limit=0.89:level=0', '-ac', '1', out + '.g.wav'], check=True)
    import os; os.replace(out + '.g.wav', out)
print('ok', total, I)
