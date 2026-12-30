#!/usr/bin/env python3
"""gate.py — the last stop before anything is scheduled on HTR Instagram (owner, 29 Dec 2026: no reel that is unchecked
or under 70% is scheduled, and a weak reel is improved until it passes — a slot is not left empty).

  check   one reel: prints the %, the reasons and what to change. --save writes it to reel_checks.json.
  audit   the whole Metricool schedule: every Instagram REEL / TRIAL_REEL must have a saved record AND still pass
          against the week as it stands NOW (each run recomputes, so an old % never survives a changed plan).
  fill    what can pass in a given slot, best first, with the account's own record behind each.

Exit code 1 = something fails: do not schedule. A missing record is a fail.

  python3 tools_viral/gate.py check --date 2026-12-30 --time 18:30 --format challenge --series vs --file videos/... --save
  python3 tools_viral/gate.py audit --posts scheduled.json     # the JSON of Metricool getScheduledPosts, saved as is
  python3 tools_viral/gate.py fill --date 2026-12-30 --time 20:30 --posts scheduled.json
"""
import argparse, csv, datetime as dt, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import predict as P

CHECKS, TRIALS = os.path.join(HERE, "reel_checks.json"), os.path.join(HERE, "calibration_trials.csv")
PLAY = ("vs", "guess", "top10", "higher-lower", "sealed", "top5")
WINDOW_MIN = 5  # a post counts as "the same slot" as its record within 5 minutes


def profile():
    path = os.path.join(HERE, "profiles", "instagram.json")
    prof = json.load(open(path, encoding="utf-8"))
    hist = P.load_history(os.path.join(HERE, "profiles", prof["history"]), prof.get("fly_hold_pct", 45),
                          prof.get("fly_views"), prof.get("fly_by"))
    return prof["rules"], hist


def load_checks(path=CHECKS):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else []


def line1(text):
    return " ".join((text or "").strip().split("\n")[0].split())


def posts_from(raw):
    """Metricool getScheduledPosts JSON (or a plain list of {date,time,type,caption}) -> Instagram reels, oldest first."""
    out = []
    for x in (raw.get("data", []) if isinstance(raw, dict) else raw):
        if "publicationDate" not in x:
            out.append({"status": "PENDING", **x, "caption": line1(x.get("caption"))})
            continue
        ig = [p for p in x.get("providers", []) if p.get("network") == "instagram"]
        kind = (x.get("instagramData") or {}).get("type", "")
        if not ig or kind not in ("REEL", "TRIAL_REEL"):
            continue
        d, t = x["publicationDate"]["dateTime"].split("T")
        status = "DRAFT" if x.get("draft") or not x.get("autoPublish", True) else ig[0].get("status", "PENDING")
        out.append({"date": d, "time": t[:5], "type": kind, "caption": line1(x.get("text")), "id": x.get("id"), "status": status})
    return sorted(out, key=lambda r: (r["date"], r["time"]))


def _mins(t):
    return int(t[:2]) * 60 + int(t[3:5])


def record_for(post, checks):
    """The saved record of this exact post: same day, same slot, same type and — when both have one — same caption line."""
    for c in reversed(checks):
        if c["date"] == post["date"] and c.get("type", "REEL") == post["type"] and abs(_mins(c["time"]) - _mins(post["time"])) <= WINDOW_MIN:
            if c.get("caption") and post.get("caption") and line1(c["caption"]) != post["caption"]:
                continue  # another video was put in the slot after the check
            return c
    return None


def as_planned(c):
    r = P.planned_rows([f"{c['date']}:{c['format']}:{c['series']}:h{int(c['time'][:2])}"])[0]
    return r


def score(rec, rules, hist, others=()):
    """rec against the settled history + every OTHER reel in the plan (those before it, or the same day)."""
    d = dt.date.fromisoformat(rec["date"])
    done = {(h["date"], h.get("hour")) for h in hist}
    plan = [r for r in map(as_planned, others) if (r["date"], r["hour"]) not in done]
    return P.predict(rec["format"], rec["series"], d, rec.get("mot_1_3"), hist + plan, rules=rules,
                     post_hour=int(rec["time"][:2]), hook_usd=rec.get("hook_usd"), opener=rec.get("opener"))


