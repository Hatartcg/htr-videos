"""Game-system HUD style: dark grid, glowing cyan UI windows with headers, typewriter text, stat bars, glitch transitions."""
import sys, os, subprocess, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from helpers import *

KEY = os.environ['OH']; D = f'/home/claude/work/{KEY}/'
VO = 0.5
BLUE = (70, 170, 255); CY = (90, 230, 255)
CFG = {
    'sl': dict(TOTAL=15.1, T_GAME=1.86, T_PROD=3.14, T_NAME=4.1, T_F1=5.82, T_F1b=6.38, T_F2=7.18, T_PRICE=9.34, T_CTA=11.62,
               game='SOLO LEVELING', name=['SWORD SET'], stats=[('خفيفة', .35), ('متينة', .92)], uses=['مثالية للعرض', 'وللكوسبلاي'],
               price='450', seed=13),
    'st33': dict(TOTAL=16.1, T_GAME=1.1, T_PROD=2.9, T_NAME=3.6, T_F1=5.94, T_F1b=7.46, T_F2=8.78, T_PRICE=11.14, T_CTA=12.98,
               game='ONE PIECE CARD GAME', name=['STARTER DECK ST-33'], hook='كوزان جاهز يجمّد الطاولة!', big='KUZAN',
               stats=[('51 كرت', 1.0), ('10 DON!!', 1.0)], uses=['+1 BOOSTER PACK OP-16'], price='105', seed=33,
               mh=760, mh_sm=280, sm_y=.372, hook_fs=64, use_fs=56, alt_w=620, alt_pos=(W / 2, H * .735, .82), name_y=.765, chk_dx=375),
    'st34': dict(TOTAL=14.6, T_GAME=1.2, T_PROD=2.74, T_NAME=3.9, T_F1=5.7, T_F1b=6.42, T_F2=6.82, T_PRICE=9.14, T_CTA=10.9,
               game='ONE PIECE CARD GAME', name=['STARTER DECK ST-34'], hook='كاتاكوري يقودك للفوز!', big='KATAKURI',
               stats=[('51 كرت', 1.0), ('10 DON!!', 1.0)], uses=['+1 BOOSTER PACK OP-16', '+ PLAYSHEET'], price='105', seed=34, cutout=True,
               mh=760, mh_sm=280, sm_y=.372, hook_fs=66, use_fs=54, alt_w=560, alt_pos=(W / 2, H * .76, .7), name_y=.765, chk_dx=375),
    'ich': dict(TOTAL=14.9, T_GAME=1.34, T_PROD=2.42, T_NAME=3.3, T_F1=5.14, T_F1b=99, T_F2=7.14, T_PRICE=10.06, T_CTA=11.94,
               game='BLEACH', name=['ICHIGO BANKAI SWORD'], hook='جاهز تطلق البانكاي؟', big='BANKAI!',
               stats=[('جودة عالية', 1.0)], uses=['سهل تعلّقه', 'وتعرضه في غرفتك'], price='216', seed=44, chk_dx=370, alt_w=520, alt_pos=(W / 2, H * .74, .75)),
    'law': dict(TOTAL=13.7, T_GAME=1.54, T_PROD=2.98, T_NAME=3.3, T_F1=4.66, T_F1b=99, T_F2=6.26, T_PRICE=8.86, T_CTA=10.66, T_END2=12.4,
               game='ONE PIECE', name=['LAW SWORD'], hook='جرّاح الموت يسلّمك سيفه!', big='ROOM!',
               stats=[('جودة عالية', 1.0)], uses=['مثالي للكوسبلاي', 'ولفعاليات الأنمي'], price='209', seed=209, chk_dx=380, alt_w=520, alt_pos=(W / 2, H * .74, .75), hook_fs=70, h0=True),
    'oph': dict(TOTAL=13.3, T_GAME=1.78, T_PROD=3.42, T_NAME=3.78, T_F1=5.78, T_F1b=99, T_F2=6.9, T_PRICE=8.74, T_CTA=10.34, T_END2=11.66,
               game='ONE PIECE', name=['HOODIE'], hook='ارفع علم قبعة القش!', big='STRAW HAT',
               stats=[('ألوان كثيرة', 1.0)], uses=['تختار اللي يناسبك'], price='200', seed=200, cutout=True, chk_dx=330,
               alt_w=900, alt_pos=(W / 2, H * .70, .9), hook_fs=74, h0=True, bar_w=300, impact=[5.78, 7.3, 11.66], punch=[(7.3, .07, 1.4)]),
    'eren': dict(TOTAL=12.9, T_GAME=1.06, T_PROD=2.62, T_NAME=2.98, T_F1=4.86, T_F1b=99, T_F2=6.7, T_PRICE=8.66, T_CTA=9.94, T_END2=11.3,
               game='ATTACK ON TITAN', name=['EREN HOODIE'], hook='حرّر العملاق اللي فيك!', big='TITAN',
               stats=[('طباعة دقيقة', 1.0)], uses=['متوفر بألوان متعددة'], price='200', seed=212, cutout=True, chk_dx=380,
               alt_w=900, alt_pos=(W / 2, H * .75, .85), hook_fs=74, h0=True, bar_w=300, impact=[2.62, 4.86, 6.7, 8.66, 9.94, 11.3], punch=[(6.7, .07, 1.4), (3.86, .06, .6)]),
    'nar': dict(TOTAL=12.6, T_GAME=1.74, T_PROD=2.5, T_NAME=2.9, T_F1=3.86, T_F1b=99, T_F2=5.18, T_PRICE=8.34, T_CTA=10.1, T_END2=11.46,
               game='NARUTO SHIPPUDEN', name=['NARUTO POSTER'], hook='جدارك يبي لمسة نينجا؟', big='SHINOBI',
               stats=[('ستايل ياباني', 1.0)], uses=['يضيف لمسة أنمي', 'لغرفتك من أول نظرة'], price='200', seed=1129, chk_dx=330, stat_fs=66, use_fs=68, stat_dx=190,
               alt_w=520, alt_pos=(W / 2, H * .76, .8), hook_fs=72, h0=True, bar_w=300, impact=[0.58, 1.74, 2.5, 3.86, 4.3, 5.18, 6.3, 7.62, 8.34, 9.38, 10.1, 11.46], punch=[(0.0, .12, .6), (0.58, .08, .4), (1.1, .08, .4), (11.8, .1, .3), (12.1, .1, .3), (12.35, .1, .25), (4.3, .07, .5), (4.7, .06, .4), (9.38, .07, .5), (9.7, .06, .4), (5.18, .07, .6), (6.02, .06, .5), (6.3, .07, .8), (7.06, .05, .5), (7.62, .08, .6), (8.98, .05, .5), (9.38, .06, .5), (10.82, .05, .5)]),
    'nar2': dict(TOTAL=15.0, T_GAME=1.58, T_PROD=3.32, T_NAME=4.54, T_F1=5.65, T_F1b=99, T_F2=7.39, T_PRICE=9.23, T_CTA=11.14, T_END2=12.33,
               game='NARUTO MYTHOS', name=['BOX 2ND EDITION'], hook='24 باك في بوكس واحد!', big='24 PACKS',
               stats=[('ندرة متعددة', 1.0)], uses=['SECRET RARE', 'PARALLEL'], price='???', sar='الكمية محدودة جدًا', order='تعالوا اطلبوه', seed=1202, chk_dx=330, stat_fs=70, use_fs=76, stat_dx=190,
               mh=760, alt_w=520, alt_pos=(W / 2, H * .77, .75), hook_fs=74, h0=True, h0s=.85, h0y=.70, endflash=150, bar_w=300,
               impact=[0.62, 1.58, 3.32, 4.54, 5.65, 7.39, 8.36, 9.23, 11.14, 12.33], punch=[(0.0, .12, .6), (0.62, .08, .4), (1.1, .08, .4), (2.3, .07, .5), (2.8, .06, .4), (4.0, .06, .4), (2.4, .07, .4), (6.1, .07, .4), (8.6, .07, .4), (10.6, .07, .4), (6.4, .07, .6), (6.9, .06, .5), (7.9, .07, .5), (10.0, .07, .5), (10.5, .06, .5), (12.9, .1, .3), (13.3, .1, .3), (13.7, .1, .3), (14.1, .1, .3), (14.5, .1, .3)]),
    'st36': dict(TOTAL=15.4, T_GAME=2.45, T_PROD=3.49, T_NAME=4.67, T_F1=6.83, T_F1b=99, T_F2=8.57, T_PRICE=11.94, T_CTA=12.95, T_END2=14.65,
               game='ONE PIECE CARD GAME', name=['ST-36 EUSTASS KID'], hook='الكابتن كيد رجع بالأصفر!', big='CAPTAIN KID',
               stats=[('51 كرت مع الليدر', 1.0)], uses=['10 DON!! CARDS', '+ OP-16 BOOSTER PACK'], price='???', sar='تقدر توقفه؟', order='تعالوا اطلبوه', seed=1206, chk_dx=330, stat_fs=66, use_fs=70, stat_dx=190,
               mh=760, alt_w=520, alt_pos=(W / 2, H * .77, .75), hook_fs=74, h0=True, h0s=.68, h0y=.72, endflash=136, bar_w=300, cutout=True,
               impact=[0.6, 2.24, 3.49, 4.67, 6.83, 8.57, 9.79, 11.94, 12.95, 14.65], punch=[(0.0, .12, .6), (0.6, .08, .4), (1.2, .08, .4), (1.8, .07, .4), (2.45, .07, .5), (3.0, .06, .4), (4.1, .06, .4), (5.3, .07, .4), (6.0, .07, .4), (7.5, .07, .5), (8.0, .06, .4), (9.2, .07, .5), (9.79, .08, .5), (10.5, .07, .5), (11.2, .06, .4), (12.4, .07, .4), (13.5, .07, .4), (14.0, .07, .4), (14.9, .1, .3), (15.2, .1, .25)]),
    'sd01s1213': dict(TOTAL=14.2, T_GAME=1.54, T_PROD=2.73, T_NAME=3.87, T_F1=5.65, T_F1b=6.13, T_F2=7.32, T_PRICE=8.95, T_CTA=11.42, T_END2=13.4,
               game='ONE PIECE CARD GAME', name=['SD-01 SET SAIL'], hook='تحدّى خويك من أول يوم!', big='LUFFY & ACE',
               stats=[('ديكين جاهزين', 1.0), ('51 كرت', 1.0)], uses=['+10 DON!! PER DECK', '+ OP-17 BOOSTER PACK'], price='-5%', sar='مين بيفوز فيكم؟', order='تعالوا اطلبوه', seed=1213, chk_dx=330, stat_fs=62, use_fs=66, stat_dx=190,
               mh=620, alt_w=480, alt_pos=(W / 2, H * .77, .75), hook_fs=70, h0=True, h0s=.68, h0y=.72, endflash=128, bar_w=300,
               impact=[0.62, 1.54, 2.73, 3.87, 5.65, 7.32, 8.95, 10.31, 11.42, 13.4], punch=[(0.0, 0.07, 0.4), (0.62, 0.1, 0.5), (0.94, 0.07, 0.4), (1.54, 0.1, 0.5), (1.88, 0.07, 0.4), (2.73, 0.1, 0.5), (3.87, 0.1, 0.5), (4.69, 0.07, 0.4), (5.65, 0.1, 0.5), (6.56, 0.07, 0.4), (7.32, 0.1, 0.5), (8.44, 0.07, 0.4), (8.95, 0.1, 0.5), (9.38, 0.07, 0.4), (10.31, 0.1, 0.5), (11.42, 0.1, 0.5), (12.19, 0.07, 0.4), (13.12, 0.07, 0.4), (13.4, 0.1, 0.5)]),
    'st28s': dict(TOTAL=13.8, T_GAME=2.52, T_PROD=3.21, T_NAME=3.8, T_F1=5.37, T_F1b=99, T_F2=7.14, T_PRICE=9.89, T_CTA=11.14, T_END2=12.95,
               game='ONE PIECE CARD GAME', name=['ST-28 YAMATO'], hook='ياماتو جاهزة تقاتل معك!', big='YAMATO',
               stats=[('51 كرت مع الليدر', 1.0)], uses=['10 DON!! CARDS', '+ OP-11 BOOSTER PACK'], price='-5%', sar='عليه خصم الحين', order='تعالوا اطلبوه', seed=1217, chk_dx=330, stat_fs=66, use_fs=70, stat_dx=190,
               mh=760, alt_w=520, alt_pos=(W / 2, H * .77, .75), hook_fs=74, h0=True, h0s=.68, h0y=.72, endflash=132, bar_w=300, cutout=True,
               impact=[0.6, 2.52, 3.21, 3.8, 5.37, 7.14, 9.89, 11.14, 12.95], punch=[(0.0, 0.12, 0.6), (0.6, .08, .4), (1.2, .08, .4), (1.8, .07, .4), (2.52, 0.1, 0.5), (2.97, 0.07, 0.4), (3.21, 0.1, 0.5), (3.8, 0.1, 0.5), (4.25, 0.07, 0.4), (5.37, 0.1, 0.5), (5.82, 0.07, 0.4), (6.5, .07, .4), (7.14, 0.1, 0.5), (7.59, 0.07, 0.4), (8.5, .07, .4), (9.2, .07, .4), (9.89, 0.1, 0.5), (10.34, 0.07, 0.4), (11.14, 0.1, 0.5), (11.59, 0.07, 0.4), (13.2, 0.1, 0.3), (13.5, 0.1, 0.25)]),
    'st28s1223': dict(TOTAL=13.7, T_GAME=3.2, T_PROD=3.51, T_NAME=4.15, T_F1=5.3, T_F1b=99, T_F2=6.93, T_PRICE=8.72, T_CTA=11.25, T_END2=12.4,
               game='ONE PIECE CARD GAME', name=['ST-28 YAMATO'], hook='جاهز يقلب الطاولة!', big='YAMATO',
               stats=[('51 كرت مع الليدر', 1.0)], uses=['10 DON!! CARDS', '+ OP-11 BOOSTER PACK'], price='-5%', sar='وش بيطلع لك؟', order='تعالوا اطلبوه', seed=1223, chk_dx=330, stat_fs=66, use_fs=70, stat_dx=190,
               mh=760, alt_w=520, alt_pos=(W / 2, H * .77, .75), hook_fs=74, h0=True, h0s=.68, h0y=.72, endflash=142, bar_w=300, cutout=True,
               impact=[0.56, 1.97, 3.2, 3.51, 4.15, 5.3, 6.93, 8.72, 10.04, 11.25, 12.4], punch=[(0.0, 0.12, 0.6), (0.56, 0.08, 0.4), (1.2, 0.07, 0.4), (1.97, 0.1, 0.5), (2.68, 0.07, 0.4), (3.2, 0.1, 0.5), (3.51, 0.1, 0.5), (4.15, 0.1, 0.5), (4.7, 0.07, 0.4), (5.3, 0.1, 0.5), (5.9, 0.07, 0.4), (6.4, 0.07, 0.4), (6.93, 0.1, 0.5), (7.28, 0.07, 0.4), (8.0, 0.07, 0.4), (8.72, 0.1, 0.5), (9.01, 0.07, 0.4), (10.04, 0.1, 0.5), (10.6, 0.07, 0.4), (11.25, 0.1, 0.5), (11.8, 0.07, 0.4), (12.4, 0.1, 0.4), (12.9, 0.1, 0.3), (13.3, 0.1, 0.25)]),
    'ygomms1228': dict(TOTAL=13.6, T_GAME=1.95, T_PROD=2.25, T_NAME=2.87, T_F1=4.47, T_F1b=5.58, T_F2=6.72, T_PRICE=8.56, T_CTA=11.21, T_END2=12.4,
               game='YU-GI-OH!', name=['MAGNIFICENT MONSTERS'], hook='خمس ألترا رير بكل باك!', big='15 ULTRA RARE',
               stats=[('3 باكات', 1.0), ('15 UR', 1.0)], uses=['+3 SECRET RARE', 'STARLIGHT CHANCE'], price='-11%', sar='يمكن تطلع ستارلايت؟', order='تعالوا اطلبوه', seed=1228, chk_dx=330, stat_fs=66, use_fs=66, stat_dx=190,
               mh=760, alt_w=520, alt_pos=(W / 2, H * .77, .75), hook_fs=72, h0=True, h0s=.68, h0y=.72, endflash=138, bar_w=300,
               impact=[0.5, 1.21, 1.95, 2.25, 2.87, 3.55, 4.47, 5.58, 6.72, 7.61, 8.56, 9.7, 10.44, 11.21, 12.4], punch=[(0.0, 0.12, 0.6), (0.5, 0.1, 0.5), (0.9, 0.07, 0.4), (1.21, 0.1, 0.5), (1.61, 0.07, 0.4), (1.95, 0.1, 0.5), (2.35, 0.07, 0.4), (2.25, 0.1, 0.5), (2.65, 0.07, 0.4), (2.87, 0.1, 0.5), (3.27, 0.07, 0.4), (3.55, 0.1, 0.5), (3.95, 0.07, 0.4), (4.47, 0.1, 0.5), (4.87, 0.07, 0.4), (5.58, 0.1, 0.5), (5.98, 0.07, 0.4), (6.72, 0.1, 0.5), (7.12, 0.07, 0.4), (7.61, 0.1, 0.5), (8.01, 0.07, 0.4), (8.56, 0.1, 0.5), (8.96, 0.07, 0.4), (9.7, 0.1, 0.5), (10.1, 0.07, 0.4), (10.44, 0.1, 0.5), (10.84, 0.07, 0.4), (11.21, 0.1, 0.5), (11.61, 0.07, 0.4), (12.4, 0.1, 0.5), (12.8, 0.07, 0.4), (12.9, 0.1, 0.3), (13.25, 0.1, 0.25)]),
    'st27s0101': dict(TOTAL=12.6, T_GAME=1.72, T_PROD=2.16, T_NAME=2.29, T_F1=3.57, T_F1b=5.17, T_F2=6.26, T_PRICE=7.92, T_CTA=10.04, T_END2=11.4,
               game='ONE PIECE CARD GAME', name=['ST-27 TEACH'], hook='تبي تلعب بالظلام؟', big='TEACH',
               stats=[('51 كرت مع الليدر', 1.0), ('10 DON!!', 1.0)], uses=['+ OP-11 BOOSTER PACK', '+ PLAYSHEET'], price='-5%', sar='وش بيطلع لك؟', order='تعالوا اطلبوه', seed=101, chk_dx=330, stat_fs=62, use_fs=66, stat_dx=190,
               mh=760, alt_w=520, alt_pos=(W / 2, H * .77, .75), hook_fs=78, h0=True, h0s=.68, h0y=.72, endflash=130, bar_w=300, cutout=True,
               impact=[0.61, 1.72, 2.16, 2.29, 3.57, 5.17, 6.26, 7.92, 9.14, 10.04, 11.4], punch=[(0.0, 0.12, 0.6), (0.61, 0.1, 0.5), (1.01, 0.07, 0.4), (1.72, 0.1, 0.5), (2.12, 0.07, 0.4), (2.16, 0.1, 0.5), (2.29, 0.1, 0.5), (2.56, 0.07, 0.4), (2.69, 0.07, 0.4), (3.57, 0.1, 0.5), (3.97, 0.07, 0.4), (5.17, 0.1, 0.5), (5.57, 0.07, 0.4), (6.26, 0.1, 0.5), (6.66, 0.07, 0.4), (7.92, 0.1, 0.5), (8.32, 0.07, 0.4), (9.14, 0.1, 0.5), (9.54, 0.07, 0.4), (10.04, 0.1, 0.5), (10.44, 0.07, 0.4), (11.4, 0.1, 0.5), (11.8, 0.07, 0.4), (11.9, 0.1, 0.3), (12.25, 0.1, 0.25)]),
}[KEY]
globals().update({k: v for k, v in CFG.items() if k.startswith('T')})
TOTAL = CFG['TOTAL']; rng = np.random.default_rng(CFG['seed'])
FD = '/home/claude/fonts/'
def FA(s): return ImageFont.truetype(FD + 'font_anton.ttf', s)
def FC(s, w=b'Bold'):
    f = ImageFont.truetype(FD + 'font_cairo.ttf', s); f.set_variation_by_name(w); return f
