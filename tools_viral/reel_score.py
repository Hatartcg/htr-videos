#!/usr/bin/env python3
"""reel_score.py — pre-publish reel check (free, local, no AI credits).

Scores a vertical video before posting and marks, second by second, where viewers are
likely to swipe away (red), may drift (yellow) or stay (green), so the weak moment can be
fixed BEFORE publishing. Heuristic, not a guarantee: use it to COMPARE versions/hooks,
and calibrate against the account's real Metricool numbers (calibration.csv).

usage: python3 reel_score.py video.mp4 [--words words.json] [--out report.json] [--png timeline.png]
        [--profile profiles/htr.json] [--format challenge] [--series guess] [--date 2026-11-14]
        [--report report.html]
  --words:   optional word timings (the ASR workflow's fetch/asr/<file>.json: [{"w","s","e","p"}])
  --profile: account profile (brand, platform, history CSV, fly threshold, length target, report look).
             Client profiles + their history live in clients/<name>/ — git-ignored, never pushed
             (this repo is PUBLIC).
  --format:  challenge|product|news|educational|promo|behind|other (guessed from the path if omitted)
  --report:  client-ready HTML report (Arabic/English, the profile's brand look)

Two numbers come out:
  prediction.verdict (بيفلير / ما بيفلير) — predict.py, learned from the account's own posts.
                     THIS is the go/no-go.
  score_estimate     — edit quality (hook, pacing, audio, length, ending) + the red seconds to fix.
                     It does NOT predict views on its own (HTR data: corr -0.23).
"""
import argparse, json, re, subprocess, sys
import numpy as np

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=False)

def probe(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nk=1:nw=1", path]).stdout
    return float(out.strip() or 0)

def motion_and_cuts(path, fps=10, w=72, h=128):
    raw = run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h},format=gray",
               "-f", "rawvideo", "-"]).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.float32)
    if len(fr) < 2:
        return np.zeros(1), [], fps
    d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))           # per-frame change
    # hard cut = big jump relative to local median
    med = np.median(d) + 1e-3
    cuts = [round((i + 1) / fps, 2) for i, v in enumerate(d) if v > max(18, 4 * med)]
    merged = []
    for c in cuts:
        if not merged or c - merged[-1] > 0.4:
            merged.append(c)
    return d, merged, fps

