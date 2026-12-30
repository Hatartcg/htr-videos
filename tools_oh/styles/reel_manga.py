import sys, os, subprocess, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import *

KEY = os.environ['OH']
D = f'/home/claude/work/{KEY}/'
VO = 0.5
INK = (18, 12, 24)
PAPER = (246, 242, 250)

CFG = {
    'op14': dict(
        TOTAL=13.9, T_GAME=1.26, T_PROD=2.18, T_NAME=3.54, T_F1=5.26, T_F2=6.74, T_PRICE=8.78, T_CTA=10.34,
        game=['ONE PIECE'], sfx='DON!!', label='BOOSTER BOX', name=['OP-14', 'ENGLISH EDITION'],
        f1=dict(kind='num', n=24, cap='باك في البوكس'), f2=dict(kind='num', n=12, cap='كرت في كل باك', img='alt.png'),
        price='1,000', spot=PINK, seed=3),
    'ygo': dict(
        TOTAL=15.3, T_GAME=1.26, T_PROD=2.48, T_NAME=2.94, T_F1=4.77, T_F2=5.76, T_F2b=7.66, T_PRICE=9.64, T_CTA=11.85,
        game=['YU-GI-OH!'], sfx='DUEL!', label='BOOSTER BOX', name=['MAGNIFICENT', 'MONSTERS'],
        f1=dict(kind='num', n=3, cap='باكات في البوكس'), f2=dict(kind='num', n=15, cap='ULTRA RARE', en=True, img='alt.png', extra='+3 SECRET RARE'),
        price='179', spot=VIOLET, seed=5),
    'suk': dict(
        TOTAL=15.0, T_GAME=1.22, T_PROD=2.58, T_NAME=2.98, T_F1=4.34, T_F1b=5.94, T_F2=7.7, T_PRICE=9.78, T_CTA=11.62,
        game=['JUJUTSU', 'KAISEN'], sfx='DOMAIN!', label='HOODIE', name=['SUKUNA', 'HOODIE'],
        f1=dict(kind='caps', caps=['خامة عالية الجودة', 'دافي للأيام الباردة']), f2=dict(kind='grid', cap='ألوان متعددة'),
        price='200', spot=(220, 40, 90), seed=9),
    'st24': dict(
        TOTAL=14.6, T_GAME=1.14, T_PROD=2.75, T_NAME=3.9, T_F1=5.1, T_F2=7.38, T_PRICE=8.95, T_CTA=11.1,
        hook='تبي تبدأ؟', game=['ONE PIECE', 'CARD GAME'], sfx='SET SAIL!', label='STARTER DECK', name=['JEWELRY BONNEY', 'ST-24'],
        f1=dict(kind='num', n=51, cap='كرت جاهزة للعب'), f2=dict(kind='num', n=1, plus=True, cap='ومعاه باك بوستر!'),
        price='165', spot=PINK, seed=11, sfx_x=.6),
    'bleach': dict(
        TOTAL=15.4, T_GAME=1.85, T_PROD=2.6, T_NAME=3.86, T_F1=4.6, T_F1b=5.2, T_F2=6.7, T_PRICE=10.05, T_CTA=12.5,
        hook='مطر ولا معركة؟', game=['BLEACH'], sfx='SLASH!', label='ANIME MERCH', name=['SWORD UMBRELLA', 'BLEACH'],
        f1=dict(kind='caps', caps=['خفيفة', 'وتنطوي بسهولة']), f2=dict(kind='grid', cap='تصاميم إيتشيغو وبياكويا وآيزن'),
        price='441', spot=(255, 61, 154), seed=21, order='اطلبها الحين!', stock='متوفرة الآن'),
    'narp': dict(
        TOTAL=13.8, T_GAME=1.45, T_PROD=2.42, T_NAME=2.9, T_F1=4.3, T_F1b=5.1, T_F2=6.7, T_PRICE=8.58, T_CTA=10.34,
        hook='الكيوبي على جدارك!', game=['NARUTO'], sfx='BELIEVE IT!', label='ANIME POSTER', name=['NARUTO', 'SHIPPUDEN'],
        f1=dict(kind='caps', caps=['ألوانه حيّة', 'وتفاصيله دقيقة']), f2=dict(kind='grid', cap='يزيّن غرفتك أو مكتبك'),
        price='200', spot=(139, 92, 246), seed=27, sfx_x=.62),
    'st36': dict(
        TOTAL=15.2, T_GAME=2.69, T_PROD=4.16, T_NAME=5.71, T_F1=6.76, T_F2=8.05, T_F2b=9.37, T_PRICE=10.84, T_CTA=12.27,
        hook='قوة المغناطيس بيدك!', game=['ONE PIECE', 'CARD GAME'], sfx='CLANG!', label='STARTER DECK', name=['CAPTAIN KID', 'ST-36'],
        f1=dict(kind='num', n=51, cap='كرت جاهزة للعب'), f2=dict(kind='num', n=10, cap='DON!! CARDS', en=True, extra='+1 BOOSTER PACK OP-16'),
        price='105', spot=(255, 61, 154), seed=36, sfx_x=.62),
    'kan': dict(
        TOTAL=13.9, T_GAME=1.3, T_PROD=2.34, T_NAME=2.66, T_F1=4.74, T_F1b=6.7, T_F2=7.78, T_PRICE=8.98, T_CTA=10.9,
        hook='الوردي صار سلاح!', game=['DEMON SLAYER'], sfx='BLOOM!', label='ANIME SWORD', name=['KANAE SWORD', 'DEMON SLAYER'],
        f1=dict(kind='caps', caps=['شفرته من مادة PU', 'ولونه وردي']), f2=dict(kind='grid', cap='يخطف العين!'),
        price='167', spot=(139, 92, 246), seed=58, sfx_x=.66),
    'tglamp': dict(
        TOTAL=14.4, T_GAME=1.0, T_PROD=3.0, T_NAME=3.4, T_F1=5.6, T_F1b=6.6, T_F2=8.0, T_PRICE=9.6, T_CTA=11.6,
        hook='خلّ كانيكي ينوّر ليلك!', game=['TOKYO GHOUL'], sfx='GLOW!', label='ANIME LAMP', name=['KANEKI LAMP', 'TOKYO GHOUL'],
        f1=dict(kind='caps', caps=['لمبة مضيئة', 'تعطي غرفتك لمسة أنمي']), f2=dict(kind='grid', cap='تخطف العين بالليل!'),
        price='84', spot=(255, 61, 154), seed=66, sfx_x=.66),
    'tanj': dict(
        TOTAL=12.3, T_GAME=1.54, T_PROD=2.34, T_NAME=2.66, T_F1=4.42, T_F1b=99, T_F2=5.62, T_PRICE=7.46, T_CTA=9.06, T_END2=10.9,
        hook='نَفَس الماء صار هودي!', game=['DEMON SLAYER'], sfx='WATER!', label='ANIME HOODIE', name=['TANJIRO HOODIE', 'DEMON SLAYER'],
        f1=dict(kind='caps', caps=['ألوان متعددة']), f2=dict(kind='grid', cap='خامة عالية الجودة'),
        price='200', spot=(139, 92, 246), seed=113, sfx_x=.66, h0=True),
    'dsk': dict(
        TOTAL=14.0, T_GAME=1.78, T_PROD=2.7, T_NAME=3.0, T_F1=4.02, T_F1b=99, T_F2=5.66, T_PRICE=8.66, T_CTA=11.22, T_END2=13.3,
        hook='سيف النيتشيرين صار بيدك!', game=['DEMON SLAYER'], sfx='SLASH!', label='ANIME KATANA', name=['NICHIRIN KATANA', 'DEMON SLAYER'],
        f1=dict(kind='num', n=27, cap='تصميم تختار منها', img='alt.png'), f2=dict(kind='grid', cap='تانجيرو، رينغوكو، شينوبو وغيرهم'),
        price='287', spot=(255, 61, 154), seed=117, sfx_x=.66, h0=True, hookfs=96, z0=.18, punch=[(6.38, .12, .5), (7.1, .10, .6), (10.1, .10, .5), (12.06, .08, .6), (13.6, .06, .4)], impact=[0.5, 6.38, 7.1, 9.6, 10.1, 12.06, 12.9, 13.62]),
    'mit': dict(
        TOTAL=13.6, T_GAME=1.74, T_PROD=2.7, T_NAME=4.18, T_F1=6.82, T_F1b=7.94, T_F2=8.4, T_PRICE=9.34, T_CTA=11.06, T_END2=12.5,
        hook='هاشيرا الحب صار تيشيرت!', game=['DEMON SLAYER'], sfx='LOVE!', label="WOMEN'S T-SHIRT", name=['MITSURI TEE', 'DEMON SLAYER'],
        f1=dict(kind='caps', caps=['مطبوع بتصميم', 'مستوحى من الأنمي']), f2=dict(kind='grid', cap='ستايل ميتسوري!'),
        price='60', spot=(255, 61, 154), seed=120, sfx_x=.66, h0=True, hookfs=82, z0=.18,
        punch=[(4.18, .10, .5), (5.34, .08, .6), (9.34, .10, .5), (11.06, .08, .6)], impact=[0.5, 4.18, 5.34, 8.4, 9.34, 11.06, 12.5]),
    'ich': dict(
        TOTAL=13.7, T_GAME=1.6, T_PROD=3.95, T_NAME=4.14, T_F1=6.54, T_F1b=7.7, T_F2=8.45, T_PRICE=9.15, T_CTA=10.97, T_END2=12.9,
        hook='سيف إيتشيغو تشيله معك!', game=['BLEACH'], sfx='GETSUGA!', label='MINI METAL SWORD', name=['ICHIGO SWORD', 'BLEACH'],
        f1=dict(kind='caps', caps=['معدن عالي الجودة', 'وتفاصيل دقيقة']), f2=dict(kind='grid', cap='صغير وتاخذه معك!'),
        price='45', spot=(139, 92, 246), seed=1123, sfx_x=.66, h0=True, hookfs=86, z0=.18,
        punch=[(2.2, .10, .5), (2.5, .06, .4), (5.05, .10, .5), (5.5, .06, .4), (7.25, .10, .5), (7.7, .08, .5), (10.32, .10, .5), (11.45, .10, .5), (11.8, .06, .5), (12.25, .08, .35), (12.9, .14, .35), (13.2, .08, .25), (13.45, .08, .25)], impact=[0.5, 1.6, 3.95, 5.33, 6.54, 7.72, 9.15, 10.97, 11.6, 12.9]),
    'zq': dict(
        TOTAL=12.0, T_GAME=1.94, T_PROD=3.3, T_NAME=3.98, T_F1=5.18, T_F1b=99, T_F2=6.26, T_PRICE=7.86, T_CTA=9.54, T_END2=11.0,
        hook='جدارك ناقصه كلمة من بطلك!', game=['ANIME', 'POSTERS'], sfx='WOW!', label='WALL POSTERS', name=['ANIME POSTERS', 'PICK YOUR DESIGN'],
        f1=dict(kind='num', n=13, cap='تصميم تختار منها', img='alt.png'), f2=dict(kind='grid', cap='وأكثر من مقاس!'),
        price='200', spot=(255, 61, 154), seed=1126, prodw=940, h0s=.98, sfx_x=.68, h0=True, hookfs=84, z0=.24,
        punch=[(0.75, .14, .3), (1.05, .12, .25), (1.3, .14, .3), (1.65, .12, .25), (1.94, .16, .35), (2.3, .14, .3), (2.6, .12, .25), (2.85, .12, .25), (3.3, .08, .5), (4.1, .10, .3), (4.54, .10, .35), (4.9, .06, .25), (5.7, .08, .5), (6.6, .08, .5), (7.1, .10, .5), (8.2, .10, .3), (8.6, .10, .3), (8.94, .10, .4), (9.15, .10, .25), (9.35, .08, .2), (10.04, .12, .3), (10.35, .10, .3), (10.7, .12, .3), (11.0, .16, .3), (11.3, .12, .25), (11.55, .12, .2), (11.75, .10, .2)],
        impact=[0.5, 1.3, 1.94, 2.5, 3.3, 4.4, 5.18, 6.26, 7.86, 8.44, 8.9, 9.54, 10.5, 11.0, 11.5]),
    'st25': dict(
        TOTAL=13.6, T_GAME=2.9, T_PROD=3.86, T_NAME=4.14, T_F1=5.06, T_F2=6.42, T_F2b=7.66, T_PRICE=9.3, T_CTA=10.58, T_END2=12.1,
        hook='باغي جاي يقلب الطاولة!', game=['ONE PIECE', 'CARD GAME'], sfx='BARA BARA!', label='STARTER DECK', name=['BUGGY', 'ST-25'],
        f1=dict(kind='num', n=51, cap='كرت جاهزة للعب'), f2=dict(kind='num', n=10, cap='DON!! CARDS', en=True, extra='+1 BOOSTER PACK OP-11'),
        price='???', sar='وش بيطلع لك؟', stock='متوفر الآن', order='تعالوا اطلبوه!', spot=(139, 92, 246), seed=1201, sfx_x=.64, h0=True, hookfs=86, z0=.22,
        punch=[(0.7, .12, .3), (1.2, .10, .3), (1.6, .12, .3), (2.2, .14, .3), (2.5, .12, .3), (2.9, .16, .35), (3.3, .10, .3), (3.86, .08, .4), (4.5, .10, .3), (5.06, .12, .35), (5.5, .12, .3), (5.9, .10, .3), (6.42, .12, .35), (7.0, .08, .3), (7.66, .12, .35), (8.2, .14, .3), (8.65, .12, .3), (9.3, .16, .35), (9.7, .10, .3), (10.1, .12, .3), (10.58, .10, .35), (11.1, .10, .3), (11.6, .10, .3), (12.1, .16, .35), (12.6, .10, .3), (13.0, .08, .25)],
        impact=[0.5, 1.6, 2.4, 2.9, 5.06, 5.7, 6.42, 7.66, 8.2, 9.3, 10.0, 10.58, 11.6, 12.1, 12.8]),
    'st30': dict(
        TOTAL=15.2, T_GAME=2.71, T_PROD=3.79, T_NAME=4.36, T_F1=6.79, T_F2=8.0, T_F2b=9.25, T_PRICE=11.19, T_CTA=12.46, T_END2=14.4,
        hook='لوفي وإيس في ليدر واحد!', game=['ONE PIECE', 'CARD GAME'], sfx='BROTHERS!', label='STARTER DECK EX', name=['LUFFY & ACE', 'ST-30'],
        f1=dict(kind='num', n=51, cap='كرت في الديك'), f2=dict(kind='num', n=10, cap='DON!! CARDS', en=True, extra='+1 BONUS PACK (3 CARDS)'),
        price='???', sar='أي كرت بيطلع لك؟', stock='متوفر الآن', order='تعالوا اطلبوه!', spot=(255, 61, 154), seed=1205, sfx_x=.64, h0=True, hookfs=80, z0=.22,
        punch=[(0.6, .12, .3), (1.1, .10, .3), (1.6, .12, .3), (2.1, .12, .3), (2.71, .16, .35), (3.2, .10, .3), (3.79, .1, .4), (4.36, .10, .35), (5.0, .10, .3), (5.6, .12, .3), (6.2, .10, .3), (6.79, .12, .35), (7.4, .10, .3), (8.0, .12, .35), (8.6, .10, .3), (9.25, .12, .35), (9.9, .12, .3), (10.5, .10, .3), (11.19, .16, .35), (11.8, .10, .3), (12.46, .10, .35), (13.0, .10, .3), (13.6, .10, .3), (14.4, .16, .35), (14.9, .08, .25)],
        impact=[0.5, 1.6, 2.54, 2.71, 3.79, 4.36, 6.79, 7.4, 8.0, 9.25, 9.9, 11.19, 12.46, 13.6, 14.4]),
    'st35': dict(
        TOTAL=15.2, T_GAME=2.1, T_PROD=2.7, T_NAME=3.7, T_F1=5.03, T_F2=6.77, T_F2b=7.87, T_PRICE=9.8, T_CTA=12.33, T_END2=14.4,
        hook='سابو ولّع الطاولة!', game=['ONE PIECE', 'CARD GAME'], sfx='MERA MERA!', label='STARTER DECK', name=['SABO', 'ST-35'],
        f1=dict(kind='num', n=51, cap='كرت مع الليدر'), f2=dict(kind='num', n=10, cap='DON!! CARDS', en=True, extra='+1 BOOSTER PACK OP-16'),
        price='-15%', sar='عليه عرض الحين!', sarfs=96, stock='متوفر الآن', order='تعالوا اطلبوه!', spot=(255, 61, 154), seed=1209, sfx_x=.64, h0=True, hookfs=86, z0=.22,
        punch=[(0.5, 0.1, .3), (0.57, 0.16, .3), (1.26, 0.1, .3), (1.37, 0.16, .3), (2.02, 0.1, .3), (2.1, 0.16, .3), (2.7, 0.16, .3), (2.78, 0.1, .3), (3.54, 0.1, .3), (3.7, 0.16, .3), (4.3, 0.1, .3), (5.03, 0.16, .3), (5.06, 0.1, .3), (5.82, 0.1, .3), (6.58, 0.1, .3), (6.77, 0.16, .3), (7.34, 0.1, .3), (7.87, 0.16, .3), (8.09, 0.1, .3), (8.85, 0.1, .3), (9.61, 0.1, .3), (9.8, 0.16, .3), (10.37, 0.1, .3), (11.1, 0.16, .3), (11.13, 0.1, .3), (11.89, 0.1, .3), (12.33, 0.16, .3), (12.65, 0.1, .3), (13.41, 0.1, .3), (14.17, 0.1, .3), (14.4, 0.16, .3), (14.93, 0.1, .3)],
        impact=[0.5, 1.37, 2.1, 2.7, 3.7, 5.03, 6.77, 7.87, 9.8, 11.1, 12.33, 13.6, 14.4]),
    'st33m1212': dict(
        TOTAL=15.0, T_GAME=2.16, T_PROD=2.8, T_NAME=3.32, T_F1=4.34, T_F2=6.0, T_F2b=6.45, T_PRICE=8.79, T_CTA=12.28, T_END2=14.1,
        hook='كوزان جمّد الطاولة!', game=['ONE PIECE', 'CARD GAME'], sfx='ICE AGE!', label='STARTER DECK', name=['KUZAN', 'ST-33'],
        f1=dict(kind='num', n=51, cap='كرت مع الليدر'), f2=dict(kind='num', n=10, cap='DON!! CARDS', en=True, extra='+1 BOOSTER PACK OP-16'),
        price='-15%', sar='مين يوقف قدام الثلج؟', sarfs=84, stock='متوفر الآن', order='تعالوا اطلبوه!', spot=(56, 225, 255), seed=1212, sfx_x=.64, h0=True, hookfs=86, z0=.22,
        punch=[(0.0, 0.1, 0.4), (0.55, 0.1, 0.5), (1.6, 0.1, 0.4), (2.16, 0.1, 0.5), (2.8, 0.1, 0.5), (3.32, 0.1, 0.5), (4.0, 0.1, 0.4), (4.34, 0.1, 0.5), (4.8, 0.1, 0.4), (5.6, 0.1, 0.4), (6.0, 0.1, 0.5), (6.45, 0.1, 0.5), (7.2, 0.1, 0.4), (8.0, 0.1, 0.4), (8.79, 0.1, 0.5), (9.6, 0.1, 0.4), (10.4, 0.1, 0.4), (10.87, 0.1, 0.5), (11.2, 0.1, 0.4), (12.0, 0.1, 0.4), (12.28, 0.1, 0.5), (12.8, 0.1, 0.4), (13.6, 0.1, 0.4), (14.1, 0.1, 0.5), (14.4, 0.1, 0.4)],
        impact=[0.55, 2.16, 2.8, 3.32, 4.34, 6.0, 6.45, 8.79, 10.87, 12.28, 14.1]),
    'ib07m': dict(
        TOTAL=15.1, T_GAME=2.66, T_PROD=3.49, T_NAME=4.53, T_F1=5.89, T_F1b=6.7, T_F2=8.05, T_F2b=9.79, T_PRICE=10.9, T_CTA=12.12, T_END2=14.3,
        hook='رايلي وشاكي في بوكس واحد!', game=['ONE PIECE', 'CARD GAME'], sfx='DARK KING!', label='ILLUSTRATION BOX', name=['IB-07', 'ONE PIECE'],
        f1=dict(kind='caps', caps=['كروت برومو', 'برسومات خاصة']), f2=dict(kind='grid', cap='ومعها باكات بوستر'),
        price='-5%', sar='عليه خصم الحين', stock='متوفر الآن', order='تعالوا اطلبوه!', spot=(139, 92, 246), seed=1221, sfx_x=.64, h0=True, hookfs=80, z0=.22,
        punch=[(0.5, 0.12, 0.3), (1.2, 0.1, 0.3), (1.8, 0.1, 0.3), (2.66, 0.14, 0.35), (3.16, 0.1, 0.3), (3.49, 0.14, 0.35), (3.99, 0.1, 0.3), (4.53, 0.14, 0.35), (5.03, 0.1, 0.3), (5.89, 0.14, 0.35), (6.39, 0.1, 0.3), (6.9, 0.1, 0.3), (8.05, 0.14, 0.35), (8.55, 0.1, 0.3), (9.79, 0.14, 0.35), (10.29, 0.1, 0.3), (10.9, 0.14, 0.35), (11.4, 0.1, 0.3), (11.5, 0.1, 0.3), (12.12, 0.14, 0.35), (12.62, 0.1, 0.3), (14.3, 0.14, 0.35), (14.8, 0.1, 0.3)],
        impact=[0.5, 2.66, 3.49, 4.53, 5.89, 8.05, 9.79, 10.9, 12.12, 14.3]),
    'st24m1224': dict(
        TOTAL=14.4, T_GAME=2.23, T_PROD=2.93, T_NAME=3.57, T_F1=4.53, T_F2=6.2, T_F2b=7.28, T_PRICE=8.85, T_CTA=11.32, T_END2=13.3,
        hook='ديك أخضر.. جاهز الليلة!', game=['ONE PIECE', 'CARD GAME'], sfx='GAME ON!', label='STARTER DECK', name=['JEWELRY BONNEY', 'ST-24'],
        f1=dict(kind='num', n=51, cap='كرت مع الليدر'), f2=dict(kind='num', n=10, cap='DON!! CARDS', en=True, extra='+1 BOOSTER PACK OP-11'),
        price='-5%', sar='عليه خصم الحين', stock='متوفر الآن', order='تعالوا اطلبوه!', spot=(56, 225, 255), seed=1224, sfx_x=.64, h0=True, hookfs=76, z0=.22,
        punch=[(0.5, 0.14, 0.35), (1.0, 0.1, 0.3), (2.23, 0.14, 0.35), (2.73, 0.1, 0.3), (2.93, 0.14, 0.35), (3.43, 0.1, 0.3), (3.57, 0.14, 0.35), (4.07, 0.1, 0.3), (4.53, 0.14, 0.35), (5.03, 0.1, 0.3), (6.2, 0.14, 0.35), (6.7, 0.1, 0.3), (7.28, 0.14, 0.35), (7.78, 0.1, 0.3), (8.85, 0.14, 0.35), (9.35, 0.1, 0.3), (10.1, 0.14, 0.35), (10.6, 0.1, 0.3), (11.32, 0.14, 0.35), (11.82, 0.1, 0.3), (13.3, 0.14, 0.35), (13.8, 0.1, 0.3)],
        impact=[0.5, 2.23, 2.93, 3.57, 4.53, 6.2, 7.28, 8.85, 10.1, 11.32, 13.3]),
    'nar1229m': dict(
        TOTAL=13.4, T_GAME=2.23, T_PROD=3.17, T_NAME=4.03, T_F1=5.3, T_F2=6.47, T_F2b=99, T_F2c=7.7, T_PRICE=8.57, T_CTA=11.37, T_END2=12.6,
        hook='٢٤ باك.. مين يطلّع سيكرت؟', game=['NARUTO'], sfx='DATTEBAYO!', label='MYTHOS BOX', name=['NARUTO MYTHOS', '2ND EDITION'],
        f1=dict(kind='num', n=24, cap='باك في البوكس'), f2=dict(kind='caps', caps=['فرص سيكرت رير', 'وبارالل!']),
        price='-5%', sar='عليه خصم الحين', stock='الكمية محدودة', order='تعالوا اطلبوه!', spot=(255, 61, 154), seed=1229, sfx_x=.64, h0=True, hookfs=74, z0=.22,
        punch=[(0.5, 0.14, 0.35), (1.0, 0.1, 0.3), (1.43, 0.14, 0.35), (1.93, 0.1, 0.3), (2.23, 0.14, 0.35), (2.73, 0.1, 0.3), (3.17, 0.14, 0.35), (3.67, 0.1, 0.3), (4.03, 0.14, 0.35), (4.53, 0.1, 0.3), (5.3, 0.14, 0.35), (5.8, 0.1, 0.3), (6.47, 0.14, 0.35), (6.97, 0.1, 0.3), (8.57, 0.14, 0.35), (9.07, 0.1, 0.3), (9.73, 0.14, 0.35), (10.23, 0.1, 0.3), (11.37, 0.14, 0.35), (11.87, 0.1, 0.3), (13.1, 0.14, 0.35), (13.6, 0.1, 0.3)],
        impact=[0.5, 1.43, 2.23, 3.17, 4.03, 5.3, 6.47, 8.57, 9.73, 11.37, 13.1]),
    'st34m1231': dict(
        TOTAL=15.1, T_GAME=2.13, T_PROD=3.06, T_NAME=3.57, T_F1=6.07, T_F2=7.76, T_F2b=8.85, T_PRICE=10.39, T_CTA=12.79, T_END2=14.0,
        hook='كاتاكوري يشوف المستقبل!', game=['ONE PIECE', 'CARD GAME'], sfx='MOCHI!', label='STARTER DECK', name=['KATAKURI', 'ST-34'],
        f1=dict(kind='num', n=51, cap='كرت مع الليدر'), f2=dict(kind='num', n=10, cap='DON!! CARDS', en=True, extra='+1 BOOSTER PACK OP-16'),
        price='-15%', sar='عليه خصم الحين', stock='متوفر الآن', order='تعالوا اطلبوه!', spot=(139, 92, 246), seed=1231, sfx_x=.64, h0=True, hookfs=62, z0=.22,
        punch=[(0.5, 0.14, 0.35), (1.0, 0.1, 0.3), (2.13, 0.14, 0.35), (2.63, 0.1, 0.3), (3.06, 0.14, 0.35), (3.57, 0.14, 0.35), (4.07, 0.1, 0.3), (4.53, 0.14, 0.35), (5.03, 0.1, 0.3), (6.07, 0.14, 0.35), (6.57, 0.1, 0.3), (7.76, 0.14, 0.35), (8.26, 0.1, 0.3), (8.85, 0.14, 0.35), (9.35, 0.1, 0.3), (10.39, 0.14, 0.35), (10.89, 0.1, 0.3), (11.57, 0.14, 0.35), (12.07, 0.1, 0.3), (12.79, 0.14, 0.35), (13.29, 0.1, 0.3), (14.0, 0.14, 0.35), (14.5, 0.1, 0.3)],
        impact=[0.5, 2.13, 3.06, 3.57, 4.53, 6.07, 7.76, 8.85, 10.39, 11.57, 12.79, 14.0]),
}[KEY]
globals().update({k: v for k, v in CFG.items() if k.startswith('T')})
TOTAL = CFG['TOTAL']; SPOT = CFG['spot']
rng = np.random.default_rng(CFG['seed'])