def G(s, font, fill=WHITE, glow=BLUE, gr=16): return text_sprite(s, font, fill=fill, glow=glow, glow_r=gr, shadow=False)

def window(w, h, header):
    """HUD window sprite (BGRA)"""
    M = 50; im = Image.new('RGBA', (w + 2 * M, h + 2 * M), (0, 0, 0, 0))
    gl = Image.new('RGBA', im.size, BLUE + (0,)); m = Image.new('L', im.size, 0)
    ImageDraw.Draw(m).rectangle((M - 4, M - 4, M + w + 4, M + h + 4), outline=255, width=8); gl.putalpha(m.filter(ImageFilter.GaussianBlur(14)))
    im = Image.alpha_composite(im, gl); d = ImageDraw.Draw(im)
    d.rectangle((M, M, M + w, M + h), fill=(8, 18, 40, 205), outline=CY + (255,), width=3)
    for (x, y, sx, sy) in ((M, M, 1, 1), (M + w, M, -1, 1), (M, M + h, 1, -1), (M + w, M + h, -1, -1)):
        d.line((x, y, x + 46 * sx, y), fill=WHITE + (255,), width=7); d.line((x, y, x, y + 46 * sy), fill=WHITE + (255,), width=7)
    f = FA(44); bb = d.textbbox((0, 0), header, font=f); tw = bb[2] - bb[0]
    d.rectangle((M + w / 2 - tw / 2 - 30, M + 20, M + w / 2 + tw / 2 + 30, M + 88), fill=(20, 60, 120, 230), outline=CY + (255,), width=2)
    d.text((M + w / 2 - tw / 2 - bb[0], M + 54 - (bb[3] + bb[1]) / 2), header, font=f, fill=WHITE)
    d.line((M + 30, M + 110, M + w - 30, M + 110), fill=CY + (160,), width=2)
    return to_bgra(im)

