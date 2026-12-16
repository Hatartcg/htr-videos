"""Shared mixing for ep46+ (build_face.py): voice + synth bed, ducked, mono, -16 LUFS."""
import numpy as np, soundfile as sf, subprocess, os
SR = 44100
def load_voice(mp3, lead=0.0, tail=0.45):
    wav = "/tmp/_v_%d.wav" % os.getpid()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ac", "1", "-ar", str(SR), wav], check=True)
    v, _ = sf.read(wav)
    return np.concatenate([np.zeros(int(lead * SR)), v, np.zeros(int(tail * SR))])
def env(n, a, r):
    x = np.arange(n) / SR; return np.minimum(1, x / max(a, 1e-4)) * np.exp(-x * r)
def osc(f, n, kind="sin"):
    x = np.arange(n) / SR; ph = 2 * np.pi * f * x
    if kind == "saw": return 2 * ((f * x) % 1) - 1
    if kind == "sq": return np.sign(np.sin(ph))
    if kind == "tri": return 2 * np.abs(2 * ((f * x) % 1) - 1) - 1
    return np.sin(ph)
def lp(x, a=0.15):  # one-pole low-pass
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y
def finish(v, m, out, music_gain=1.0, duck_depth=0.75):
    N = len(v); m = m[:N] if len(m) >= N else np.pad(m, (0, N - len(m)))
    e = np.convolve(np.abs(v), np.ones(int(.08 * SR)) / int(.08 * SR), "same"); e /= e.max() + 1e-9
    d = 1 - duck_depth * np.clip(e * 6, 0, 1); d = np.convolve(d, np.ones(int(.15 * SR)) / int(.15 * SR), "same")
    t = np.arange(N) / SR; T = N / SR
    m = m * d * np.minimum(1, t / .04) * np.minimum(1, (T - t) / .25 + 0.2)
    mix = v + m * music_gain; mix /= max(1, np.abs(mix).max() / 0.95)
    tmp = out + ".pre.wav"; sf.write(tmp, mix, SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ac", "1", "-ar", "48000", out], check=True)
    os.remove(tmp)
