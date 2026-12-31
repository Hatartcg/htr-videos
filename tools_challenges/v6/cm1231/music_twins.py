#!/usr/bin/env python3
"""quirky pizzicato + glockenspiel «puzzle page» bed, 116 bpm, + SFX + voice (content-maker 31 Dec 2026, twins / spot-the-difference).
usage: music_twins.py out.wav dur spec...   spec = kind@time  (tick, buzz, chime, stamp, whoosh, stop, clip:path:a0:a1@t, ref@t)"""
import sys, numpy as np, wave, subprocess
SR = 44100
out, DUR = sys.argv[1], float(sys.argv[2])
n = int(SR * DUR); mix = np.zeros(n); rng = np.random.default_rng(11)
BPM = 116; beat = 60 / BPM; bar = 4 * beat
mid = lambda m: 440 * 2 ** ((m - 69) / 12)

def add(sig, at, g=1.0, buf=None):
    b = mix if buf is None else buf
    i = int(at * SR)
    if i >= n or i + len(sig) <= 0: return
    if i < 0: sig = sig[-i:]; i = 0
    sig = sig[: n - i]; b[i:i + len(sig)] += sig * g

def env(L, a=0.004, r=0.2):
    t = np.arange(L) / SR; return np.minimum(1, t / a) * np.exp(-t / r)

def pluck(f, dur=0.45, damp=0.996):  # Karplus-Strong pizzicato
    N = max(2, int(SR / f)); buf = rng.uniform(-1, 1, N); L = int(dur * SR); y = np.zeros(L)
    for i in range(L):
        y[i] = buf[i % N]; buf[i % N] = damp * 0.5 * (buf[i % N] + buf[(i + 1) % N])
    return y * env(L, 0.002, dur / 3)

def glock(f, dur=0.6):
    L = int(dur * SR); t = np.arange(L) / SR
    return (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) + 0.15 * np.sin(2 * np.pi * f * 5.4 * t)) * np.exp(-t * 5)

def tuba(f, dur):
    L = int(dur * SR); t = np.arange(L) / SR
    x = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.25 * np.sin(6 * np.pi * f * t)
    return x * np.minimum(1, t / 0.02) * np.exp(-t * 3)

def snap():
    L = int(0.07 * SR); nz = np.diff(rng.standard_normal(L), prepend=0); return nz * env(L, 0.0005, 0.012)

def soft_kick():
    L = int(0.25 * SR); t = np.arange(L) / SR; f = 55 + 70 * np.exp(-t * 35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)

prog = [(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)]  # C Am F G
mel = [72, 76, 79, 76, 74, 77, 74, 71, 69, 72, 76, 72, 74, 71, 67, 71]
DRUMS_AT = 2.4   # calm cold-open: pizz only
CACHE = {}
def P(m, d=0.4):
    k = (m, d)
    if k not in CACHE: CACHE[k] = pluck(mid(m), d)
    return CACHE[k]
b = 0
while b * bar < DUR:
    ch = prog[b % 4]; t0 = b * bar
    add(tuba(mid(ch[0] - 24), beat * 0.9), t0, 0.32); add(tuba(mid(ch[2] - 24), beat * 0.9), t0 + 2 * beat, 0.28)
    for j in range(8):  # off-beat pizz chords
        if j % 2:
            for m in ch: add(P(m, 0.3), t0 + j * beat / 2, 0.09)
    for j in range(4):
        add(P(mel[(b * 4 + j) % 16], 0.5), t0 + j * beat, 0.16)
        if t0 + j * beat >= DRUMS_AT:
            add(soft_kick(), t0 + j * beat, 0.55 if j % 2 == 0 else 0.0)
            if j % 2: add(snap(), t0 + j * beat, 0.5)
    if b % 2 == 1: add(glock(mid(mel[(b * 4) % 16] + 12)), t0 + 3.5 * beat, 0.12)
    b += 1

sfx = np.zeros(n); VOICE = []
for spec in sys.argv[3:]:
    kind, at = spec.rsplit("@", 1); at = float(at)
    if kind == "tick":
        L = int(0.05 * SR); add(np.sin(2 * np.pi * 2400 * np.arange(L) / SR) * env(L, 0.0005, 0.01), at, 0.5, sfx)
    elif kind == "buzz":
        L = int(0.45 * SR); t = np.arange(L) / SR; add(np.sign(np.sin(2 * np.pi * 110 * t)) * env(L, 0.005, 0.25), at, 0.18, sfx)
    elif kind == "chime":
        for k, m in enumerate((84, 88, 91, 96)): add(glock(mid(m), 0.9), at + k * 0.07, 0.25, sfx)
    elif kind == "stamp":
        L = int(0.2 * SR); t = np.arange(L) / SR; add((rng.standard_normal(L) * 0.5 + np.sin(2 * np.pi * 80 * t)) * np.exp(-t * 25), at, 0.5, sfx)
    elif kind == "whoosh":
        L = int(0.6 * SR); nz = rng.standard_normal(L); w = np.sin(np.linspace(0, np.pi, L)) ** 2
        y = np.zeros(L); s = 0.0; a = np.linspace(0.02, 0.4, L)
        for i in range(L): s += a[i] * (nz[i] - s); y[i] = s
        add(y * w, at, 0.5, sfx)
    elif kind == "stop":
        i = int(at * SR); L = int(0.35 * SR); mix[i:i + L] *= np.linspace(1, 0.0, min(L, n - i)); mix[i + L:i + int(1.0 * SR)] = 0
    elif kind.startswith("clip:"):
        _, pth, a0, a1 = kind.split(":"); VOICE.append((pth, float(a0), float(a1), at, False))
    elif kind == "ref":
        VOICE.append(("audio/ref_htr_word.mp3", 0.0, 99.0, at, True))
    elif kind.startswith("bank:"):
        VOICE.append((kind[5:], 0.0, 99.0, at, True))

duck = np.ones(n); vo = np.zeros(n)
for pth, a0, a1, at, whole in VOICE:
    x = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a0), "-t", str(a1 - a0), "-i", pth, "-af", "highpass=f=75",
                        "-f", "f64le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    x = np.frombuffer(x, dtype=np.float64).copy()
    if not whole:
        f = int(0.02 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    act = np.abs(x) > 0.02 * np.abs(x).max(); x = x / (np.sqrt((x[act] ** 2).mean()) + 1e-9) * 0.13
    i0 = int(at * SR); i1 = min(n, i0 + len(x)); vo[i0:i1] += x[: i1 - i0]; duck[max(0, i0 - 3000):i1 + 3000] = 0.22
duck = np.convolve(duck, np.ones(6000) / 6000, "same")
mix = (mix * duck * 0.30 + sfx * 0.45 + vo) * 0.8
mix[-int(0.3 * SR):] *= np.linspace(1, 0.6, int(0.3 * SR))
mix = np.tanh(mix)
pcm = (np.stack([mix, mix], 1) * 32767 * 0.95).astype(np.int16)
w = wave.open(out + ".raw.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.7:level=false", "-ar", "44100", out], check=True)
