#!/usr/bin/env python3
"""predict.py — "will it fly?" verdict before posting, learned from the account's own history.

Why: on HTR's posted reels (Oct–Nov 2026) the edit-quality score had NO link to views
(corr -0.23, 29% right). What did predict the 3-second hold rate (and with it the views):
  1. the FORMAT — an interactive challenge/game the viewer plays along with flies; product
     showcases and news recaps don't,
  2. FATIGUE — the same series again within 3 days drops hard (guess 25 Oct flew, 27/28 Oct flopped),
  3. a calm, readable 1–3 s (flyers move LESS there: median 0.7 vs 1.1 of the clip's motion).
Walk-forward test (each reel predicted only from reels posted before it): 33/36 = 92%,
6 of 8 flyers caught, 1 false alarm. Small sample — keep calibrating on every new post.

The history CSV is per account (HTR, Otaku Haven, each High Brand client): its rows teach the
format fly-rates for THAT audience. Columns used: date,file,watch_3s_pct[,format,series].
"""
import csv, datetime as dt, os

FORMATS = ["challenge", "opening", "event", "arrival", "product", "news", "educational", "promo", "behind", "other"]
LABELS = {"challenge": "تحدي/لعبة يشارك فيها المشاهد", "opening": "فتح باكات/بوكس حقيقي وردة فعل",
          "event": "فعالية/بطولة من المحل", "arrival": "وصول شحنة/منتج جديد", "product": "عرض منتج (موشن)",
          "news": "أخبار/ملخص", "educational": "تعليمي/نصائح", "promo": "إعلان/عرض", "behind": "كواليس/يوميات",
          "other": "أخرى"}
# What each platform rewards differs (HTR, Oct–Nov 2026): Instagram → interactive challenges;
# TikTok and YouTube Shorts → real footage (pack openings, store events). So every platform keeps
# its own history and the fly-rates are learned per platform, never shared.
FATIGUE_DAYS, FATIGUE_X, CALM_LIMIT, CALM_X, FLY_P = 3, 0.35, 1.6, 0.7, 0.4
SERIES_M = 2
MOTION_M = 2      # v6 pseudo-count for the motion/ad-style blend
TOPIC_X = 0.5     # v8 penalty when the same iconic item was posted by ANOTHER series in the last FATIGUE_DAYS
# v8: iconic items the audience recognises; two reels on the same item within 3 days split the audience.
TOPIC_KW = {"rayquaza": ("rayquaza", "ريكوازا", "ركوازا"), "pikachu": ("pikachu", "بيكاتشو"),
            "charizard": ("charizard", "تشارزرد", "شارزرد"), "magikarp": ("magikarp", "ماجيكارب"),
            "mew": ("mew", "ميو"), "op18": ("op 18", "op18"), "digimon": ("digimon", "ديجيمون"),
            "deltareign": ("deltareign", "delta reign", "دلتا رين"), "romance": ("romance dawn",)}
# v10 (27 Nov 2026): a STORY hook (fake slab, scam, theft, betrayal) — public TCG outliers (platform_refs.csv,
# vidIQ 26 Nov: 3 of 5 recent TCG outliers were fake/scam stories) and the account's own sends: the $660K fake-slab
# news got 14 shares while bare-price news (Magikarp $1.1M, Charizard $990K) got 0.
STORY_KW = ("fake", "scam", "stolen", "fraud", "counterfeit", "betray", "مزيف", "مزوّر", "مزور", "نصب", "احتيال",
            "سرق", "مسروق", "خدع", "تقليد")
EXTREME_P = 0.5   # v6 floor for a hook with an extreme dollar number (rule extreme_usd)  # pseudo-count: how strongly the format rate pulls a series with few posts


def _fatigued(h, history, days=None):
    days = days or FATIGUE_DAYS
    return any(o is not h and o["series"] == h["series"] and 0 < (h["date"] - o["date"]).days <= days for o in history)


def topics_of(text):
    """v8: the iconic items a reel is about, from an explicit 'topic' column or from file name + hook text."""
    import re
    t = " " + re.sub(r"[_./\\-]+", " ", (text or "").lower()) + " "
    return {k for k, kws in TOPIC_KW.items()
            if any(re.search(r"(?<![a-z])" + re.escape(w.strip().replace("-", " ")) + r"(?![a-z])", t) for w in kws)}


# v19 (7 Dec 2026): sealed product (booster box / ETB / UPC) — what a TCG store sells and what followers own.
SEALED_KW = ("box", "بوكس", "sealed", "مقفول", "etb", "upc", "booster display")


def is_sealed(text):
    t = (text or "").lower()
    return any(k in t for k in SEALED_KW)


def _template_repeat(fmt, flag, post_date, past, rules):
    """v20 (8 Dec 2026): the same TEMPLATE (same format AND the same face/sealed flag) was posted within
    `template_repeat_days`. Then the face-led / sealed-news floors are NOT applied: the audience just saw that template.
    HTR IG: the face-led sealed-box news template flew with the 30th UPC (17 Nov 13:06, 1,488) and flopped two days
    later as OP-18 (19 Nov 13:04, 285) — same Hadi character, same "official price -> market price" box hook.
    Instagram: "we try to avoid showing too many posts from the same person in a row" and Reels rank on the chance
    you "reshare a reel, watch a reel all the way through, like it" (about.instagram.com/blog/announcements/
    instagram-ranking-explained) — a near-repeat gets watched less and reshared less. Walk-forward n=74:
    97.3% 21/21 FA2 -> 98.6% 21/21 FA1 (same for 2, 3 and 4 days; 1 day no change)."""
    td = (rules or {}).get("template_repeat_days")
    if not td:
        return False
    return any(h["format"] == fmt and h.get(flag) and 0 < (post_date - h["date"]).days <= td for h in past)