# ---------------------------------------------------------------- trial copies
def trial_rows():
    return list(csv.DictReader(open(TRIALS, encoding="utf-8"))) if os.path.exists(TRIALS) else []


def fresh_sources(rows, top=3):
    """The account's strongest play-alongs that were never copied as a Trial Reel: [(views, short name, first words)]."""
    import re
    used, out = {r["source"] for r in rows}, []
    for r in csv.DictReader(open(os.path.join(HERE, "calibration.csv"), encoding="utf-8")):
        m = re.search(r"(\d{4})-(\d\d)-(\d\d)", r["file"])
        if not m or P.kind_of(r["format"], r["series"]) != "play" or float(r["views"] or 0) < 1000:
            continue
        name = {"higher-lower": "hilo"}.get(r["series"], r["series"]) + m.group(2) + m.group(3)
        if name not in used:
            out.append((int(float(r["views"])), name, line1(r["hook"])[:40]))
    return sorted(out, reverse=True)[:top]


def source_names():
    """Every play-along of the account under the one short name a copy must use: series + MMDD (hilo1213, top101126)."""
    import re
    out = set()
    for r in csv.DictReader(open(os.path.join(HERE, "calibration.csv"), encoding="utf-8")):
        m = re.search(r"(\d{4})-(\d\d)-(\d\d)", r["file"])
        if m and P.kind_of(r["format"], r["series"]) == "play":
            out.add({"higher-lower": "hilo"}.get(r["series"], r["series"]) + m.group(2) + m.group(3))
    return out


def score_trial(rec, rules, day_index, rows=None, known=None):
    """A Trial Reel is a copy, so the question is: has this source been copied before, and how many go out that day?
    30 Dec 2026 (trial-lab): "top10" passed 73% though it is top101126, copied before, and "pricetag1201" passed with no
    reel behind it. With `known` (the CLI and audit pass source_names()), a name with no row in calibration.csv fails."""
    rows = trial_rows() if rows is None else rows
    if known is not None and rec.get("source") not in known | {r["source"] for r in rows}:
        near = sorted(n for n in known if n.startswith((rec.get("source") or "")[:4]))[:4]
        return {"fly_probability": 0.0, "over_daily_cap": False,
                "why": [f"المصدر «{rec.get('source')}» ما له صف بريلز الحساب (calibration.csv)، فما نعرف هو أي ريل ولا إذا انسخ قبل"],
                "to_make_it_fly": ["اكتب اسم المصدر نفسه: السلسلة + الشهر واليوم" + (": " + " · ".join(near) if near else "")]}
    rows = [r for r in rows if r["date"] < rec["date"]]
    m = rules.get("cell_m", 3)
    fly = lambda s: sum(float(r["views"]) >= 1000 for r in s)
    prior = (fly(rows) + 1) / (len(rows) + 2)
    used = sorted({r["date"] for r in rows if r["source"] == rec.get("source")})
    group = [r for r in rows if (int(r["batch"]) > 1) == bool(used)]
    p = (fly(group) + m * prior) / (len(group) + m)
    why = [(f"نفس المقطع سبق ونسخناه ({len(used)} مرة): الإعادات طار منها {fly(group)} من {len(group)}" if used
            else f"أول مرة ينسخ هالمقطع: أول نسخ طار منها {fly(group)} من {len(group)}")]
    fix = []
    if used:
        fix.append("خذ ريل قوي ما انسخ من قبل بدل إعادة نفس المقطع: " + " · ".join(f"{n} ({v:,} مشاهدة)" for v, n, _ in fresh_sources(rows)))
    cap = rules.get("trial_max_per_day", 3)
    over = day_index >= cap
    if over:
        why.append(f"رقم {day_index + 1} بنفس اليوم: بآخر يومين تجريبي نزّلنا ١٠ باليوم وانستقرام وزّع ٣ ثم ٢ بس")
        fix.append(f"أقصى شي {cap} نسخ باليوم")
    return {"fly_probability": round(p, 2), "over_daily_cap": over, "why": why, "to_make_it_fly": fix}


