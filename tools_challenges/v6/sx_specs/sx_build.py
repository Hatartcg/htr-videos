# build.py day  — writes <day>/mix.json, spec.json, words.json for the sx stream reels (Sun 20 / Mon 21 / Tue 22 Dec 2026)
import sys, json
day = sys.argv[1]; S = '/home/claude/sx/src/'; V = '/home/claude/sx/vo/'; D = f'/home/claude/sx/{day}/'
ASR = '/home/claude/htr-videos/fetch/sw/'
if day == 'sun':
    src = 'sx1618'; dur = 25.6; vo = V + 'sx2022_sun.mp3'; VO_AT = 8.2   # take: part1 0–2.7 at 8.2, part2 2.75–end at 11.2
    clips = [[0.0, src, 121.6, 126.7, 1.0, .04], [13.8, src, 129.0, 131.4, .35, .1],
             [8.2, 'VO', 0.0, 2.72, 1.15, .02], [11.2, 'VO', 2.72, 13.95, 1.15, .02]]
    duck = [[0, 5.1, .25], [8.1, 25.6, .3]]
    segs = [dict(t0=0, t1=3.3, s0=121.6, speed=1, push=.05),
            dict(t0=3.3, t1=4.8, s0=124.9, speed=.7, push=.06, full=True, fx=180),
            dict(t0=4.8, t1=8.0, s0=116.0, speed=1.6, push=.04, mono=True),
            dict(t0=8.0, t1=11.0, s0=122.6, speed=.5, push=.06, tag='THE HIT'),
            dict(t0=11.0, t1=14.2, s0=128.6, speed=.8, push=.05, like=11.5),
            dict(t0=14.2, t1=17.2, s0=136.4, speed=.6, push=.06, full=True, fx=140),
            dict(t0=17.2, t1=20.4, s0=124.0, speed=.45, face_s0=131.0, face_speed=.8, push=.05),
            dict(t0=20.4, t1=22.8, s0=137.0, speed=.6, push=.04, full=True, fx=140, end=True),
            dict(t0=22.8, t1=dur, s0=126.0, speed=.5, face_s0=129.5, face_speed=.6, push=.04, blur=3, end=True)]
    caps = [[0.12, 1.7, "جالك Charizard!", "w"], [1.75, 3.25, "اللحظة اللي ننتظرها", "m"], [3.6, 4.75, "كله ex!", "r"],
            [4.9, 7.9, "قبلها بثواني…", "w"], [8.25, 10.9, "اللحظة اللي كل واحد يفتح باك ينتظرها!", "m"],
            [11.2, 12.9, "لو صارت معك…", "w"], [14.3, 17.1, "وش أقوى كرت طلع لك؟ بالتعليقات", "w"],
            [17.3, 20.3, "تابعنا… ولا تفوتك لحظة زيها", "r"], [21.4, 25.5, "زورونا في معرضنا!", "w"]]
    spec = dict(theme='reactsplit', hcrop=[480, 364, 240, 560], bpm=[[0, 96], [1.3, 150], [3.3, 140], [4.8, 82], [7.6, 118], [9.0, 172], [11.0, 150], [14.0, 120], [20.0, 96]],
                end_t=20.6, end_lines=[["معرض HTR", [255, 86, 92], 1160, .2], ["أبحر الجنوبية · العليا سكوير", [20, 30, 66], 1280, .45]])
