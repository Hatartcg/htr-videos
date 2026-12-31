"""Play-along ENGAGEMENT reel (no voice): kinetic-type look, deep purple + pink/violet/cyan, diagonal stripes, hard cuts.
Modes:  pick3 -> 'اختار ١ ولا ٢ ولا ٣'   |   blur -> pixelated box un-blurs with a countdown, then reveal.
Usage:  OH=<key> python3 reel_play.py stills t1 t2 ...   |   OH=<key> python3 reel_play.py a b out.mp4
Images: CFG imgs = paths (relative to repo root). Music: music_play.py (same key).
"""
import sys, os, subprocess, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import *
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
KEY = os.environ['OH']; D = f'/home/claude/work/{KEY}/'; os.makedirs(D, exist_ok=True)
CFG = {
    'pick1201': dict(mode='pick3', TOTAL=13.0, B=60 / 128, seed=1201,
                     imgs=['fetch/oh1201_st25.webp', 'fetch/oh1130_st27_og.webp', 'fetch/oh1130_st28_og.webp'],
                     labels=['ST-25 BUGGY', 'ST-27 TEACH', 'ST-28 YAMATO'], game='ONE PIECE CARD GAME',
                     hook=['أي ستارتر ديك', 'تبدأ فيه؟'], punch=[0.25, 0.47, 0.7, 0.94, 4.3, 4.65, 6.0, 6.5, 7.0, 7.5, 9.0, 9.5, 10.0, 11.2, 11.7, 12.2, 12.6], ask='علّق برقم: ١ ولا ٢ ولا ٣؟', send='أرسله لخويك اللي يلعب ون بيس',
                     follow='تابعنا.. بكرة تحدي جديد'),
    'blur1202': dict(mode='blur', TOTAL=13.0, B=60 / 140, seed=1202, pw=700,
                     imgs=['/home/claude/work/blur1202/box.png'], game='YU-GI-OH!', title='MAGNIFICENT MONSTERS', sub='BOOSTER BOX',
                     hook=['خمّن البوكس', 'قبل يبان!'], punch=[0.25, 0.43, 0.86, 1.1, 2.2, 2.6, 3.6, 3.9, 4.3, 5.0, 6.4, 7.8, 9.0, 9.4, 9.9, 11.1, 11.5, 12.0, 12.4], hint='تلميح: وحوش أيقونية', ask='صدت ولا لا؟ علّق', send='أرسله لخويك اللي يلعب يوغي أوو',
                     follow='تابعنا.. بكرة تحدي جديد'),
    'pick1203': dict(mode='pick3', TOTAL=13.0, B=60 / 132, seed=1203,
                     imgs=['/home/claude/work/assets/naruto2_box.png', '/home/claude/work/assets/ygomm_box.png', '/home/claude/work/assets/ib07_box.png'],
                     labels=['NARUTO MYTHOS', 'YU-GI-OH! MM', 'ONE PIECE IB-07'], game='TCG BOX BATTLE',
                     hook=['معك بوكس واحد..', 'أي واحد تفتح؟'], punch=[0.25, 0.48, 0.71, 0.95, 4.3, 4.7, 6.0, 6.5, 7.0, 7.5, 9.0, 9.45, 9.9, 11.2, 11.65, 12.1, 12.55], ask='اكتب رقمه: ١ ولا ٢ ولا ٣؟', send='أرسله لخويك اللي يفتح باكات',
                     follow='تابعنا.. كل يوم تحدي'),
    'blur1204': dict(mode='blur', TOTAL=13.0, B=60 / 118, seed=1204, pw=860,
                     imgs=['/home/claude/work/assets/sd01_box.png'], game='ONE PIECE CARD GAME', title='SET SAIL DECK SET', sub='SD-01',
                     hook=['تقدر تعرفه', 'قبل الثانية ٣؟'], punch=[0.25, 0.5, 1.0, 1.5, 2.3, 2.8, 3.7, 4.2, 5.1, 6.5, 7.9, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: ديكين.. وأخوين', ask='عرفته؟ اكتب رقم الثانية', send='أرسله لخويك اللي بتتحداه',
                     follow='تابعنا.. التحدي الجاي أصعب'),
    'pick1205': dict(mode='pick3', TOTAL=13.0, B=60 / 124, seed=1205,
                     imgs=['fetch/ohi_st33_00.webp', 'fetch/oh1203_st34_og.webp', 'fetch/oh1203_st35_og.webp'],
                     labels=['ST-33 KUZAN', 'ST-34 KATAKURI', 'ST-35 SABO'], game='ONE PIECE CARD GAME',
                     hook=['ثلاث ليدرز..', 'مين يمشي معك؟'], punch=[0.25, 0.49, 0.73, 0.97, 4.3, 4.8, 6.0, 6.5, 7.0, 7.5, 8.9, 9.4, 9.9, 11.1, 11.6, 12.1, 12.6], ask='علّق برقم ليدرك: ١ أو ٢ أو ٣', send='أرسله لخويك وشوف وش يختار',
                     follow='تابعنا.. كل يوم تحدي جديد'),
    'blur1206': dict(mode='blur', TOTAL=13.0, B=60 / 146, seed=1206, pw=720,
                     imgs=['/home/claude/work/assets/ib07_box.png'], game='ONE PIECE CARD GAME', title='ILLUSTRATION BOX', sub='IB-07',
                     hook=['بوكس رسومات..', 'خمّن مين عليه!'], punch=[0.25, 0.41, 0.82, 1.1, 2.1, 2.5, 3.5, 3.9, 4.4, 5.0, 6.3, 7.7, 8.9, 9.3, 9.8, 11.0, 11.4, 11.9, 12.3], hint='تلميح: أسطورة من الماضي', ask='صدت؟ اكتب اسمهم', send='أرسله لخويك اللي يحب ون بيس',
                     follow='تابعنا.. وخلك جاهز للجاي'),
    'pick1207': dict(mode='pick3', TOTAL=13.0, B=60 / 136, seed=1207,
                     imgs=['fetch/oh1201_st25.webp', 'fetch/oh1130_st27_og.webp', 'fetch/oh1203_st36_og.webp'],
                     labels=['ST-25 BLUE', 'ST-27 BLACK', 'ST-36 YELLOW'], game='ONE PIECE CARD GAME',
                     hook=['ثلاث ألوان..', 'أي واحد لونك؟'], punch=[0.25, 0.47, 0.69, 0.91, 4.3, 4.75, 6.0, 6.45, 7.0, 7.45, 9.0, 9.45, 9.9, 11.2, 11.65, 12.1, 12.55], ask='علّق بلونك: ١ ولا ٢ ولا ٣', send='أرسله لخويك وشوف لونه وش',
                     follow='تابعنا.. وبكرة تحدي أصعب'),
    'blur1208': dict(mode='blur', TOTAL=13.0, B=60 / 122, seed=1208, pw=640,
                     imgs=['/home/claude/work/blur1208/box.png'], game='ONE PIECE CARD GAME', title='STARTER DECK KUZAN', sub='ST-33  OFFER -15%',
                     hook=['مين الليدر', 'ورا البكسلات؟'], punch=[0.25, 0.49, 0.98, 1.47, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: ليدر أزرق', ask='صدت؟ اكتب كم ثانية احتجت', send='أرسله لخويك اللي يلعب أزرق',
                     follow='تابعنا.. وبكرة نكشف غيره'),
    'pick1209': dict(mode='pick3', TOTAL=13.0, B=60 / 130, seed=1209,
                     imgs=['fetch/oh1201_ygomm_box_crop.png', 'fetch/oh1203_st34_og.webp', '/home/claude/work/assets/naruto2_box.png'],
                     labels=['YU-GI-OH!  -11%', 'ST-34  -15%', 'NARUTO  -5%'], game='TCG OFFERS',
                     hook=['ثلاث عروض..', 'أي واحد تمسك؟'], punch=[0.25, 0.48, 0.71, 0.94, 4.3, 4.75, 6.0, 6.45, 7.0, 7.45, 9.0, 9.45, 9.9, 11.2, 11.65, 12.1, 12.55], ask='علّق برقمك: ١ ولا ٢ ولا ٣', send='أرسله لخويك اللي يدور عرض',
                     follow='تابعنا.. العروض ما تطول'),
    'blur1210': dict(mode='blur', TOTAL=13.0, B=60 / 134, seed=1210, pw=600,
                     imgs=['/home/claude/work/blur1210/box.png'], game='ONE PIECE CARD GAME', title='LUFFY & ACE  STARTER DECK EX', sub='ST-30  OFFER -36%',
                     hook=['ديك ورا البكسلات..', 'تعرفه قبل الثانية ٥؟'], punch=[0.25, 0.47, 0.92, 1.37, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: أخوين بديك واحد', ask='صدت؟ علّق بالثانية', send='أرسله لخويك اللي يحب إيس',
                     follow='تابعنا.. كل يوم تحدي'),
    'pick1211': dict(mode='pick3', TOTAL=13.0, B=60 / 126, seed=1211,
                     imgs=['fetch/oh1203_st24_og.webp', 'fetch/oh1201_st25.webp', 'fetch/oh1203_st28_og.webp'],
                     labels=['ST-24 BONNEY', 'ST-25 BUGGY', 'ST-28 YAMATO'], game='ONE PIECE CARD GAME',
                     hook=['ليدر الويكند..', 'مين تختار؟'], punch=[0.25, 0.49, 0.73, 0.97, 4.3, 4.75, 6.0, 6.45, 7.0, 7.45, 9.0, 9.45, 9.9, 11.2, 11.65, 12.1, 12.55], ask='علّق برقمه: ١ ولا ٢ ولا ٣', send='أرسله لخويك اللي ما يعرف يختار',
                     follow='تابعنا.. بكرة تحدي البكسلات'),
    'blur1212': dict(mode='blur', TOTAL=13.0, B=60 / 116, seed=1212, pw=620,
                     imgs=['fetch/oh1130_st27_og.webp'], game='ONE PIECE CARD GAME', title='ST-27 TEACH', sub='STARTER DECK  OFFER -5%',
                     hook=['ليدر غامض..', 'تعرفه قبل الثانية ٤؟'], punch=[0.25, 0.51, 1.03, 1.55, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: ليدر أسود', ask='عرفته؟ اكتب اسمه', send='أرسله لخويك اللي يحب الأشرار',
                     follow='تابعنا.. وبكرة سؤال جديد'),
    'pick1213': dict(mode='pick3', TOTAL=13.0, B=60 / 138, seed=1213,
                     imgs=['/home/claude/work/assets/sd01_box.png', 'fetch/ohp_st30_main.webp', 'fetch/oh1203_st36_og.webp'],
                     labels=['SD-01  2 DECKS', 'ST-30  -36%', 'ST-36  -15%'], game='ONE PIECE CARD GAME',
                     hook=['آخر الويكند..', 'أي واحد تاخذ؟'], punch=[0.25, 0.47, 0.69, 0.91, 4.3, 4.75, 6.0, 6.45, 7.0, 7.45, 9.0, 9.45, 9.9, 11.2, 11.65, 12.1, 12.55], ask='علّق برقمك وخلنا نشوف', send='أرسله لخويك اللي بتلعب ضده',
                     follow='تابعنا.. الأسبوع الجاي أقوى'),
    'blur1217': dict(mode='blur', TOTAL=13.0, B=60 / 120, seed=1217, pw=640, imgs=['fetch/oh1130_st25_og.webp'], game='ONE PIECE CARD GAME', title='ST-25 BUGGY', sub='STARTER DECK  OFFER -5%', hook=['ضحكته تفضحه..', 'تعرفه قبل الثانية ٣؟'], punch=[0.25, 0.5, 1.0, 1.5, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: مهرّج القراصنة', ask='عرفته؟ اكتب اسمه بالتعليقات', send='أرسله لخويك اللي يضحك مثله', follow='تابعنا.. البكسلات راجعة بكرة'),
    'blur1218': dict(mode='blur', TOTAL=13.0, B=60 / 138, seed=1218, pw=620, imgs=['fetch/oh1203_st34_og.webp'], game='ONE PIECE CARD GAME', title='ST-34 KATAKURI', sub='STARTER DECK  OFFER -15%', hook=['يخبي وجهه..', 'بس تقدر تكشفه؟'], punch=[0.25, 0.43, 0.87, 1.3, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: ليدر بنفسجي', ask='كم ثانية أخذت؟ علّق', send='أرسله لخويك اللي يحب الكيك', follow='تابعنا.. وكل يوم لغز'),
    'blur1219': dict(mode='blur', TOTAL=13.0, B=60 / 126, seed=1219, pw=700, imgs=['/home/claude/work/assets/naruto2_box.png'], game='NARUTO', title='NARUTO MYTHOS BOX', sub='2ND EDITION  OFFER -5%', hook=['بوكس نينجا..', 'تعرفه قبل يبان؟'], punch=[0.25, 0.48, 0.95, 1.43, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: فريق ٧', ask='صدت؟ اكتب ناروتو لو عرفته', send='أرسله لخويك اللي يحب ناروتو', follow='تابعنا.. وبكرة لغز جديد'),
    'blur1220': dict(mode='blur', TOTAL=13.0, B=60 / 144, seed=1220, pw=620, imgs=['fetch/oh1203_st36_og.webp'], game='ONE PIECE CARD GAME', title='ST-36 EUSTASS KID', sub='STARTER DECK  OFFER -15%', hook=['ليدر غاضب..', 'عرفته من أول بكسل؟'], punch=[0.25, 0.42, 0.83, 1.25, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: ليدر أصفر', ask='اكتب رقم الثانية اللي عرفته فيها', send='أرسله لخويك اللي دايم معصب', follow='تابعنا.. بكرة واحد أصعب'),
    'blur1221': dict(mode='blur', TOTAL=13.0, B=60 / 130, seed=1221, pw=640, imgs=['fetch/oh1203_st28_og.webp'], game='ONE PIECE CARD GAME', title='ST-28 YAMATO', sub='STARTER DECK  OFFER -5%', hook=['محاربة بقرون..', 'تعرفها قبل الثانية ٤؟'], punch=[0.25, 0.46, 0.92, 1.38, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: ليدر أخضر وأصفر', ask='عرفتها؟ اكتب اسمها', send='أرسله لخويك اللي يحب وانو', follow='تابعنا.. والجاي أغرب'),
    'blur1222': dict(mode='blur', TOTAL=13.0, B=60 / 150, seed=1222, pw=620, imgs=['fetch/oh1203_st35_og.webp'], game='ONE PIECE CARD GAME', title='ST-35 SABO', sub='STARTER DECK  OFFER -15%', hook=['أخو لوفي الثاني..', 'تعرفه من البكسلات؟'], punch=[0.25, 0.4, 0.8, 1.2, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: ليدر أحمر وأسود', ask='صدت؟ علّق بالثانية', send='أرسله لخويك اللي يحب إيس وسابو', follow='تابعنا.. وكل يوم لغز جديد'),
    'blur1223': dict(mode='blur', TOTAL=13.0, B=60 / 124, seed=1223, pw=640, imgs=['fetch/oh1203_st24_og.webp'], game='ONE PIECE CARD GAME', title='ST-24 JEWELRY BONNEY', sub='STARTER DECK  OFFER -5%', hook=['ليدر جوعانة دايم..', 'تعرفها قبل الثانية ٥؟'], punch=[0.25, 0.48, 0.97, 1.45, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: ليدر أخضر', ask='اكتب اسمها لو عرفتها', send='أرسله لخويك اللي ياكل كثير', follow='تابعنا.. وخلك جاهز للجاي'),
    'pick1220': dict(mode='pick3', TOTAL=13.0, B=60 / 134, seed=1220, imgs=['/home/claude/work/assets/naruto2_box.png', 'fetch/oh1201_ygomm_box_crop.png', '/home/claude/work/assets/sd01_box.png'], labels=['NARUTO MYTHOS', 'YU-GI-OH! MM', 'SET SAIL SD-01'], game='SATURDAY NIGHT BOX', hook=['سهرة السبت..', 'أي بوكس تفتح؟'], punch=[0.25, 0.47, 0.7, 0.92, 4.3, 4.75, 6.0, 6.45, 7.0, 7.45, 9.0, 9.45, 9.9, 11.2, 11.65, 12.1, 12.55], ask='علّق برقم البوكس: ١ ولا ٢ ولا ٣', send='أرسله لخويك اللي يسهر معك', follow='تابعنا.. وبكرة ليدرز جدد'),
    'pick1222': dict(mode='pick3', TOTAL=13.0, B=60 / 140, seed=1222, imgs=['fetch/oh1203_st34_og.webp', 'fetch/oh1203_st36_og.webp', 'fetch/oh1203_st30_og.webp'], labels=['ST-34 KATAKURI', 'ST-36 KID', 'ST-30 LUFFY & ACE'], game='ONE PIECE CARD GAME', hook=['ديك واحد بس..', 'أي واحد تشيله؟'], punch=[0.25, 0.46, 0.68, 0.89, 4.3, 4.75, 6.0, 6.45, 7.0, 7.45, 9.0, 9.45, 9.9, 11.2, 11.65, 12.1, 12.55], ask='اكتب رقمه وليش اخترته', send='أرسله لخويك وشوف وش يشيل', follow='تابعنا.. بكرة آخر سؤال'),
    'pick1223': dict(mode='pick3', TOTAL=13.0, B=60 / 128, seed=1223, imgs=['fetch/oh1130_st27_og.webp', 'fetch/ohi_st33_00.webp', 'fetch/oh1203_st35_og.webp'], labels=['ST-27 TEACH', 'ST-33 KUZAN', 'ST-35 SABO'], game='ONE PIECE CARD GAME', hook=['ثلاث ليدرز أقوياء..', 'مين الأقوى عندك؟'], punch=[0.25, 0.48, 0.72, 0.95, 4.3, 4.75, 6.0, 6.45, 7.0, 7.45, 9.0, 9.45, 9.9, 11.2, 11.65, 12.1, 12.55], ask='علّق برقم الأقوى: ١ ولا ٢ ولا ٣', send='أرسله لخويك وخلوها نقاش', follow='تابعنا.. والأسبوع الجاي أقوى'),
    'blur1222k': dict(mode='blur', TOTAL=13.0, B=60 / 138, seed=1218, ends=.74, revs=1.2, pw=410, imgs=['/home/claude/work/assets/st34_crop.png'], game='ONE PIECE CARD GAME', title='ST-34 KATAKURI', sub='STARTER DECK  OFFER -15%', hook=['يخبي وجهه..', 'تقدر تكشفه؟'], punch=[0.25, 0.87, 1.3, 2.2, 3.6, 5.0, 6.4, 7.8, 8.5, 9.5, 11.1, 12.1], hint='تلميح: ليدر بنفسجي', ask='كم ثانية أخذت؟ علّق', send='أرسله لخويك اللي يحب الدونات', follow='تابعنا.. وكل يوم لغز'),
    'blur1223s': dict(mode='blur', TOTAL=13.0, B=60 / 150, seed=1223, ends=.74, revs=1.2, pw=410, imgs=['/home/claude/work/assets/st35_crop.png'], game='ONE PIECE CARD GAME', title='ST-35 SABO', sub='STARTER DECK  OFFER -15%', hook=['أخو لوفي الثاني..', 'تعرفه قبل يبان؟'], punch=[0.25, 0.4, 0.8, 1.2, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: ليدر أحمر وأسود', ask='صدت؟ علّق بالثانية', send='أرسله لخويك اللي يحب إيس وسابو', follow='تابعنا.. وكل يوم لغز جديد'),
    'blur1224y': dict(mode='blur', TOTAL=13.0, B=60 / 128, seed=1224, ends=.74, revs=1.2, pw=430, imgs=['/home/claude/htr-videos/fetch/oh1201_ygomm_box_crop.png'], game='YU-GI-OH!', title='MAGNIFICENT MONSTERS', sub='BOOSTER BOX  OFFER -11%', hook=['15 ألترا رير..', 'بأي بوكس؟ خمّن!'], punch=[0.25, 0.4, 0.8, 1.2, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: لعبة المبارزات والوحوش', ask='عرفته؟ علّق باسم اللعبة', send='أرسله لخويك اللي يبارز يوغي أوو', follow='تابعنا عشان لغز الجمعة'),
    'blur1225b': dict(mode='blur', TOTAL=13.0, B=60 / 132, seed=1225, ends=.74, revs=1.2, pw=410, imgs=['/home/claude/work/assets/st25_crop.png'], game='ONE PIECE CARD GAME', title='ST-25 BUGGY', sub='STARTER DECK  OFFER -5%', hook=['أنفه يفضحه..', 'تعرفه قبل يبان؟'], punch=[0.25, 0.45, 0.91, 1.36, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: ليدر أزرق', ask='عرفته؟ علّق ولو بنقطة', send='أرسله لخويك اللي دايم يهرّج', follow='تابعنا.. لغز السبت أصعب'),
    'pick1226': dict(mode='pick3', TOTAL=13.0, B=60 / 128, seed=1226, imgs=['fetch/oh1130_st27_og.webp', 'fetch/ohi_st33_00.webp', 'fetch/oh1203_st35_og.webp'], labels=['ST-27 TEACH', 'ST-33 KUZAN', 'ST-35 SABO'], game='ONE PIECE CARD GAME', hook=['ثلاث ليدرز أقوياء..', 'مين الأقوى عندك؟'], punch=[0.25, 0.48, 0.72, 0.95, 4.3, 4.75, 6.0, 6.45, 7.0, 7.45, 9.0, 9.45, 9.9, 11.2, 11.65, 12.1, 12.55], ask='علّق برقم الأقوى: ١ ولا ٢ ولا ٣', send='أرسله لخويك وخلوها نقاش', follow='تابعنا.. وبكرة لغز جديد'),
    'blur1227l': dict(mode='blur', TOTAL=13.0, B=60 / 146, seed=1227, ends=.74, revs=1.2, pw=410, imgs=['/home/claude/work/assets/st30_crop.png'], game='ONE PIECE CARD GAME', title='ST-30 LUFFY & ACE', sub='STARTER DECK EX  OFFER -36%', hook=['أخوين بعلبة..', 'تعرفهم قبل يبانون؟'], punch=[0.25, 0.41, 0.82, 1.23, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: نار ومطاط', ask='كم ثانية أخذت؟ اكتب الرقم', send='أرسله لأخوك أو خويك الأقرب', follow='تابعنا.. وكل يوم لغز جديد'),
    'pick1228': dict(mode='pick3', TOTAL=13.0, B=60 / 136, seed=1228, imgs=['fetch/oh1203_st34_og.webp', 'fetch/oh1203_st36_og.webp', 'fetch/oh1203_st30_og.webp'], labels=['ST-34 KATAKURI', 'ST-36 KID', 'ST-30 LUFFY & ACE'], game='ONE PIECE CARD GAME', hook=['ديك واحد بس..', 'أي واحد تشيله؟'], punch=[0.25, 0.47, 0.69, 0.91, 4.3, 4.75, 6.0, 6.45, 7.0, 7.45, 9.0, 9.45, 9.9, 11.2, 11.65, 12.1, 12.55], ask='علّق برقم اختيارك بس', send='أرسله لخويك وشوف وش يختار', follow='تابعنا.. وبكرة سؤال أصعب'),
    'blur1229k': dict(mode='blur', TOTAL=13.0, B=60 / 140, seed=1229, ends=.74, revs=1.2, pw=410, imgs=['fetch/oh1228_st36_crop.png'], game='ONE PIECE CARD GAME', title='ST-36 EUSTASS KID', sub='STARTER DECK  OFFER -15%', hook=['شعر أحمر ناري..', 'تعرفه قبل يبان؟'], punch=[0.25, 0.43, 0.86, 1.29, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: ليدر أصفر', ask='علّق بأول حرف منه', send='أرسله لخويك اللي يحب الكباتن المجانين', follow='تابعنا.. الأربعاء لغز جديد'),
    'pick1230': dict(mode='pick3', TOTAL=13.0, B=60 / 130, seed=1230, imgs=['/home/claude/work/assets/naruto2_box.png', 'fetch/oh1201_ygomm_box_crop.png', '/home/claude/work/assets/ib07_box.png'], labels=['NARUTO MYTHOS 2ND', 'YU-GI-OH! MM', 'ONE PIECE IB-07'], game='LAST BOX OF 2026', hook=['آخر بوكس بالسنة..', 'أي واحد تفتح؟'], punch=[0.25, 0.48, 0.71, 0.94, 4.3, 4.75, 6.0, 6.45, 7.0, 7.45, 9.0, 9.23, 9.45, 9.68, 9.9, 11.0, 11.23, 11.46, 11.69, 11.92, 12.15, 12.38, 12.61, 12.84], ask='علّق برقم البوكس بس', send='أرسله لخويك وخله يختار قبلك', follow='تابعنا.. وبكرة سؤال جديد'),
    'blur1231z': dict(mode='blur', TOTAL=13.0, B=60 / 152, seed=1231, ends=.74, revs=1.2, pw=410, imgs=['fetch/oh1230_st33_crop.png'], game='ONE PIECE CARD GAME', title='ST-33 KUZAN', sub='STARTER DECK  OFFER -15%', hook=['آخر لغز بالسنة..', 'تكشفه قبل يبان؟'], punch=[0.25, 0.41, 0.81, 1.22, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: ليدر أزرق', ask='اكتب اسمه بالتعليقات', send='أرسله لخويك اللي يحب الأميرالات', follow='تابعنا.. ولغز جديد بأول السنة'),
    'blur0101n': dict(mode='blur', TOTAL=13.0, B=60 / 134, seed=101, ends=.74, revs=1.2, pw=430, imgs=['/home/claude/work/assets/naruto2_box.png'], game='NARUTO', title='NARUTO MYTHOS BOX', sub='2ND EDITION  OFFER -5%', hook=['أول لغز بالسنة..', 'تعرفه قبل يبان؟'], punch=[0.25, 0.43, 0.86, 1.29, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: ٢٤ باك نينجا', ask='اكتب اسم الأنمي!', send='أرسله لخويك اللي تربّى على ناروتو', follow='تابعنا.. السبت لغز جديد'),
    'blur0102y': dict(mode='blur', TOTAL=13.0, B=60 / 124, seed=102, ends=.74, revs=1.2, pw=430, imgs=['/home/claude/htr-videos/fetch/oh1201_ygomm_box_crop.png'], game='YU-GI-OH!', title='MAGNIFICENT MONSTERS', sub='BOOSTER BOX  OFFER -11%', hook=['خمس ألترا رير..', 'تعرف أي بوكس؟'], punch=[0.25, 0.48, 0.97, 1.45, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: وحوش ومبارزات', ask='علّق بأول حرف منها', send='أرسله لخويك اللي دايم يبي مبارزة', follow='تابعنا.. الأحد آخر لغز بالأسبوع'),
    'blur0103i': dict(mode='blur', TOTAL=13.0, B=60 / 144, seed=103, ends=.74, revs=1.2, pw=470, imgs=['/home/claude/work/assets/ib07_box.png'], game='ONE PIECE CARD GAME', title='ILLUSTRATION BOX 07', sub='IB-07  OFFER -5%', hook=['بوكس كله رسومات..', 'تعرفه من البكسلات؟'], punch=[0.25, 0.42, 0.83, 1.25, 2.2, 2.7, 3.6, 4.1, 4.6, 5.0, 6.4, 7.8, 8.5, 9.0, 9.5, 10.0, 11.1, 11.6, 12.1], hint='تلميح: ون بيس.. بس مو ديك', ask='كم ثانية أخذت؟', send='أرسله لخويك اللي يجمع الرسومات', follow='تابعنا.. وكل يوم لغز'),
}[KEY]
C = CFG; TOTAL = C['TOTAL']; B = C['B']; rng = np.random.default_rng(C['seed'])
FD = '/home/claude/fonts/'
def FA(s): return ImageFont.truetype(FD + 'font_anton.ttf', s)
def T(s, f, fill=WHITE, glow=PINK, gr=18, stroke=0): return text_sprite(s, f, fill=fill, glow=glow, glow_r=gr, stroke=stroke)

def fitf(s, mk, maxw, start):
    sz = start
    while sz > 30:
        f = mk(sz); bb = ImageDraw.Draw(Image.new('RGB', (4, 4))).textbbox((0, 0), s, font=f)
        if bb[2] - bb[0] <= maxw: return f
        sz -= 4
    return mk(sz)

def card_img(im, w, border=PINK):
    h = int(im.height * w / im.width); im = im.convert('RGB').resize((w, h), Image.LANCZOS)
    pad = 50; c = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    g = Image.new('RGBA', c.size, border + (0,)); m = Image.new('L', c.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((pad - 8, pad - 8, pad + w + 8, pad + h + 8), 40, fill=255); g.putalpha(m.filter(ImageFilter.GaussianBlur(24)))
    c.alpha_composite(g); ImageDraw.Draw(c).rounded_rectangle((pad - 7, pad - 7, pad + w + 7, pad + h + 7), 38, fill=border + (255,))
    mm = Image.new('L', (w, h), 0); ImageDraw.Draw(mm).rounded_rectangle((0, 0, w - 1, h - 1), 32, fill=255)
    p = im.convert('RGBA'); p.putalpha(mm); c.alpha_composite(p, (pad, pad)); return to_bgra(c)

def badge(n, col):
    s = 190; im = Image.new('RGBA', (s + 60, s + 60), (0, 0, 0, 0)); g = Image.new('RGBA', im.size, col + (0,)); m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).ellipse((30, 30, 30 + s, 30 + s), fill=255); g.putalpha(m.filter(ImageFilter.GaussianBlur(16))); im.alpha_composite(g)
    d = ImageDraw.Draw(im); d.ellipse((30, 30, 30 + s, 30 + s), fill=col + (255,), outline=WHITE, width=8)
    d.text((30 + s / 2, 30 + s / 2 + 4), str(n), font=FA(130), fill=WHITE, anchor='mm'); return to_bgra(im)

logo = Image.open(os.path.join(ROOT, 'fetch/bn_ohlogo.png')).convert('RGBA')
def logo_spr(w): return to_bgra(logo.resize((w, int(logo.height * w / logo.width)), Image.LANCZOS))
LOGO_WM, LOGO_BIG = logo_spr(170), logo_spr(420)
RAW = [Image.open(os.path.join(ROOT, p)) for p in C['imgs']]
COLS = [PINK, CYAN, VIOLET]
S = dict(hook=[T(h, fitf(h, FL, 980, 150), glow=PINK, gr=22) for h in C['hook']],
         ask=T(C['ask'], fitf(C['ask'], FL, 1000, 104), glow=VIOLET), send=T(C['send'], fitf(C['send'], FL, 980, 70), glow=CYAN, gr=12),
         follow=T(C['follow'], fitf(C['follow'], FL, 980, 92), glow=PINK), order=T('تعالوا اطلبوه من أوتاكو هيفن!', fitf('تعالوا اطلبوه من أوتاكو هيفن!', FL, 1000, 96), glow=VIOLET),
         url=pill('otakkuhaveen.com', FA(64), (150, 20, 90), border=WHITE + (255,)), game=T(C['game'], fitf(C['game'], FA, 960, 90), glow=VIOLET, gr=12))
if C['mode'] == 'pick3':
    BIG = [card_img(r, 720, COLS[i]) for i, r in enumerate(RAW)]; SM = [card_img(r, 300, COLS[i]) for i, r in enumerate(RAW)]
    BADGE = [badge(i + 1, COLS[i]) for i in range(3)]
    LAB = [T(l, fitf(l, FA, 980, 120), glow=COLS[i], gr=14) for i, l in enumerate(C['labels'])]
    LAB_SM = [T(l, fitf(l, FA, 330, 54), glow=COLS[i], gr=8) for i, l in enumerate(C['labels'])]
    CNT = [T(s, FA(420), glow=PINK, gr=30) for s in ('3', '2', '1')]
    QUICK = T('اختار بسرعة!', FL(120), glow=CYAN)
else:
    P0 = RAW[0].convert('RGB'); PW = C.get('pw', 960); PH = int(P0.height * PW / P0.width); P0 = P0.resize((PW, PH), Image.LANCZOS)
    def pix(px):
        if px <= 1: return card_img(P0, PW, PINK)
        sm = P0.resize((max(4, PW // px), max(3, PH // px)), Image.BILINEAR).resize((PW, PH), Image.NEAREST)
        return card_img(sm, PW, VIOLET)
    STEPS = [96, 64, 44, 30, 20, 14]; PIX = {p: pix(p) for p in STEPS + [1, 140]}
    CNT = [T(str(n), FA(300), glow=PINK, gr=26) for n in (5, 4, 3, 2, 1)]
    HINT = T(C['hint'], fitf(C['hint'], FL, 900, 92), glow=CYAN, gr=14)
    TTL = T(C['title'], fitf(C['title'], FA, 1000, 130), glow=PINK, gr=16); SUB = T(C['sub'], FA(80), fill=(210, 240, 255), glow=VIOLET, gr=10)
    QM = T('?', FA(520), glow=PINK, gr=34); ASK2 = T('علّق باسمه قبل يبان!', fitf('علّق باسمه قبل يبان!', FL, 1000, 100), glow=VIOLET)
    SM1 = card_img(RAW[0], 520, PINK)

# ---------- background: deep purple, moving diagonal stripes, glows ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
BASE = np.zeros((H, W, 3), np.float32); BASE[:] = DEEP[::-1]; BASE += (yy / H)[..., None] * np.array((50, 6, 30), np.float32)
G1 = np.exp(-((xx - W * .1) ** 2 + (yy - H * .15) ** 2) / 700 ** 2)[..., None] * np.array(PINK[::-1], np.float32) * .45
G2 = np.exp(-((xx - W * .95) ** 2 + (yy - H * .6) ** 2) / 800 ** 2)[..., None] * np.array(VIOLET[::-1], np.float32) * .55
DIAG = (xx + yy * .55)
def background(t, hue=0):
    off = (t * 240) % 414
    st = (((DIAG + off) // 46) % 9 == 0)
    f = BASE + G1 * (1 + .25 * math.sin(t * 4)) + G2 + st[..., None] * (24 + 10 * math.sin(t * 8))
    return f

def beat_pulse(t): x = (t % B) / B; return math.exp(-x * 6)
def shake(f, amt, t):
    if amt < .5: return f
    M = np.float32([[1, 0, amt * math.sin(t * 91)], [0, 1, amt * math.cos(t * 77)]]); return cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)

def render_pick(t):
    f = background(t); bp = beat_pulse(t)
    blit(f, LOGO_WM, 120, 110, 1, .95)
    t1, t2, t3, t4, t5, t6 = 1.4, 2.6, 3.8, 5.0, 8.0, 10.6
    if t < t1:
        for i, y in enumerate((H * .19, H * .27)): blit(f, S['hook'][i], W / 2, y, 1 + .05 * bp + .12 * (1 - eo(t / .25)), 1)
        for i in range(3):
            x = W * (.2 + .3 * i); blit(f, SM[i], x + 25 * math.sin(t * 9 + i), H * .58 + 40 * math.sin(t * 7 + i), (1.0 + .06 * bp) * (.75 + .25 * eo((t - .05 * i) / .3)), 1)
            blit(f, BADGE[i], x, H * .58 - 290, .6 * max(.6, ebk((t - .1 * i) / .3)), 1)
        blit(f, S['game'], W / 2, H * .80, 1, max(.5, eo(t / .3)))
    elif t < t4:
        i = 0 if t < t2 else 1 if t < t3 else 2; lt = t - (t1, t2, t3)[i]
        blit(f, BIG[i], W / 2 + (1 - eo(lt / .2)) * 400 * (1 if i % 2 else -1), H * .46, 1 + .05 * eo(lt / 1.2) + .03 * bp, 1, (1 - eo(lt / .2)) * 8 * (1 if i % 2 else -1))
        blit(f, BADGE[i], W / 2 - 330, H * .2, ebk(lt / .3), 1, -10)
        blit(f, LAB[i], W / 2, H * .83, ebk((lt - .1) / .3), 1)
    elif t < t5:
        lt = t - t4; k = min(2, int(lt / 1.0)); hl = int(lt / (B / 2)) % 3
        for i in range(3):
            x = W * (.2 + .3 * i); on = (i == hl)
            blit(f, SM[i], x, H * .40, 1.0 + (.12 if on else 0) + .04 * bp, 1 if on else .55)
            blit(f, BADGE[i], x, H * .40 - 300, .55, 1)
            blit(f, LAB_SM[i], x, H * .40 + 270, 1, 1)
        kl = lt - k * 1.0
        blit(f, CNT[k], W / 2, H * .72, 1.4 - .4 * eo(kl / .25), 1 - max(0, (kl - .75) / .25))
        blit(f, QUICK, W / 2, H * .87, 1 + .05 * bp, 1)
    elif t < t6:
        lt = t - t5
        blit(f, S['ask'], W / 2, H * .18, ebk(lt / .3) + .04 * bp, 1)
        for i in range(3):
            x = W * (.2 + .3 * i); blit(f, SM[i], x, H * .47 + 15 * math.sin(t * 6 + i * 2), 1 + .08 * (int(t / B) % 3 == i), 1)
            blit(f, BADGE[i], x, H * .47 - 300, .55 + .1 * bp * (int(t / B) % 3 == i), 1)
        blit(f, S['send'], W / 2, H * .76, ebk((lt - .5) / .3), 1)
        blit(f, S['follow'], W / 2, H * .86, ebk((lt - 1.0) / .3), 1)
    else:
        lt = t - t6
        blit(f, LOGO_BIG, W / 2, H * .22, ebk(lt / .35) * (1 + .03 * bp), 1)
        blit(f, S['order'], W / 2, H * .42, ebk((lt - .15) / .3), 1)
        blit(f, S['url'], W / 2, H * .51, ebk((lt - .3) / .3), 1)
        for i in range(4): blit(f, SM[i % 3], (W * (.3 * i) + lt * 520) % (W * 1.2) - W * .1, H * .72 + 30 * math.sin(t * 7 + i), .9 * ebk((lt - .4 - .1 * i) / .3), 1, 8 * math.sin(t * 5 + i))
    cuts = [0, t1, t2, t3, t4, t5, t6]
    fl = max([env(t, c, .12) for c in cuts[1:]] + [0])
    if fl > .01: f = f + (255 - f) * fl * .6
    f = shake(np.clip(f, 0, 255), 10 * max([env(t, c, .2) for c in cuts[1:]] + [0]), t)
    z = 1 + .08 * max([env(t, c, .3) for c in cuts] + [0])
    if z > 1.001: M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return f

def render_blur(t):
    f = background(t); bp = beat_pulse(t)
    blit(f, LOGO_WM, 120, 110, 1, .95)
    t1, tr, t5, t6 = 1.5, 8.5, 10.6, 13.0
    if t < tr:
        if t < .7: px = 140
        elif t < t1: px = STEPS[0]
        else: px = STEPS[min(5, int((t - t1) / ((tr - t1) / 6)))]
        si = 0 if t < t1 else min(5, int((t - t1) / ((tr - t1) / 6))) + 1; sg = 1 if si % 2 else -1
        blit(f, PIX[px], W / 2 + 70 * sg * (si > 0), H * .50, 1 + .03 * bp + .04 * (t / tr) + .1 * (si % 3 == 2), 1, 5 * sg * (si > 0))
        blit(f, QM, W / 2, H * .50, 1 + .06 * bp, .55 if t > t1 else .8)
        for i, y in enumerate((H * .14, H * .22)): blit(f, S['hook'][i], W / 2, y, 1 + .05 * bp + .12 * (1 - eo(t / .25)), 1)
        if t >= t1:
            k = min(4, int((t - t1) / 1.4)); kl = (t - t1) - k * 1.4
            blit(f, CNT[k], W / 2, H * .84, 1.4 - .4 * eo(kl / .25), 1)
            blit(f, ASK2 if (t - t1) < 3.0 else HINT, W / 2, H * .935, 1 + .03 * bp, 1)
    elif t < t5:
        lt = t - tr
        blit(f, PIX[1], W / 2, H * .425, C.get('revs', 1.0) - .2 * eo(lt / .4) + .02 * bp, 1)
        blit(f, S['game'], W / 2, H * .72, ebk((lt - .1) / .3), 1)
        blit(f, TTL, W / 2, H * .78, ebk((lt - .2) / .3), 1)
        blit(f, SUB, W / 2, H * .835, ebk((lt - .3) / .3), 1)
        blit(f, S['ask'], W / 2, H * .1, ebk((lt - .5) / .3) + .04 * bp, 1)
        blit(f, S['send'], W / 2, H * .91, ebk((lt - .9) / .3), 1)
    else:
        lt = t - t5
        blit(f, LOGO_BIG, W / 2, H * .2, ebk(lt / .35) * (1 + .03 * bp), 1)
        blit(f, S['follow'], W / 2, H * .36, ebk((lt - .1) / .3), 1)
        for i in range(3): blit(f, SM1, (W * .55 * i + lt * 600) % (W * 1.65) - W * .3, H * .58 + 30 * math.sin(t * 7 + i), .75 * C.get('ends', 1) * ebk((lt - .2 - .1 * i) / .35), 1, 8 * math.sin(t * 5 + i))
        blit(f, S['order'], W / 2, H * .78, ebk((lt - .35) / .3), 1)
        blit(f, S['url'], W / 2, H * .86, ebk((lt - .5) / .3), 1)
    if t >= t5: f = f + (255 - f) * .22 * bp
    cuts = [0, .7, t1] + [t1 + i * (tr - t1) / 6 for i in range(1, 6)] + [tr, t5]
    fl = max([env(t, c, .12) for c in cuts[1:]] + [0])
    if fl > .01: f = f + (255 - f) * fl * .7
    f = shake(np.clip(f, 0, 255), 12 * max([env(t, c, .22) for c in (t1, tr, t5)] + [0]), t)
    z = 1 + .08 * max([env(t, c, .3) for c in cuts] + [0])
    if z > 1.001: M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return f

def render(t):
    f = render_pick(t) if C['mode'] == 'pick3' else render_blur(t)
    pz = max([env(t, c, .25) for c in C.get('punch', [])] + [0])
    if pz > .01: M = cv2.getRotationMatrix2D((W / 2, H / 2), 1.5 * pz * (1 if int(t / B) % 2 else -1), 1 + .07 * pz); f = cv2.warpAffine(np.clip(f, 0, 255).astype(np.float32), M, (W, H), borderMode=cv2.BORDER_REFLECT)
    f = np.clip(f, 0, 255).astype(np.uint8)
    if t > TOTAL - .2: f = (f * max(.3, (TOTAL - t) / .2)).astype(np.uint8)
    return f

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2:]]; ims = [cv2.resize(render(t), (270, 480)) for t in ts]
        rows = [np.hstack(ims[i:i + 6] + [np.zeros((480, 270, 3), np.uint8)] * (6 - len(ims[i:i + 6]))) for i in range(0, len(ims), 6)]
        cv2.imwrite(D + 'sts.jpg', np.vstack(rows))
    else:
        a, b, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(int(round(a * FPS)), int(round(b * FPS))): p.stdin.write(render(i / FPS).tobytes())
        p.stdin.close(); p.wait()