def is_story(text):
    t = (text or "").lower()
    return any(k in t for k in STORY_KW)


def guess_format(path):
    p = path.replace("\\", "/").lower()
    if "/challenges/" in p or any(k in p for k in ("guess", "vs_", "challenge", "quiz", "top10")):
        return "challenge"
    if "/news" in p or "news_" in p:
        return "news"
    if "promo" in p or "offer" in p or "ad_" in p:
        return "promo"
    return "product"


def guess_series(path):
    """v15 (3 Dec 2026): HTR reel files start with "htr_" (reels/htr_race_top5_...), which made every reel's fallback
    series "htr". Skip that prefix, and keep the weekly price-jump report ("top5", "race_top5") apart from the
    hidden-#1 "top10" game: race top5 1 Dec flopped (275) and top10 2 Dec flew (1,444) one day later — they are not
    the same series, so one must not fatigue the other."""
    b = os.path.basename(path).lower()
    if "top5" in b:
        return "top5"
    parts = b.split("_")
    if parts[0] in ("htr", "oh") and len(parts) > 1:
        parts = parts[1:]
    return parts[0]


def is_motion(r):
    """v6 (23 Nov 2026): ad-pipeline motion graphics (files under ads/, or column footage=motion) vs original
    footage. Instagram says it favours original content (Creators 'original content' update, Apr 2024; Mosseri
    on Reels ranking), and on HTR IG every ad-pipeline motion reel posted organically flopped."""
    f = (r.get("footage") or "").strip().lower()
    if f:
        return f == "motion"
    return (r.get("file") or "").replace("\\", "/").lower().startswith("ads/")


def _dur_from_notes(notes):
    """v13 (30 Nov 2026): most rows keep the length only in notes ("dur 52.0s"). Read it so length/completion rules
    (short_max) can be tested walk-forward instead of silently seeing no duration."""
    import re
    m = re.search(r"\bdur (\d+(?:\.\d+)?)s", notes or "")
    return float(m.group(1)) if m else None


SETTLE_H = 48  # a reel under 1,000 is not a flop until it has been READ at 48 h or later


def _unsettled(r):
    """21 Dec 2026: True when the row's last read (last "Metricool pull D Mon YYYY HH:MM UTC" in notes) was taken < 48 h
    after posting. Evening reels often cross 1,000 on day 2 (sort vs 19 Dec: 609 at 29 h -> 1,328 at 52 h); while it sat
    in the CSV as a «flop» the momentum rule cut the vs planned for 23 Dec from 94% to 54%."""
    import re
    m = re.findall(r"Metricool pull (\d{1,2} [A-Z][a-z]{2} \d{4} \d{2}:\d{2}) UTC", r.get("notes") or "")
    if not m or not (r.get("hour") or "").strip():
        return False
    read = dt.datetime.strptime(m[-1], "%d %b %Y %H:%M") + dt.timedelta(hours=3)  # UTC -> Riyadh, like "hour"
    posted = dt.datetime.fromisoformat(r["date"][:10]) + dt.timedelta(hours=int(r["hour"]))
    return (read - posted).total_seconds() / 3600 < SETTLE_H


def planned_rows(specs, before=None):
    """21 Dec 2026: reels already SCHEDULED/planned before the one being checked, as "YYYY-MM-DD:format:series[:face][:sealed]".
    They have no result yet, so they only feed the spacing rules (fatigue, template repeat), never a fly-rate.
    Why: news 19 Dec was scored 75% on 16 Dec, with the week's other face-news missing from the history, and got 782;
    with the plan it scores 3% before posting."""
    out = []
    for sp in specs or []:
        d, fmt, ser, *fl = [x.strip().lower() for x in sp.split(":")]
        hh = next((int(x[1:]) for x in fl if x[:1] == "h" and x[1:].isdigit()), None)  # v26: optional ":h18" posting hour
        fl = [x for x in fl if not (x[:1] == "h" and x[1:].isdigit())]
        bad = set(fl) - {"face", "sealed", ""}
        if fmt not in FORMATS or bad:
            raise ValueError(f"--planned {sp!r}: use YYYY-MM-DD:format:series[:face][:sealed], format one of {FORMATS}")
        out.append({"date": dt.date.fromisoformat(d), "format": fmt, "series": ser, "fly": False, "pending": True,
                    "dur": None, "placement": "", "hour": hh, "motion": False, "topics": set(), "story": False,
                    "sealed": "sealed" in fl, "face": "face" in fl, "hook_usd": None})
    return out