elif day == 'mon':
    src = 'sx1639'; dur = 33.4; vo = V + 'sx2022_mon.mp3'; VO_AT = 18.5
    FACE_MAIN = [424, 455, 148, 0]; HANDS_SMALL = [720, 546, 0, 600]
    clips = [[0.0, src, 104.25, 107.1, 1.0, .04], [3.5, src, 27.45, 31.3, 1.0, .04], [7.6, src, 85.45, 86.6, 1.0, .03],
             [8.85, src, 88.75, 91.9, 1.0, .04], [15.05, src, 115.7, 116.65, 1.1, .03], [VO_AT, 'VO', 0.0, 10.66, 1.15, .02], [VO_AT + 10.66, 'VOS', 0.06, 4.08, 1.15, .02]]
    duck = [[0, 3.0, .25], [3.4, 12.1, .3], [14.9, 16.7, .3], [18.4, dur, .3]]
    segs = [dict(t0=0, t1=3.4, s0=104.2, speed=1, push=.05, hcrop=FACE_MAIN, fcrop=HANDS_SMALL, rot=-2.5),
            dict(t0=3.4, t1=5.2, s0=27.4, speed=1, push=.05, full=True, fx=160),
            dict(t0=5.2, t1=7.6, s0=29.2, speed=1, push=.04, rot=2.0),
            dict(t0=7.6, t1=10.0, s0=85.5, speed=1, push=.05, hcrop=FACE_MAIN, fcrop=HANDS_SMALL, rot=-1.5),
            dict(t0=10.0, t1=11.9, s0=89.6, speed=1, push=.05, full=True, fx=150),
            dict(t0=11.9, t1=14.0, s0=100.0, speed=1.2, push=.04, rot=1.5),
            dict(t0=14.0, t1=15.6, s0=114.55, speed=.9, push=.06, rot=-2.0),
            dict(t0=15.6, t1=18.6, s0=114.95, speed=.45, push=.06, full=True, fx=150),
            dict(t0=18.6, t1=21.8, s0=82.5, speed=.8, push=.05, rot=2.5),
            dict(t0=21.8, t1=24.2, s0=115.3, speed=.35, push=.05, full=True, fx=150),
            dict(t0=24.2, t1=27.6, s0=47.0, speed=.8, push=.04, rot=-1.5),
            dict(t0=27.6, t1=28.8, s0=31.5, speed=.8, push=.05, full=True, fx=150),
            dict(t0=28.8, t1=31.0, s0=40.0, speed=.8, push=.04, rot=1.5, end=True, blur=2),
            dict(t0=31.0, t1=dur, s0=50.0, speed=.7, push=.04, full=True, fx=160, end=True)]
    caps = [[0.12, 3.3, "Pikachu متعبنا نفسيًا يا جماعة الخير!", "w"], [3.55, 7.4, "خلينا نسوي ريب لنفسنا… ونشوف وش يطلع لنا", "w"],
            [7.65, 12.0, "يا رب Pikachu… يا رب!", "r"], [12.1, 13.9, "باك ورا باك…", "w"], [15.0, 16.35, "Mewtwo!", "en"],
            [18.6, 21.7, "كنا ندور Pikachu… وجانا Mewtwo!", "w"], [21.9, 24.9, "قول لنا قصة كرتك بالتعليقات", "r"],
            [25.1, 28.5, "احفظ الفيديو… وتابعنا للصفحة الجاية", "w"], [29.2, 33.3, "زورونا في معرضنا!", "w"]]
    spec = dict(theme='diary', circles=[[14.9, 540, 800, 330]],
                type=[[3.5, 7.5, "١ · بدينا الصيد", .8, 1560], [7.7, 11.8, "٢ · الدعاء", .6, 1560], [12.0, 13.95, "٣ · باك ورا باك", .6, 1560], [14.05, 15.55, "٤ · وفجأة…", .5, 1560]],
                end_t=28.8, end_lines=[["معرض HTR", [214, 52, 66], 1180, .2], ["أبحر الجنوبية · العليا سكوير", [28, 44, 110], 1300, .45]])
    for s_ in segs:
        if s_.get('hcrop') == FACE_MAIN: s_['tag_y'] = 1310
    segs[6]['tag'] = 'Mewtwo'