# ---------------------------------------------------------------- what can pass instead
def record_of(series, hist, d, days):
    rows = [h for h in hist if h["series"] == series and P.slot_of(h.get("hour")) == "eve" and h["format"] == "challenge"
            and not h.get("pending") and 0 < (d - h["date"]).days <= days]
    return sum(h["fly"] for h in rows), len(rows)


def fill(date, time, rules, hist, others=()):
    d, out = dt.date.fromisoformat(date), []
    # looking forward too: a series already planned within the next days would then be the repeat
    after = {c["series"] for c in others if 0 <= (dt.date.fromisoformat(c["date"]) - d).days <= rules.get("fatigue_days", 2)}
    for s in PLAY:
        r = score({"date": date, "time": time, "format": "challenge", "series": s}, rules, hist, others)
        if r["verdict"] == "بيفلير" and s not in after:
            k, n = record_of(s, hist, d, rules.get("cell_days", 45))
            out.append((r["fly_probability"], s, k, n))
    return sorted(out, reverse=True)


def advise(rec, res, rules, hist, others=()):
    """What to change so THIS slot carries a reel that passes. Evidence comes from the account's own rows."""
    tips = list(res["to_make_it_fly"])
    kind, hour = P.kind_of(rec["format"], rec["series"]), int(rec["time"][:2])
    if hour < 18:
        ev = fill(rec["date"], "18:30", rules, hist, others)
        if kind == "play" and ev:
            tips.append("انقله لـ٦:٣٠ أو ٨:٣٠ المسا")
        elif kind == "news":
            tips.append("حوّل الخبر لتحدي سعر ونزله المسا: خبر المزاد نزل «أي ظرف فيه السعر» ١٨ ديسمبر ٦:٣٠ وجاب ١,٣٣٤")
    if kind == "stream":
        tips.append("خل لقطة الستريم افتتاحية لتحدي سعر على نفس الكرت، بدل مقطع ستريم لحاله")
    best = fill(rec["date"], rec["time"] if hour >= 18 else "18:30", rules, hist, others)[:3]
    if best and kind != "play":
        tips.append("يعدّي بهالخانة: " + " · ".join(f"{s} {p:.0%} (طار {k} من {n})" for p, s, k, n in best))
    return tips


# ---------------------------------------------------------------- commands
def audit(posts, checks, rules, hist, now=None):
    now = now or (dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) + dt.timedelta(hours=3)).strftime("%Y-%m-%dT%H:%M")
    out, per_day, recs = [], {}, {}
    for i, p in enumerate(posts):
        recs[i] = record_for(p, checks)
    for i, p in enumerate(posts):
        trial = p["type"] == "TRIAL_REEL"
        idx = per_day.get(p["date"], 0)
        if trial:
            per_day[p["date"]] = idx + 1
        if p["status"] in ("PUBLISHED", "DRAFT") or f"{p['date']}T{p['time']}" < now:
            continue
        c = recs[i]
        row = {"id": p.get("id"), "date": p["date"], "time": p["time"], "type": p["type"], "caption": p["caption"]}
        if c is None:
            out.append({**row, "pass": False, "fly_probability": None, "why": ["ما له فحص محفوظ لهالخانة"], "fix": ["افحصه بـ gate.py check --save قبل الجدولة"]})
            continue
        if trial:
            r = score_trial(c, rules, idx, known=source_names())
            ok, fix = r["fly_probability"] >= rules["fly_p"] and not r["over_daily_cap"], r["to_make_it_fly"]
        else:
            others = [recs[j] for j, q in enumerate(posts) if j != i and recs[j] and q["type"] == "REEL"]
            r = score(c, rules, hist, others)
            ok = r["fly_probability"] >= rules["fly_p"]
            fix = [] if ok else advise(c, r, rules, hist, others)
        out.append({**row, "series": c.get("series") or c.get("source"), "pass": ok, "fly_probability": r["fly_probability"], "why": r["why"], "fix": fix})
    return out


