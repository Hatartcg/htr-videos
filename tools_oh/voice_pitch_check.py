import sys, numpy as np, librosa
for f in sys.argv[1:]:
    y, sr = librosa.load(f, sr=16000)
    f0 = librosa.yin(y, fmin=60, fmax=500, sr=sr, frame_length=2048)
    t = librosa.times_like(f0, sr=sr, hop_length=512)
    rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]
    m = rms > rms.max() * .12
    segs = []
    for a in np.arange(0, t.max(), .25):
        k = m & (t >= a) & (t < a + .25)
        if k.sum() >= 3: segs.append((a, np.median(f0[k])))
    low = [f'{a:.2f}:{v:.0f}' for a, v in segs if v < 170]
    print(f, 'median=%.0f' % np.median(f0[m]), 'low(<170Hz):', len(low), ' '.join(low))