def fit(spr, maxw=980):
    h, w = spr.shape[:2]
    return spr if w <= maxw else cv2.resize(spr, (maxw, int(h * maxw / w)), interpolation=cv2.INTER_AREA)

# ---------- sprite makers ----------
def ink_text(s, font, fill=WHITE, stroke=14, shadow_col=None, off=12):
    """manga title: fill + thick ink stroke + hard offset spot-colour shadow"""
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10))); bb = d0.textbbox((0, 0), s, font=font, stroke_width=stroke)
    pad = 30; w, h = bb[2] - bb[0] + 2 * pad + off, bb[3] - bb[1] + 2 * pad + off
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); ox, oy = pad - bb[0], pad - bb[1]
    if shadow_col: d.text((ox + off, oy + off), s, font=font, fill=shadow_col, stroke_width=stroke, stroke_fill=shadow_col)
    d.text((ox, oy), s, font=font, fill=fill, stroke_width=stroke, stroke_fill=INK)
    return to_bgra(im)

def bubble(s, font, tail=(-.25, 1), pad=(60, 40), fill=WHITE, fg=INK, jag=False):
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10))); bb = d0.textbbox((0, 0), s, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]; w, h = tw + 2 * pad[0], th + 2 * pad[1]
    M = 90; im = Image.new('RGBA', (w + 2 * M, h + 2 * M), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = M + w / 2, M + h / 2
    if jag:
        pts = []
        for i in range(36):
            a = i / 36 * 2 * math.pi; r = 1.0 if i % 2 == 0 else .82
            pts.append((cx + (w / 2 + 40) * r * math.cos(a), cy + (h / 2 + 40) * r * math.sin(a)))
        d.polygon(pts, fill=INK); pts2 = [(cx + (x - cx) * .93, cy + (y - cy) * .9) for x, y in pts]; d.polygon(pts2, fill=fill)
    else:
        tx = cx + tail[0] * w; ty = cy + tail[1] * (h / 2 + 70)
        tri = [(tx, ty), (cx + tail[0] * w * .3 - 30, cy + h * .3), (cx + tail[0] * w * .3 + 40, cy + h * .3)]
        d.polygon(tri, fill=INK); d.ellipse((M - 10, M - 10, M + w + 10, M + h + 10), fill=INK)
        tri2 = [(tx + (cx - tx) * .12, ty + (cy - ty) * .12 - 6), tri[1], tri[2]]
        d.ellipse((M, M, M + w, M + h), fill=fill); d.polygon([(p[0], p[1] - 2) for p in tri2], fill=fill)
    d.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1]), s, font=font, fill=fg)
    return to_bgra(im)

