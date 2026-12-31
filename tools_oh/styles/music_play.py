"""Voice-free music bed for engagement reels (reel_play.py). Bouncy future-funk / hyperpop: four-on-floor, plucky arps,
supersaw stabs on cuts, ticks on countdowns, risers into reveals.  Usage: OH=<key> python3 music_play.py out.wav
Vary per key: bpm, root/progression, arp pattern, swing."""
import os, sys, numpy as np
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'music_jpop.py')).read()
exec(SRC.split('# A major royal road')[0])  # SR, helpers
KEY = os.environ['OH']
P = {
    # bpm, chords (midi), bass roots, cuts, countdown ticks, reveal
    'pick1201': dict(bpm=128, DUR=13.0, seed=11,
                     CH=[[64, 67, 71, 76], [60, 64, 67, 72], [62, 66, 69, 74], [59, 62, 66, 71]], BS=[40, 36, 38, 35],  # E minor: Em C D Bm
                     cuts=[1.4, 2.6, 3.8, 5.0, 8.0, 10.6], ticks=[5.0, 6.0, 7.0], reveal=None, arp=(0, 2, 1, 3, 2, 1, 3, 0)),
    'blur1202': dict(bpm=140, DUR=13.0, seed=12,
                     CH=[[62, 65, 69, 74], [58, 62, 65, 70], [60, 64, 67, 72], [57, 61, 64, 69]], BS=[38, 34, 36, 33],  # D minor: Dm Bb C A
                     cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(0, 1, 2, 3, 3, 2, 1, 2)),
    'pick1203': dict(bpm=132, DUR=13.0, seed=13,
                     CH=[[65, 69, 72, 77], [62, 65, 69, 74], [58, 62, 65, 70], [60, 64, 67, 72]], BS=[41, 38, 34, 36],  # F major: F Dm Bb C
                     cuts=[1.4, 2.6, 3.8, 5.0, 8.0, 10.6], ticks=[5.0, 6.0, 7.0], reveal=None, arp=(0, 3, 1, 2, 0, 2, 3, 1)),
    'blur1204': dict(bpm=118, DUR=13.0, seed=14,
                     CH=[[57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67], [52, 56, 59, 64]], BS=[33, 29, 31, 28],  # A minor: Am F G E
                     cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(0, 2, 3, 1, 0, 3, 2, 1)),
    'pick1205': dict(bpm=124, DUR=13.0, seed=15,
                     CH=[[67, 71, 74, 79], [64, 67, 71, 76], [60, 64, 67, 72], [62, 66, 69, 74]], BS=[43, 40, 36, 38],  # G major: G Em C D
                     cuts=[1.4, 2.6, 3.8, 5.0, 8.0, 10.6], ticks=[5.0, 6.0, 7.0], reveal=None, arp=(1, 2, 3, 2, 0, 1, 3, 0)),
    'blur1206': dict(bpm=146, DUR=13.0, seed=16,
                     CH=[[61, 64, 68, 73], [57, 61, 64, 69], [59, 63, 66, 71], [56, 60, 63, 68]], BS=[37, 33, 35, 32],  # C# minor: C#m A B G#
                     cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(0, 1, 3, 2, 3, 1, 2, 0)),
    'pick1207': dict(bpm=136, DUR=13.0, seed=17,
                     CH=[[59, 62, 66, 71], [55, 59, 62, 67], [57, 61, 64, 69], [54, 58, 61, 66]], BS=[35, 31, 33, 30],  # B minor: Bm G A F#
                     cuts=[1.4, 2.6, 3.8, 5.0, 8.0, 10.6], ticks=[5.0, 6.0, 7.0], reveal=None, arp=(0, 3, 2, 1, 3, 0, 2, 1)),
    'blur1208': dict(bpm=122, DUR=13.0, seed=18,
                     CH=[[60, 63, 67, 72], [56, 60, 63, 68], [58, 62, 65, 70], [55, 59, 62, 67]], BS=[36, 32, 34, 31],  # C minor: Cm Ab Bb G
                     cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(0, 2, 1, 3, 1, 2, 0, 3)),
    'pick1209': dict(bpm=130, DUR=13.0, seed=19,
                     CH=[[62, 66, 69, 74], [57, 61, 64, 69], [59, 62, 66, 71], [55, 59, 62, 67]], BS=[38, 33, 35, 31],  # D major: D A Bm G
                     cuts=[1.4, 2.6, 3.8, 5.0, 8.0, 10.6], ticks=[5.0, 6.0, 7.0], reveal=None, arp=(2, 0, 3, 1, 2, 3, 0, 1)),
    'blur1210': dict(bpm=134, DUR=13.0, seed=20,
                     CH=[[65, 68, 72, 77], [61, 65, 68, 73], [63, 67, 70, 75], [60, 64, 67, 72]], BS=[41, 37, 39, 36],  # F minor: Fm Db Eb C
                     cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(3, 1, 0, 2, 1, 3, 2, 0)),
    'pick1211': dict(bpm=126, DUR=13.0, seed=21,
                     CH=[[57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67], [52, 56, 59, 64]], BS=[33, 29, 31, 28],  # A minor: Am F G E
                     cuts=[1.4, 2.6, 3.8, 5.0, 8.0, 10.6], ticks=[5.0, 6.0, 7.0], reveal=None, arp=(1, 3, 0, 2, 3, 1, 2, 0)),
    'blur1212': dict(bpm=116, DUR=13.0, seed=22,
                     CH=[[64, 67, 71, 76], [60, 64, 67, 72], [62, 66, 69, 74], [59, 63, 66, 71]], BS=[40, 36, 38, 35],  # E minor: Em C D B
                     cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(0, 3, 1, 2, 0, 2, 3, 1)),
    'pick1213': dict(bpm=138, DUR=13.0, seed=23,
                     CH=[[67, 71, 74, 79], [64, 67, 71, 76], [60, 64, 67, 72], [62, 66, 69, 74]], BS=[43, 40, 36, 38],  # G major: G Em C D
                     cuts=[1.4, 2.6, 3.8, 5.0, 8.0, 10.6], ticks=[5.0, 6.0, 7.0], reveal=None, arp=(3, 0, 2, 1, 0, 3, 1, 2)),
    'blur1217': dict(bpm=120, DUR=13.0, seed=53, CH=[[58, 61, 65, 70], [54, 58, 61, 66], [56, 60, 63, 68], [53, 57, 60, 65]], BS=[34, 30, 32, 29], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(0, 3, 1, 2, 2, 0, 3, 1)),  # Bb minor
    'blur1218': dict(bpm=138, DUR=13.0, seed=54, CH=[[63, 66, 70, 75], [59, 63, 66, 71], [61, 65, 68, 73], [58, 62, 65, 70]], BS=[39, 35, 37, 34], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(1, 0, 2, 3, 0, 2, 1, 3)),  # Eb minor
    'blur1222k': dict(bpm=138, DUR=13.0, seed=54, CH=[[63, 66, 70, 75], [59, 63, 66, 71], [61, 65, 68, 73], [58, 62, 65, 70]], BS=[39, 35, 37, 34], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(1, 0, 2, 3, 0, 2, 1, 3)),  # Eb minor
    'blur1219': dict(bpm=126, DUR=13.0, seed=55, CH=[[55, 58, 62, 67], [51, 55, 58, 63], [53, 57, 60, 65], [50, 54, 57, 62]], BS=[31, 27, 29, 26], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(0, 2, 3, 1, 2, 0, 1, 3)),  # G minor
    'blur1220': dict(bpm=144, DUR=13.0, seed=56, CH=[[64, 67, 71, 76], [60, 64, 67, 72], [62, 66, 69, 74], [59, 63, 66, 71]], BS=[40, 36, 38, 35], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(3, 2, 0, 1, 2, 3, 1, 0)),  # E minor
    'blur1221': dict(bpm=130, DUR=13.0, seed=57, CH=[[57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67], [52, 56, 59, 64]], BS=[33, 29, 31, 28], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(0, 1, 3, 2, 1, 0, 2, 3)),  # A minor
    'blur1222': dict(bpm=150, DUR=13.0, seed=58, CH=[[62, 65, 69, 74], [58, 62, 65, 70], [60, 64, 67, 72], [57, 61, 64, 69]], BS=[38, 34, 36, 33], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(2, 1, 0, 3, 1, 2, 3, 0)),  # D minor
    'blur1223s': dict(bpm=150, DUR=13.0, seed=59, CH=[[62, 65, 69, 74], [58, 62, 65, 70], [60, 64, 67, 72], [57, 61, 64, 69]], BS=[38, 34, 36, 33], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(2, 1, 0, 3, 1, 2, 3, 0)),  # D minor
    'blur1223': dict(bpm=124, DUR=13.0, seed=59, CH=[[60, 63, 67, 72], [56, 60, 63, 68], [58, 62, 65, 70], [55, 59, 62, 67]], BS=[36, 32, 34, 31], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(0, 3, 2, 1, 0, 1, 3, 2)),  # C minor
    'pick1220': dict(bpm=134, DUR=13.0, seed=56, CH=[[64, 68, 71, 76], [61, 64, 68, 73], [57, 61, 64, 69], [59, 63, 66, 71]], BS=[40, 37, 33, 35], cuts=[1.4, 2.6, 3.8, 5.0, 8.0, 10.6], ticks=[5.0, 6.0, 7.0], reveal=None, arp=(0, 2, 1, 3, 2, 0, 3, 1)),  # E major
    'pick1222': dict(bpm=140, DUR=13.0, seed=58, CH=[[65, 69, 72, 77], [62, 65, 69, 74], [58, 62, 65, 70], [60, 64, 67, 72]], BS=[41, 38, 34, 36], cuts=[1.4, 2.6, 3.8, 5.0, 8.0, 10.6], ticks=[5.0, 6.0, 7.0], reveal=None, arp=(1, 3, 0, 2, 3, 1, 0, 2)),  # F major
    'pick1223': dict(bpm=128, DUR=13.0, seed=59, CH=[[62, 66, 69, 74], [59, 62, 66, 71], [55, 59, 62, 67], [57, 61, 64, 69]], BS=[38, 35, 31, 33], cuts=[1.4, 2.6, 3.8, 5.0, 8.0, 10.6], ticks=[5.0, 6.0, 7.0], reveal=None, arp=(0, 1, 2, 3, 2, 1, 3, 0)),  # D major
    'blur1225b': dict(bpm=132, DUR=13.0, seed=61, CH=[[64, 67, 71, 76], [60, 64, 67, 72], [62, 66, 69, 74], [59, 63, 66, 71]], BS=[40, 36, 38, 35], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(0, 2, 1, 3, 2, 0, 3, 1)),  # E minor i-VI-VII-V
    'pick1226': dict(bpm=124, DUR=13.0, seed=62, CH=[[65, 69, 72, 77], [62, 65, 69, 74], [58, 62, 65, 70], [60, 64, 67, 72]], BS=[41, 38, 34, 36], cuts=[1.4, 2.6, 3.8, 5.0, 8.0, 10.6], ticks=[5.0, 6.0, 7.0], reveal=None, arp=(3, 1, 2, 0, 1, 3, 0, 2)),  # F major I-vi-IV-V
    'pick1228': dict(bpm=136, DUR=13.0, seed=63, CH=[[67, 70, 74, 79], [63, 67, 70, 75], [65, 69, 72, 77], [62, 66, 69, 74]], BS=[43, 39, 41, 38], cuts=[1.4, 2.6, 3.8, 5.0, 8.0, 10.6], ticks=[5.0, 6.0, 7.0], reveal=None, arp=(2, 0, 3, 1, 0, 2, 1, 3)),  # G minor i-VI-VII-V
    'blur1227l': dict(bpm=146, DUR=13.0, seed=63, CH=[[61, 64, 68, 73], [57, 61, 64, 69], [59, 63, 66, 71], [56, 60, 63, 68]], BS=[37, 33, 35, 32], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(1, 3, 2, 0, 3, 1, 0, 2)),  # C# minor
    'blur1224y': dict(bpm=128, DUR=13.0, seed=60, CH=[[57, 60, 64, 69], [53, 57, 60, 65], [50, 53, 57, 62], [52, 56, 59, 64]], BS=[33, 29, 26, 28], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(1, 3, 0, 2, 3, 1, 2, 0)),  # A minor i-VI-iv-V
    'blur1229k': dict(bpm=140, DUR=13.0, seed=64, CH=[[62, 66, 69, 74], [59, 62, 66, 71], [55, 59, 62, 67], [57, 61, 64, 69]], BS=[38, 35, 31, 33], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(0, 2, 1, 3, 1, 3, 0, 2)),  # D major I-vi-IV-V
    'pick1230': dict(bpm=130, DUR=13.0, seed=65, CH=[[58, 62, 65, 70], [55, 58, 62, 67], [51, 55, 58, 63], [53, 57, 60, 65]], BS=[34, 31, 27, 29], cuts=[1.4, 2.6, 3.8, 5.0, 8.0, 10.6], ticks=[5.0, 6.0, 7.0], reveal=None, arp=(3, 0, 2, 1, 2, 3, 1, 0)),  # Bb major I-vi-IV-V
    'blur1231z': dict(bpm=152, DUR=13.0, seed=66, CH=[[59, 62, 66, 71], [55, 59, 62, 67], [62, 66, 69, 74], [57, 61, 64, 69]], BS=[35, 31, 38, 33], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(2, 0, 3, 1, 0, 2, 1, 3)),  # B minor i-VI-III-VII
    'blur0101n': dict(bpm=134, DUR=13.0, seed=67, CH=[[57, 61, 64, 69], [56, 59, 64, 68], [54, 57, 61, 66], [57, 62, 66, 69]], BS=[33, 28, 30, 26], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(0, 3, 1, 2, 0, 3, 2, 1)),  # A major I-V-vi-IV
    'blur0102y': dict(bpm=124, DUR=13.0, seed=68, CH=[[53, 56, 60, 65], [56, 61, 65, 68], [56, 60, 63, 68], [55, 58, 63, 67]], BS=[29, 25, 32, 27], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(1, 3, 0, 2, 3, 1, 2, 0)),  # F minor i-VI-III-VII
    'blur0103i': dict(bpm=144, DUR=13.0, seed=69, CH=[[56, 59, 64, 68], [56, 61, 64, 68], [57, 61, 64, 69], [59, 63, 66, 71]], BS=[28, 37, 33, 35], cuts=[1.5, 8.5, 10.6], ticks=[1.5, 2.9, 4.3, 5.7, 7.1], reveal=8.5, arp=(2, 1, 3, 0, 2, 3, 0, 1)),  # E major I-vi-IV-V
}[KEY]
globals().update(DUR=P['DUR']); N = int(SR * DUR); rng = np.random.default_rng(P['seed'])
mus = np.zeros((N, 2)); drm = np.zeros((N, 2)); sfx = np.zeros((N, 2)); kenv = np.zeros(N)
globals().update(N=N, mus=mus, drm=drm, sfx=sfx, kenv=kenv, rng=rng)
B = 60 / P['bpm']; CH, BS = P['CH'], P['BS']
# intro hit from frame 1 (no silent start)
kk(0.0); add(sfx, 0.0, impact(1.2), .7); add(mus, 0.0, supersaw(CH[0], 4 * B, fc=3000), .5)
t = 0.0; k = 0
rv = P['reveal']
while t < DUR - 1.0:
    bar = (k // 4) % 4; beat = k % 4
    build = rv is not None and rv - 4 * B <= t < rv
    if beat == 0 and not build: add(mus, t, supersaw(CH[bar], 4 * B * .95, fc=5000), .42)
    kk(t, .9 if not build else .6)
    if beat in (1, 3): add(drm, t, clap(), .5)
    add(drm, t + B / 2, hat(True), .14, pan=.3); add(drm, t + B / 4, hat(), .07, pan=-.3); add(drm, t + 3 * B / 4, hat(), .07, pan=-.3)
    for h in range(2):
        add(mus, t + h * B / 2, bass(BS[bar] + (12 if (k + h) % 4 == 3 else 0), B / 2 * .85), .5)
        a = P['arp'][(beat * 2 + h) % 8]; add(mus, t + h * B / 2, pluck(CH[bar][a] + 12), .17, pan=(.45 if h else -.45))
    t += B; k += 1
# outro ring
add(mus, DUR - 1.0, supersaw([c + 0 for c in CH[0]] + [CH[0][0] - 12], 1.0, fc=4000), .55); kk(DUR - 1.0)
for c in P['cuts']: add(sfx, c - .25, whoosh(.3), .5); add(sfx, c, impact(1.0), .55); add(sfx, c + .02, pop(), .3)
for c in P['ticks']:
    for j in range(4): add(sfx, c + j * .25, tick(2600 if j == 0 else 1800), .5 if j == 0 else .25)
if rv:
    add(sfx, rv - 4 * B, riser(4 * B), .7); add(sfx, rv, impact(1.8), 1.0); add(sfx, rv + .03, ding(), .45); add(sfx, rv + .1, chime(86), .5)
mus *= (1 - .45 * kenv[:, None])
ir = rng.standard_normal(int(.9 * SR)) * np.exp(-np.arange(int(.9 * SR)) / SR / .28) * .01
for c in range(2): mus[:, c] += fftconvolve(mus[:, c], ir)[:N] * .5; sfx[:, c] += fftconvolve(sfx[:, c], ir)[:N] * .3
def norm(x): return x / (np.abs(x).max() + 1e-9)
out = norm(mus) * .55 + norm(drm) * .65 + norm(sfx) * .5
fo = int(.25 * SR); out[-fo:] *= np.linspace(1, .2, fo)[:, None]
out = np.tanh(out * 1.3) / np.tanh(1.3); out = out / np.abs(out).max() * .5
wavfile.write(sys.argv[1], SR, (out * 32767).astype(np.int16)); print('ok', sys.argv[1])
