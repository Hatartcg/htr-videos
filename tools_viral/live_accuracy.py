"""Live (pre-posting) accuracy: the fly % the tool gave BEFORE a reel went out vs the real result.

Walk-forward (predict.py) re-scores old reels with today's rules, so after 20 rule versions on ~76 rows
it is optimistic. This script reads the first "reel-check NN%" / "tool NN%" written in each row's notes
(the number given at check time) and compares it with views >= fly_views. Rows posted without a check
are counted separately.  Usage: python3 tools_viral/live_accuracy.py tools_viral/profiles/instagram.json
"""
import csv, json, os, re, sys

PAT = re.compile(r"(?:reel[- ]check|tool)(?: v\d+)?(?: at check)?(?: \([^)]*\))? (\d{1,3})%")


def live(profile_path, since=None):
    P = json.load(open(profile_path, encoding="utf-8"))
    hp = P["history"] if os.path.isabs(P["history"]) else os.path.join(os.path.dirname(os.path.abspath(profile_path)), P["history"])
    fv, fp = P.get("fly_views", 1000), P.get("rules", {}).get("fly_p", 0.4) * 100
    ok = c = f = fa = n = unchecked = 0
    wrong = []
    for r in csv.DictReader(open(hp, encoding="utf-8")):
        if since and r["date"] < since:
            continue
        notes = r.get("notes") or ""
        m = PAT.search(notes)
        if not m or "no reel-checks doc" in notes.lower():  # a % written after posting is not a live check
            unchecked += 1
            continue
        p = int(m.group(1)); fly = int(float(r["views"] or 0)) >= fv; pf = p >= fp
        n += 1; ok += pf == fly; f += fly; c += pf and fly; fa += pf and not fly
        if pf != fly:
            wrong.append(f"{r['date']} {r['series']} {p}% -> {r['views']}")
    return {"n": n, "accuracy": ok / max(1, n), "caught": c, "flyers": f, "false_alarms": fa,
            "unchecked": unchecked, "wrong": wrong}


if __name__ == "__main__":
    R = live(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    print(f"live: {R['n']} checked reels · accuracy {R['accuracy']:.1%} · flyers caught {R['caught']}/{R['flyers']} · "
          f"false alarms {R['false_alarms']} · posted without a check {R['unchecked']}")
    for w in R["wrong"]:
        print("  wrong:", w)