def load_history(csv_path, fly_hold=45.0, fly_views=None, fly_by=None, placement=None):
    """fly = 3-second hold ≥ fly_hold when the platform gives it (Instagram), else views ≥ fly_views.
    fly_by="views": the owner's rule (16 Nov 2026) — a reel under fly_views (1,000) views is rejected,
    whatever its hold rate, so views decide when the row has them.
    placement: keep only rows whose placement starts with it ("ig", "fb"); rows without one are kept."""
    rows = []
    if not csv_path or not os.path.exists(csv_path):
        return rows
    for r in csv.DictReader(open(csv_path, encoding="utf-8")):
        pl = (r.get("placement") or "").strip()
        if placement and pl and not pl.startswith(placement):
            continue
        if fly_by == "views" and fly_views and r.get("views"):
            fly = float(r["views"]) >= fly_views
        elif r.get("watch_3s_pct"):
            fly = float(r["watch_3s_pct"]) >= fly_hold
        elif fly_views and r.get("views"):
            fly = float(r["views"]) >= fly_views
        else:
            continue
        rows.append({"date": dt.date.fromisoformat(r["date"][:10]),
                     "format": (r.get("format") or guess_format(r["file"])).strip(),
                     "series": (r.get("series") or guess_series(r["file"])).strip(), "fly": fly,
                     "pending": not fly and _unsettled(r),
                     "dur": float(r.get("duration") or 0) or _dur_from_notes(r.get("notes")), "placement": pl,
                     "hour": int(r["hour"]) if (r.get("hour") or "").strip() else None,
                     "motion": is_motion(r),
                     "topics": set((r.get("topic") or "").lower().split("|")) - {""} or topics_of((r.get("file") or "") + " " + (r.get("hook") or "")),
                     "story": is_story((r.get("file") or "") + " " + (r.get("hook") or "")),
                     "sealed": is_sealed((r.get("file") or "") + " " + (r.get("hook") or "")),
                     "face": (r.get("face") or "").strip().lower() in ("yes", "1", "true"),
                     "opener": (r.get("opener") or "").strip().lower(),
                     "hook_usd": float(r["hook_usd"]) if (r.get("hook_usd") or "").strip() else None})
    return rows


def best_formats(history):
    g = {}
    for h in history:
        g.setdefault(h["format"], []).append(h["fly"])
    rate = {k: (sum(v) + 1) / (len(v) + 3) for k, v in g.items() if len(v) >= 3}
    return sorted(rate, key=lambda k: -rate[k])


# ---------------------------------------------------------------------------------------------------------------
# v26 (29 Dec 2026): the probability IS the account's own result for the same KIND of reel at the same TIME of day.
# Why: v18's face floor lifted every reel with Hadi's face to one pooled number (~75%), whatever the kind and hour. From
# 16 Dec it gave 70-75% to 12 stream / morning reels: 6 flew, 6 did not. The experiments log could not see it because
# every variant was scored at 0.40 while the makers' gate is 0.70 ("75% -> 57%" counted as "no change").
# Reading: account -> kind -> kind+time of day -> series (play-alongs only), each level pulled toward the one above by
# `cell_m` pseudo-posts, over the last `cell_days` days. Only three spacing/number penalties stay. No floors.
CELL_AR = {"play": "تحدي يلعبه المشاهد", "stream": "مقطع ستريم", "news": "أخبار"}
SLOT_AR = {"am": "قبل ١٢ الظهر", "noon": "من ١٢ الظهر لـ٦ المغرب", "eve": "من ٦ المغرب وبعد"}


def kind_of(fmt, series):
    if fmt == "challenge":
        return "stream" if (series or "").startswith("stream") else "play"
    return fmt


def slot_of(hour):
    return "eve" if hour is None or hour >= 18 else ("noon" if hour >= 12 else "am")


def _n(rows):
    return sum(h["fly"] for h in rows), len(rows)