def tag(s, font, bg=INK, fg=WHITE, skew=-8):
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10))); bb = d0.textbbox((0, 0), s, font=font)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]; w, h = tw + 80, th + 44
    im = Image.new('RGBA', (w + 60, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(30 + 20, 8 + 8), (30 + w + 20, 8 + 8), (30 + w - 0, 8 + h + 8), (30 - 0, 8 + h + 8)], fill=SPOT)
    d.polygon([(30 + 20, 8), (30 + w + 20, 8), (30 + w, 8 + h), (30, 8 + h)], fill=bg)
    d.text((30 + 10 + 40 - bb[0], 8 + 22 - bb[1]), s, font=font, fill=fg)
    return to_bgra(im)

def panel_img(im, w, border=12, tone=True):
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    c = Image.new('RGBA', (im.width + 2 * border + 24, im.height + 2 * border + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rectangle((24, 24, c.width - 1, c.height - 1), fill=SPOT + (255,))  # hard spot shadow
    d.rectangle((0, 0, c.width - 25, c.height - 25), fill=INK + (255,))
    c.paste(im, (border, border)); return to_bgra(c)

# ---------- assets ----------
logo = Image.open('/home/claude/oh/fetch/bn_ohlogo.png').convert('RGBA')
def logo_spr(w):
    l = logo.resize((w, int(logo.height * w / logo.width)), Image.LANCZOS)
    pd = int(w * .1); g = Image.new('RGBA', (l.width + 2 * pd + 20, l.height + 2 * pd + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    d.rounded_rectangle((20, 20, g.width - 1, g.height - 1), pd, fill=SPOT + (255,))
    d.rounded_rectangle((0, 0, g.width - 21, g.height - 21), pd, fill=INK + (255,))
    g.alpha_composite(l, (pd, pd)); return to_bgra(g)
LOGO_BIG, LOGO_MID, LOGO_WM = logo_spr(600), logo_spr(480), logo_spr(160)

prod = Image.open(D + 'main.png').convert('RGB')
PROD = panel_img(prod, CFG.get('prodw', 700 if prod.height / prod.width > 1.05 else 760))
PROD_SM = panel_img(prod, 340, border=8)
ALT = panel_img(Image.open(D + 'alt.png').convert('RGB'), 500, border=10) if os.path.exists(D + 'alt.png') else PROD_SM
GRID = [panel_img(Image.open(D + f'c{i}.png').convert('RGB'), 290, border=8) for i in (1, 3, 4, 5, 7, 8)] if CFG['f2']['kind'] == 'grid' else []

S = dict(
    ya=bubble(CFG.get('hook', 'تبي؟'), FL(CFG.get('hookfs', 120)), tail=(.3, 1)),
    game=[fit(ink_text(g, FB(160 if len(CFG['game']) == 1 else 140), fill=WHITE, stroke=16, shadow_col=SPOT + (255,), off=16), 1000) for g in CFG['game']],
    sfx=ink_text(CFG['sfx'], FB(120), fill=SPOT, stroke=10, shadow_col=INK + (255,), off=8),
    label=tag(CFG['label'], FB(56)),
    name=[fit(ink_text(CFG['name'][0], FB(150), fill=WHITE, stroke=14, shadow_col=SPOT + (255,))), fit(tag(CFG['name'][1], FB(64), bg=WHITE, fg=INK))],
    burst=bubble(CFG['price'], FB(230 if len(CFG['price']) > 3 else 260), fill=SPOT, fg=WHITE, jag=True, pad=(90, 70)),
    sar=bubble(CFG.get('sar', 'ريال بس!'), FL(CFG.get('sarfs', 110)), tail=(-.3, -1)),
    stock=tag(CFG.get('stock','متوفر الآن'), FL(64)),
    bam=ink_text('BAM!', FB(110), fill=WHITE, stroke=10, shadow_col=SPOT + (255,), off=8),
    order=bubble(CFG.get('order','اطلبه الحين!'), FL(140), tail=(.25, 1)),
    url=tag('otakkuhaveen.com', FB(52), bg=SPOT),
    game_sm=fit(ink_text(' '.join(CFG['game']), FB(66), fill=WHITE, stroke=8, shadow_col=SPOT + (255,), off=6), 900),
)
for k in ('f1', 'f2'):
    f = CFG[k]
    if f.get('cap'): S[k + 'cap'] = fit(tag(f['cap'], FB(70), bg=SPOT) if f.get('en') else bubble(f['cap'], FL(110), tail=(-.3, -1)))
    if f.get('caps'): S[k + 'caps'] = [fit(bubble(c, FL(104), tail=((-.3, -1) if i == 0 else (.3, -1)))) for i, c in enumerate(f['caps'])]
    if f.get('extra'): S[k + 'extra'] = tag(f['extra'], FB(60))
NMAX = max([CFG[k].get('n', 1) for k in ('f1', 'f2')])
PLUS = ink_text('+1', FB(400), fill=WHITE, stroke=20, shadow_col=SPOT + (255,), off=22)
NUMS = {n: ink_text(str(n), FB(400), fill=WHITE, stroke=20, shadow_col=SPOT + (255,), off=22) for n in range(1, NMAX + 1)}

# ---------- paper background + halftone ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
PAPERF = np.empty((H, W, 3), np.float32); PAPERF[:] = PAPER[::-1]
def halftone(cell, dens, col):
    """dot screen: dens (H,W) in 0..1 -> mask"""
    gx = (xx % cell) - cell / 2; gy = (yy % cell) - cell / 2
    r = np.sqrt(gx * gx + gy * gy); rad = dens * cell * .62
    return np.clip(rad - r + .5, 0, 1)[..., None] * (np.array(col[::-1], np.float32) - PAPERF)
dens = np.clip(((xx / W) * .6 + (1 - yy / H) * .5 - .35), 0, 1) * .9
TONE1 = halftone(18, dens, VIOLET)
dens2 = np.clip(((1 - xx / W) * .6 + (yy / H) * .6 - .5), 0, 1)
TONE2 = halftone(14, dens2, SPOT)
BG0 = np.clip(PAPERF + TONE1 * .55 + TONE2 * .45, 0, 255)
ANG = np.arctan2(yy - H * .45, xx - W / 2); RR = np.sqrt((xx - W / 2) ** 2 + (yy - H * .45) ** 2)
LINES = rng.uniform(0, 2 * np.pi, 90); LW = rng.uniform(.004, .014, 90)

def speedlines(f, amt, cx=W / 2, cy=H * .45, r0=330, seed=0):
    if amt <= .01: return f
    r2 = np.random.default_rng(seed)
    ov = f.copy().astype(np.uint8)
    for a, w in zip(LINES + r2.uniform(-.03, .03, len(LINES)), LW):
        r1 = r0 + r2.uniform(0, 160); R = 1500
        p = [(cx + r1 * math.cos(a), cy + r1 * math.sin(a)), (cx + R * math.cos(a - w), cy + R * math.sin(a - w)), (cx + R * math.cos(a + w), cy + R * math.sin(a + w))]
        cv2.fillPoly(ov, [np.int32(p)], INK[::-1], cv2.LINE_AA)
    return f * (1 - amt) + ov.astype(np.float32) * amt

def background(t, lines=0, cy=H * .45):
    f = BG0.copy()
    # slow tone drift
    sh = int(6 * math.sin(t * 1.3))
    if sh: f = np.roll(f, sh, axis=0)
    return speedlines(f, lines, cy=cy, seed=int(t * 15))

def panel_mask(poly):
    m = np.zeros((H, W), np.uint8); cv2.fillPoly(m, [np.int32(poly)], 255, cv2.LINE_AA); return (m.astype(np.float32) / 255)[..., None]
def draw_border(f, poly, th=12):
    fx = np.clip(f, 0, 255).astype(np.uint8); cv2.polylines(fx, [np.int32(poly)], True, INK[::-1], th, cv2.LINE_AA); f[:] = fx

def shine(spr, p01):
    h, w = spr.shape[:2]; ys, xs = np.mgrid[0:h, 0:w]; p = p01 * (w + h * .6) - h * .3
    band = np.exp(-(((xs + ys * .5) - p) / 50.0) ** 2)
    spr = spr.copy(); spr[..., :3] = np.clip(spr[..., :3] + (band[..., None] * 170 * (spr[..., 3:4] > 0)), 0, 255).astype(np.uint8)
    return spr

def ink_flash(t):  # black/white impact frames
    return env(t, T_GAME, .08) * 1.0 + env(t, T_PRICE + .02, .08) * 1.0

def wipe(t, t0):  # diagonal page-wipe transition progress (ink slab sweeping)
    return eio((t - t0 + .16) / .32)

def slab(f, p, col=INK):
    """diagonal slab sweeping right->left, p 0..1"""
    if p <= 0 or p >= 1: return
    x = 1600 - p * 3300; SW = 1700
    poly = [(x, 0), (x + SW, 0), (x + SW - 500, H), (x - 500, H)]
    fx = np.clip(f, 0, 255).astype(np.uint8); cv2.fillPoly(fx, [np.int32(poly)], col[::-1], cv2.LINE_AA)
    poly2 = [(x - 60, 0), (x, 0), (x - 500, H), (x - 560, H)]
    cv2.fillPoly(fx, [np.int32(poly2)], SPOT[::-1], cv2.LINE_AA); f[:] = fx

def num_scene(f, t, t0, t1, fc, which):
    lt = t - t0; n = fc['n']
    m = max(1, min(n, int(1 + (n - 1) * eo(lt / .5))))
    # top panel (number)
    top = [(40, 210), (W - 40, 170), (W - 40, 1010), (40, 1060)]
    sub = background(t, lines=.9 * (1 - .4 * eo(lt / 1)), cy=600)
    mk = panel_mask(top); f[:] = f * (1 - mk) + sub * mk
    s = 1 + 1.2 * (1 - eo(lt / .18)) + .12 * env(t, t0 + .5, .25)
    blit(f, PLUS if fc.get('plus') else NUMS[m], W / 2, 590, s, min(1, lt / .06), -4)
    draw_border(f, top)
    cap = S[which + 'cap']
    if lt > .4: blit(f, cap, W / 2 + 40, 990 + 40 * (1 - eo((lt - .4) / .25)), ebk((lt - .4) / .3), 1, 2)
    if fc.get('extra') and t > T_F2b: blit(f, S['f2extra'], W / 2, 1150, ebk((t - T_F2b) / .3), 1, -3)
    # bottom panel (image)
    side = ALT if fc.get('img') else PROD_SM
    sp = shine(side, (lt - .5) / .8) if .5 < lt < 1.3 else side
    yb = 1500 if not fc.get('extra') else 1560
    blit(f, sp, W / 2 + 700 * (1 - eo((lt - .15) / .35)), yb + 8 * math.sin(t * 2.4), .9, 1, -3 + 2 * math.sin(t * 1.4))

def caps_scene(f, t, t0, t1, fc, which='f1'):
    lt = t - t0
    blit(f, PROD_SM, W / 2, 470 + 8 * math.sin(t * 2), ebk(lt / .4) * 1.25, 1, -4)
    for i, (tc, spr) in enumerate(zip([t0 + .05, (T_F1b if which == 'f1' else CFG.get('T_F2c', 99))], S[which + 'caps'])):
        if t > tc:
            k = t - tc; x = W / 2 + (650 if i % 2 == 0 else -650) * (1 - eo(k / .25))
            blit(f, spr, x + (60 if i == 0 else -60), 1020 + 300 * i, 1 + .12 * env(t, tc + .2, .25), eo(k / .15), 3 if i == 0 else -3)

def grid_scene(f, t, t0, t1, fc):
    lt = t - t0
    for i, spr in enumerate(GRID):
        r, c = divmod(i, 3); x = W / 2 + (c - 1) * 335; y = 470 + r * 400
        blit(f, spr, x, y + 6 * math.sin(t * 2 + i), ebk((lt - i * .06) / .35), 1, (-3, 2, -2, 3, -2, 2)[i])
    if lt > .45: blit(f, S['f2cap'], W / 2, 1360, ebk((lt - .45) / .3), 1, -2)

def render(t):
    lines = .85 * env(t, T_GAME, 1.4) + .9 * env(t, T_PRICE, 1.6) + .5 * env(t, T_PROD, .8)
    f = background(t, lines=min(1, lines))
    sh = env(t, T_GAME, .25) * 22 + env(t, T_PRICE + .03, .3) * 20 + env(t, T_F1, .15) * 8 + env(t, T_F2, .15) * 8
    # S0 logo stamp
    H0 = CFG.get('h0', False)
    if t < VO + .2 and not H0:
        k = t / .22; s = 2.2 - 1.2 * eo(k); out = eo((t - VO + .1) / .25)
        blit(f, LOGO_BIG, W / 2, H * .45 - 600 * out, s, min(1, k * 2) * (1 - out), -6 * (1 - eo(k)))
    if (VO <= t or H0) and t < T_CTA - .1: blit(f, LOGO_WM, 125, 110, 1, 1 if H0 else min(1, (t - VO) / .2))
    # S1 hook
    if (VO <= t or H0) and t < T_PROD:
        lt = t - VO if not H0 else t + .12
        if H0:  # product visible from frame 1, punch-in
            pz = 1.0 + .10 * eo(t / .5) + .05 * (t / max(.1, T_PROD))
            sc = CFG.get('h0s', .78) * pz * (1 - .3 * eo((t - T_GAME) / .2) if t > T_GAME else 1)
            blit(f, PROD, W / 2, H * .60 + 8 * math.sin(t * 2), sc, 1, -3)
        blit(f, S['ya'], W / 2 - 60 + 500 * (1 - eo(lt / .25)), H * .27, ebk(lt / .3), 1, -3)
        if t >= T_GAME:
            for i, g in enumerate(S['game']):
                kk = t - T_GAME - i * .1
                if kk < 0: continue
                s = 1 + 2.0 * (1 - eo(kk / .14))
                blit(f, g, W / 2, H * (.47 + .1 * i), s * (1 + .02 * math.sin(t * 11)), min(1, kk / .05), -5)
            k = t - T_GAME - .25
            if k > 0: blit(f, S['sfx'], W * CFG.get('sfx_x', .72), H * .66 + len(S['game']) * 60, ebk(k / .25), 1, 12)
    # S2 product
    if T_PROD <= t < T_F1:
        lt = t - T_PROD
        ang = 60 * (1 - eo(lt / .5))
        spr = persp(PROD, ang, .8 + .2 * ebk(lt / .5))
        if .7 < lt < 1.4: spr = shine(spr, (lt - .7) / .7)
        blit(f, spr, W / 2 + 900 * (1 - eo(lt / .3)), H * .42 + 10 * math.sin(t * 2), 1, 1, -3 + 2 * math.sin(t * 1.2))
        if lt > .3: blit(f, S['label'], W * .36, H * .12, ebk((lt - .3) / .25), 1, -4)
        if t > T_NAME:
            k = t - T_NAME
            blit(f, S['name'][0], W / 2 - 600 * (1 - eo(k / .2)), H * .76, 1 + .5 * (1 - eo(k / .15)), 1, -4)
            if k > .15: blit(f, S['name'][1], W / 2 + 600 * (1 - eo((k - .15) / .2)), H * .84, 1, 1, -3)
    # facts
    if T_F1 <= t < T_F2:
        fc = CFG['f1']
        if fc['kind'] == 'num': num_scene(f, t, T_F1, T_F2, fc, 'f1')
        else: caps_scene(f, t, T_F1, T_F2, fc)
    if T_F2 <= t < T_PRICE:
        fc = CFG['f2']
        if fc['kind'] == 'num': num_scene(f, t, T_F2, T_PRICE, fc, 'f2')
        elif fc['kind'] == 'caps': caps_scene(f, t, T_F2, T_PRICE, fc, 'f2')
        else: grid_scene(f, t, T_F2, T_PRICE, fc)
    # price
    if T_PRICE <= t < T_CTA:
        lt = t - T_PRICE
        blit(f, PROD_SM, W * .30, H * .20 + 8 * math.sin(t * 2), ebk(lt / .4), 1, -8)
        if lt > .02:
            k = lt - .02; s = 1 + 1.6 * (1 - eo(k / .14))
            blit(f, S['burst'], W / 2, H * .50, s * (1 + .025 * math.sin(t * 9)), min(1, k / .05), -4 + 2 * math.sin(t * 3))
        if lt > .2: blit(f, S['bam'], W * .74, H * .26, ebk((lt - .2) / .25), 1, 14)
        if lt > .45: blit(f, S['sar'], W * .62, H * .70, ebk((lt - .45) / .3), 1, 3)
        if lt > .95: blit(f, S['stock'], W * .40, H * .82, ebk((lt - .95) / .3), 1, -3)
    # CTA
    if t >= T_CTA:
        lt = t - T_CTA
        blit(f, LOGO_MID, W / 2, H * .25 + 6 * math.sin(t * 2), ebk(lt / .4), 1, -3)
        if lt > .15: blit(f, S['order'], W / 2, H * .46, ebk((lt - .15) / .3), 1, -3)
        if lt > .4: blit(f, S['url'], W / 2, H * .60, ebk((lt - .4) / .3) * (1 + .03 * math.sin(t * 6)), 1, -3)
        if lt > .6: blit(f, S['game_sm'], W / 2, H * .69, ebk((lt - .6) / .3), 1, -3)
        if lt > .6: blit(f, PROD_SM, W / 2, H * .83 + 20 * (1 - eo((lt - .6) / .4)), .7 * ebk((lt - .6) / .4), 1, 4)
    # page-wipe transitions
    for tw in (T_PROD, T_F1, T_F2, T_PRICE, T_CTA):
        p = wipe(t, tw)
        if 0 < p < 1: slab(f, p)
    f = np.clip(f, 0, 255)
    fl = ink_flash(t)
    if fl > .01: f = f * (1 - fl) + (255 - f) * fl  # inverted impact frame
    f = f.astype(np.uint8)
    if sh > .5: f = cv2.warpAffine(f, np.float32([[1, 0, sh * math.sin(t * 93)], [0, 1, sh * math.cos(t * 71)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    if t > TOTAL - .35: f = (f * max(0, (TOTAL - t) / .35)).astype(np.uint8)
    return f

# ---------- end card (cut + punch-in to the last frame; CFG T_END2) ----------
_render0 = render
def render(t):
    if t < CFG.get('T_END2', 99): return _render0(t)
    lt = t - CFG['T_END2']
    f = background(t, lines=.7)
    blit(f, PROD, W / 2, H * .40, (.85 + .25 * eo(lt / 1.5)) * (1 + .03 * math.sin(t * 9)), 1, -3 + 2 * math.sin(t * 2))
    blit(f, S['order'], W / 2, H * .74, ebk(lt / .25) * (1 + .04 * math.sin(t * 7)), 1, -3)
    blit(f, S['url'], W / 2, H * .85, ebk((lt - .15) / .25), 1, -3)
    blit(f, LOGO_WM, 125, 110, 1, 1)
    f = np.clip(f, 0, 255).astype(np.uint8)
    if t > TOTAL - .25: f = (f * max(0, (TOTAL - t) / .25)).astype(np.uint8)
    return f

# ---------- optional punch-ins (CFG punch=[(t, amount, dur)], CFG z0=zoom-out at frame 0) ----------
_render1 = render
def render(t):
    f = _render1(t)
    z = 1 + CFG.get('z0', 0) * max(0, 1 - t / .9) ** 2
    for tp, a, d in CFG.get('punch', []):
        if tp <= t < tp + d: z += a * (1 - (t - tp) / d) ** 1.5 if t - tp > .06 else a * (t - tp) / .06
    if z > 1.001:
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z); f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    for tp in CFG.get('impact', []):
        if tp <= t < tp + .08: f = 255 - f  # inverted manga impact frame (hard cut)
    return f

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2:]]; ims = [cv2.resize(render(t), (270, 480)) for t in ts]
        rows = [np.hstack(ims[i:i + 6] + [np.zeros((480, 270, 3), np.uint8)] * (6 - len(ims[i:i + 6]))) for i in range(0, len(ims), 6)]
        cv2.imwrite(D + 'stm.jpg', np.vstack(rows))
    else:
        a, b, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(int(round(a * FPS)), int(round(b * FPS))):
            fa = render(i / FPS).astype(np.uint16); fb = render(i / FPS + .5 / FPS).astype(np.uint16)
            p.stdin.write(((fa + fb) // 2).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait()