def cutout(im):  # remove white background (flood fill from the border), crop to the product
    a = np.array(im.convert('RGB')); h, w = a.shape[:2]
    wh = (a.min(2) > 235).astype(np.uint8); m = np.zeros((h + 2, w + 2), np.uint8)
    for x, y in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        if wh[y, x]: cv2.floodFill(wh, m, (x, y), 2)
    al = np.where(wh == 2, 0, 255).astype(np.uint8); al = cv2.GaussianBlur(cv2.erode(al, np.ones((3, 3), np.uint8)), (3, 3), 0)
    o = Image.fromarray(np.dstack([a, al]), 'RGBA'); return o.crop(o.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox())

def item_img(im, w, mh=None):
    if CFG.get('cutout'):
        if mh and im.height * w / im.width > mh: w = int(im.width * mh / im.height)
        im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
        g = Image.new('RGBA', (im.width + 80, im.height + 80), CY + (0,)); m = Image.new('L', g.size, 0)
        m.paste(im.getchannel('A'), (40, 40)); g.putalpha(m.filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .7)))
        g.alpha_composite(im, (40, 40)); return to_bgra(g)
    if mh and im.height * w / im.width > mh: w = int(im.width * mh / im.height)
    im = im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)
    # put white-bg product on a soft light card so it reads on dark UI
    c = Image.new('RGBA', (im.width + 16, im.height + 16), CY + (255,)); c.paste(im, (8, 8)); return to_bgra(c)