def predict_cell(fmt, series, post_date, mot_1_3, history, rules, post_hour=None, hook_usd=None, opener=None):
    m, days = rules.get("cell_m", 3), rules.get("cell_days", 45)
    kind, slot = kind_of(fmt, series), slot_of(post_hour)
    known = [h for h in history if h["date"] < post_date and not h.get("pending") and (post_date - h["date"]).days <= days]
    sm = lambda rows, prior: (sum(h["fly"] for h in rows) + m * prior) / (len(rows) + m)
    p = sm(known, rules.get("cell_prior", 0.35))
    same = [h for h in known if kind_of(h["format"], h["series"]) == kind]
    p = sm(same, p)
    cell = [h for h in same if slot_of(h.get("hour")) == slot]
    p = sm(cell, p)
    name = CELL_AR.get(kind, LABELS.get(fmt, fmt))
    k, n = _n(cell)
    why = [f"«{name}» {SLOT_AR[slot]}: طار {k} من {n} بآخر {days} يوم" if n else
           f"«{name}» {SLOT_AR[slot]}: ما نزل منه شي بآخر {days} يوم، فالرقم تقدير من باقي الحساب"]
    tips = []
    if kind == "play":
        ser = [h for h in cell if h["series"] == series]
        p = (min(sm(ser, p), (k + 1) / (n + 2)) if rules.get("cell_cap", True) else sm(ser, p)) if n else p  # never surer than the evidence: 20 of 21 is 91%, not 98%
        if ser:
            why.append(f"سلسلة «{series}» نفسها: طار {_n(ser)[0]} من {len(ser)}")
        fd = rules.get("fatigue_days", 2)
        # `history` also carries planned rows; a same-day reel of the same series counts as a repeat too
        near = [h for h in history if h["series"] == series and 0 <= (post_date - h["date"]).days <= fd
                and not (h["date"] == post_date and h.get("hour") is not None and h["hour"] == post_hour)
                and not (h["date"] == post_date and h.get("hour") is not None and post_hour is not None and h["hour"] > post_hour)]
        if near:
            gap = min((post_date - h["date"]).days for h in near)
            p *= FATIGUE_X
            why.append(f"نفس السلسلة «{series}» " + ("نفس اليوم" if gap == 0 else f"قبل {gap} يوم") + f": لازم بينهم {fd + 1} أيام")
            tips.append(f"أبعد «{series}» {fd + 1} أيام عن اللي قبلها، أو بدّل السلسلة")
        mu = rules.get("modest_usd")
        if mu and hook_usd and hook_usd < mu:
            p *= rules.get("modest_x", 0.5)
            why.append(f"الرقم على الشاشة صغير (${hook_usd:,.0f})")
            tips.append(f"خل أول رقم على الشاشة ${mu:,.0f} أو أكثر")
    if kind == "stream" and opener and rules.get("stream_opener"):
        # v25's ask-opener cap, now read both ways: the opening line's own record, once it has 3 settled reels
        grp = [h for h in cell if h.get("opener") == opener.lower()]
        if len(grp) >= 3:
            gk, gn = _n(grp)
            p = min(sm(grp, p), (gk + 1) / (gn + 2))
            why.append(("يبدأ بسؤال للمشاهد" if opener.lower() == "ask" else "يبدأ بردة فعل أو جملة حقيقية") + f": طار {gk} من {gn}")
        if opener.lower() == "ask":
            tips.append("ابدأ بردة الفعل أو الجملة الحقيقية، وخل السؤال بعد الثانية ٣")
    if rules.get("calm") and mot_1_3 is not None and mot_1_3 > CALM_LIMIT:
        p *= CALM_X
        why.append("الثانية ١ إلى ٣ فيها حركة زايدة")
        tips.append("ثبّت اللقطة من ١ إلى ٣ ثواني")
    gate = rules.get("fly_p", 0.70)
    return {"fly_probability": round(p, 2), "verdict": "بيفلير" if round(p, 2) >= gate else "ما بيفلير", "format": fmt, "series": series,
            "kind": kind, "slot": slot, "history_n": len(known), "why": why, "to_make_it_fly": tips,
            "note": "تقدير من نتايج هالحساب لنفس النوع ونفس الوقت، مو ضمان"}


