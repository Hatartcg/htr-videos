#!/usr/bin/env python3
# spec.json for nbuild.py per episode. words: ASR word list (fetch/asr/<f>.json) on the final timeline (voice at 0.0).
import json, sys, os
ep = sys.argv[1]; words_path = sys.argv[2] if len(sys.argv) > 2 else None
FX = '/home/claude/htr-videos/fetch/'
def F(s, e, **k): return dict(s=s, e=e, layout='face', **k)
def C(s, e, img, **k): return dict(s=s, e=e, layout='card', img=img, **k)
if ep == '49':
    total = 32.7; pal = dict(bg1=[226, 242, 236], bg2=[170, 214, 204], accent=[0, 140, 118], accent2=[120, 255, 225], head=[6, 52, 58], hstroke=[255, 255, 255], sub=[0, 110, 95], sstroke=[255, 255, 255]); flip = False
    segs = [F(0, 3.35, head='POKÉMON +52%', hsize=150, chip='TCG NEWS', sub='RIFTBOUND −61%'),
            C(3.35, 5.8, 'img/bars.jpg', pipside='r'),
            F(5.8, 8.1, head='TCGplayer', hsize=140, sub='JAN 2 – DEC 5, 2026'),
            C(8.1, 10.5, 'img/n62.jpg'),
            F(10.5, 12.8, head='86%', hsize=190, sub='OF POKÉMON CARDS ROSE'),
            C(12.8, 15.0, 'img/ex.jpg', pipside='r'),
            F(15.0, 16.4, head='EX ERA ×2', hsize=150),
            C(16.4, 18.6, FX + 'gc_riftbound0.jpg', head='RIFTBOUND', box=[700, 760]),
            F(18.6, 20.1, head='22%', hsize=190, sub='OF RIFTBOUND CARDS ROSE'),
            C(20.1, 22.3, 'img/tip.jpg', pipside='r'),
            F(22.3, 24.4, head='1 YEAR', hsize=170, sub='شوف السعر على سنة'),
            C(24.4, 26.7, 'img/cta.jpg'),
            F(26.7, 29.0, head='FOLLOW · SAVE', hsize=130, sub='تابعنا واحفظ الفيديو'),
            C(29.0, 31.0, 'img/show.jpg', pipside='r'),
            F(31.0, 32.7, head='Al-Ulayya Square', hsize=120, sub='معرضنا في أبحر الجنوبية')]
elif ep == '50':
    total = 32.95; pal = dict(bg1=[250, 236, 226], bg2=[236, 196, 180], accent=[200, 50, 40], accent2=[255, 190, 170], head=[90, 14, 14], hstroke=[255, 255, 255], sub=[180, 40, 30], sstroke=[255, 255, 255]); flip = True
    segs = [F(0, 3.35, head='159,156', hsize=200, chip='TCG NEWS', sub='COPIES · ONE CARD'),
            C(3.35, 5.6, FX + 'n50_stonerain_lea.jpg', head='STONE RAIN', box=[700, 940]),
            F(5.6, 7.6, head='MAGIC', hsize=170, sub='THE GATHERING'),
            C(7.6, 10.0, 'img/n159.jpg', pipside='r'),
            F(10.0, 12.4, head='GUINNESS', hsize=170, sub='DEC 6, 2026'),
            C(12.4, 14.8, 'img/gwr.jpg'),
            F(14.8, 17.1, head='2 YEARS AGO', hsize=150, sub='138,639'),
            C(17.1, 19.5, FX + 'n50_stonerain_mir.jpg', head='+20,517', box=[700, 940], pipside='r'),
            F(19.5, 21.9, head='TIP', hsize=180, sub='SLEEVE IT · BOX IT'),
            C(21.9, 24.3, FX + 'n50_stonerain_7ed.jpg', head='سليف وبوكس', box=[700, 940]),
            F(24.3, 26.6, head='?', hsize=200, sub='WHAT CARD DO YOU COLLECT'),
            C(26.6, 28.9, 'img/cta.jpg', pipside='r'),
            F(28.9, 31.0, head='HTR SHOWROOM', hsize=130, sub='معرضنا في أبحر الجنوبية'),
            C(31.0, 32.95, 'img/show.jpg')]