logo = Image.open('/home/claude/oh/fetch/bn_ohlogo.png').convert('RGBA')
def logo_spr(w):
    l = logo.resize((w, int(logo.height * w / logo.width)), Image.LANCZOS)
    g = Image.new('RGBA', (l.width + 100, l.height + 100), (0, 0, 0, 0)); gl = Image.new('RGBA', g.size, BLUE + (0,))
    m = Image.new('L', g.size, 0); m.paste(l.getchannel('A'), (50, 50)); gl.putalpha(m.filter(ImageFilter.GaussianBlur(22)))
    g = Image.alpha_composite(g, gl); g.alpha_composite(l, (50, 50)); return to_bgra(g)
LOGO_BIG, LOGO_MID, LOGO_WM = logo_spr(540), logo_spr(430), logo_spr(140)
prod = cutout(Image.open(D + 'main.png')) if CFG.get('cutout') else Image.open(D + 'main.png').convert('RGB'); ITEM = item_img(prod, 640, CFG.get('mh')); ITEM_SM = item_img(prod, 300, CFG.get('mh_sm'))
alt = cutout(Image.open(D + 'alt.png')) if CFG.get('cutout') else Image.open(D + 'alt.png').convert('RGB'); ALT = item_img(alt, CFG.get('alt_w', 420))