def predict(fmt, series, post_date, mot_1_3, history, fly_hold=45.0, rules=None, dur=None, post_hour=None,
            motion=None, hook_usd=None, topics=None, story=None, face=None, sealed=None, opener=None):
    rules = rules or {"fatigue": True, "calm": True}
    if rules.get("model") == "cell":  # v26: HTR Instagram. Other profiles keep the rules below.
        return predict_cell(fmt, series, post_date, mot_1_3, history, rules, post_hour, hook_usd, opener)
    past = [h for h in history if h["date"] < post_date]
    done = [h for h in past if not h.get("pending")]  # results known; `past` also holds pending/planned reels (spacing only)
    same = [h for h in done if h["format"] == fmt]
    # v4 (17 Nov 2026): learn the format and SERIES rates only from "fresh" posts (not fatigued). Fatigued
    # repeats (same series ≤ FATIGUE_DAYS after the last one) flopped for a known reason and were dragging the
    # format rate down, so a fresh, proven series (guess: 3/3 fresh posts flew) could never reach 70%.
    # v11 (28 Nov 2026): fatigue window is a profile rule ("fatigue_days", default FATIGUE_DAYS = 3). HTR IG uses 2:
    # the vs split 27 Nov 18:32 (same 3 rounds + Rayquaza as vs 24 Nov, 3 days later) flew 1,484; every fatigued
    # flop on record came 1–2 days after (guess 26 Oct 205, guess 28 Oct 216). Walk-forward n=64: 93.8% 13/15 FA2
    # -> 95.3% 14/15 FA2. Rejected the same run: original-footage evening challenge ignores fatigue (92.2%, FA 4).
    fd = rules.get("fatigue_days") or FATIGUE_DAYS
    fresh = [h for h in same if not _fatigued(h, past, fd)] if rules.get("fatigue") else same
    kf, nf = sum(h["fly"] for h in fresh), len(fresh)
    p = (kf + 1) / (nf + 3)
    why = [f"نوع الفكرة «{LABELS.get(fmt, fmt)}»: طار {kf} من {nf} (بدون الحلقات المكررة ورا بعض) في هالحساب"
           if fresh else f"نوع الفكرة «{LABELS.get(fmt, fmt)}» جديد على هالحساب: ما فيه تاريخ نقيس عليه"]
    ser = [h for h in fresh if h["series"] == series]
    if ser:
        ks, ns = sum(h["fly"] for h in ser), len(ser)
        p = (ks + SERIES_M * p) / (ns + SERIES_M)
        why.append(f"سلسلة «{series}» نفسها: طارت {ks} من {ns} لما نزلت بعد راحة كافية")
    nsp = rules.get("new_series_prior")
    if nsp and fmt == "challenge" and not motion and not any(h["series"] == series for h in past):
        # v7 (24 Nov 2026): platform prior for a BRAND-NEW play-along series. The account's own history can't
        # judge a series it has never posted (first VS 23 Oct flew at 1,060 but got 33%). Public TCG outliers
        # (platform_refs.csv, vidIQ) are novel, real-footage, play-along hooks; Instagram ranks on watch time,
        # sends and likes per reach and pushes unconnected reach for fresh original content. Applied BEFORE the
        # hour/fatigue/calm penalties, so a new series posted off-hours is still held back.
        p = max(p, nsp)
        why.append(f"سلسلة تحدي جديدة بتصوير أصلي: الحساب ما عنده تاريخ لها، فنستخدم مرجع المنصة (ريلز TCG طايرة بحسابات ثانية) كحد أدنى {nsp:.0%}")
    if rules.get("motion_learn") and motion:
        # v6: blend with the account's own fly-rate of motion/ad-style reels (learned from past rows only).
        mo = [h for h in done if h.get("motion")]
        km, nm = sum(h["fly"] for h in mo), len(mo)
        p = (km + MOTION_M * p) / (nm + MOTION_M)
        why.append(f"فيديو موشن/إعلاني مو تصوير أصلي: في هالحساب طار {km} من {nm} — انستقرام يقدّم المحتوى الأصلي")
    big = rules.get("extreme_usd")
    extreme = bool(big and hook_usd and hook_usd >= big)
    mega = rules.get("extreme_mega")
    # v14 (2 Dec 2026): HTR IG mega raised $2M -> $3M (Torchic $2.7M bare price 469 views; Pikachu $5M flew).
    if extreme and mega and hook_usd < mega and not story:
        # v10 (27 Nov 2026): below `mega` a big number alone is not enough — it needs a story hook. Instagram ranks
        # Reels on sends and likes per reach; a bare price gets watched (Charizard $990K hold 51.8%) but not sent.
        extreme = False
        why.append(f"رقم كبير (${hook_usd:,.0f}) بس بدون قصة (مزيف/نصب/سرقة): أخبار السعر لحالها تنشاف وما تنرسل — حوّلها لقصة أو رقم ${mega:,.0f}+")
    if extreme:
        why.append(f"رقم صادم على أول فريم (${hook_usd:,.0f}): أخبار الكروت بنص مليون دولار وفوق تطير حتى قبل وقت المساء")
        # v9 (26 Nov 2026): HTR IG threshold 1M -> 500K: the $660K fake-slab Rayquaza news (24 Nov 13:04) flew 1,185.
    recent = [h for h in past if h["series"] == series and 0 <= (post_date - h["date"]).days <= fd] \
        if rules.get("fatigue") else []
    if recent:
        p *= FATIGUE_X
        why.append(f"نفس السلسلة «{series}» نزلت قبل {min((post_date - h['date']).days for h in recent)} يوم: الجمهور يتشبع، أبعدها {fd + 1} أيام")
    sd, sx = rules.get("fatigue_soft_days"), rules.get("fatigue_soft_x")
    soft = [h for h in past if h["series"] == series and fd < (post_date - h["date"]).days <= sd] \
        if (rules.get("fatigue") and sd and sx and not recent) else []
    if soft:
        # v12 (29 Nov 2026): fatigue fades instead of switching off. Same series 1–2 days apart: x0.35 (guess 26/28 Oct
        # flopped); 3 days apart: a half penalty. At 3 days one repeat flew (vs split 27 Nov, 1,484 → 1,837) and one did
        # not (stream last-pack guess 28 Nov, 562). Instagram's ranking spreads a viewer's feed across creators and
        # topics, so a near-repeat gets a smaller first test pool — the penalty shrinks as the gap grows.
        p *= sx
        why.append(f"نفس السلسلة «{series}» نزلت قبل {min((post_date - h['date']).days for h in soft)} أيام: تشبّع خفيف، الأفضل {sd + 1} أيام")
        recent = soft
    # v9 (26 Nov 2026): topic_fatigue is OFF in the HTR IG profile — the Rayquaza gold-vs-SIR it penalised flew
    # (1,279 at 48 h); walk-forward 90.0% 9/12 -> 91.7% 10/12 without it. Kept here for re-testing.
    tx = rules.get("topic_fatigue")
    if tx and topics:
        # v8 (25 Nov 2026): same iconic item from ANOTHER series in the last FATIGUE_DAYS (the same series is
        # already covered by fatigue). HTR IG: Rayquaza gold-vs-SIR 24 Nov 21:30 (hold 56%, 310 views) came 8 h
        # after the $660K Rayquaza news; OP-18 dead boxes 22 Nov (387) came 3 d after the OP-18 news. Instagram
        # caps how often one account's near-duplicate topic is shown to the same people.
        # same-day rows count only when posted at an earlier hour (the morning news before an evening reel)
        before = past + [h for h in history if h["date"] == post_date and post_hour is not None
                         and h.get("hour") is not None and h["hour"] < post_hour]
        dup = [h for h in before if h["series"] != series and 0 <= (post_date - h["date"]).days <= FATIGUE_DAYS
               and topics & h.get("topics", set())]
        if dup:
            p *= tx
            why.append(f"نفس الموضوع ({', '.join(sorted(topics & dup[-1]['topics']))}) نزل بفيديو ثاني قبل {min((post_date - h['date']).days for h in dup)} يوم: الجمهور شافه، غيّر الكرت/الموضوع أو أبعده {FATIGUE_DAYS + 1} أيام")
    short = rules.get("short_max")
    if short and dur:
        if dur <= short:
            p *= 1.3
        else:
            p *= 0.8
            why.append(f"الطول {dur:.0f} ث: على هالمنصة الفيديوهات اللي {short} ث أو أقل تجيب مشاهدات أكثر")
    # Posting hour (Riyadh). HTR Instagram 20 Oct–15 Nov 2026: reels posted 18:00–00:00 flew 7 of 17,
    # reels posted before 17:00 flew 1 of ~25 (the showroom audience is online in the evening).
    late = rules.get("evening_from")
    if late and post_hour is not None and post_hour < late:
        # v21 (10 Dec 2026): the reason line now counts the evidence from past rows (it was a fixed "1 of 25 / 7 of 17"
        # written on 15 Nov), so the owner sees how many reels the hour cap rests on.
        ear = [h for h in done if h.get("hour") is not None and h["hour"] < late]
        eve = [h for h in done if h.get("hour") is not None and h["hour"] >= late]
        ke, ne = sum(h["fly"] for h in ear), len(ear)
        hx = rules.get("hour_x", 0.35)
        if rules.get("hour_learn") and ne and eve:
            hx = min(1.0, max(0.2, ((ke + 1) / (ne + 2)) / ((sum(h["fly"] for h in eve) + 1) / (len(eve) + 2))))
        fm = rules.get("hour_fmt_min")
        if fm:
            ef = [h for h in ear if h["format"] == fmt]
            if len(ef) < fm:
                hx = max(hx, rules.get("hour_x_untested", 0.6))
        p *= hx
        why.append(f"وقت النشر {post_hour}:00 — في هالحساب الريلز اللي نزلت قبل {late}:00 طار منها {ke} من {ne}، واللي نزلت من {late}:00 وبعد طار {sum(h['fly'] for h in eve)} من {len(eve)}")
    calm_hit = rules.get("calm") and mot_1_3 is not None and mot_1_3 > CALM_LIMIT
    if calm_hit:
        p *= CALM_X
        why.append("الثانية 1–3 فيها حركة زايدة (%.1f× من معدل الفيديو)، والفيديوهات اللي طارت كانت أهدى وأوضح هنا" % mot_1_3)
    erp = rules.get("edu_real_prior")
    if erp and fmt == "educational" and not motion and not recent and post_hour is not None and late and post_hour >= late:
        # v7 (24 Nov 2026): a real-footage explainer posted in the evening, not a repeat. Instagram ranks on saves
        # and watch time, which explainers earn; on HTR IG the real-footage pack-rarities explainer flew (1,452)
        # while every motion explainer (OP-18 dead boxes 364) did not. Fatigued repeats get no floor.
        p = max(p, erp)
        why.append(f"شرح بتصوير حقيقي بوقت المساء: انستقرام يكافئ الحفظ ووقت المشاهدة، فحده الأدنى {erp:.0%}")
    mu = rules.get("modest_usd")
    if mu and fmt == "challenge" and hook_usd and hook_usd < mu:
        # v16 (4 Dec 2026): a play-along whose on-screen hook number is small (< modest_usd) is halved. HTR IG: the
        # race top5 «+$677 in one week» (1 Dec 18:33, hold 58.7%) got 290 views and 8 likes while «+$950» with Hadi's
        # face (26 Nov) flew 1,352; the owner's own pattern list says modest numbers ($200–$1,200) lose. Instagram
        # ranks Reels on likes and sends per reach — a small number gives no reason to react or forward it.
        # Walk-forward n=72: 94.4% 18/19 FA3 -> 95.8% 18/19 FA2 (any limit 678–950 gives the same; 1,000+ loses +$950).
        p *= rules.get("modest_x", 0.5)
        why.append(f"الرقم على الشاشة صغير (${hook_usd:,.0f}): التحديات برقم تحت ${mu:,.0f} ما تجيب لايكات ولا إرسال — كبّر الرقم أو حط وجه هادي/قصة")
    md = rules.get("momentum_days")
    if md:
        # v17 (5 Dec 2026): account momentum (platform signal). Instagram ranks a reel for each viewer partly on
        # "your history of interacting with the person who posted" (about.instagram.com/blog/announcements/
        # instagram-ranking-explained). When the account's last play-alongs (same format, last `md` days, >= 2 posts)
        # mostly flopped, the followers in the first test pool have just skipped it, so the next one starts cold.
        # HTR IG: elevator 31 Oct (after fight 30 Oct + 2 guess flops) 614 views. Walk-forward n=73:
        # 95.9% 19/20 FA2 -> 97.3% 19/20 FA1; same result for days 3-4, rate < 0.4-0.6, x 0.6-0.7 (min 2 posts).
        rec = [h for h in done if h["format"] == fmt and 0 < (post_date - h["date"]).days <= md]
        if len(rec) >= 2 and sum(h["fly"] for h in rec) / len(rec) < rules.get("momentum_rate", 0.5):
            p *= rules.get("momentum_x", 0.65)
            why.append(f"آخر {len(rec)} {LABELS.get(fmt, fmt)} بآخر {md} أيام طار منها {sum(h['fly'] for h in rec)} بس: المتابعين تجاهلوا الحساب مؤخراً فالريل يبدأ بارد — انشر أقوى حلقة مجرّبة أو استنى")
    fmh = rules.get("floor_min_hour")
    am_block = bool(fmh) and post_hour is not None and post_hour < fmh
    ff = rules.get("face_floor")
    if ff and face and not (am_block and rules.get("floor_block_face", True)):
        # v18 (6 Dec 2026): a real person (Hadi's face/character/genuine reaction) on screen in the first 3 s.
        # Instagram says it favours original content over reposts/aggregated clips (creators.instagram.com/recommendations-and-originality, "original
        # content" update Apr 2024) and ranks on watch time + sends per reach; the public TCG outliers we log
        # (platform_refs.csv: split-screen reaction 828K, talking head + listing 276K, genuine scream 825K) are
        # face-led. HTR IG: 5 of 6 face-led reels flew, incl. the 30th UPC news at 13:06 (1,488) that every
        # account-history rule missed. Learned walk-forward: past face rows' rate once there are >= 3, else the
        # platform prior. Applied after the hour penalty (UPC flew at 13:00). Walk-forward n=73:
        # 97.3% 19/20 FA1 -> 97.3% 20/20 FA2 (new FA: OP-18 news 19 Nov, same template, 285).
        fr = [h for h in done if h.get("face")]
        if rules.get("face_by_family"):
            fam = [h for h in fr if h["series"].split("-")[0] == series.split("-")[0]]
            if len(fam) >= 3:
                fr = fam
        fp = (sum(h["fly"] for h in fr) + 1) / (len(fr) + 2) if len(fr) >= 3 else ff
        if fp > p and not _template_repeat(fmt, "face", post_date, past, rules):
            p = fp
            why.append(f"وجه هادي/ردة فعل حقيقية بأول ٣ ثواني: انستقرام يقدّم المحتوى الأصلي، والريلز بوجه في هالحساب طار منها {sum(h['fly'] for h in fr)} من {len(fr)} — حدها الأدنى {fp:.0%}")
            if post_hour is not None and post_hour < 12:
                # v22 (16 Dec 2026): evidence line only (no number changes). The face floor lifts a 10:00 news reel to
                # the face-reel rate, but every face reel on record was posted at 13:00 or later, and no reel posted
                # before 12:00 has ever flown. The maker and the owner must see that this % rests on other hours.
                fm_ = [h for h in fr if h.get("hour") is not None and h["hour"] < 12]
                am = [h for h in done if h.get("hour") is not None and h["hour"] < 12]
                why.append(f"تنبيه: نسبة الوجه هذي جاية من ريلز نزلت الظهر والمساء — ريلز الوجه قبل ١٢ الظهر: {len(fm_)} (طار {sum(h['fly'] for h in fm_)})، وكل ريلز قبل ١٢ الظهر: طار {sum(h['fly'] for h in am)} من {len(am)}. الرقم هنا تقدير بدون دليل لهالوقت")
    sf = rules.get("sealed_news_floor")
    if sf and fmt == "news" and sealed and not am_block:
        # v19 (7 Dec 2026): news about a SEALED box (booster box / ETB / UPC). HTR IG: 30th UPC 180->300 (17 Nov
        # 13:06, 1,488) and the $1,171,200 sealed-box auction record (6 Dec 13:07, 1,430 at 33 h, 5 sends, 3 saves)
        # both flew at 13:00, while card-price news at the same hour flopped ($990K Charizard 306, $2.7M Torchic 475).
        # Instagram ranks Reels on sends and saves per reach (about.instagram.com/blog/announcements/
        # instagram-ranking-explained; creators.instagram.com/grow/reels-tips): a box price is something a
        # follower owns or is about to buy, so it gets kept and forwarded. Learned walk-forward: past sealed-news
        # rate once >= 3 rows, else the floor. n=74: 95.9% 20/21 FA2 -> 97.3% 21/21 FA2 (any floor 0.40-0.50).
        sr = [h for h in done if h["format"] == "news" and h.get("sealed")]
        sp = (sum(h["fly"] for h in sr) + 1) / (len(sr) + 2) if len(sr) >= 3 else sf
        if sp > p and not _template_repeat(fmt, "sealed", post_date, past, rules):
            p = sp
            why.append(f"خبر عن بوكس مقفول: الأخبار عن البوكسات في هالحساب طار منها {sum(h['fly'] for h in sr)} من {len(sr)} حتى الساعة 1 الظهر — الناس تحفظها وترسلها لأنها شي يملكونه أو بيشترونه (حدها الأدنى {sp:.0%})")
    if rules.get("ask_opener_cap") and series.startswith("stream") and (opener or "").lower() == "ask":
        # v25 (27 Dec 2026): a stream reel (20:30) whose first line ASKS THE VIEWER to answer/guess/rate
        # («فيه هِت ولا لا؟», «خرافة ولا حقيقة؟», «الهِت طلع بأي باك؟», «تذكر أول كرت…؟», «كم تعطي…من ١٠؟») is capped at the
        # learned rate of past ask-opener stream reels (Laplace, once >= 3 known rows), AFTER the face floor. Reaction
        # openers (his real line: «رسمياً… تالت مرة يطلع!», «البرامو مو زي الراير!», «جالك زارد… كله ex») flew 4 of 5;
        # ask openers 1 of 5 (last-pack 28 Nov only). Instagram ranks Reels on watch time and sends per reach
        # (about.instagram.com/blog/announcements/instagram-ranking-explained; creators.instagram.com/grow/reels-tips):
        # a question before the viewer has seen a reason to care loses the first seconds. Walk-forward n=109:
        # 92.7% 38/40 FA6 -> 93.6% 38/40 FA5 (rate10 22 Dec fixed; the cap starts only once 3 ask rows are known).
        ar = [h for h in done if h["series"].startswith("stream") and h.get("opener") == "ask"]
        if len(ar) >= 3:
            ap_ = (sum(h["fly"] for h in ar) + 1) / (len(ar) + 2)
            if ap_ < p:
                p = ap_
                why.append(f"ريل ستريم يبدأ بسؤال للمشاهد: ريلز الستريم اللي تبدأ بسؤال طار منها {sum(h['fly'] for h in ar)} من {len(ar)}، واللي تبدأ بردة فعل/جملته الحقيقية أكثر — ابدأ بجملته أو ردة فعله وخلّ السؤال بعد الثانية ٣ (سقفها {ap_:.0%})")
    if extreme and not am_block:
        p = max(p, EXTREME_P)  # applied last: the hour/fatigue penalties do not hold a million-dollar hook back
    verdict = "بيفلير" if p >= rules.get("fly_p", FLY_P) else "ما بيفلير"
    tips = []
    top = [f for f in best_formats(done) if f != fmt][:2]
    if verdict == "ما بيفلير" and top:
        tips.append("على هالمنصة الأنواع اللي تطير أكثر: " + " ثم ".join(f"«{LABELS.get(f, f)}»" for f in top))
    if recent:
        tips.append("أجّل هالحلقة أو غيّر السلسلة")
    if short and dur and dur > short:
        tips.append(f"قصّره لـ{short} ث أو أقل")
    if late and post_hour is not None and post_hour < late:
        tips.append(f"انشره بين {late}:00 و 21:00")
    if calm_hit:
        tips.append("ثبّت اللقطة من 1 إلى 3 ثواني عشان المشاهد يقرأ السؤال أو الرقم")
    if fmt == "challenge":
        # Owner rule (16 Nov 2026): a challenge must make people engage — either the answer goes in the
        # comments (pinned comment / reply), or the video ends WITHOUT the answer and asks to share and comment.
        tips.append("تحدي: لا تعطي الجواب في الفيديو — يا تحطه في التعليقات (تعليق مثبّت/رد)، يا تنهي بدون جواب وتطلب «اكتب جوابك وأرسله لخويك»")
    return {"fly_probability": round(p, 2), "verdict": verdict, "format": fmt, "series": series,
            "history_n": len(done), "why": why, "to_make_it_fly": tips,
            "note": "تقدير من تاريخ هالحساب على هالمنصة نفسها، مو ضمان"}


