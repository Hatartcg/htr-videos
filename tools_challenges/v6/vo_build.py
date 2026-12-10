"""vo_build.py — place pieces of ONE ElevenLabs take (keep-ranges squeeze pauses, optional atempo) plus approved bank clips
on the final timeline, and write the matching word list (EL word times mapped through cuts + tempo). Zero credits. 10 Dec 2026.
python3 vo_build.py plan.json voice.wav words.json
plan: {"take": mp3, "words": [{text,start,end},..] (EL alignment), "tempo": 1.07, "dur": 40,
       "pieces": [{"at": t, "keep": [[a,b],..]}], "clips": [{"src": mp3, "s0": a, "s1": b, "at": t, "words": [[w, rel_s, rel_e],..]}]}"""
import json, sys, subprocess, numpy as np, scipy.io.wavfile as w
SR = 48000
plan = json.load(open(sys.argv[1])); OUTW, OUTJ = sys.argv[2], sys.argv[3]
def load(path, s0=None, s1=None, tempo=1.0):
    af = [] if abs(tempo - 1) < 1e-3 else ['-af', f'atempo={tempo}']
    cmd = ['ffmpeg', '-v', 'error'] + (['-ss', str(s0), '-t', str(s1 - s0)] if s0 is not None else []) + ['-i', path] + af + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).copy()
def fade(a, fi=.008, fo=.025):
    n1, n2 = min(len(a), int(fi * SR)), min(len(a), int(fo * SR)); a[:n1] *= np.linspace(0, 1, n1); a[len(a) - n2:] *= np.linspace(1, 0, n2); return a
def rms_db(a):
    l = np.abs(a) > .01; return 20 * np.log10(np.sqrt(np.mean(a[l] ** 2)) + 1e-9) if l.any() else -99
N = int(plan['dur'] * SR); out = np.zeros(N); words = []; tempo = plan.get('tempo', 1.0)
EW = [x for x in plan['words'] if not x['text'].startswith('[')]
for p in plan['pieces']:
    t = p['at']
    for a, b in p['keep']:
        seg = fade(load(plan['take'], a, b, tempo)); seg *= 10 ** ((-19 - rms_db(seg)) / 20)
        i = int(t * SR); seg = seg[:max(0, N - i)]; out[i:i + len(seg)] += seg
        for x in EW:
            mid = (x['start'] + x['end']) / 2
            if a <= mid < b: words.append({'w': x['text'].strip('،.؟!…:'), 's': round(t + (max(x['start'], a) - a) / tempo, 2), 'e': round(t + (min(x['end'], b) - a) / tempo, 2)})
        t += (b - a) / tempo
    print('piece at', p['at'], 'ends', round(t, 2))
for c in plan.get('clips', []):
    seg = fade(load(c["src"], c.get("s0"), c.get("s1")), .005, .04); seg *= 10 ** ((-19 - rms_db(seg)) / 20)
    i = int(c['at'] * SR); seg = seg[:max(0, N - i)]; out[i:i + len(seg)] += seg
    for ww, rs, re_ in c.get('words', []): words.append({'w': ww, 's': round(c['at'] + rs, 2), 'e': round(c['at'] + re_, 2)})
    print('clip', c['src'].split('/')[-1], 'at', c['at'], 'ends', round(c['at'] + len(seg) / SR, 2))
words.sort(key=lambda x: x['s'])
w.write(OUTW, SR, out.astype(np.float32)); json.dump(words, open(OUTJ, 'w'), ensure_ascii=False)
print('words', len(words), 'last', words[-1])