W_NOTE = window(880, 560, '[ NOTIFICATION ]'); W_ITEM = window(900, 1040, '[ ITEM ACQUIRED ]')
W_STAT = window(900, 1180, '[ STATUS ]'); W_SHOP = window(860, 1000, '[ SHOP ]')
S = dict(ya=G(CFG.get('hook', 'حس إنك صياد من رتبة'), FC(CFG.get('hook_fs', 80))), game=G(CFG.get('big', 'S-RANK'), FA(190), glow=CY, gr=28),
         name=G(CFG['name'][0], FA(110 if len(CFG['name'][0]) < 12 else 84), glow=CY), gname=G(CFG['game'], FA(64), fill=(200, 235, 255)),
         stats=[G(s, FC(CFG.get('stat_fs', 84))) for s, _ in CFG['stats']], uses=[G(u, FC(CFG.get('use_fs', 80))) for u in CFG['uses']],
         price=G(CFG['price'], FA(330), glow=CY, gr=30), sar=G(CFG.get('sar', 'ريال'), FC(100 if 'sar' not in CFG else 78)),
         stock=pill('متوفر الآن', FC(52), (10, 40, 80), border=CY + (255,)),
         order=G(CFG.get('order', 'اطلبه الحين'), FC(130 if 'order' not in CFG else 112, b'Black'), glow=PINK), url=pill('otakkuhaveen.com', FA(54), (20, 60, 130), border=CY + (255,)),
         lvl=G('LEVEL UP!', FA(90), fill=CY, glow=BLUE), check=G('✓', FC(80), fill=CY))