def walk_forward(history, rules=None):
    """Honest test: each post predicted only from posts before it. Returns (accuracy, caught, flyers, false_alarms, n)."""
    ok = caught = fa = 0
    hs = sorted(history, key=lambda h: h["date"])
    for i, h in enumerate(hs):
        if h.get("pending"):  # 21 Dec 2026: read < 48 h after posting and under 1,000 — not a result yet, so not scored
            continue
        # v5 (18 Nov 2026): the posting hour (Riyadh, column "hour") is now part of the honest test, so the
        # evening rule is checked on history like the other rules (HTR IG: 87.8% → 89.8%, no flyer lost).
        r = predict(h["format"], h["series"], h["date"], None, hs[:i], rules=rules, dur=h.get("dur"), post_hour=h.get("hour"),
                    motion=h.get("motion"), hook_usd=h.get("hook_usd"), topics=h.get("topics"), story=h.get("story"),
                    face=h.get("face"), sealed=h.get("sealed"), opener=h.get("opener"))
        pf = r["verdict"] == "بيفلير"
        ok += pf == h["fly"]; caught += pf and h["fly"]; fa += pf and not h["fly"]
    n = sum(not h.get("pending") for h in hs)
    return ok / max(1, n), caught, sum(h["fly"] for h in hs), fa, n


