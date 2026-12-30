"""python3 tools_viral/test_gate.py — the gate's promises, on made-up data (no network, no files written)."""
import datetime as dt, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gate as G, predict as P

RULES = {"model": "cell", "cell_days": 45, "cell_m": 3, "fly_p": 0.70, "fatigue_days": 2, "modest_usd": 800, "modest_x": 0.5,
         "calm": True, "stream_opener": True, "trial_max_per_day": 3}


def row(day, fmt, series, hour, fly, opener=""):
    return {**P.planned_rows([f"2026-12-{day:02d}:{fmt}:{series}:h{hour}"])[0], "fly": fly, "pending": False, "opener": opener}


H = [row(d, "challenge", s, 18, True) for d, s in ((1, "vs"), (3, "guess"), (5, "top10"), (7, "vs"), (9, "guess"), (11, "sealed"), (13, "vs"))]
H += [row(d, "news", "news", 10, d == 4) for d in range(2, 14)]
H += [row(d, "challenge", f"stream-{d}", 20, d % 2 == 0, "ask" if d % 2 else "react") for d in range(2, 12)]
post = lambda **k: {"date": "2026-12-20", "time": "18:30", "type": "REEL", "caption": "أ", "status": "PENDING", **k}
rec = lambda **k: {"date": "2026-12-20", "time": "18:30", "type": "REEL", "format": "challenge", "series": "vs", **k}
NOW = "2026-12-15T00:00"
run = lambda posts, recs: G.audit(posts, recs, RULES, H, NOW)

assert run([post()], [])[0]["pass"] is False, "no record = fail"
assert run([post()], [rec()])[0]["pass"] is True, "a proven play-along in the evening passes"
assert run([post(caption="ب")], [rec(caption="أ")])[0]["pass"] is False, "another video put in a checked slot = no record"
assert run([post(time="10:00")], [rec(time="10:00", format="news", series="news")])[0]["pass"] is False, "morning news fails"
r = run([post(time="10:00")], [rec(time="10:00", format="news", series="news")])[0]
assert r["fix"], "a failed reel always says what to change"
# the plan changed after the check: the same series lands a day earlier -> the once-passed reel fails on the next audit
two = [post(date="2026-12-19"), post()]
res = run(two, [rec(date="2026-12-19"), rec()])
assert [x["pass"] for x in res] == [True, False], res
# one same-day repeat: only the later one is the repeat
res = run([post(time="18:30"), post(time="20:30")], [rec(time="18:30"), rec(time="20:30")])
assert [x["pass"] for x in res] == [True, False], res
assert run([post(status="PUBLISHED")], []) == [], "published posts are not re-judged"
# the % never claims more than the evidence (7 of 7 -> at most 8/9)
assert G.score(rec(), RULES, H)["fly_probability"] <= 0.89
assert G.score(rec(time="20:30", series="stream-x", opener="ask"), RULES, H)["fly_probability"] < G.score(rec(time="20:30", series="stream-x", opener="react"), RULES, H)["fly_probability"]
# every suggestion made by fill() really passes
for p, s, *_ in G.fill("2026-12-20", "20:30", RULES, H, [rec()]):
    assert s != "vs" and p >= 0.70, s
# trial copies
T = [{"date": "2026-12-10", "source": f"s{i}", "batch": "1", "views": "1500"} for i in range(8)] + [{"date": "2026-12-12", "source": "s1", "batch": "2", "views": "0"}] * 8
t = {"date": "2026-12-20", "source": "new"}
assert G.score_trial(t, RULES, 0, T)["fly_probability"] >= 0.70 and not G.score_trial(t, RULES, 0, T)["over_daily_cap"]
assert G.score_trial(t, RULES, 3, T)["over_daily_cap"]
assert G.score_trial({**t, "source": "s1"}, RULES, 0, T)["fly_probability"] < 0.70, "a source already copied fails"
# 30 Dec 2026: a short name with no reel behind it fails ("top10" is top101126; "pricetag1201" has no row)
K = {"new", "s1", "top101126"}
assert G.score_trial({**t, "source": "top10"}, RULES, 0, T, known=K)["fly_probability"] == 0.0
assert G.score_trial({**t, "source": "pricetag1201"}, RULES, 0, T, known=K)["fly_probability"] == 0.0
assert G.score_trial(t, RULES, 0, T, known=K)["fly_probability"] >= 0.70
assert "top101126" in G.source_names() and "top10" not in G.source_names()
# Metricool's own JSON is read as is; stories, other networks and drafts are left out
raw = {"data": [{"id": 1, "publicationDate": {"dateTime": "2026-12-20T18:30:00"}, "text": "أ\nب", "autoPublish": True,
                 "providers": [{"network": "instagram", "status": "PENDING"}], "instagramData": {"type": "REEL"}},
                {"id": 2, "publicationDate": {"dateTime": "2026-12-20T18:35:00"}, "text": "أ", "providers": [{"network": "tiktok"}], "instagramData": {}}]}
assert [(p["id"], p["caption"]) for p in G.posts_from(raw)] == [(1, "أ")]
print("ok")
