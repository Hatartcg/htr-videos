# words.py mix.json out.json — final-timeline word list [{"w","s","e","p"}] from the stream ASR (fetch/sw/<name>.asr.json) + voice take words
import sys, json, re
VO = {'fric2': (0, 6.1, 'f2'), 'thufo': (0, 2.9, 'fo'), 'frifo': (3.0, 5.75, 'fo'), 'satfo': (5.9, 9.04, 'fo'), 'thu': (0, 4.85), 'frih': (5.0, 8.1), 'fric': (8.3, 13.1), 'sath': (13.3, 15.5), 'satc': (15.7, 21.35), 'end': (21.4, 25.15)}
VW = {'vo': json.load(open('/home/claude/sw/vo/vo_words.json')), 'fo': json.load(open('/home/claude/sw/vo/fo_words.json')), 'f2': json.load(open('/home/claude/sw/vo/fric2_words.json'))}; sp = json.load(open(sys.argv[1])); out = []
for at, src, s0, s1, g, fd in sp['clips']:
    m = re.search(r'sw1719_(\w+)\.mp3', src)
    if m:
        v = VO[m.group(1)]; a, b = v[0], v[1]; vw = VW[v[2] if len(v) > 2 else 'vo']
        out += [{'w': w, 's': round(at + s - a, 2), 'e': round(at + e - a, 2), 'p': 1.0} for w, s, e in vw if a <= s < b]
    else:
        n = re.search(r'(sw\d{4})', src).group(1)
        for seg in json.load(open(f'/home/claude/htr-videos/fetch/sw/{n}.asr.json')):
            for w, s, e, p in seg['w']:
                if s0 <= s < s1 - .1: out.append({'w': w.strip(), 's': round(at + s - s0, 2), 'e': round(at + min(e, s1) - s0, 2), 'p': round(p, 2)})
out.sort(key=lambda x: x['s']); json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False); print(len(out), 'words', ' '.join(x['w'] for x in out))