if __name__ == "__main__":
    import argparse, json
    ap = argparse.ArgumentParser(description="walk-forward accuracy of a platform profile's history")
    ap.add_argument("profile")
    A = ap.parse_args()
    P = json.load(open(A.profile, encoding="utf-8"))
    hp = P["history"] if os.path.isabs(P["history"]) else os.path.join(os.path.dirname(os.path.abspath(A.profile)), P["history"])
    H = load_history(hp, P.get("fly_hold_pct", 45), P.get("fly_views"), P.get("fly_by"))
    if P.get("brand", "").upper() == "HTR":
        import csv as _c
        bad = [r for r in _c.DictReader(open(hp, encoding="utf-8")) if r.get("format") == "oh_reel" or ("/oh/" in (r.get("file") or "") or (r.get("file") or "").startswith("oh/")) or (r.get("notes") or "").startswith("OH")]
        if bad:
            print(f"WARNING: {len(bad)} Otaku Haven rows inside {os.path.basename(hp)} — move them to calibration_otaku.csv (they inflate HTR accuracy)")
    acc, c, f, fa, n = walk_forward(H, P.get("rules"))
    gate = P.get("rules", {}).get("fly_p", FLY_P)
    print(f"{P['platform']}: {n} posts · pass mark {gate:.0%} · accuracy {acc:.0%} · flyers caught {c}/{f} · false alarms {fa} · "
          f"of the reels it passed {c / max(1, c + fa):.0%} flew · best formats {best_formats([h for h in H if not h['pending']])[:3]}")
    if any(h["pending"] for h in H):
        print("pending (read before 48 h, not scored): " + " · ".join(f"{h['date']} {h['series']}" for h in H if h["pending"]))
