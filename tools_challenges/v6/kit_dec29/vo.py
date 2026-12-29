"""vo.py — one take cut at its real silences and laid on the video timeline. lines: [(src0, src1, gap_after)] -> offsets, wav, word list."""
import subprocess, json, numpy as np
from scipy.io import wavfile
SR = 48000
def lay(mp3, lines, tail, out, words=None, lead=.03, scale=1.0):
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', mp3, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    t = lead; off = []; seg = []
    for s0, s1, g in lines:
        s0 = max(0, s0 - .04); s1 = s1 + .07; x = a[int(s0 * SR):int(s1 * SR)].copy(); f = 480; x[:f] *= np.linspace(0, 1, f); x[-f * 2:] *= np.linspace(1, 0, f * 2)
        off.append((t, s0, s1)); seg.append(x); t += len(x) / SR + g
    dur = round((t - lines[-1][2] + tail) * 30) / 30; v = np.zeros(int(dur * SR))
    for (o, _, _), x in zip(off, seg): i = int(o * SR); v[i:i + len(x)] += x[:len(v) - i]
    wavfile.write(out, SR, v.astype(np.float32))
    W = []
    if words:
        for w in json.load(open(words)):
            w = dict(w, s=w['s'] / scale, e=w['e'] / scale)
            for o, s0, s1 in off:
                m = max((w['s'] + w['e']) / 2, min(w['e'] - .03, (w['s'] + w['e']) / 2 + .25))
                if s0 <= m < s1: W.append(dict(w=w['w'], s=round(max(0, w['s'] - s0 + o), 2), e=round(w['e'] - s0 + o, 2), p=w.get('p', .9))); break
    return dur, off, W
def at(off, i, src): o, s0, _ = off[i]; return o + src - s0      # source second -> video second, inside line i
