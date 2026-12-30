#!/usr/bin/env python3
"""synthwave 108 bpm bed + sfx for the STOP challenge (content-maker 30 Dec 2026). usage: music.py out.wav dur ref_clip_start"""
import sys, numpy as np, wave, subprocess
SR = 44100
out, DUR, REF_AT = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
n = int(SR * DUR); mix = np.zeros(n)
BPM = 108; beat = 60 / BPM
t_all = np.arange(n) / SR

def add(sig, at, g=1.0):
    i = int(at * SR)
    if i >= n: return
    sig = sig[: n - i]; mix[i:i + len(sig)] += sig * g

def env(L, a=0.005, r=0.2):
    t = np.arange(L) / SR; e = np.minimum(1, t / a) * np.exp(-t / r); return e

def kick():
    L = int(0.35 * SR); t = np.arange(L) / SR
    f = 50 + 120 * np.exp(-t * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)

def snare():
    L = int(0.4 * SR); t = np.arange(L) / SR
    nz = np.random.default_rng(1).standard_normal(L)
    return (0.6 * nz * np.exp(-t * 14) + 0.4 * np.sin(2 * np.pi * 190 * t) * np.exp(-t * 20))

def hat():
    L = int(0.06 * SR); nz = np.random.default_rng(2).standard_normal(L); nz = np.diff(nz, prepend=0)
    return nz * env(L, 0.001, 0.015)

def saw(f, L):
    t = np.arange(L) / SR; return 2 * ((t * f) % 1) - 1

def lp(x, a=0.15):
    y = np.zeros_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y

chords = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]  # Am F C G
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
bar = 4 * beat
start_drums = 2.0  # hook stays calm: pad + arp only for the first 2 s
k, s, h = kick(), snare(), hat()
b = 0
while b * bar < DUR:
    ch = chords[b % 4]; t0 = b * bar
    L = int(bar * SR)
    pad = sum(saw(mid(m), L) + saw(mid(m) * 1.004, L) for m in ch) / 6
    add(lp(pad, 0.04) * np.minimum(1, np.arange(L) / (0.3 * SR)), t0, 0.22)
    for j in range(8):  # 8th-note bass
        bl = int(beat / 2 * SR); f = mid(ch[0] - 12)
        add(lp(saw(f, bl), 0.08) * env(bl, 0.003, 0.18), t0 + j * beat / 2, 0.30)
    for j in range(16):  # arp
        al = int(beat / 4 * SR); m = ch[j % 3] + 12 * (1 + (j // 3) % 2)
        sq = np.sign(np.sin(2 * np.pi * mid(m) * np.arange(al) / SR))
        add(lp(sq, 0.12) * env(al, 0.002, 0.08), t0 + j * beat / 4, 0.07)
    for j in range(4):
        tb = t0 + j * beat
        if tb >= start_drums:
            add(k, tb, 0.8)
            if j % 2: add(s, tb, 0.35)
            add(h, tb + beat / 2, 0.25)
    b += 1

VOICE = []
# glitch / static bursts and countdown beeps (times passed in by the timeline)
for spec in sys.argv[4:]:
    kind, at = spec.split("@"); at = float(at)
    if kind == "beep":
        L = int(0.18 * SR); add(np.sin(2 * np.pi * 1320 * np.arange(L) / SR) * env(L, 0.002, 0.08), at, 0.35)
    elif kind == "go":
        L = int(0.4 * SR); add(np.sin(2 * np.pi * 1760 * np.arange(L) / SR) * env(L, 0.002, 0.2), at, 0.4)
    elif kind == "static":
        L = int(0.35 * SR); nz = np.random.default_rng(int(at * 100)).standard_normal(L); add(nz * env(L, 0.001, 0.2), at, 0.25)
    elif kind.startswith("clip:"):
        _, pth, a0, a1 = kind.split(":"); VOICE.append((pth, float(a0), float(a1), at))
    elif kind == "stop":  # tape stop: duck everything after
        i = int(at * SR); L = int(0.5 * SR); mix[i:i + L] *= np.linspace(1, 0.15, min(L, n - i))

# his approved lines + the whole showroom line (never cut); music ducked under them
VOICE.append(("audio/ref_htr_word.mp3", 0.0, 99.0, REF_AT))
duck = np.ones(n); vo = np.zeros(n)
for pth, a0, a1, at in VOICE:
    x = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(a0), "-t", str(a1 - a0), "-i", pth, "-af", "highpass=f=75",
                        "-f", "f64le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True).stdout
    x = np.frombuffer(x, dtype=np.float64).copy()
    if pth.endswith("ref_htr_word.mp3"): pass
    else:
        f = int(0.02 * SR); x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    act = np.abs(x) > 0.02 * np.abs(x).max(); x = x / (np.sqrt((x[act] ** 2).mean()) + 1e-9) * 0.16
    i0 = int(at * SR); i1 = min(n, i0 + len(x)); vo[i0:i1] += x[: i1 - i0]; duck[max(0, i0 - 3000):i1 + 3000] = 0.25
duck = np.convolve(duck, np.ones(6000) / 6000, "same")
mix = mix * duck * 0.35 + vo
mix[-int(0.3 * SR):] *= np.linspace(1, 0.6, int(0.3 * SR))
mix = np.tanh(mix)
pcm = (np.stack([mix, mix], 1) * 32767 * 0.95).astype(np.int16)
w = wave.open(out + ".raw.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out + ".raw.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.85", "-ar", "44100", out], check=True)
