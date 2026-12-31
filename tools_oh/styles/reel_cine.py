"""Dark cinematic style: letterbox, smoke, crimson/violet neon rim light, film grain, slow push-ins, lower-third text, filmstrip carousel."""
import sys, os, subprocess, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import *

KEY = os.environ['OH']; D = f'/home/claude/work/{KEY}/'
VO = 0.5
RED = (230, 30, 70)
CFG = {
    'dn': dict(TOTAL=14.4, T_GAME=0.6, T_PROD=3.14, T_NAME=3.5, T_F1=7.98, T_F1b=8.5, T_F2=4.26, T_PRICE=9.22, T_CTA=10.9,
               game=['DEATH', 'NOTE'], hook=['فريق إل؟', 'هذا لك!'], name=['DEATH NOTE PULLOVER', 'ANIME MERCH'], caps=['مقاسات لين XXXL', 'دافي للبرد'], cap2='ألوان كثيرة',
               price='200', seed=13),
    'suk': dict(TOTAL=15.1, T_GAME=0.58, T_PROD=2.5, T_NAME=2.82, T_F1=4.66, T_F1b=6.18, T_F2=8.02, T_PRICE=9.94, T_CTA=11.62,
                game=['JUJUTSU', 'KAISEN'], hook=['ملك اللعنات', 'صار هودي!'], name=['SUKUNA HOODIE', 'JUJUTSU KAISEN'], caps=['خامة عالية الجودة', 'دافي للأيام الباردة'], cap2='ألوان متعددة',
                price='200', seed=9),
    'akaza': dict(TOTAL=14.2, T_GAME=0.64, T_PROD=3.14, T_NAME=3.46, T_F2=5.14, T_C1=7.14, T_F1=7.14, T_F1b=7.6, T_PRICE=8.98, T_CTA=10.74,
                game=['DEMON', 'SLAYER'], hook=['الرتبة العليا الثالثة', 'صارت هودي!'], name=['AKAZA HOODIE', 'DEMON SLAYER'], caps=['', 'دافي للأيام الباردة'], cap2='ألوان كثيرة تختار منها',
                price='200', seed=33, hook_fs=98),
    'dagger': dict(TOTAL=15.3, T_GAME=0.6, T_PROD=3.1, T_NAME=3.54, T_F2=4.7, T_C1=6.1, T_F1=6.1, T_F1b=7.42, T_PRICE=9.46, T_CTA=11.94,
                game=['SOLO', 'LEVELING'], hook=['سلاح ملك الشياطين', 'صار بيدك!'], name=['DEMON KING DAGGER', 'SOLO LEVELING'], caps=['', 'خفيف الوزن', 'مثالي لفعاليات الأنمي'], cap2='أسود بتفاصيل بني',
                price='249', seed=52, hook_fs=96, accent=(255, 61, 154), cut=True),
    'jjk': dict(TOTAL=14.4, T_GAME=0.64, T_PROD=3.5, T_NAME=3.86, T_F2=5.06, T_C1=6.86, T_F1=6.86, T_F1b=8.66, T_PRICE=10.18, T_CTA=11.38,
                game=['JUJUTSU', 'KAISEN'], hook=['الشتا جاي،', 'وجوجتسو كايسن معك!'], name=['JUJUTSU KAISEN HOODIE', 'ANIME MERCH'], caps=['', 'ينغسل بالغسالة', 'ألوان كثيرة'], cap2='دافي للأيام الباردة',
                price='200', seed=71, hook_fs=78, accent=(139, 92, 246)),
    'narlamp': dict(TOTAL=14.4, T_GAME=0.6, T_PROD=3.3, T_NAME=3.7, T_F2=6.5, T_C1=6.5, T_F1=6.5, T_F1b=7.7, T_PRICE=9.3, T_CTA=11.5,
                game=['NARUTO'], hook=['خلّ غرفتك تنوّر', 'بروح ناروتو!'], name=['NARUTO LAMP', 'LED LAMP'], caps=['', 'تنوّر بأكثر من لون', 'تتحكم بالإضاءة بزر'], cap2=' ',
                price='99', seed=24, hook_fs=104, accent=(255, 61, 154), game_sm='NARUTO'),
    'npost': dict(TOTAL=12.0, T_END2=10.4, T_GAME=1.54, T_PROD=2.62, T_NAME=3.0, T_F2=4.34, T_C1=4.34, T_F1=4.34, T_F1b=5.38, T_PRICE=6.98, T_CTA=8.58,
                game=['NARUTO'], hook=['غرفتك ناقصها', 'ناروتو!'], name=['UZUMAKI NARUTO', 'ANIME POSTER'], caps=['', 'ألوانه زاهية', 'وتفاصيله دقيقة'], cap2=' ',
                price='200', seed=200, hook_fs=120, accent=(255, 61, 154), game_sm='NARUTO', h0=True),
    'bleachswords': dict(TOTAL=14.2, T_END2=12.8, T_GAME=1.3, T_PROD=2.26, T_NAME=2.66, T_F2=3.42, T_C1=6.62, T_F1=6.62, T_F1b=8.5, T_PRICE=9.6, T_CTA=11.46,
                game=['BLEACH'], hook=['أي زانباكتو', 'بتختار؟'], name=['BLEACH SWORDS', 'ZANPAKUTO'], caps=['', 'تصاميم كثيرة', 'كل شخصية بتصميمها'], cap2='اختار سيف شخصيتك',
                price='214', seed=314, hook_fs=130, accent=(255, 61, 154), game_sm='BLEACH', h0=True),
    'dds': dict(TOTAL=13.95, T_END2=12.9, T_GAME=1.9, T_PROD=2.5, T_NAME=2.98, T_F2=3.86, T_C1=6.34, T_F1=6.34, T_F1b=7.58, T_PRICE=8.9, T_CTA=11.62,
                game=['DANDADAN'], hook=['ستايل داندادان', 'وصل!'], name=['DANDADAN T-SHIRT', 'ANIME MERCH'], caps=['', 'تلبسه وتبيّن', 'إنك من الفانز'], cap2='مستوحى من داندادان',
                price='131', seed=1118, hook_fs=118, accent=(139, 92, 246), game_sm='DANDADAN', h0=True, cut=True,
                punch=[(0, .14, .6), (2.5, .1, .35), (6.34, .08, .3), (7.0, .05, .3), (7.58, .06, .3), (8.4, .05, .3), (8.9, .12, .35), (9.42, .05, .3), (9.95, .06, .3), (10.52, .06, .3), (11.62, .1, .35), (12.9, .14, .35), (13.2, .08, .25), (13.45, .08, .25), (13.7, .08, .25)], impact=[2.5, 11.62, 12.9]),
    'tghood': dict(TOTAL=12.9, T_END2=11.2, T_GAME=1.62, T_PROD=2.26, T_NAME=2.66, T_F2=3.62, T_C1=5.62, T_F1=5.62, T_F1b=6.74, T_PRICE=7.54, T_CTA=9.22,
                game=['TOKYO GHOUL'], hook=['طلّع الغول', 'اللي فيك!'], name=['TOKYO GHOUL HOODIE', 'ANIME MERCH'], caps=['', 'يدفّيك في', 'الأيام الباردة'], cap2='ألوان كثيرة تختار منها',
                price='200', seed=1124, hook_fs=132, accent=(255, 61, 154), game_sm='TOKYO GHOUL', h0=True, cut=True,
                punch=[(0, .14, .6), (1.62, .1, .35), (2.26, .1, .35), (2.66, .05, .3), (3.62, .06, .3), (4.18, .05, .3), (4.62, .05, .3), (5.62, .08, .3), (6.74, .06, .3), (7.54, .12, .35), (8.18, .05, .3), (8.7, .06, .3), (9.22, .1, .35), (9.68, .05, .3), (10.18, .05, .3), (10.66, .06, .3), (11.2, .14, .35), (11.6, .08, .25), (12.0, .08, .25), (12.4, .08, .25)], impact=[1.62, 7.54, 11.2]),
    'dsh': dict(TOTAL=14.0, T_END2=12.86, T_GAME=1.74, T_PROD=3.38, T_NAME=3.7, T_F2=4.82, T_C1=7.62, T_F1=7.62, T_F1b=8.74, T_PRICE=9.78, T_CTA=11.46,
                game=['DEMON SLAYER'], hook=['عيون فريق', 'قاتل الشياطين!'], name=['DEMON SLAYER HOODIE', 'ANIME MERCH'], caps=['', 'ألوان كثيرة', 'تختار منها'], cap2='الأبطال الأربعة',
                price='200', seed=1127, hook_fs=120, accent=(255, 61, 154), game_sm='DEMON SLAYER', h0=True,
                punch=[(0, .14, .6), (1.74, .1, .35), (2.54, .06, .3), (3.38, .1, .35), (3.7, .05, .3), (4.82, .08, .3), (5.46, .06, .3), (6.14, .06, .3), (6.74, .06, .3), (7.62, .08, .3), (8.26, .05, .3), (8.74, .06, .3), (9.78, .12, .35), (10.42, .05, .3), (10.94, .06, .3), (11.46, .1, .35), (11.86, .05, .3), (12.38, .06, .3), (12.86, .14, .35), (13.1, .12, .3), (13.4, .12, .3), (13.7, .12, .3), (0.98, .08, .4), (1.38, .08, .4), (2.2, .08, .4), (2.9, .07, .4), (8.0, .07, .4), (10.2, .07, .4)], impact=[0.98, 1.74, 2.54, 4.82, 8.26, 9.78, 10.42, 12.86]),
    'st27': dict(TOTAL=14.3, T_END2=13.2, T_GAME=0.63, T_PROD=2.87, T_NAME=3.2, T_F2=5.17, T_C1=6.43, T_F1=6.43, T_F1b=8.8, T_PRICE=10.13, T_CTA=11.91,
                game=['ONE PIECE'], hook=['ديك أسود', 'جاهز للعب؟'], name=['MARSHALL.D.TEACH', 'STARTER DECK'], caps=['', 'واحد وخمسين كرت', 'عشرة دون + باك بوستر'], prodw=(640, 620, 260), cap2='كابتن اللحية السوداء',
                price='105', seed=1130, hook_fs=140, accent=(139, 92, 246), game_sm='ONE PIECE CARD GAME', h0=True, cut=True,
                punch=[(0, .14, .6), (0.63, .1, .35), (1.6, .06, .3), (2.87, .1, .35), (3.65, .06, .3), (4.06, .05, .3), (5.17, .08, .3), (5.8, .05, .3), (6.43, .08, .3), (7.0, .05, .3), (7.69, .07, .3), (8.8, .07, .3), (9.4, .05, .3), (10.13, .12, .35), (10.6, .06, .3), (11.1, .06, .3), (11.91, .1, .35), (12.4, .05, .3), (12.8, .06, .3), (13.2, .14, .35), (13.55, .1, .3), (13.9, .1, .3), (14.2, .1, .3), (1.1, .08, .4), (2.2, .07, .4), (4.6, .07, .4), (9.9, .06, .4), (0.3, .08, .3), (1.4, .09, .35), (1.9, .09, .35), (2.4, .09, .35), (3.25, .07, .35), (4.5, .07, .35), (7.3, .07, .35), (9.1, .07, .35), (12.1, .07, .35), (13.75, .12, .3), (14.0, .12, .25)], impact=[0.63, 1.68, 2.87, 5.17, 6.43, 8.8, 10.13, 11.91, 13.2]),
    'st24': dict(TOTAL=16.0, T_END2=15.2, T_GAME=2.16, T_PROD=3.19, T_NAME=5.11, T_F2=6.07, T_C1=7.09, T_F1=7.09, T_F1b=9.01, T_PRICE=11.99, T_CTA=13.4,
                game=['ONE PIECE'], hook=['بوني جاية', 'تاكل الطاولة!'], name=['JEWELRY BONNEY', 'STARTER DECK ST-24'], caps=['', 'واحد وخمسين كرت', 'عشرة دون + باك بوستر'], prodw=(640, 620, 260), cap2='الديك الأخضر',
                price='???', sar='جاهز تلعب من أول يوم؟', order='تعالوا اطلبوه!', seed=1204, hook_fs=140, accent=(255, 61, 154), game_sm='ONE PIECE CARD GAME', h0=True, cut=True,
                punch=[(0, .14, .6), (0.5, .1, .35), (1.2, .08, .3), (1.97, .1, .35), (2.6, .06, .3), (3.19, .1, .35), (4.1, .06, .3), (5.11, .08, .3), (5.6, .05, .3), (6.07, .08, .3), (6.6, .05, .3), (7.09, .08, .3), (7.7, .05, .3), (8.3, .07, .3), (9.01, .08, .3), (9.6, .05, .3), (10.3, .07, .35), (11.0, .06, .3), (11.99, .12, .35), (12.6, .06, .3), (13.4, .1, .35), (14.0, .06, .3), (14.6, .06, .3), (15.2, .14, .35), (15.5, .1, .3), (15.8, .1, .25)], impact=[0.5, 1.97, 3.19, 5.11, 6.07, 7.09, 9.01, 10.3, 11.99, 13.4, 15.2]),
    'ygomm7': dict(TOTAL=14.6, T_END2=13.4, T_GAME=1.47, T_PROD=3.21, T_NAME=3.56, T_F2=5.72, T_C1=6.62, T_F1=6.62, T_F1b=9.09, T_PRICE=11.07, T_CTA=12.26,
                game=['YU-GI-OH!'], hook=['كل كرت بالباك', 'ألترا رير؟'], name=['MAGNIFICENT MONSTERS', 'BOOSTER BOX'], caps=['', '١٥ ألترا رير و٣ سيكرت', 'وفرصة ستارلايت رير'], cap2='ثلاث باكات في البوكس',
                price='-11%', sar='عرض على البوكس الحين', order='تعالوا اطلبوه!', seed=1207, hook_fs=130, accent=(139, 92, 246), game_sm='YU-GI-OH! TCG', h0=True,
                punch=[(0, .14, .6), (0.6, .08, .35), (1.47, .12, .35), (2.31, .1, .35), (3.21, .1, .35), (3.56, .06, .3), (4.74, .08, .3), (5.72, .1, .35), (6.62, .08, .3), (7.3, .05, .3), (7.8, .07, .3), (8.4, .05, .3), (9.09, .08, .3), (9.96, .1, .35), (10.5, .05, .3), (11.07, .14, .35), (11.39, .08, .3), (12.26, .1, .35), (12.9, .06, .3), (13.4, .14, .35), (13.8, .1, .3), (14.2, .1, .25)], impact=[0.6, 1.47, 2.31, 3.21, 5.72, 6.62, 9.09, 9.96, 11.07, 12.26, 13.4]),
    'st34c': dict(TOTAL=15.8, T_END2=14.0, T_GAME=1.92, T_PROD=3.42, T_NAME=4.01, T_F2=4.96, T_C1=6.81, T_F1=6.81, T_F1b=8.44, T_PRICE=10.35, T_CTA=12.16,
                game=['ONE PIECE'], hook=['كاتاكوري يشوف المستقبل', 'ومستقبلك فيه هالديك!'], name=['CHARLOTTE KATAKURI', 'STARTER DECK ST-34'], caps=['', '٥١ كرت مع الليدر', 'وباك بوستر داخل العلبة'], prodw=(620, 700, 260), cap2='نسخة إنجليزية',
                price='-15%', sar='خصم على الديك الحين', order='تعالوا اطلبوه!', seed=1210, hook_fs=62, accent=(139, 92, 246), game_sm='ONE PIECE CARD GAME', h0=True, cut=True,
                punch=[(0, .14, .6), (0.5, .08, .35), (1.12, .08, .3), (1.92, .12, .35), (2.68, .08, .3), (3.42, .1, .35), (4.01, .08, .3), (4.56, .05, .3), (4.96, .1, .35), (5.79, .06, .3), (6.81, .1, .35), (7.42, .05, .3), (7.82, .07, .3), (8.44, .08, .3), (8.96, .06, .3), (9.7, .07, .3), (10.35, .14, .35), (10.93, .08, .3), (11.42, .1, .3), (12.16, .1, .35), (12.65, .07, .3), (13.3, .08, .3), (14.0, .14, .35), (14.41, .1, .3), (14.9, .1, .25), (15.3, .08, .25)], impact=[0.5, 1.92, 3.42, 4.96, 6.81, 8.44, 10.35, 12.16, 14.0]),
    'st24c2': dict(TOTAL=14.3, T_END2=13.6, T_GAME=2.59, T_PROD=3.94, T_NAME=5.3, T_F2=6.2, T_C1=7.98, T_F1=7.98, T_F1b=9.13, T_PRICE=10.07, T_CTA=11.49,
                game=['ONE PIECE'], hook=['بوني بتاكل', 'الطاولة كلها!'], name=['JEWELRY BONNEY', 'STARTER DECK ST-24'], caps=['', '٥١ كرت جاهزة', 'عشرة دون + لوحة لعب'], prodw=(640, 620, 260), cap2='الديك الأخضر',
                price='-5%', sar='عليه خصم الحين', order='تعالوا اطلبوه!', seed=1218, hook_fs=104, accent=(255, 61, 154), game_sm='ONE PIECE CARD GAME', h0=True, cut=True,
                punch=[(0, .14, .6), (0.5, .08, .35), (1.3, .08, .3), (2.59, .12, .35), (3.2, .06, .3), (3.94, .1, .35), (4.6, .05, .3), (5.3, .1, .35), (6.2, .1, .35), (6.9, .05, .3), (7.98, .1, .35), (8.5, .05, .3), (9.13, .08, .3), (10.07, .14, .35), (10.7, .07, .3), (11.49, .1, .35), (12.1, .06, .3), (12.7, .07, .3), (13.6, .14, .35), (13.85, .1, .3), (14.1, .1, .25)], impact=[0.5, 2.59, 3.94, 5.3, 6.2, 7.98, 9.13, 10.07, 11.49, 13.6]),
    'ib07c': dict(TOTAL=15.1, T_END2=13.95, T_GAME=1.97, T_PROD=4.02, T_NAME=4.4, T_F2=5.68, T_C1=7.8, T_F1=7.8, T_F1b=8.6, T_PRICE=9.68, T_STOCK=11.0, T_CTA=12.44,
                game=['ONE PIECE'], hook=['رايلي طلع من تقاعده!', 'وجاب معه شاكي'], name=['ILLUSTRATION BOX', 'IB-07 RAYLEIGH / SHAKUYAKU'], caps=['', 'ومعها باكات بوستر', 'تفتحها بنفسك'], prodw=(900, 880, 400), cap2='برومو برسومات خاصة',
                price='-5%', sar='عليه خصم الحين', stock='وش مخبي لك رايلي جوا؟', order='تعالوا اطلبوه!', seed=1222, lift=1.7, hook_fs=82, accent=(255, 61, 154), game_sm='ONE PIECE CARD GAME', h0=True, cut=True,
                punch=[(0, .1, .6), (1.97, .09, .45), (3.0, .06, .4), (4.02, .09, .45), (4.4, .05, .4), (5.68, .08, .45), (6.5, .06, .4), (7.8, .08, .45), (8.6, .06, .4), (9.68, .12, .45), (11.0, .08, .4), (12.44, .09, .45), (13.95, .12, .4)], impact=[0.56, 1.97, 4.02, 5.68, 7.8, 9.68, 11.0, 12.44, 13.95]),
    'sd01c1227': dict(TOTAL=12.7, T_END2=11.6, T_GAME=2.37, T_PROD=2.83, T_NAME=3.3, T_F2=4.17, T_C1=5.73, T_F1=5.73, T_F1b=6.63, T_PRICE=8.0, T_STOCK=9.23, T_CTA=10.23,
                game=['ONE PIECE'], hook=['تتحدّى خويك الليلة؟', 'ديكين بعلبة وحدة'], name=['SET SAIL SD-01', 'LUFFY VS ACE DECK SET'], caps=['', 'وباك بوستر داخل الطقم', 'ولوحة لعب لشخصين'], cap2='ديكين جاهزين للعب',
                price='-5%', sar='عليه خصم الحين', stock='مين فيكم بيفوز؟', order='تعالوا اطلبوه!', seed=1227, hook_fs=80, accent=(56, 225, 255), game_sm='ONE PIECE CARD GAME', h0=True,
                punch=[(0, 0.12, 0.6), (0.6, 0.1, 0.4), (1.15, 0.06, 0.3), (2.37, 0.1, 0.4), (2.83, 0.1, 0.4), (2.92, 0.06, 0.3), (3.3, 0.1, 0.4), (3.38, 0.06, 0.3), (3.85, 0.06, 0.3), (4.17, 0.1, 0.4), (4.72, 0.06, 0.3), (5.73, 0.1, 0.4), (6.28, 0.06, 0.3), (6.63, 0.1, 0.4), (7.18, 0.06, 0.3), (8.0, 0.1, 0.4), (8.55, 0.06, 0.3), (9.23, 0.1, 0.4), (9.78, 0.06, 0.3), (10.23, 0.1, 0.4), (10.78, 0.06, 0.3), (11.6, 0.1, 0.4), (12.0, 0.1, 0.3), (12.3, 0.08, 0.25)], impact=[0.6, 2.37, 2.83, 3.3, 4.17, 5.73, 6.63, 8.0, 9.23, 10.23, 11.6]),
    'st36c0102': dict(TOTAL=14.2, T_END2=13.1, T_GAME=2.16, T_PROD=2.74, T_NAME=3.12, T_F2=4.28, T_C1=5.88, T_F1=5.88, T_F1b=6.96, T_PRICE=8.79, T_STOCK=10.61, T_CTA=11.8,
                game=['ONE PIECE'], hook=['كيد جاي يسحب الفوز!', 'ليدر أصفر جاهز'], name=['ST-36 EUSTASS KID', 'STARTER DECK'], caps=['', 'وعشر كروت دون', 'وباك بوستر بالعلبة'], cap2='51 كرت مع الليدر',
                price='-15%', sar='عليه خصم الحين', stock='مين بيوقف قدامه؟', order='تعالوا اطلبوه!', seed=102, hook_fs=78, accent=(139, 92, 246), game_sm='ONE PIECE CARD GAME', h0=True,
                punch=[(0.0, 0.12, 0.6), (0.56, 0.1, 0.4), (1.11, 0.06, 0.3), (1.72, 0.1, 0.4), (2.16, 0.1, 0.4), (2.27, 0.06, 0.3), (2.71, 0.06, 0.3), (2.74, 0.1, 0.4), (3.12, 0.1, 0.4), (3.29, 0.06, 0.3), (3.67, 0.06, 0.3), (4.28, 0.1, 0.4), (4.83, 0.06, 0.3), (5.88, 0.1, 0.4), (6.43, 0.06, 0.3), (6.96, 0.1, 0.4), (7.51, 0.06, 0.3), (8.79, 0.1, 0.4), (9.34, 0.06, 0.3), (10.61, 0.1, 0.4), (11.16, 0.06, 0.3), (11.8, 0.1, 0.4), (12.35, 0.06, 0.3), (13.1, 0.1, 0.4), (13.6, 0.1, 0.3), (13.65, 0.06, 0.3), (13.9, 0.08, 0.25)], impact=[0.56, 1.72, 2.16, 2.74, 3.12, 4.28, 5.88, 6.96, 8.79, 10.61, 11.8, 13.1]),
}[KEY]
RED = CFG.get('accent', RED)
globals().update({k: v for k, v in CFG.items() if k.startswith('T')})
TOTAL = CFG['TOTAL']; rng = np.random.default_rng(CFG['seed'])
FD = '/home/claude/fonts/'
def FA(s): return ImageFont.truetype(FD + 'font_anton.ttf', s)
def FC(s, w=b'Bold'):
    f = ImageFont.truetype(FD + 'font_cairo.ttf', s); f.set_variation_by_name(w); return f