def show(rows):
    for r in rows:
        pct = "بدون فحص" if r["fly_probability"] is None else f"{r['fly_probability']:.0%}"
        print(f"{'✅ يعدّي' if r['pass'] else '❌ يرسب'} {r['date']} {r['time']} {r['type']} {pct} · {r['caption'][:60]}")
        for w in r["why"]: print("     السبب:", w)
        for f in r["fix"]: print("     التعديل:", f)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "audit", "fill"])
    ap.add_argument("--posts", help="Metricool getScheduledPosts JSON for the week around the date")
    ap.add_argument("--date"); ap.add_argument("--time")
    ap.add_argument("--type", default="REEL", choices=["REEL", "TRIAL_REEL"])
    ap.add_argument("--format", choices=P.FORMATS); ap.add_argument("--series"); ap.add_argument("--file"); ap.add_argument("--caption")
    ap.add_argument("--hook-usd", type=float); ap.add_argument("--opener", choices=["ask", "react"])
    ap.add_argument("--report", help="reel_score.py --out file of the rendered video (adds the 1-3 s motion)")
    ap.add_argument("--source", help="TRIAL_REEL: short name of the reel it copies, the same name every time (e.g. hilo1213)")
    ap.add_argument("--save", action="store_true"); ap.add_argument("--json")
    A = ap.parse_args()
    rules, hist = profile()
    checks = load_checks()
    posts = posts_from(json.load(open(A.posts, encoding="utf-8"))) if A.posts else []
    if A.cmd == "audit":
        if not A.posts: ap.error("audit needs --posts")
        rows = audit(posts, checks, rules, hist)
        show(rows)
        if A.json: json.dump(rows, open(A.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        bad = sum(not r["pass"] for r in rows)
        print(f"\n{len(rows)} مجدول · يعدّي {len(rows) - bad} · يرسب {bad}")
        sys.exit(1 if bad else 0)
    if not (A.date and A.time): ap.error("--date and --time are required")
    A.time = A.time.zfill(5)
    dt.date.fromisoformat(A.date); dt.time.fromisoformat(A.time)
    # the plan = the saved records of what Metricool really holds; with no --posts, every saved record
    rec_posts = [record_for(p, checks) for p in posts if p["type"] == "REEL"] if posts else [c for c in checks if c.get("type", "REEL") == "REEL"]
    others = [c for c in rec_posts if c and not (c["date"] == A.date and c["time"] == A.time)]
    if A.cmd == "fill":
        best = fill(A.date, A.time, rules, hist, others)
        for p, s, k, n in best: print(f"{s}: {p:.0%} · طار {k} من {n}")
        sys.exit(0 if best else 1)
    rec = {"date": A.date, "time": A.time, "type": A.type, "file": A.file, "caption": line1(A.caption) or None}
    if A.type == "TRIAL_REEL":
        if not A.source: ap.error("a TRIAL_REEL needs --source")
        rec["source"] = A.source
        same = {c["time"] for c in checks if c["date"] == A.date and c.get("type") == "TRIAL_REEL" and c["time"] < A.time}
        r = score_trial(rec, rules, len(same), known=source_names())
        ok, fix = r["fly_probability"] >= rules["fly_p"] and not r["over_daily_cap"], r["to_make_it_fly"]
    else:
        if not (A.format and A.series): ap.error("--format and --series are required")
        rec.update(format=A.format, series=A.series.lower(), hook_usd=A.hook_usd, opener=A.opener)
        if A.report: rec["mot_1_3"] = json.load(open(A.report, encoding="utf-8"))["hook_features"]["mot_1_3"]
        r = score(rec, rules, hist, others)
        ok = r["fly_probability"] >= rules["fly_p"]
        fix = [] if ok else advise(rec, r, rules, hist, others)
    show([{**rec, "caption": rec["caption"] or rec["file"] or "", "pass": ok, "fly_probability": r["fly_probability"], "why": r["why"], "fix": fix}])
    if A.save:
        rec.update(fly_probability=r["fly_probability"], passed=ok, checked_at=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"))
        rec = {k: v for k, v in rec.items() if v is not None}
        checks = [c for c in checks if not (c["date"] == rec["date"] and c["time"] == rec["time"] and c.get("type", "REEL") == rec["type"])] + [rec]
        checks.sort(key=lambda c: (c["date"], c["time"]))
        json.dump(checks, open(CHECKS, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
