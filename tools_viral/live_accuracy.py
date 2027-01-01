"""Live (pre-posting) accuracy: the fly % the tool gave BEFORE a reel went out vs the real result.

Walk-forward (predict.py) re-scores old reels with today's rules, so after 20 rule versions on ~76 rows
it is optimistic. This script reads the first "reel-check NN%" / "tool NN%" written in each row's notes
(the number given at check time) and compares it with views >= fly_views. Rows posted without a check
are counted separately.  Usage: python3 tools_viral/live_accuracy.py tools_viral/profiles/instagram.json
"""
import csv, json, os, re, sys

PAT = re.compile(r"(?:reel[- ]check|tool)(?: v\d+)?(?: at check)?(?: \([^)]*\))? (\d{1,3})%")


PENDING_H = 48  # 18 Dec 2026: 3 of the last 8 evening reels crossed 1,000 only on day 2 — a flop under 48 h is not final


def _age_h(r, now):
    import datetime as _dt
    try:
        t = _dt.datetime.fromisoformat(r["date"]) + _dt.timedelta(hours=int(r.get("hour") or 12))
    except ValueError:
        return None
    return (now - t).total_seconds() / 3600


def live(profile_path, since=None, now=None):
    import datetime as _dt
    now = now or (_dt.datetime.now(_dt.timezone.utc).replace(tzinfo=None) + _dt.timedelta(hours=3))  # Riyadh, like the "hour" column
    P = json.load(open(profile_path, encoding="utf-8"))
    hp = P["history"] if os.path.isabs(P["history"]) else os.path.join(os.path.dirname(os.path.abspath(profile_path)), P["history"])
    fv, fp = P.get("fly_views", 1000), P.get("rules", {}).get("fly_p", 0.4) * 100
    ok = c = f = fa = n = unchecked = g70 = g70_flop = 0
    wrong, pending = [], []
    for r in csv.DictReader(open(hp, encoding="utf-8")):
        if since and r["date"] < since:
            continue
        notes = r.get("notes") or ""
        m = PAT.search(notes)
        if not m or "no reel-checks doc" in notes.lower():  # a % written after posting is not a live check
            unchecked += 1
            continue
        p = int(m.group(1)); fly = int(float(r["views"] or 0)) >= fv; pf = p >= fp
        age = _age_h(r, now)
        if not fly and age is not None and age < PENDING_H:  # not flown YET: wait for the 48-h read
            pending.append(f"{r['date']} {r['series']} {p}% -> {r['views']} at ~{age:.0f} h")
            continue
        g70 += p >= 70; g70_flop += p >= 70 and not fly  # the makers' 70% gate
        n += 1; ok += pf == fly; f += fly; c += pf and fly; fa += pf and not fly
        if pf != fly:
            wrong.append(f"{r['date']} {r['series']} {p}% -> {r['views']}")
    return {"n": n, "accuracy": ok / max(1, n), "caught": c, "flyers": f, "false_alarms": fa,
            "unchecked": unchecked, "wrong": wrong, "pending": pending, "gate70": g70, "gate70_flop": g70_flop}


def slots(profile_path):
    """Evidence behind the hour cap: reels per posting window (Riyadh), median views, how many flew, the best one."""
    import statistics
    P = json.load(open(profile_path, encoding="utf-8"))
    hp = P["history"] if os.path.isabs(P["history"]) else os.path.join(os.path.dirname(os.path.abspath(profile_path)), P["history"])
    fv = P.get("fly_views", 1000)
    rows = [r for r in csv.DictReader(open(hp, encoding="utf-8")) if (r.get("hour") or "").strip()]
    out = []
    for lab, lo, hi in (("before 12:00", 0, 12), ("12:00-17:59", 12, 18), ("18:00+", 18, 24)):
        s = [r for r in rows if lo <= int(r["hour"]) < hi]
        if not s:
            continue
        v = [int(float(r["views"] or 0)) for r in s]
        b = max(s, key=lambda r: float(r["views"] or 0))
        out.append(f"{lab}: {len(s)} reels · median {statistics.median(v):.0f} · flew {sum(x >= fv for x in v)} · "
                   f"best {b['views']} ({b['date']} {b['series']}) · formats {sorted(set(r['format'] for r in s))}")
    return out


if __name__ == "__main__":
    import datetime as _dt
    # 12 Dec 2026: the owner's report counts the LAST 30 DAYS by default (pass a date to change it, "all" for everything)
    if len(sys.argv) < 2 or any(a in ("-h", "--help") for a in sys.argv[1:]):  # 17 Dec 2026 / 1 Jan 2027: "--help" was read as a date and printed every row ever as "since --help"
        sys.exit("usage: python3 tools_viral/live_accuracy.py tools_viral/profiles/instagram.json [since YYYY-MM-DD | all]")
    if len(sys.argv) > 3 and sys.argv[2] == "since":  # 20 Dec 2026: "since 2026-11-20" was read as the date "since" (0 rows, silently)
        del sys.argv[2]
    since = sys.argv[2] if len(sys.argv) > 2 else (_dt.date.today() - _dt.timedelta(days=30)).isoformat()
    if since != "all":
        try:
            _dt.date.fromisoformat(since)
        except ValueError:
            sys.exit(f"'{since}' is not a date: use YYYY-MM-DD or all")
    R = live(sys.argv[1], None if since == "all" else since)
    print(f"window: {'all rows' if since == 'all' else 'posted since ' + since}")
    print(f"live: {R['n']} checked reels · accuracy {R['accuracy']:.1%} · flyers caught {R['caught']}/{R['flyers']} · "
          f"false alarms {R['false_alarms']} · posted without a check {R['unchecked']}")
    print(f"gate 70%: {R['gate70']} checked reels scored 70%+ · {R['gate70_flop']} of them did not fly")
    for w in R["wrong"]:
        print("  wrong:", w)
    for w in R["pending"]:
        print(f"  pending (< {PENDING_H} h, not counted yet):", w)
    for line in slots(sys.argv[1]):
        print("slot", line)