def T(s, font, fill=WHITE, glow=RED, gr=26, track=0):
    if track:  # letter-spaced latin
        parts = [text_sprite(c, font, fill=fill, glow=None, shadow=False, pad=10) for c in s]
        h = max(p.shape[0] for p in parts); w = sum(p.shape[1] for p in parts) + track * (len(parts) - 1)
        out = np.zeros((h + 60, w + 60, 4), np.uint8); x = 30
        for p in parts:
            out[30 + (h - p.shape[0]):30 + h, x:x + p.shape[1]] = np.maximum(out[30 + (h - p.shape[0]):30 + h, x:x + p.shape[1]], p); x += p.shape[1] + track
        im = Image.fromarray(out[..., [2, 1, 0, 3]], 'RGBA')
        g = Image.new('RGBA', im.size, glow + (0,)); g.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(gr)))
        return to_bgra(Image.alpha_composite(g, im))
    return text_sprite(s, font, fill=fill, glow=glow, glow_r=gr, shadow=True)

def rim(im, w, col=RED):
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS); im = rounded(im, 10)
    pad = 70; c = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    g = Image.new('RGBA', c.size, col + (0,)); m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((pad - 6, pad - 6, pad + im.width + 6, pad + im.height + 6), 14, fill=255)
    g.putalpha(m.filter(ImageFilter.GaussianBlur(30))); c = Image.alpha_composite(c, g); c.alpha_composite(im, (pad, pad)); return to_bgra(c)