elif day == 'tue':
    src = 'sx1732'; dur = 31.15; vo = V + 'sx2022_tue.mp3'; VO_AT = 17.9
    clips = [[0.0, src, 81.75, 85.8, 1.0, .04], [5.1, src, 61.1, 63.45, 1.0, .04], [7.85, src, 69.85, 71.45, 1.0, .03],
             [13.0, src, 78.5, 79.65, 1.0, .03], [14.6, src, 84.6, 87.75, 1.0, .04], [VO_AT, 'VO', 0.0, 13.2, 1.15, .02]]
    duck = [[0, 4.0, .25], [5.0, 9.5, .3], [12.9, 17.8, .3], [17.8, dur, .3]]
    segs = [dict(t0=0, t1=3.3, s0=78.0, speed=1, face_s0=81.75, push=.05),
            dict(t0=3.3, t1=4.9, s0=79.6, speed=.7, face_s0=85.0, push=.06, full=True, fx=170),
            dict(t0=4.9, t1=7.6, s0=60.9, speed=1, push=.04),
            dict(t0=7.6, t1=9.6, s0=69.6, speed=1, push=.05),
            dict(t0=9.6, t1=11.6, s0=63.5, speed=1.0, face_s0=72.0, push=.04, full=True, fx=170),
            dict(t0=11.6, t1=14.6, s0=77.0, speed=.5, face_s0=78.3, face_speed=.5, push=.06, tag='Lycanroc'),
            dict(t0=14.6, t1=17.8, s0=84.6, speed=1, push=.05),
            dict(t0=17.8, t1=20.6, s0=80.4, speed=.6, face_s0=88.0, push=.06, full=True, fx=170),
            dict(t0=20.6, t1=24.0, s0=80.0, speed=.5, face_s0=90.0, push=.05),
            dict(t0=24.0, t1=27.4, s0=78.8, speed=.4, face_s0=93.0, push=.04, blur=2),
            dict(t0=27.4, t1=dur, s0=81.5, speed=.75, face_s0=95.0, push=.04, full=True, fx=170, end=True)]
    caps = [[0.12, 1.9, "والله جالك Hit!", "w"], [2.9, 4.0, "جالك Hit!", "p"], [5.1, 7.5, "نبدأ بـ Journey…", "w"],
            [7.85, 9.55, "ما أتفاءل كثير صراحة", "w"], [9.7, 11.5, "كرت ورا كرت…", "c"], [13.0, 14.5, "نايس!", "p"],
            [14.65, 15.9, "جالك Hit…", "w"], [15.9, 17.75, "لسه لسه ما خلصنا!", "p"],
            [17.9, 20.5, "كم تعطي هالسحبة من ١٠؟", "w"], [20.7, 23.9, "اكتب رقمك بالتعليقات!", "c"],
            [24.1, 27.3, "لايك واحفظ… وتابعنا للسحبة الجاية", "w"], [27.4, 31.1, "زورونا في معرضنا!", "w"]]
    spec = dict(theme='rate10', meter=[18.0], meter_q=24.2,
                end_t=27.4, end_lines=[["معرض HTR", [255, 80, 170], 1160, .2], ["أبحر الجنوبية · العليا سكوير", [64, 22, 96], 1280, .45]])
for c in clips:
    c[1] = vo if c[1] == 'VO' else (V + 'sx2022_mon_show2.mp3' if c[1] == 'VOS' else S + c[1] + '_48.wav')
mix = dict(dur=dur, music=D + 'music.wav', music_gain=.42, lufs=-16, clips=clips, duck=duck)
json.dump(mix, open(D + 'mix.json', 'w'), ensure_ascii=False)
spec.update(src=S + src + '.mp4', audio=D + 'audio.wav', dur=dur, segs=segs, caps=caps)
for c in caps: c[2] = c[2].replace('…', '..')
for ty in spec.get('type', []): ty[2] = ty[2].replace('…', '..')
json.dump(spec, open(D + 'spec.json', 'w'), ensure_ascii=False, indent=1)
# words on the final timeline: stream ASR words inside each used piece + voice words (ElevenLabs alignment, checked by free ASR)
out = []
vw = json.load(open(V + day + '_words.json'))
for at, path, s0, s1, g, fd in clips:
    if path.endswith('_show2.mp3'):
        out += [{'w': x['text'], 's': round(at + x['start'] - s0, 2), 'e': round(at + x['end'] - s0, 2), 'p': 1.0} for x in json.load(open(V + 'mon_show2_words.json'))]
    elif path == vo:
        out += [{'w': w, 's': round(at + a - s0, 2), 'e': round(at + b - s0, 2), 'p': 1.0} for w, a, b in vw if s0 <= a < s1]
    else:
        for seg in json.load(open(ASR + src + '.asr.json')):
            for w, a, b, p in seg['w']:
                if s0 - .05 <= a < s1 - .1: out.append({'w': w.strip(), 's': round(at + a - s0, 2), 'e': round(at + min(b, s1) - s0, 2), 'p': p})
for x in out: x['w'] = 'العليا' if x['w'] == 'Al-Ulayya' else x['w'].replace('..', '').replace('…', '')
out.sort(key=lambda x: x['s']); json.dump(out, open(D + 'words.json', 'w'), ensure_ascii=False)
print(day, len(out), 'words:', ' '.join(x['w'] for x in out))
