"""words_map.py — final-timeline word list from ASR words + silence-based speech spans (zero credits). 29 Nov 2026.
Whisper word times on ElevenLabs takes drift 0.3–0.7 s early and the drift changes line to line, so each piece's ASR words
are linearly mapped onto that piece's REAL speech span (from silencedetect) and placed at its offset in the final video.
python3 words_map.py pieces.json out.json
pieces: [{asr: file.json, i0, i1 (word index range, inclusive), real: [s, e] (speech span in the source), s0 (piece start in source), at},
         {showroom: at} (the approved clip ref_htr_word 0.185–3.03, 7 words evenly)]"""
import json, sys
out = []
for p in json.load(open(sys.argv[1])):
    if 'showroom' in p:
        ws = ['في', 'معرضنا', 'في', 'أبحر', 'الجنوبية', 'في', 'العليا', 'سكوير']
        for i, w in enumerate(ws): out.append({'w': w, 's': round(p['showroom'] + .05 + i * .345, 2), 'e': round(p['showroom'] + .05 + i * .345 + .32, 2), 'p': .95})
        continue
    W = json.load(open(p['asr']))[p['i0']:p['i1'] + 1]
    a_s, a_e = W[0]['s'], max(W[-1]['e'], W[0]['s'] + .1); rs, re_ = p['real']
    f = lambda x: p['at'] + (rs - p['s0']) + (x - a_s) / (a_e - a_s) * (re_ - rs)
    for w in W: out.append({'w': w['w'], 's': round(f(w['s']), 2), 'e': round(f(w['e']), 2), 'p': w.get('p', .9)})
json.dump(sorted(out, key=lambda w: w['s']), open(sys.argv[2], 'w'), ensure_ascii=False); print(len(out), 'words')