logo = Image.open('/home/claude/oh/fetch/bn_ohlogo.png').convert('RGBA')
def logo_spr(w):
    l = logo.resize((w, int(logo.height * w / logo.width)), Image.LANCZOS)
    g = Image.new('RGBA', (l.width + 100, l.height + 100), (0, 0, 0, 0)); gl = Image.new('RGBA', g.size, RED + (0,))
    m = Image.new('L', g.size, 0); m.paste(l.getchannel('A'), (50, 50)); gl.putalpha(m.filter(ImageFilter.GaussianBlur(24)))
    g = Image.alpha_composite(g, gl); g.alpha_composite(l, (50, 50)); return to_bgra(g)
LOGO_BIG, LOGO_MID, LOGO_WM = logo_spr(520), logo_spr(420), logo_spr(140)
def rim_cut(im, w, col=None):  # transparent cutout: glow follows the object's alpha
    col = col or RED; im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    pad = 80; c = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    m = Image.new('L', c.size, 0); m.paste(im.getchannel('A'), (pad, pad))
    g = Image.new('RGBA', c.size, col + (0,)); g.putalpha(m.filter(ImageFilter.GaussianBlur(26)).point(lambda v: min(255, int(v * 1.6))))
    c = Image.alpha_composite(c, g); c.alpha_composite(im, (pad, pad)); return to_bgra(c)
