"""mixd.py vo.wav music.wav out.wav [mg=.42] [duck=.42] — sidechain-ducked bed under the voice, -14 LUFS, peak-safe."""
import sys, os, subprocess, numpy as np
from scipy.io import wavfile
vo, mu, out = sys.argv[1:4]; kw = dict(a.split('=') for a in sys.argv[4:]); mg = float(kw.get('mg', .42)); dk = float(kw.get('duck', .42))
tmp = os.path.abspath(out) + '.tmp.wav'; sr, v = wavfile.read(vo); _, m = wavfile.read(mu); n = len(v); m = np.pad(m, (0, max(0, n - len(m))))[:n]
e = np.convolve(np.abs(v), np.ones(4800) / 4800, 'same'); act = np.convolve((e > .012).astype(float), np.ones(7200) / 7200, 'same'); g = 1 - (1 - dk) * np.clip(act * 1.3, 0, 1)
v = v / (np.sqrt((v[np.abs(v) > .01] ** 2).mean()) + 1e-9) * .17; y = np.tanh((v + m * mg * g) * 1.05)
wavfile.write(tmp, sr, y.astype(np.float32))
subprocess.run(['python3', os.environ.get('HV', '/home/claude/htr-videos') + '/tools_challenges/v6/finalize_audio.py', tmp, out, '-14'], check=True)