elif ep == '51':
    total = 36.0; pal = dict(bg1=[120, 70, 210], bg2=[60, 30, 130], accent=[235, 90, 170], accent2=[255, 190, 235], head=[255, 255, 255], hstroke=[40, 10, 80], sub=[255, 200, 240], sstroke=[40, 10, 80]); flip = False
    segs = [F(0, 3.35, head='60,000', hsize=200, chip='TCG NEWS', sub='BEERUS · FB12'),
            C(3.35, 5.7, FX + 'fb12_hero.jpg', head='REACH THE GOD', box=[900, 700]),
            F(5.7, 8.0, head='DEC 18', hsize=190, sub='ENGLISH RELEASE'),
            C(8.0, 10.4, FX + 'fb12_box.jpg', head='123 CARDS', box=[820, 760], pipside='r'),
            F(10.4, 12.6, head='5 NEW LEADERS', hsize=140, sub='Vegeta · Goku · Beerus · Whis'),
            C(12.6, 14.4, 'img/lead.jpg'),
            F(14.4, 16.8, head='SORBET', hsize=170, sub='→ GOLDEN FRIEZA'),
            C(16.8, 19.2, 'img/scr.jpg', pipside='r'),
            F(19.2, 21.2, head='GOKU 40,000', hsize=150, sub='FB12-122 SCR'),
            C(21.2, 23.0, 'img/p60.jpg'),
            F(23.0, 25.4, head='TIP', hsize=180, sub='WAIT · FIRST WEEK'),
            C(25.4, 27.6, 'img/tip.jpg', pipside='r'),
            F(27.6, 30.0, head='?', hsize=200, sub='WHICH LEADER'),
            C(30.0, 32.5, 'img/cta.jpg'),
            F(32.5, 34.4, head='HTR SHOWROOM', hsize=130, sub='معرضنا في أبحر الجنوبية'),
            C(34.4, 36.0, 'img/show.jpg', pipside='r')]
SC = float(os.environ.get('SCALE', '1'))
if SC != 1:
    total = round(total / SC, 2)
    for g in segs: g['s'] = round(g['s'] / SC, 2); g['e'] = round(g['e'] / SC, 2)
    segs[-1]['e'] = total
words = []
if words_path and os.path.exists(words_path):
    raw = json.load(open(words_path))
    lst = raw if isinstance(raw, list) else raw.get('words', [])
    for w in lst:
        if isinstance(w, dict): words.append({'w': w.get('word', w.get('w', w.get('text', ''))).strip(), 's': float(w.get('start', w.get('s', 0))), 'e': float(w.get('end', w.get('e', 0)))})
        else: words.append({'w': str(w[0]).strip(), 's': float(w[1]), 'e': float(w[2])})
# captions = the script's own words (exact spelling, English names in Latin) timed from the ASR words
import re, difflib
script = open(f'/home/claude/n49/ep{ep}/script.txt').read().replace('[excited]', ' ')
toks = [t for t in script.split() if t.strip('…،.!?؟:')]
def norm(x): return re.sub(r'[^\w]', '', x.lower()).replace('ة', 'ه').replace('أ', 'ا').replace('إ', 'ا').replace('ى', 'ي')
cap = []
if words:
    a = [norm(t) for t in toks]; b = [norm(w['w']) for w in words]
    tm = [None] * len(toks)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(blk.size): tm[blk.a + k] = (words[blk.b + k]['s'], words[blk.b + k]['e'])
    # interpolate gaps
    k = 0
    while k < len(toks):
        if tm[k] is None:
            j = k
            while j < len(toks) and tm[j] is None: j += 1
            t0 = tm[k - 1][1] if k > 0 else 0.0
            t1 = tm[j][0] if j < len(toks) else words[-1]['e']
            n = j - k
            for q in range(n): tm[k + q] = (t0 + (t1 - t0) * q / n, t0 + (t1 - t0) * (q + 1) / n)
            k = j
        else: k += 1
    cap = [{'w': toks[k], 's': round(tm[k][0], 3), 'e': round(tm[k][1], 3)} for k in range(len(toks))]
    print('matched', sum(1 for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks() for _ in range(blk.size)), 'of', len(toks))
spec = dict(total=total, palette=pal, segs=segs, words=cap, face='face.mp4', face_t0=0, mix='mix.wav', smooth_zoom=0.05, flip=flip)
if ep == '51': spec['side_fade'] = 110
json.dump(spec, open(f'/home/claude/n49/ep{ep}/spec.json', 'w'), ensure_ascii=False, indent=1)
print(ep, len(segs), len(words))