if CFG.get('cut'):
    prod = Image.open(D + 'main.png').convert('RGBA')
    _pw = CFG.get('prodw', (900, 720, 330)); PROD_BIG = rim_cut(prod, _pw[0]); PROD = rim_cut(prod, _pw[1]); PROD_SM = rim_cut(prod, _pw[2])
else:
    prod = Image.open(D + 'main.png').convert('RGB')
    PROD_BIG = rim(prod, 900); PROD = rim(prod, 760); PROD_SM = rim(prod, 330)
STRIP = [rim(Image.open(D + f'c{i}.png').convert('RGB'), 400, col=(c if c else RED)) for i, c in zip((8, 4, 3, 1, 5, 7), (RED, RED, VIOLET, VIOLET, PINK, (60, 110, 255)))]
T_C1 = CFG.get('T_C1', 5.82)
S = dict(
    size=T('المقاسات', FC(92)), sizes=T('S · M · L · XL · XXL · XXXL', FA(62), fill=WHITE, glow=VIOLET, gr=16),
    ya=np.zeros((4, 4, 4), np.uint8),
    game=[T(g, FC(CFG.get('hook_fs', 160), b'Black')) for g in CFG['hook']],
    name0=(lambda sp: cv2.resize(sp, (960, int(sp.shape[0] * 960 / sp.shape[1])), interpolation=cv2.INTER_AREA) if sp.shape[1] > 960 else sp)(T(CFG['name'][0], FA(130), track=6)), name1=(lambda sp: cv2.resize(sp, (960, int(sp.shape[0] * 960 / sp.shape[1])), interpolation=cv2.INTER_AREA) if sp.shape[1] > 1060 else sp)(T(CFG['name'][1], FA(70), fill=(240, 220, 230), glow=VIOLET, track=26)),
    caps=[T(c or ' ', FC(92)) for c in CFG['caps']], cap2=T(CFG['cap2'], FC(96)),
    price=T(CFG['price'], FA(380), track=10), sar=T(CFG.get('sar', 'ريال'), FC(110 if 'sar' not in CFG else 76), glow=VIOLET),
    stock=T(CFG.get('stock', 'متوفر الآن'), FC(60 if 'stock' not in CFG else 84, b'SemiBold'), fill=(220, 210, 230), glow=VIOLET, gr=12),
    order=T(CFG.get('order', 'اطلبه الحين'), FC(130 if 'order' not in CFG else 108, b'Black')), url=T('otakkuhaveen.com', FA(66), fill=WHITE, glow=VIOLET, track=4),
    game_sm=T(CFG.get('game_sm', ' '.join(CFG['game'])), FA(64), fill=(230, 220, 235), glow=RED, gr=12, track=8),
)