def audio_rms(path, sr=16000, win=0.5):
    raw = run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"]).stdout
    a = np.frombuffer(raw, np.float32)
    if a.size == 0:
        return np.zeros(1), 0.0
    n = int(sr * win)
    k = len(a) // n
    rms = np.sqrt((a[: k * n].reshape(k, n) ** 2).mean(axis=1) + 1e-12)
    db = 20 * np.log10(rms + 1e-9)
    return db, float(20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--words"); ap.add_argument("--out"); ap.add_argument("--png")
    ap.add_argument("--profile"); ap.add_argument("--format"); ap.add_argument("--series")
    ap.add_argument("--date"); ap.add_argument("--time", help="planned posting time HH:MM (Riyadh)"); ap.add_argument("--report"); ap.add_argument("--history")
    ap.add_argument("--footage", choices=["real", "motion"], help="original footage or ad/motion graphics (default: motion if the file is under ads/)")
    ap.add_argument("--topic", help="v8: iconic item(s) the reel is about, e.g. rayquaza or rayquaza|op18 (default: guessed from the file name)")
    ap.add_argument("--hook-usd", type=float, help="biggest dollar number shown on frame 1 (e.g. 5000000)")
    ap.add_argument("--opener", choices=["ask", "react"], help="v25: stream reels — does the first line ASK the viewer (guess/rate/yes-no) or is it his real reaction/statement?")
    ap.add_argument("--face", action="store_true", help="v18: Hadi's real face/character or a genuine reaction is on screen in the first 3 s")
    ap.add_argument("--hook-text", help="v10: the hook / title line; a story word (fake, scam, مزيف, نصب...) lets a $500K-$2M number count as extreme")
    ap.add_argument("--planned", action="append", default=[], metavar="YYYY-MM-DD:format:series[:face][:sealed]",
                    help="a reel already scheduled/planned BEFORE this one (repeat the flag); without it a reel checked days ahead ignores its own week")
    A = ap.parse_args()
    import os, datetime as dt
    here = os.path.dirname(os.path.abspath(__file__))
    prof = {"brand": "HTR", "platform": "instagram", "fly_hold_pct": 45, "length": [20, 50],
            "history": os.path.join(here, "calibration.csv"), "look": "neutral", "lang": "ar"}
    if A.profile:
        prof.update(json.load(open(A.profile, encoding="utf-8")))
        if not os.path.isabs(prof["history"]):
            prof["history"] = os.path.join(os.path.dirname(os.path.abspath(A.profile)), prof["history"])
    if A.history:
        prof["history"] = A.history
    prof["own_history"] = prof["history"]
    fb = prof.get("fallback_history")
    if fb and (not os.path.exists(prof["history"]) or sum(1 for _ in open(prof["history"], encoding="utf-8")) < 9):
        prof["history"] = fb if os.path.isabs(fb) else os.path.join(os.path.dirname(os.path.abspath(A.profile)), fb)
    lo_len, hi_len = prof["length"]
    dur = probe(A.video)
    secs = max(1, int(np.ceil(dur)))
    d, cuts, fps = motion_and_cuts(A.video)
    db, overall_db = audio_rms(A.video)
    words = json.load(open(A.words, encoding="utf-8")) if A.words else []

    # per-second features
    mot = np.array([d[int(s * fps): int((s + 1) * fps)].mean() if int(s * fps) < len(d) else 0 for s in range(secs)])
    loud = np.array([db[2 * s: 2 * s + 2].max() if 2 * s < len(db) else -90 for s in range(secs)])
    speech = np.zeros(secs)
    for wd in words:
        for s in range(int(wd["s"]), min(secs, int(wd["e"]) + 1)):
            speech[s] = 1
    silent = loud < (overall_db - 18)
    mot_lo = np.percentile(mot, 30) if secs > 3 else 0

    timeline, last_cut = [], 0.0
    for s in range(secs):
        cs = [c for c in cuts if s <= c < s + 1]
        if cs:
            last_cut = cs[-1]
        since_cut = (s + 1) - last_cut
        issues = []
        if since_cut > 4: issues.append("لقطة طويلة بدون قطع (%.0f ث)" % since_cut)
        if mot[s] <= mot_lo and not cs: issues.append("حركة قليلة")
        if silent[s]: issues.append("صمت")
        elif words and not speech[s] and s > 0: issues.append("ما فيه كلام")
        level = "green" if not issues else ("yellow" if len(issues) == 1 else "red")
        timeline.append({"sec": s, "level": level, "issues": issues, "cut": bool(cs)})

    # hook (first 3 s) — the account's data: >50% watching past 3 s ⇒ 1,000+ views
    first_word = words[0]["s"] if words else None
    hook_cut = any(c < 3 for c in cuts)
    hook_motion = mot[: min(3, secs)].mean() >= np.median(mot)
    hook_audio = not silent[: min(2, secs)].any()
    hook = 0
    hook += 12 if (first_word is None or first_word <= 1.0) else (6 if first_word <= 2 else 0)
    hook += 9 if hook_cut else 0
    hook += 8 if hook_motion else 3
    hook += 6 if hook_audio else 0                      # /35
    reds = sum(t["level"] == "red" for t in timeline); yel = sum(t["level"] == "yellow" for t in timeline)
    pacing = max(0, 25 - reds * 4 - yel * 1.5)          # /25
    cps = len(cuts) / max(dur, 1)
    pacing = min(25, pacing + (3 if 0.25 <= cps <= 1.2 else 0))
    audio = 15 if -24 <= overall_db <= -8 else (9 if -30 <= overall_db <= -6 else 4)   # /15
    length = 15 if lo_len * 0.35 <= dur <= hi_len else (10 if dur <= 60 else (6 if dur <= 90 else 2))  # /15
    tail = mot[-2:].mean() >= np.median(mot) and not silent[-2:].all()
    ending = 10 if tail else 5                           # /10 (energy/loop at the end)
    score = int(round(hook + pacing + audio + length + ending))

    worst = [t for t in timeline if t["level"] == "red"][:5]
    fixes = []
    if first_word is not None and first_word > 1.0: fixes.append("الكلام يبدأ متأخر (%.1f ث) — خلي أقوى جملة/رقم في أول ثانية" % first_word)
    if not hook_cut: fixes.append("ما فيه قطع في أول ٣ ثواني — أضف قطع/زووم/نص كبير يتحرك")
    if not hook_audio: fixes.append("بداية صامتة — ابدأ بصوت أو مؤثر من أول فريم")
    for t in worst: fixes.append("ث %d: %s" % (t["sec"], "، ".join(t["issues"])))
    if dur > hi_len * 1.7: fixes.append("الفيديو %.0f ث — جرّب نسخة أقصر (%d–%d ث)" % (dur, lo_len, hi_len))

    sys.path.insert(0, here)
    from predict import predict, load_history, guess_format, guess_series, topics_of, planned_rows
    from hook_features import extract
    feats = extract(A.video, cuts=cuts)
    pdate = dt.date.fromisoformat(A.date) if A.date else dt.date.today()
    fmt_, ser_ = A.format or guess_format(A.video), (A.series or guess_series(A.video)).lower()
    hist = lambda pl=None: load_history(prof["history"], prof.get("fly_hold_pct", 45), prof.get("fly_views"),
                                        prof.get("fly_by"), pl) + planned_rows(A.planned)
    ph = int(A.time.split(":")[0]) if A.time else None
    from predict import is_motion
    mo = is_motion({"footage": A.footage or "", "file": os.path.relpath(os.path.abspath(A.video), os.path.dirname(here))})
    tps = set(A.topic.lower().split("|")) if A.topic else topics_of(A.video)
    from predict import is_story
    sto = is_story(A.video + " " + (A.hook_text or ""))
    from predict import is_sealed
    sea = is_sealed(A.video + " " + (A.hook_text or ""))
    pred = predict(fmt_, ser_, pdate, feats["mot_1_3"], hist(), prof.get("fly_hold_pct", 45), prof.get("rules"), dur, ph,
                   motion=mo, hook_usd=A.hook_usd, topics=tps, story=sto, face=A.face, sealed=sea, opener=A.opener)
    if prof["platform"] == "instagram" and prof["brand"] == "HTR" and A.date and A.time and not prof.get("placements"):
        # 29 Dec 2026: the same number the scheduling gate gives, i.e. against the reels already in this week's plan
        # (reel_checks.json). Before this a second «guess» two days later still read 91% here and 32% at the gate.
        import gate as G
        others = [c for c in G.load_checks() if c.get("type", "REEL") == "REEL" and not (c["date"] == A.date and c["time"] == A.time.zfill(5))]
        rules, h = G.profile()
        rec = {"date": A.date, "time": A.time.zfill(5), "format": fmt_, "series": ser_, "mot_1_3": feats["mot_1_3"], "hook_usd": A.hook_usd, "opener": A.opener}
        pred = G.score(rec, rules, h + planned_rows(A.planned), others)
        pred["gate_pass"] = pred["fly_probability"] >= rules["fly_p"]
        if not pred["gate_pass"]: pred["to_make_it_fly"] = G.advise(rec, pred, rules, h, others)
    if prof.get("placements"):
        # Paid Meta video: Instagram and Facebook audiences behave differently (Delta Reign ad, 15 Nov 2026:
        # 3-s hook 33–44% on Instagram vs 10–11% on Facebook; FB "reel overlay" never plays the video).
        # Predict each placement group from its own rows; fall back to the shared history under 3 rows.
        byp = {}
        for pl, name in prof["placements"].items():
            own = load_history(prof["own_history"], prof.get("fly_hold_pct", 45), prof.get("fly_views"),
                               prof.get("fly_by"), pl)
            own = [x for x in own if x["placement"]]
            h = own
            byp[pl] = dict(predict(fmt_, ser_, pdate, feats["mot_1_3"], h if len(own) >= 3 else hist(),
                                   prof.get("fly_hold_pct", 45), prof.get("rules"), dur, ph, motion=mo, hook_usd=A.hook_usd, topics=tps, story=sto, face=A.face, sealed=sea, opener=A.opener), name=name, own_rows=len(own))
        pred["by_placement"] = {k: {"name": v["name"], "fly_probability": v["fly_probability"], "verdict": v["verdict"],
                                    "own_rows": v["own_rows"]} for k, v in byp.items()}
        weak = [v["name"] for v in byp.values() if v["verdict"] != "بيفلير"]
        if weak:
            pred["to_make_it_fly"].append("اعرض الإعلان في الأماكن اللي تطير بس، وشيل: " + "، ".join(weak))

    rep = {"file": A.video, "brand": prof["brand"], "platform": prof["platform"], "duration": round(dur, 1),
           "prediction": pred, "score_estimate": score,
           "breakdown": {"hook/35": hook, "pacing/25": round(pacing, 1), "audio/15": audio, "length/15": length, "ending/10": ending},
           "cuts": cuts, "cuts_per_sec": round(cps, 2), "first_word_at": first_word, "loudness_db": round(overall_db, 1),
           "timeline": timeline, "fix_first": fixes,
           "hook_features": {k: round(v, 3) for k, v in feats.items()},
           "note": "score_estimate = جودة المونتاج (للمقارنة بين النسخ). القرار من prediction.verdict. كله تقدير، مو ضمان."}
    js = json.dumps(rep, ensure_ascii=False, indent=1)
    if A.out: open(A.out, "w", encoding="utf-8").write(js)
    if A.png:
        try:
            from PIL import Image, ImageDraw
            W, H = 900, 60
            im = Image.new("RGB", (W, H), (20, 20, 24)); dr = ImageDraw.Draw(im)
            col = {"green": (34, 197, 94), "yellow": (249, 115, 22), "red": (239, 68, 68)}
            bw = W / secs
            for t in timeline:
                dr.rectangle([t["sec"] * bw + 1, 10, (t["sec"] + 1) * bw - 1, 50], fill=col[t["level"]])
            im.save(A.png)
        except Exception as e:
            print("png skipped:", e, file=sys.stderr)
    if A.report:
        from report_html import write_report
        write_report(rep, prof, A.report, A.png)
    print(js if not A.out else f"{pred['verdict']} (p={pred['fly_probability']}) · edit {score}/100 → {A.out}")
    if A.out and "gate_pass" in pred:
        print("البوابة: " + ("يعدّي" if pred["gate_pass"] else "يرسب، لا ينجدول") + f" {pred['fly_probability']:.0%}")
        for x in pred["to_make_it_fly"] if not pred["gate_pass"] else []: print("  التعديل: " + x)

if __name__ == "__main__":
    main()
