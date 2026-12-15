"""sw_mix.py (copy of mix.py for the stream-week builder sw, 15 Dec 2026: -16 LUFS default, local paths) spec.json out.wav — music bed + real stream audio pieces + voice clips, music ducked under speech, mono, -14 LUFS.
spec: {dur, music, music_gain, clips:[[at, src, s0, s1, gain, fade]], duck:[[t0,t1,level]]}  (15 Dec 2026, content-maker)"""
import sys, json, subprocess, numpy as np, scipy.io.wavfile as w
SR = 48000; sp = json.load(open(sys.argv[1])); N = int(sp['dur'] * SR)
def load(path, s0=None, s1=None):
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', str(s0), '-t', str(s1 - s0)] if s0 is not None else []) + ['-i', path, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
mus = load(sp['music'])[:N]; mus = np.pad(mus, (0, N - len(mus))) * sp.get('music_gain', .5)
env = np.ones(N)
for t0, t1, lv in sp.get('duck', []):
    a, b = int(t0 * SR), int(t1 * SR); env[a:b] = np.minimum(env[a:b], lv)
env = np.convolve(env, np.ones(2400) / 2400, 'same')
out = mus * env
for at, src, s0, s1, g, fd in sp['clips']:
    x = load(src, s0, s1); n = len(x); f = int(fd * SR)
    if f: x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f)
    rms = np.sqrt(np.mean(x ** 2)) + 1e-9; x = x / rms * 0.1 * g        # level-match every piece (~-20 dBFS rms)
    a = int(at * SR); b = min(N, a + n); out[a:b] += x[:b - a]
fin = np.tanh(out * 1.2) / 1.2
w.write('/tmp/sw_mix.wav', SR, fin.astype(np.float32))
subprocess.run(['python3', '/home/claude/htr-videos/tools_challenges/v6/sw_finalize.py', '/tmp/sw_mix.wav', sys.argv[2], str(sp.get('lufs', -16))], check=True); print('mixed', sys.argv[2])