# ---------- background: smoke + neon + grain ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
def smoke_tex(seed, sc):
    r = np.random.default_rng(seed); acc = np.zeros((H // 4 + 200, W // 4 + 100), np.float32)
    for o in range(5):
        n = r.standard_normal((acc.shape[0] // (2 ** (4 - o)) + 2, acc.shape[1] // (2 ** (4 - o)) + 2)).astype(np.float32)
        acc += cv2.resize(n, (acc.shape[1], acc.shape[0]), interpolation=cv2.INTER_CUBIC) * (.55 ** o)
    acc = (acc - acc.min()) / (acc.max() - acc.min()); return np.clip((acc - .45) * 2.2, 0, 1)
SM1 = smoke_tex(1, 1); SM2 = smoke_tex(2, 1)
def radial(cx, cy, r): return np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)))[..., None]
VIG = (1 - .75 * np.clip(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .62)) ** 2, 0, 1))[..., None]
NEON_R = radial(W * 1.0, H * .25, 700) * np.array(RED[::-1], np.float32)
NEON_V = radial(0, H * .75, 750) * np.array(VIOLET[::-1], np.float32)
BAR = 150
def background(t, hit=0):
    o1 = int(t * 22) % 200; o2 = int(t * 14) % 100
    s1 = cv2.resize(SM1[o1:o1 + H // 4, :W // 4], (W, H)); s2 = cv2.resize(SM2[200 - o1 // 2 - 1:200 - o1 // 2 - 1 + H // 4, o2:o2 + W // 4] if False else SM2[:H // 4, o2:o2 + W // 4], (W, H))
    f = np.zeros((H, W, 3), np.float32) + (10, 6, 8)
    f += NEON_R * (.35 + .1 * math.sin(t * 1.7) + .4 * hit) * (.4 + s1[..., None])
    f += NEON_V * (.30 + .08 * math.sin(t * 1.1 + 1)) * (.4 + s2[..., None])
    f += (s1 * .5 + s2 * .5)[..., None] * 26
    return f * CFG.get('lift', 1)

def grain_vig_bars(f, t, ca=0):
    if ca > .5:
        sh = int(ca); f[..., 2] = np.roll(f[..., 2], sh, 1); f[..., 0] = np.roll(f[..., 0], -sh, 1)
    f *= VIG
    g = np.random.default_rng(int(t * 30)).standard_normal((H // 2, W // 2)).astype(np.float32)
    f += cv2.resize(g, (W, H), interpolation=cv2.INTER_NEAREST)[..., None] * 7
    f[:BAR] = 0; f[H - BAR:] = 0
    return f

def reveal(spr, p, rtl=False):  # wipe reveal (rtl for Arabic)
    if p >= 1: return spr
    out = spr.copy(); w = spr.shape[1]; c = int(w * max(0, p))
    if rtl: out[:, :w - c, 3] = 0; out[:, w - c:min(w, w - c + 6), :3] = 255
    else: out[:, c:, 3] = 0; out[:, max(0, c - 6):c, :3] = 255
    return out

def line(f, x0, x1, y, a, col=RED):
    if a <= .01: return
    fx = np.clip(f, 0, 255).astype(np.uint8); ov = fx.copy(); cv2.line(ov, (int(x0), int(y)), (int(x1), int(y)), col[::-1], 4, cv2.LINE_AA)
    cv2.addWeighted(ov, a, fx, 1 - a, 0, fx); f[:] = fx

def fade_cut(t):  # dip to black around cuts
    return max([env(t, tc - .12, .12) * 0 + (1 - min(1, abs(t - tc) / .12)) for tc in (T_PROD, T_F2, T_C1, T_F1, T_CTA)] + [0])

def render(t):
    hit = env(t, T_GAME, .7) + env(t, T_PRICE, .8)
    f = background(t, hit)
    H0 = CFG.get('h0', False)
    if t < VO + .3 and not H0:
        p = eio(t / .6); out = eio((t - VO) / .3)
        blit(f, LOGO_BIG, W / 2, H * .46, .92 + .08 * p, p * (1 - out))
    if (VO <= t or H0) and t < T_CTA: blit(f, LOGO_WM, 120, BAR + 70, 1, .85 if H0 else min(1, (t - VO) / .4) * .85)
    if (VO <= t or H0) and t < T_PROD:
        lt = t - VO
        if H0:  # product from frame 1: slow push-in behind the hook, hook text shown at once
            blit(f, PROD, W / 2, H * .655, .68 + .08 * t / T_PROD + .06 * env(t, T_GAME, .4), .9 * (1 - eo((t - T_PROD + .2) / .2)))
            lt = t + .6
        blit(f, S['ya'], W / 2, H * .36, 1, eo(lt / .4) * (1 - eo((t - T_PROD + .25) / .25)))
        if t > T_GAME or H0:
            k = (t + .4) if H0 else t - T_GAME; push = 1 + .05 * (k / 1.4) + (.08 * env(t, T_GAME, .3) if H0 else 0)
            for i, g in enumerate(S['game']):
                kk = k - i * .18 if not H0 else (k if i == 0 else t - T_GAME)
                if kk > 0: blit(f, reveal(g, eo(kk / .35), True), W / 2, H * ((.25 + .085 * i) if H0 else (.42 + .1 * i)), push, 1 - eo((t - T_PROD + .2) / .2))
            line(f, W / 2 - 330 * eo(k / .5), W / 2 + 330 * eo(k / .5), H * (.37 if H0 else .62), 1)
    if T_PROD <= t < T_F2:
        lt = t - T_PROD; s = .86 + .08 * (lt / (T_F1 - T_PROD))
        blit(f, PROD_BIG, W / 2 + 40 * (1 - eo(lt / .6)), H * .42, s, eo(lt / .35))
        if t > T_NAME:
            k = t - T_NAME
            blit(f, reveal(S['name0'], eo(k / .35)), W / 2, H * .74, 1, 1)
            blit(f, S['name1'], W / 2, H * .80, 1, eo((k - .3) / .3))
            line(f, W / 2 - 260 * eo((k - .2) / .4), W / 2 + 260 * eo((k - .2) / .4), H * .775, 1)
    if T_C1 <= t < T_F1:
        lt = t - T_C1
        blit(f, PROD, W / 2 + 30 * (lt / 3), H * .36, .9 + .03 * lt / 3, eo(lt / .3))
        blit(f, reveal(S['size'], eo(lt / .4), True), W / 2, H * .68, 1, 1)
        blit(f, S['sizes'], W / 2, H * .76, 1, eo((lt - .35) / .3))
        line(f, W * .2, W * .2 + W * .6 * eo(lt / .5), H * .645, .9)
    if T_F1 <= t < T_PRICE:
        lt = t - T_F1
        blit(f, PROD, W / 2 - 30 * (lt / 3), H * .36, .9 + .03 * lt / 3, eo(lt / .3))
        for i, (tc, spr) in enumerate(zip([T_F1 + .05, CFG.get('T_F1b', 99)], S['caps'][1:])):
            if t > tc:
                k = t - tc; y = H * (.68 + .075 * i)
                blit(f, reveal(spr, eo(k / .4), True), W / 2, y, 1, 1)
        line(f, W * .2, W * .2 + W * .6 * eo(lt / .5), H * .645, .9)
    if T_F2 <= t < T_C1:
        lt = t - T_F2; off = -lt * 260 + 700 * (1 - eo(lt / .6))
        for i, sp in enumerate(STRIP):
            x = W / 2 + (i - 1) * 460 + off; blit(f, sp, x, H * .44 + (i % 2) * 40 - 20, .95, eo((lt - i * .05) / .3))
        if lt > .4: blit(f, reveal(S['cap2'], eo((lt - .4) / .4), True), W / 2, H * .74, 1, 1)
    if T_PRICE <= t < T_CTA:
        lt = t - T_PRICE
        blit(f, PROD_SM, W / 2, H * .26, 1, eo(lt / .3))
        blit(f, S['price'], W / 2, H * .50, 1.25 - .25 * eo(lt / .3), min(1, lt / .08))
        if lt > .45: blit(f, S['sar'], W / 2, H * .64, 1, eo((lt - .45) / .3))
        ts = CFG.get('T_STOCK', T_PRICE + 1.0)
        if t > ts: blit(f, S['stock'], W / 2, H * .72, 1, eo((t - ts) / .3))
        line(f, W / 2 - 300 * eo(lt / .4), W / 2 + 300 * eo(lt / .4), H * .585, 1)
    if t >= T_CTA:
        lt = t - T_CTA
        blit(f, LOGO_MID, W / 2, H * .30, .95 + .05 * eo(lt / .5), eo(lt / .4))
        if lt > .2: blit(f, reveal(S['order'], eo((lt - .2) / .4), True), W / 2, H * .48, 1, 1)
        if lt > .5: blit(f, S['url'], W / 2, H * .57, 1, eo((lt - .5) / .3))
        if lt > .7: blit(f, S['game_sm'], W / 2, H * .64, 1, eo((lt - .7) / .3))
        if lt > .7: blit(f, PROD_SM, W / 2, H * .76, .8, eo((lt - .7) / .4))
    fc = fade_cut(t)
    if fc > 0: f *= (1 - .85 * fc)
    fl = env(t, T_GAME, .12) * .7 + env(t, T_PRICE, .12) * .6
    if fl > .01: f = f + (np.array(RED[::-1], np.float32) * 1.1 - f) * fl
    ca = env(t, T_GAME, .4) * 10 + env(t, T_PRICE, .4) * 10
    f = grain_vig_bars(np.clip(f, 0, 255), t, ca)
    f = np.clip(f, 0, 255).astype(np.uint8)
    if t > TOTAL - .6: f = (f * max(0, (TOTAL - t) / .6)).astype(np.uint8)
    return f

# ---------- end card (cut + punch-in to the last frame; CFG T_END2) ----------
_render0 = render
def render(t):
    if t < CFG.get('T_END2', 99): return _render0(t)
    lt = t - CFG['T_END2']
    f = background(t, .5)
    blit(f, PROD_BIG, W / 2, H * .40, .62 + .2 * eo(lt / 1.5), 1)
    blit(f, S['order'], W / 2, H * .72, 1 + .04 * math.sin(t * 7), eo(lt / .2))
    blit(f, S['url'], W / 2, H * .80, 1, eo((lt - .1) / .25))
    blit(f, LOGO_WM, 120, BAR + 70, 1, .85)
    f = grain_vig_bars(np.clip(f, 0, 255), t, 6 * env(t, CFG['T_END2'], .3))
    f = np.clip(f, 0, 255).astype(np.uint8)
    if t > TOTAL - .25: f = (f * max(0, (TOTAL - t) / .25)).astype(np.uint8)
    return f

# ---------- punch-in zooms + impact frames (CFG punch=[(t, amt, dur)], impact=[t]); impact frames count as cuts in reel_score ----------
_render1 = render
def render(t):
    f = _render1(t)
    z = 1 + sum(a * max(0, 1 - (t - tc) / d) ** 2 for tc, a, d in CFG.get('punch', []) if 0 <= t - tc < d)
    if z > 1.001:
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    for tc in CFG.get('impact', []):
        if 0 <= t - tc < 2 / FPS: f = 255 - f
    return f

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2:]]; ims = [cv2.resize(render(t), (270, 480)) for t in ts]
        rows = [np.hstack(ims[i:i + 6] + [np.zeros((480, 270, 3), np.uint8)] * (6 - len(ims[i:i + 6]))) for i in range(0, len(ims), 6)]
        cv2.imwrite(D + 'stc.jpg', np.vstack(rows))
    else:
        a, b, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(int(round(a * FPS)), int(round(b * FPS))):
            fa = render(i / FPS).astype(np.uint16); fb = render(i / FPS + .5 / FPS).astype(np.uint16)
            p.stdin.write(((fa + fb) // 2).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait()