MAXSTAT = [G(f'{int(v * 100)}', FA(70), fill=CY) for _, v in CFG['stats']]

# ---------- background ----------
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
BASE = np.zeros((H, W, 3), np.float32); BASE[:] = (24, 10, 4)
def radial(cx, cy, r): return np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)))[..., None]
GLOW = radial(W / 2, H * .45, 700) * np.array(BLUE[::-1], np.float32) * .35 + radial(W, 0, 600) * np.array(VIOLET[::-1], np.float32) * .3
SCAN = (1 - .12 * ((yy.astype(np.int32) // 3) % 2))[..., None]
HEX = [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(6, 18), rng.uniform(0, 6.28), rng.uniform(15, 50)) for _ in range(40)]
def background(t):
    f = BASE + GLOW * (1 + .15 * math.sin(t * 3))
    off = (t * 60) % 90
    gx = np.abs(((xx + 0) % 90) - 45) > 43.5; gy = np.abs(((yy + off) % 90) - 45) > 43.5
    f += (gx | gy)[..., None] * np.array((90, 50, 10), np.float32) * (.35 + .65 * (yy / H))[..., None]
    f = np.clip(f, 0, 255).astype(np.uint8)
    for x, y, r, ph, vy in HEX:
        yy_ = (y - vy * t) % H; pts = [(x + r * math.cos(ph + t + k * math.pi / 3), yy_ + r * math.sin(ph + t + k * math.pi / 3)) for k in range(6)]
        cv2.polylines(f, [np.int32(pts)], True, (255, 200, 90), 1, cv2.LINE_AA)
    return f.astype(np.float32)

def typed(spr, p):  # typewriter: reveal right->left for Arabic, left->right for latin handled by caller
    if p >= 1: return spr
    out = spr.copy(); w = spr.shape[1]; c = int(w * max(0, p)); out[:, :w - c, 3] = 0; return out
def typed_ltr(spr, p):
    if p >= 1: return spr
    out = spr.copy(); w = spr.shape[1]; c = int(w * max(0, p)); out[:, c:, 3] = 0; return out
def win_open(spr, p):  # window opens vertically from center line
    if p >= 1: return spr
    h = spr.shape[0]; k = max(.02, eo(p)); out = spr.copy(); cut = int(h * (1 - k) / 2)
    out[:cut, :, 3] = 0; out[h - cut:, :, 3] = 0; return out

def bar(f, x, y, w, h, p, a=1):
    fx = np.clip(f, 0, 255).astype(np.uint8); ov = fx.copy()
    cv2.rectangle(ov, (int(x), int(y)), (int(x + w), int(y + h)), (120, 60, 20), -1)
    cv2.rectangle(ov, (int(x), int(y)), (int(x + w * p), int(y + h)), CY[::-1], -1)
    cv2.rectangle(ov, (int(x), int(y)), (int(x + w), int(y + h)), (255, 230, 150), 2, cv2.LINE_AA)
    cv2.addWeighted(ov, a, fx, 1 - a, 0, fx); f[:] = fx

def glitch(f, amt, t):
    if amt <= .02: return f
    r = np.random.default_rng(int(t * 60)); out = f.copy()
    for _ in range(int(8 * amt) + 2):
        y0 = int(r.uniform(0, H - 80)); hh = int(r.uniform(10, 90)); dx = int(r.uniform(-80, 80) * amt)
        out[y0:y0 + hh] = np.roll(out[y0:y0 + hh], dx, axis=1)
    sh = int(14 * amt); out[..., 2] = np.roll(out[..., 2], sh, 1); out[..., 0] = np.roll(out[..., 0], -sh, 1)
    return out

def render(t):
    f = background(t)
    H0 = CFG.get('h0', False)
    if t < VO + .2 and not H0:
        p = eo(t / .3); out = eo((t - VO) / .2)
        blit(f, LOGO_BIG, W / 2, H * .45, .9 + .1 * p, p * (1 - out))
    if (VO <= t or H0) and t < T_CTA: blit(f, LOGO_WM, 115, 100, 1, .9)
    if (VO <= t or H0) and t < T_PROD:
        lt = t - VO if not H0 else t + .5
        if H0:  # product on screen from frame 1, slow push-in
            blit(f, ITEM, W / 2, H * CFG.get('h0y', .73) + 6 * math.sin(t * 2), CFG.get('h0s', .62) * (1.0 + .12 * t / T_PROD) * (1 + .15 * env(t, T_GAME, .3)), 1)
        blit(f, win_open(W_NOTE, lt / .3), W / 2, H * .42, 1, 1)
        if lt > .2: blit(f, typed(S['ya'], (lt - .2) / .3), W / 2, H * .42 - 90, 1, 1)
        if t > T_GAME:
            k = t - T_GAME
            blit(f, typed_ltr(S['game'], k / .45), W / 2, H * .42 + 80, 1 + .25 * env(t, T_GAME + .45, .25), 1)
    if T_PROD <= t < T_F1:
        lt = t - T_PROD
        blit(f, win_open(W_ITEM, lt / .3), W / 2, H * .47, 1, 1)
        if lt > .2:
            sp = ITEM.copy()
            if .5 < lt < 1.3:  # scan line over the item
                y = int(sp.shape[0] * (lt - .5) / .8); sp[max(0, y - 4):y + 4, :, :3] = (255, 240, 160)
            blit(f, sp, W / 2, H * .45, .2 + .8 * eo((lt - .2) / .3), 1)
        if t > T_NAME:
            k = t - T_NAME
            blit(f, typed_ltr(S['gname'], k / .3), W / 2, H * CFG.get('name_y', .69), 1, 1)
            blit(f, typed_ltr(S['name'], (k - .2) / .3), W / 2, H * (CFG.get('name_y', .69) + .055), 1, 1)
        if lt > .3: blit(f, S['lvl'], W / 2, H * .17 - 30 * eo((lt - .3) / .4), 1, env(t, T_PROD + .3, 1.2) * 1.2 if lt < 1.5 else 0)
    if T_F1 <= t < T_PRICE:
        lt = t - T_F1
        blit(f, win_open(W_STAT, lt / .3), W / 2, H * .47, 1, 1)
        blit(f, ALT, *CFG.get('alt_pos', (W / 2 + 250, H * .70, .42)), eo((lt - .1) / .3), -12 if 'alt_pos' not in CFG else -5)
        for i, (tc, (sname, val)) in enumerate(zip([T_F1, T_F1b], CFG['stats'])):
            if t > tc:
                k = t - tc; y = H * (.30 + .08 * i)
                blit(f, typed(S['stats'][i], k / .25), W / 2 + CFG.get('stat_dx', 270), y, 1, 1)
        for i, (tc, (sname, val)) in enumerate(zip([T_F1, T_F1b], CFG['stats'])):
            pass
        # bars for each stat (lightness shown as weight bar = low, durability = high)
        if t > T_F1: bar(f, 140, H * .30 - 11, CFG.get('bar_w', 480), 22, 1.0 * eo((t - T_F1 - .15) / .5))
        if t > T_F1b: bar(f, 140, H * .38 - 11, 480, 22, 1.0 * eo((t - T_F1b - .15) / .5))
        if t > T_F2:
            for i, u in enumerate(S['uses']):
                k = t - T_F2 - i * .55
                if k > 0:
                    y = H * (.50 + .075 * i)
                    blit(f, typed(u, k / .3), W / 2 + 40, y, 1, 1)
                    if k > .2:
                        q = eo((k - .2) / .25); fx = np.clip(f, 0, 255).astype(np.uint8); cx_, cy_ = int(W / 2 - CFG.get('chk_dx', 300)), int(y)
                        cv2.line(fx, (cx_ - 26, cy_), (cx_ - 8, cy_ + 20), CY[::-1], 9, cv2.LINE_AA)
                        if q > .4: cv2.line(fx, (cx_ - 8, cy_ + 20), (int(cx_ - 8 + 40 * q), int(cy_ + 20 - 44 * q)), CY[::-1], 9, cv2.LINE_AA)
                        f[:] = fx
    if T_PRICE <= t < T_CTA:
        lt = t - T_PRICE
        blit(f, win_open(W_SHOP, lt / .25), W / 2, H * .50, 1, 1)
        blit(f, ITEM_SM, W / 2, H * CFG.get('sm_y', .385), .8 * ebk((lt - .1) / .35), 1)
        if lt > .05: blit(f, S['price'], W / 2, H * .535, 1 + 1.0 * (1 - eo((lt - .05) / .16)), min(1, (lt - .05) / .05))
        if lt > .45: blit(f, S['sar'], W / 2, H * .645, ebk((lt - .45) / .3), 1)
        if lt > 1.0: blit(f, S['stock'], W / 2, H * .705, ebk((lt - 1.0) / .3), 1)
    if t >= T_CTA:
        lt = t - T_CTA
        blit(f, LOGO_MID, W / 2, H * .27, ebk(lt / .4), 1)
        if lt > .2: blit(f, typed(S['order'], (lt - .2) / .35), W / 2, H * .46, 1, 1)
        if lt > .5: blit(f, S['url'], W / 2, H * .56, ebk((lt - .5) / .3), 1)
        if lt > .7: blit(f, S['gname'], W / 2, H * .64, ebk((lt - .7) / .3), 1)
        if lt > .7: blit(f, ITEM_SM, W / 2, H * .77, .8 * ebk((lt - .7) / .4), 1)
    f = np.clip(f * SCAN, 0, 255)
    g = max([env(t, tc - .06, .22) for tc in (T_GAME, T_PROD, T_F1, T_PRICE, T_CTA)] + [0])
    f = glitch(f, g, t)
    fl = env(t, T_PRICE, .15) * .5 + env(t, T_GAME, .12) * .4
    if fl > .01: f = f + (np.array((255, 240, 200), np.float32) - f) * fl
    f = np.clip(f, 0, 255).astype(np.uint8)
    if t > TOTAL - .4: f = (f * max(0, (TOTAL - t) / .4)).astype(np.uint8)
    return f

# ---------- end card (cut + punch-in to the last frame; CFG T_END2) ----------
_render0 = render
def render(t):
    if t < CFG.get('T_END2', 99): return _render0(t)
    lt = t - CFG['T_END2']
    f = background(t)
    sw = 110 * math.sin(t * 6) if CFG.get('endflash') else 0
    blit(f, ITEM, W / 2 + sw, H * .40, (.8 + .22 * eo(lt / 1.5)) * (1 + .02 * math.sin(t * 9)), 1, sw / 25)
    blit(f, S['order'], W / 2, H * .73, 1 + .04 * math.sin(t * 7), eo(lt / .2))
    blit(f, S['url'], W / 2, H * .81, 1, eo((lt - .1) / .25))
    blit(f, LOGO_WM, 115, 100, 1, .9)
    if CFG.get('endflash'): bt = 60 / CFG['endflash']; f = f + (255 - f) * .22 * math.exp(-((t % bt) / bt) * 6)
    f = glitch(np.clip(f, 0, 255), env(t, CFG['T_END2'], .25), t)
    f = np.clip(f, 0, 255).astype(np.uint8)
    if t > TOTAL - .25: f = (f * max(0, (TOTAL - t) / .25)).astype(np.uint8)
    return f

# ---------- impact frames (CFG impact=[t,...]: 2 inverted frames = hard cut) ----------
_render1 = render
def render(t):
    f = _render1(t)
    for ti in CFG.get('impact', []):
        if ti <= t < ti + .07: f = 255 - f
    for (ti, amt, dur) in CFG.get('punch', []):
        if ti <= t < ti + dur:
            M = cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 + amt); f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return f

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2:]]; ims = [cv2.resize(render(t), (270, 480)) for t in ts]
        rows = [np.hstack(ims[i:i + 6] + [np.zeros((480, 270, 3), np.uint8)] * (6 - len(ims[i:i + 6]))) for i in range(0, len(ims), 6)]
        cv2.imwrite(D + 'sts.jpg', np.vstack(rows))
    else:
        a, b, out = float(sys.argv[1]), float(sys.argv[2]), sys.argv[3]
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(int(round(a * FPS)), int(round(b * FPS))):
            fa = render(i / FPS).astype(np.uint16); fb = render(i / FPS + .5 / FPS).astype(np.uint16)
            p.stdin.write(((fa + fb) // 2).astype(np.uint8).tobytes())
        p.stdin.close(); p.wait()
