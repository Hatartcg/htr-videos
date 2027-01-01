
## 2026-11-23 — reel-coach (v6)
Data fix first: 28 Otaku Haven rows had been added again to calibration.csv (commit 9d1f9bdc); removed (all but one were
already in calibration_otaku.csv; that one moved). predict.py now prints a WARNING when OH rows appear in an HTR history.
Added 4 HTR reels of 22 Nov (song v1 122, song v2 151, Mew $4,000 news 232, OP-18 dead-boxes explainer 268) and 1 OH (AoT hoodie 73).

Walk-forward HTR IG, n=56 (honest, HTR only):
| variant | accuracy | flyers caught | false alarms |
|---|---|---|---|
| baseline v5 | 87.5% | 5/9 | 3 |
| A motion_learn (ad-pipeline motion vs original footage, blended with own motion fly-rate, M=2) | 89.3% | 5/9 | 2 | KEEP
| B extreme_usd ≥ $1,000,000 on frame 1 → floor 0.50 | 87.5% | 6/9 | 4 | KEEP (flyer +1, FA +1 allowed)
| B2 extreme_usd ≥ $4,000 | 85.7% | 6/9 | 5 | rejected
| A+B (shipped) | 89.3% | 6/9 | 3 |
Otaku IG n=34: 100% / 0 of 0 flyers / FA 0 before and after (no flyers yet — accuracy there means nothing).
Still missed: vs 23 Oct (first VS ever), pack_rarities_explainer 29 Oct (educational, real footage?), 30th UPC news 17 Nov (+$300 only — not extreme).
B caught Pikachu $5M (8 Nov) and raised Magikarp $1.1M (893 views, 15 Nov) as a false alarm.
Platform prior: platform_refs.csv (8 vidIQ IG outliers, Sep–Nov 2026): 8/8 real footage (hands/face), 6/8 show a dollar figure in the first 3 s.
Not tried yet / next: share trigger in caption (mixed on HTR: Pikachu yes-flew, Magikarp yes-flopped, Romance Dawn no-flew);
'real person on screen' feature for news (30th UPC had Hadi's character); completion = avg watch / length once a duration column is filled.

## 2026-11-24 — reel-coach (v7)
Data fix first: 8 Otaku Haven rows had been added AGAIN to calibration.csv (commit 2311401, "Metricool pull 24 Nov"); all 8
were already in calibration_otaku.csv → removed. The predict.py warning missed them (files start with "oh/", not "/oh/") — fixed.
No new HTR IG reel ≥24 h (nothing posted 23 Nov; the 23 Nov reels are still "PENDING owner approval"). 48h updates: OP-18
dead boxes 364 (shares 15 = 5.7% of reach, account best, but 3-s rate 40%), Mew $4,000 news 270, song v2 157. OH: Ichigo sword 120 (3-s 59.6%).

Walk-forward HTR IG, n=56:
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v6 | 89.3% | 6/9 | 3 | |
| fly_p 0.35 / 0.45 | 89.3% | 6/9 | 3 | no change |
| momentum (a flyer in last 7 d ×1.25) | 89.3% | 6/9 | 3 | no change |
| cold account (no flyer in 14 d ×0.7) | 89.3% | 6/9 | 3 | no change |
| hold≥50% format blend | 85.7% | 6/9 | 5 | rejected |
| hold≥50% series blend | 89.3% | 5/9 | 2 | rejected (loses Pikachu $5M) |
| sends/reach of past series (platform signal) ×1.2/×0.85 | 89.3% | 6/9 | 3 | no change (only 19 rows have shares) |
| new format, real footage → floor .5 | 78.6% | 7/9 | 10 | rejected |
| A new_series_prior .45 (brand-new play-along series, real footage, BEFORE hour/fatigue penalties) | 91.1% | 7/9 | 3 | KEEP (catches first VS 23 Oct) |
| B edu_real_prior .45 (real-footage explainer, evening, not a repeat) | 91.1% | 7/9 | 3 | KEEP (catches pack-rarities explainer 29 Oct) |
| B without the fatigue guard | 89.3% | 7/9 | 4 | (collector_types_tip FA) — guard kept |
| A+B shipped | 92.9% | 8/9 | 3 | |
Otaku IG n=35: 100% / 0 of 0 flyers / FA 0 (no flyers yet — accuracy means nothing). Meta ads n=5: 60%, 0/2.
Still missed: 30th UPC news 17 Nov 13:06 (+$300 only). Still false alarms: elevator 31 Oct, market 4 Nov, Magikarp $1.1M 15 Nov (902 — near miss).
Caution: A and B each rest on ONE flyer; recheck them every run. Next: share trigger column from captions; duration column for completion.

## 2026-11-25 — reel-coach (v8)
New HTR IG rows (Metricool pull 25 Nov 19:20 UTC): news_ep32 $660K fake-slab Rayquaza 24 Nov 13:04 → 648 (3-s 55.7%, tool 2% right);
Digimon pre-order v2 24 Nov 18:31 → 155 (3-s 29.5%; labeled promo — 6 s question + ad-style showcase; tool had said 83% as guess → wrong);
Rayquaza gold vs SIR 24 Nov 21:32 → 310 at 25 h (3-s 56.3%, tool 72% → wrong so far). Updates: OP-18 dead boxes 387, Mew 281, song v2 161.
OH: Tokyo Ghoul hoodie 127 (3-s 49.5%).

Walk-forward HTR IG, n=59 (each reel predicted only from reels before it):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v7 (with the 3 new rows) | 91.5% | 8/9 | 4 | |
| account momentum: median views of last 5 reels < 250 → ×0.5 | 88.1% | 6/9 | 4 | rejected |
| account momentum < 300 / 400 / 500 (×0.5 or ×0.35) | 81–83% | 1–2/9 | 2–3 | rejected — HTR flyers come straight out of slumps |
| A topic_fatigue ×0.5: same iconic item (Rayquaza, OP-18, Pikachu…) from ANOTHER series in the last 3 d (same-day only if earlier hour) | 93.2% | 8/9 | 3 | KEEP |
Topic window 1 d / 2 d / 3 d gave the same numbers; 3 d kept (= FATIGUE_DAYS). It fires on 2 rows, both flopped
(Rayquaza vs 8 h after the Rayquaza news; OP-18 dead boxes 3 d after the OP-18 news). Rests on 2 cases — recheck every run.
Platform basis: Instagram says it avoids showing people too many similar posts in a row / from one account (feed diversity),
and ranks Reels on watch time, likes and sends per reach — a second reel on the same card in one evening competes with itself.
Otaku IG n=36: 100% / 0 of 0 flyers / FA 0. Meta ads n=5: 60%, 0/2 (no new ad data — not reachable read-only this run).
Still missed: 30th UPC news 17 Nov 13:06. Still false alarms: elevator 31 Oct, market 4 Nov, Magikarp $1.1M 15 Nov (893).
reel_score.py: new --topic flag (default: guessed from the file name).
Sources checked by WebSearch 25 Nov: https://about.instagram.com/blog/announcements/instagram-ranking-explained (ranking signals; feed avoids too many posts from one account in a row),
https://about.instagram.com/blog/announcements/shedding-more-light-on-how-instagram-works , https://creators.instagram.com/blog/tips-for-improving-your-reach .
(The creators.instagram.com/blog/instagram-algorithm-reels-ranking link in commit c5ca52ca was not verified — use the links above.)

## 2026-11-26 — reel-coach (v9)
Data (Metricool pull 26 Nov 19:25 UTC): removed 4 DUPLICATE rows added 26 Nov 04:10 (news_ep27/28/29/30 = ig/rayquaza_news,
ig/magikarp_news, ig/30th_upc_news, ig/op18_news) — they counted the 30th UPC flyer twice; 7d numbers merged into the originals.
LATE FLYERS: Rayquaza gold vs SIR 24 Nov 21:32 went 310 (25 h) → 1,279 (48 h); news_ep32 $660K fake slab 24 Nov 13:04 went
648 (33 h) → 1,185 (shares 14). Both were called «ما طار» at 24 h — a 24 h verdict is prelim only, re-check at 48 h before judging.
New: guess 25 Nov 21:21 (Kai'Sa / Umbreon / Exodia) → 1,142 at ~22 h (3-s 56.0%), tool 83% → right.
OH: Luffy Watermelon Oda card 25 Nov 19:06 → 122 (3-s 55.5%).

Walk-forward HTR IG, n=60 (each reel predicted only from reels before it):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v8 (deduped data) | 90.0% | 9/12 | 3 | |
| A remove topic_fatigue (alone) | 91.7% | 10/12 | 3 | KEEP — the only case it rescued now flew |
| B extreme_usd 1M → 500K (alone) | 91.7% | 10/12 | 3 | KEEP (rests on 1 case: $660K) |
| A + B | 93.3% | 11/12 | 3 | SHIPPED (v9) |
| B' extreme 600K + A | 93.3% | 11/12 | 3 | same; 500K kept (round, below $660K) |
| C platform signal: send trigger «أرسله» in caption (5–26 Nov, 18 reels, counted by hand) | — | — | — | REJECTED: with trigger 2/6 flew (33%), without 5/12 (42%) — no lift; not coded |
Still missed: 30th UPC news 17 Nov 13:06 ($300). Still false alarms: elevator 31 Oct, market 4 Nov, Magikarp $1.1M (905, 95 short).
Otaku IG n=37: 100% / 0 of 0 flyers / FA 0. Meta ads n=5: 60%, 0/2 (not reachable read-only this run — skipped).
Platform refs (vidIQ, 4 new rows): 3 of 5 TCG outliers in the last 30 days are fake/tampered-slab or scam STORIES (real hands/face,
253K–828K views, 22–824× median) — same angle as news_ep32. Next candidate: a 'story' hook flag (scam/fake/betrayal) for news.

## 2026-11-27 — reel-coach (v10)
New HTR IG rows (Metricool pull 27 Nov 19:20 UTC): news_ep33 $990K Charizard PSA 10, 26 Nov 13:08 → 239 at ~33 h (3-s 51.8%, reach 196,
0 likes/shares/saves; tool v9 50% → false alarm, PRELIM — re-check at 48 h, two reels flew late last week);
top5 kinetic +$950 (Hadi face cam split screen) 26 Nov 18:31 → 1,208 (3-s 71.9% = account best; tool 72% right);
top10 Ascended Heroes 26 Nov 21:11 → 1,437 (3-s 62.3%, avg 17.6 s; tool 72% right). Same series twice in one evening — both flew.
Updates: guess 25 Nov 1,606 · Rayquaza vs 1,306 · news_ep32 1,202 (stalled) · OP-18 412 · Mew 290 · Digimon v2 179 · song v2 165.
OH: anime quote posters 26 Nov 19:08 → 122 (3-s 43.0%); Luffy Oda card 131.

Walk-forward HTR IG, n=63 (each reel predicted only from reels before it):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v9 (with the 3 new rows) | 92.1% | 13/14 | 4 | FA: elevator, market, Magikarp $1.1M, Charizard $990K |
| A extreme floor needs a STORY hook (fake/scam/theft) unless ≥ $2M | 95.2% | 13/14 | 2 | KEEP — shipped v10 |
| A2 story gate with no $2M bypass | 93.7% | 12/14 | 2 | rejected (loses Pikachu $5M) |
| A3 extreme_usd $2M, no story check | 93.7% | 12/14 | 2 | rejected (loses $660K fake-slab story) |
| A4 story gate, bypass at $1.5M | 95.2% | 13/14 | 2 | same as A; $2M kept (no case between) |
| B fly_p 0.45 / 0.35 | 92.1% | 13/14 | 4 | no change |
Platform basis: Instagram ranks Reels on watch time, likes per reach and SENDS per reach
(https://about.instagram.com/blog/announcements/instagram-ranking-explained ; Mosseri on sends:
https://www.searchenginejournal.com/instagram-algorithm-shift-why-sends-matter-more-than-ever/521389/ ). Bare-price news holds viewers
(Charizard 51.8%, Magikarp 56%) but gets 0 sends; the fake-slab story got 14. vidIQ hook search «record-price card news» (27 Nov):
6 of 6 IG outliers were real-footage stories / openings / reactions, NONE a bare price headline (2 new rows in platform_refs.csv).
Caution: A rests on 3 cases (Magikarp, Charizard, $660K). If Charizard passes 1,000 at 48 h, A turns into a miss — recheck next run.
Otaku IG n=38: 100% / 0 of 0 flyers / FA 0. Meta ads n=5: 60%, 0/2 (not reachable read-only this run — skipped).
Still missed: 30th UPC news 17 Nov ($300). Still false alarms: elevator 31 Oct, market 4 Nov.
reel_score.py: new --hook-text flag (story words are read from it and from the file name).

## 2026-11-28 — reel-coach (v11)
New HTR IG row (Metricool pull 28 Nov 19:22 UTC): vs split (Rayquaza/Gengar · Merida/Pooh · Zed/Jinx), 27 Nov 18:32 → 1,484 at ~28 h
(3-s 58.7%, avg 14.4 s, reach 1,147, likes 18, shares 0, saves 1; reel check 72% → right). Same 3 rounds as vs 24 Nov 21:32 — flew 3 days later.
Updates: Charizard $990K news 281 at 2.3 d (did not fly — v10 story gate confirmed) · top10 1,647 · top5 1,311 · guess 25 Nov 1,613 ·
Rayquaza vs 1,308 · news_ep32 1,208 (stalled). OH: Demon Slayer hoodie 27 Nov 19:07 → 107 (3-s 47.5%).

Walk-forward HTR IG, n=64:
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v10 (with the new row) | 93.8% | 13/15 | 2 | missed: 30th UPC 17 Nov, vs 27 Nov (fatigue x0.35 → 30%) |
| A fatigue window 3 → 2 days (profile rule fatigue_days) | 95.3% | 14/15 | 2 | SHIPPED v11 |
| A1 FATIGUE_X 0.35 → 0.5 | 95.3% | 14/15 | 2 | rejected: same score, but vs lands at a thin margin and weakens every repeat |
| A2 FATIGUE_X 0.6 | 92.2% | 14/15 | 4 | rejected (guess 26/28 Oct back as FA) |
| C platform: original-footage evening challenge ignores fatigue (Instagram originality) | 92.2% | 14/15 | 4 | rejected (+2 FA) |
| A + C | 92.2% | 14/15 | 4 | rejected |
Every fatigued flop on record came 1–2 days after the same series (guess 25→26 Oct, 26→28 Oct); 3+ days apart flew (vs 24→27, guess 21→25).
Caution: A rests on one case (vs 27 Nov). The 28 Nov 20:30 stream reel is series "guess" 3 days after guess 25 Nov — it tests A next run.
Otaku IG n=39: 100% / 0 of 0 flyers / FA 0 (best OH ever 177). Meta ads: not reachable read-only this run — skipped.
vidIQ platform refs: not refreshed this run.
Still missed: 30th UPC news 17 Nov ($300). Still false alarms: elevator 31 Oct, market 4 Nov.

## 2026-11-29 — reel-coach (v12)
New HTR IG row (Metricool pull 29 Nov 19:20 UTC): stream last-pack guess (June live clip, «فيه هِت ولا لا؟» A/B), 28 Nov 20:33 → 562 at ~26 h
(3-s 51.5%, avg 10.1 s, reach 422, likes 9, shares 0, saves 0; reel check 83% → WRONG so far). Series guess, 3 days after guess 25 Nov.
Updates: vs split 1,484 → 1,837 at 48 h · top10 1,675 · top5 1,319 · Rayquaza vs 1,312 · news_ep32 1,217 · OP-18 dead boxes 421 (7 d, final) ·
news_ep33 286 · Digimon 185. OH: SD-01 deck 28 Nov 19:07 → 14 views (3-s 21.4%, worst of the month).

Walk-forward HTR IG, n=65:
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v11 (with the new row) | 93.8% | 14/15 | 3 | new FA: stream guess 28 Nov (p 0.76) |
| A revert fatigue window to 3 days | 93.8% | 13/15 | 2 | rejected (loses vs 27 Nov again) |
| N new_series_prior 0.30 / 0.35 / 0.50 | 92.3 / 92.3 / 93.8% | 13 / 13 / 14 | 3 | rejected (0.30–0.35 lose first vs 23 Oct) |
| B soft fatigue: 3 days apart x0.5 (1–2 days stay x0.35) | 95.4% | 14/15 | 2 | SHIPPED v12 |
| B x0.40 / x0.45 | 93.8% | 13/15 | 2 | rejected (vs 27 Nov drops under 0.40) |
| B x0.55 / x0.60 | 93.8% | 14/15 | 3 | rejected (stream guess stays FA) |
| B with window 3–4 days | 93.8% | 13/15 | 2 | rejected (loses guess 1 Nov, 4 days after) |
CAUTION: B works only at x0.5 (vs lands 0.43, stream guess 0.38, cut 0.40). It separates the two 3-day repeats by series strength
(vs 3/3 fresh flew → raw 0.86; guess 4/6 → raw 0.76). Two cases — re-test every run, and drop it the moment one more 3-day case breaks it.
Platform basis: Instagram spreads a viewer's feed across creators/topics, so near-repeats get a smaller first test pool
(https://about.instagram.com/blog/announcements/instagram-ranking-explained). vidIQ concept search «stream clip: last pack, will it hit?»
(29 Nov, 6 IG outliers 34K–902K, 4.8–56.9x median): ALL show the hit / raw reaction on screen; none makes the viewer guess first
(6 rows in platform_refs.csv). Opening clips fly as reactions, not as guess games.
Heads-up: guess 29 Nov 21:00 is now 1 day after the stream guess → v12 says 23% (was 76% without the stream row). It tests the
series label next run: if it flies, the stream clip should be its own series (stream-guess), not guess.
Otaku IG n=40: 100% / 0 of 0 / FA 0. Meta ads: not reachable read-only this run — skipped.
Still missed: 30th UPC news 17 Nov ($300). Still false alarms: elevator 31 Oct, market 4 Nov.

## 2026-11-30 — reel-coach (v13)
Metricool pull 30 Nov 19:20 UTC. BIG update: stream last-pack guess 28 Nov 20:33 flew late — 562 at 26 h -> 1,463 at 2 d
(3-s 55.6%, avg 12.4 s, reach 1,178, likes 14, comments 2, shares 0). The v11 check (83%) was RIGHT; v12 soft fatigue (38%) made it a miss.
New HTR IG row: news_ep34 Torchic Gold Star PSA 10 $2.7M, 29 Nov 13:06 -> 361 at ~33 h (3-s 59.3%, shares 0, saves 1) — prelim, not a verdict.
Updates: vs split 1,862 · top10 1,685 · top5 1,332 · Rayquaza vs 1,323 · news_ep32 1,222 · guess 25 Nov 1,617 · news_ep33 298 · Digimon 191 · OP-18 431.
guess 29 Nov 21:00 (reel-checks 88%) was NOT posted — nothing to score.
OH: Naruto Shippuden poster 29 Nov 19:07 -> 119 (3-s 41.3%) · SD-01 deck 14 -> 55 · Demon Slayer hoodie 116 · posters 131.

Walk-forward HTR IG, n=66:
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v12 (with new rows) | 92.4% | 14/16 | 3 | misses 30th UPC 17 Nov + stream guess 28 Nov (0.38) |
| A drop soft fatigue (back to fatigue_days=2 only) | 93.9% | 15/16 | 3 | SHIPPED v13 |
| B soft x0.6 / x0.7 / x0.8 | 93.9% | 15/16 | 3 | same as A, adds a knob for nothing — rejected |
| C fatigue_days 1, no soft | 92.4% | 15/16 | 4 | rejected (guess 28 Oct back as FA) |
| D fatigue_days 1 + soft 2 d x0.5 | 93.9% | 15/16 | 3 | ties A, more complex — rejected |
| F platform: completion / length (short_max 45/50/60, x1.3 short, x0.8 long) | 93.9% | 15/16 | 3 | no gain (elevator 65 s drops to 0.46, still FA; market 40 s rises to 0.72) — rejected |
| G extreme_mega 2M -> 3M | 95.5% | 15/16 | 2 | NOT shipped: only gain is the Torchic $2.7M row, which is 33 h prelim (news_ep32 was 648 at 33 h and flew). Re-test at 7 d. |
Tool fix shipped with A: predict.load_history now reads "dur NNs" from notes (24 rows had a length nobody could test before —
F was silently a no-op). Platform basis for F: Instagram ranks Reels on watch time and how likely a viewer watches to the end
(https://about.instagram.com/blog/announcements/instagram-ranking-explained, https://creators.instagram.com/grow/reels-tips).
Both 3-day repeats on record flew (vs 27 Nov, stream guess 28 Nov); every fatigued flop is 1–2 days apart. v12's two-case split was noise.
Otaku IG n=41: 100% / 0 of 0 / FA 0. Meta ads: not reachable read-only this run — skipped. vidIQ refs: not refreshed this run.
Still missed: 30th UPC news 17 Nov ($300). Still false alarms: elevator 31 Oct, market 4 Nov, Torchic 29 Nov (prelim).

## 2026-12-02 — reel-coach (v14)
Metricool pull 2 Dec 19:20 UTC. New HTR IG rows (prelim 24–36 h):
- vs 1 Dec 18:12 (Charizard/Gengar · Blue-Eyes/Stardust · Elsa/Mickey) -> 2,258 at ~25 h, 3-s 66.6%, avg 18.3 s, 31 likes, 6 comments — FLEW, account best. Check 85% RIGHT.
- race top5 +$677, posted 1 Dec 15:33 (planned 30 Nov 18:30) -> 201 at ~30 h, 3-s 62.6% but reach 164. Check 87% was for 18:30; the tool at the real hour 15 gives 31% -> RIGHT so far. The slot, not the video, lost it.
- news_ep35 fake-employee pack swap $180K, 1 Dec 10:08 -> 185, 3-s 23.4% (account worst), 0 likes. Check 1% RIGHT.
Torchic $2.7M bare price (29 Nov 13:06): 469 at 3.4 d, 0 shares — did NOT fly (48 h+ row, so G from 30 Nov is now testable).
OH: ST-27 Teach 110 · starter pick 1-2-3 (12:10) 29 · ST-25 Buggy 22 (2nd OP deck in 7 h) · Naruto poster 158 final.

Walk-forward HTR IG, n=69:
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v13 (with new rows) | 94.2% | 16/17 | 3 | FA elevator 31 Oct, market 4 Nov, Torchic 29 Nov; miss 30th UPC 17 Nov |
| A extreme_mega $2M -> $3M (= $5M on this data) | 95.7% | 16/17 | 2 | SHIPPED v14 |
| B platform: caption send trigger («أرسله لخويك») x1.2 / x1.4 bonus | 94.2% | 16/17 | 3 | rejected — only adds to Torchic (had a send trigger, flopped) |
| B' no send trigger x0.6 / x0.8 | 94.2% | 16/17 | 3 | rejected — caption text is logged on 12 rows only; news_ep32 flew without one |
| C drop mega path (story-only floor) | 94.2% | 15/17 | 2 | rejected (loses Pikachu $5M) |
| D A + evening_from 17 | 95.7% | 16/17 | 2 | no gain over A |
Platform basis: Instagram ranks Reels on watch time, likes/sends per reach and original content
(https://about.instagram.com/blog/announcements/instagram-ranking-explained, https://creators.instagram.com/grow/reels-tips).
A bare price is a number, not a story; zero sends on every bare $990K–$2.7M hook says viewers don't forward it.
Otaku IG n=44: 100% / 0 of 0 / FA 0 (no flyer yet — nothing to tune). Meta ads: not reachable read-only this run — skipped.
vidIQ refs: not refreshed (outlier search returned 'Not enough credits' on 1 Dec; no paid calls).

## 2026-12-03 — reel-coach (v15)
Metricool pull 3 Dec 19:20 UTC. DATA FIX: the 2 Dec run wrote the 1 Dec hours in UTC. IGRE02 is UTC (+3 h):
news_ep35 13:08 (not 10:08), race top5 18:33 (not 15:33 — it WAS posted in the evening slot as planned), vs 21:12.
So «the slot lost the race top5» was wrong: it flopped at 18:33 with a 58.7% hold (275 at 2 d, reach 218).
New HTR IG rows (prelim ~25–27 h):
- guess (Giratina V / Mickey / Summoned Skull), 2 Dec 18:49 -> 1,882, 3-s 56.7%, avg 18.0 s, SHARES 11, saves 6 — FLEW. Check 88% RIGHT.
- top10 Magnificent Monsters (Yu-Gi-Oh, #1 hidden), 2 Dec 21:12 -> 1,444, 3-s 59.9%, avg 14.7 s, 29 likes — FLEW. Check 87% RIGHT.
Update: vs 1 Dec 7,280 at 2 d (2,258 -> 7,280, reach 5,104, 3-s 70.8%, 87 likes) — account record by 4x.
OH: Metricool returned 0 rows for brand 7513169 (3 tries, 12 Nov–3 Dec and 25 Nov–3 Dec) — no OH update this run.

Walk-forward HTR IG, n=71:
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v14 (new rows + hour fix) | 93.0% | 17/19 | 3 | miss top10 2 Dec (25%, fatigued by race top5 1 day before) + 30th UPC 17 Nov; FA elevator, market, race top5 |
| A series label: weekly price-jump report = "top5", hidden-#1 list = "top10" | 94.4% | 18/19 | 3 | SHIPPED v15 (+ guess_series skips "htr_" prefix, maps *top5* -> top5) |
| B fatigue only counts a same-series FLYER (a flop saturates nobody) | 91.5% | 18/19 | 5 | rejected (guess 28 Oct + tips 21 Oct back as FA) |
| C fatigue_days 1 / 3 | 91.5% / 90.1% | 17/19 / 15/19 | 4 / 3 | rejected |
| D no fatigue | 88.7% | 17/19 | 6 | rejected — fatigue still earns its place |
| E platform: length/completion short_max 45/50/60 (x1.3 short, x0.8 long), on A labels | 94.4% | 18/19 | 3 | no change (only 25 rows carry a length) — rejected |
| F evening_from 19 (A labels) | 88.7% | 13/19 | 2 | rejected (18:xx flyers lost) |
Platform basis: Instagram/Mosseri — Reels rank on watch time, likes per reach and SENDS per reach; sends weigh most for reach
to non-followers (https://about.instagram.com/blog/announcements/instagram-ranking-explained,
https://creators.instagram.com/grow/reels-tips, https://www.socialmediatoday.com/news/instagram-chief-post-share-rates-key-driver-reach/716540/).
The account matches it: guess 2 Dec (11 sends) and vs 1 Dec (87 likes) flew; race top5 (1 send, 8 likes) did not.
Still FA: elevator 31 Oct, market 4 Nov, race top5 1 Dec (79% as top5: one fresh flyer in the series). Still missed: 30th UPC 17 Nov.
Otaku IG n=44: 100% / 0 of 0 / FA 0. Meta ads: not reachable read-only this run — skipped. vidIQ: no paid calls (credits out since 1 Dec).

## 2026-12-04 — reel-coach (v16)
Metricool pull 4 Dec 19:20 UTC (IGRE02 is UTC, +3 h). New HTR IG row (prelim ~33 h):
- news_ep36 Mega Rayquaza gold PSA 10 $2,000 -> $13,000+ after a PSA decision, 3 Dec 13:07 -> 608, 3-s 60.6%, avg 7.9 s, 5 likes, 0 shares, 0 saves. Not flying yet (news_ep32 was 648 at 33 h and flew). No reel-checks doc — posted without a check.
Updates: guess 2 Dec 2,208 (11 sends, 7 saves); top10 Yu-Gi-Oh 2 Dec 1,658; vs 1 Dec 7,554 (3 d); race top5 290 final; news_ep35 211 final.
OH: Metricool brand 7513169 is no longer in getBrandSettings (only hatar_tcg 7321148) — 0 rows, no OH update.

Walk-forward HTR IG, n=72 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v15 (new row) | 94.4% | 18/19 | 3 | FA elevator 31 Oct, market 4 Nov, race top5 1 Dec; miss 30th UPC 17 Nov |
| A challenge hook number < $800 x0.5 (modest number) | 95.8% | 18/19 | 2 | SHIPPED v16 (limit 678–950 identical; 1,000/1,500 lose +$950 kinetic -> 93.1% 17/19) |
| B platform: previous same-series episode likes/reach < 1.1% x0.5 | 95.8% | 18/19 | 2 | rejected — knife-edge: 1.2% loses guess 28 Nov + guess 2 Dec (93.1% 16/19) |
| C platform: previous same-series episode 0 sends x0.5 / x0.45 | 90.3% / 88.9% | 14/19 / 13/19 | 2 | rejected — guess series flies with 0 sends |
| D brand-new challenge series x0.7 / x0.65 | 93.1% / 90.3% | 15/19 / 13/19 | 1 | rejected — loses first vs/top10/sealed |
Platform basis: Instagram ranks Reels on watch time, likes per reach and sends per reach
(https://about.instagram.com/blog/announcements/instagram-ranking-explained, https://creators.instagram.com/grow/reels-tips,
https://www.searchenginejournal.com/instagram-algorithm-shift-why-sends-matter-more-than-ever/521389/).
Per-episode likes/sends from the account are too sparse/noisy to use as a series prior yet (B, C).
Still FA: elevator 31 Oct, market 4 Nov (new challenge series, 0.56–0.57). Still missed: 30th UPC 17 Nov.
Otaku IG n=44: 100% / 0 of 0 / FA 0. Meta ads: not reachable read-only this run — skipped. vidIQ: no paid calls (credits out since 1 Dec).

## 2026-12-05 — reel-coach (v17)
Metricool pull 5 Dec 19:20 UTC (IGRE02 is UTC, +3 h). New HTR IG row (prelim ~25 h):
- vs 4 Dec (vintage Charizard vs Lugia · Dark Magician vs Blue-Eyes · Mufasa vs Mickey), 21:13 -> 1,548, 3-s 57.3%, avg 15.3 s, 14 likes, 0 shares — FLEW. Check 90% RIGHT. Not the 7,280 repeat (vs 1 Dec was 2,258 at the same age).
Updates: news_ep36 701 at 2.4 d — final, did NOT fly (no check doc; tool ~2% right). guess 2 Dec 2,256; top10 2 Dec 1,669; vs 1 Dec 7,722.
OH: brand 7513169 still missing from Metricool getBrandSettings — no OH data.

Walk-forward HTR IG, n=73 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v16 (new row) | 95.9% | 19/20 | 2 | FA elevator 31 Oct, market 4 Nov; miss 30th UPC 17 Nov |
| A platform: account momentum — same format in last 4 d (>=2 posts) fly rate < 50% x0.65 | 97.3% | 19/20 | 1 | SHIPPED v17 (stable: days 3–4, rate 0.4–0.6, x 0.6–0.7; min 1 post loses flyers 93.2%) |
| B label: market 4 Nov = weekly top-5 risers -> series top5 | 94.5% | 18/20 | 2 | rejected (top5 26 Nov +$950 drops to 0.39) |
| C platform: previous same-series episode 3-s hold < 45/40/30% x0.5 | 90.4/91.8/94.5% | 15–18/20 | 2 | rejected — guess 1 Nov followed 15% holds and flew |
| D fatigue_days 3 · modest $1,000 · extreme_mega $2M · fly_p 0.35/0.5 | 91.8/94.5/94.5/94.5/93.2% | 16–19/20 | 2–3 | rejected |
| E SERIES_M 2–6 · new_series_prior 0.4–0.6 · evening_from 17 · short_max 45–65 | 95.9% | 19/20 | 2 | no change |
Platform basis: Instagram ranks each post for a viewer partly on "your history of interacting with the person who posted",
plus watch time, likes and sends per reach (https://about.instagram.com/blog/announcements/instagram-ranking-explained).
Still FA: market 4 Nov (0.56 — new series one day after the guess 1 Nov flyer). Still missed: 30th UPC 17 Nov (news $300 at 13:00).
Otaku IG n=44: 100% / 0 of 0 / FA 0. Meta ads: not reachable read-only this run — skipped. vidIQ: no paid calls (credits out since 1 Dec).

## 2026-12-06 — reel-coach (v18)
Metricool pull 6 Dec 19:20 UTC. NO new HTR IG reel since vs 4 Dec (the reel-checks for 5–7 Dec are not posted yet). Updates:
vs 4 Dec 1,658 at 2 d (0 sends, flew); news_ep36 709 final (did not fly); guess 2 Dec 2,304; top10 2 Dec 1,674; vs 1 Dec 8,023 (+301/day); race top5 310; news_ep35 221.
OH: brand 7513169 still missing from Metricool getBrandSettings — no OH data.

Walk-forward HTR IG, n=73 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v17 | 97.3% | 19/20 | 1 | FA market 4 Nov (0.56); miss 30th UPC 17 Nov (0.03) |
| A recency-weighted format rate, half-life 14/21/30/45 d | 94.5/95.9/95.9/95.9% | 18–19/20 | 2 | rejected |
| D positive momentum (same format last 4 d fly rate >= 75%) x1.2 / x1.4 | 95.9% | 19/20 | 2 | rejected — lifts race top5 1 Dec into FA |
| E platform watch-time: mean 3-s hold of last 3 same-format reels < 40/45/50% x0.7/0.8 | 90.4–94.5% | 15–18/20 | 2 | rejected |
| H platform original content: face-led floor 0.40/0.45/0.50 (learned once >= 3 face rows) | 97.3% | 20/20 | 2 | SHIPPED v18 at 0.45 (any 0.40–0.50 same; x1.5/x3 multiplier no gain) |
| H as a multiplier x1.5 / x3 | 97.3% | 19/20 | 1 | no change |
New CSV column `face` (yes = Hadi's real face/character or a genuine reaction in the first 3 s): 5 of 6 face-led reels flew.
New FA from H: OP-18 news 19 Nov (Hadi character, +$200, 285) — same template as the UPC that flew; watch the next face-led news.
Platform basis: Instagram favours original content over reposts and ranks Reels on watch time, likes and sends per reach
(https://creators.instagram.com/recommendations-and-originality, https://techcrunch.com/2024/04/30/instagram-is-updating-its-ranking-systems-to-surface-more-content-from-smaller-original-creators, https://about.instagram.com/blog/announcements/instagram-ranking-explained);
public TCG outliers in platform_refs.csv are face-led (split-screen reaction 828K, genuine scream 825K, talking head 276K).
Otaku IG n=44: 100% / 0 of 0 / FA 0. Meta ads: not reachable read-only this run — skipped. vidIQ: no paid calls (credits out since 1 Dec).

## 2026-12-07 — reel-coach (v19)
Metricool pull 7 Dec 19:20 UTC (IGRE02 is UTC, +3 h). New HTR IG row (prelim ~33 h):
- sealed-box news «بوكس بوكيمون مقفول انباع بـ $1,171,200 — أغلى بوكس مقفول ينباع في مزاد», 6 Dec 13:07 -> 1,430, 3-s 61.5%, avg 14.0 s, 13 likes, 5 sends, 3 saves — FLEW at 13:00. No reel-checks doc (posted without a check). v18 said ~0.09 (bare $1.17M, no story, < $3M) -> MISSED.
Updates: vs 1 Dec 8,403 (+380/day, still growing); guess 2 Dec 2,339; vs 4 Dec 1,684 final; top10 2 Dec 1,684 final; news_ep36 717 final; race top5 315; news_ep35 226.
Data fix: hook text filled for 30th UPC news 17 Nov and OP-18 news 19 Nov from the Metricool captions (both sealed-box news).
OH: brand 7513169 still missing from Metricool getBrandSettings — no OH data.

Walk-forward HTR IG, n=74 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v18 (new row) | 95.9% | 20/21 | 2 | miss sealed-box news 6 Dec; FA market 4 Nov, OP-18 news 19 Nov |
| A platform: sealed-box news floor 0.40/0.45/0.50 (learned once >= 3 rows) | 97.3% | 21/21 | 2 | SHIPPED v19 at 0.45 |
| A2 sealed + Pokémon only | 97.3% | 21/21 | 2 | same — kept the simpler A (OP-18 is already an FA via face floor) |
| B record/«أغلى» superlative news floor 0.40–0.50 | 97.3% | 21/21 | 2 | rejected — same numbers but one row of evidence |
Platform basis: Instagram ranks Reels on sends and saves per reach and watch time
(https://about.instagram.com/blog/announcements/instagram-ranking-explained, https://creators.instagram.com/grow/reels-tips).
Sealed news: 2 of 3 flew at 13:00 (UPC 1,488; $1.17M box 1,430 with 5 sends); card-price news at 13:00 flopped ($990K 306, $2.7M 475, $13K 717).
Heads-up: news ep41 (10 Dec 13:00, $2.44M Mario Stadium Squirtle, bare price) -> v19 9% — under $3M with no story and not a box.
Otaku IG n=44: 100% / 0 of 0 / FA 0. Meta ads: not reachable read-only this run — skipped. vidIQ: no paid calls.

## 2026-12-08 — reel-coach (v20)
Metricool pull 8 Dec 19:20 UTC (IGRE02 is UTC, +3 h). NO new HTR IG reel since the sealed-box news 6 Dec (the reel-checks for 7–9 Dec are not posted yet).
Updates: sealed-box news 6 Dec 1,493 at 2.4 d (5 sends, 4 saves — flew, v19 right); vs 1 Dec 8,756 at 7 d (+353/day); guess 2 Dec 2,441 final; vs 4 Dec 1,695 final; top10 2 Dec 1,688 final; news_ep36 721; race top5 324; news_ep35 232.
OH: brand 7513169 returns no rows in Metricool — no OH data.

Walk-forward HTR IG, n=74 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v19 | 97.3% | 21/21 | 2 | FA market 4 Nov (0.56), OP-18 news 19 Nov (0.45) |
| A platform: template-repeat gate — skip face/sealed floors when same format + same flag posted in last 1/2/3/4 d | 97.3/98.6/98.6/98.6% | 21/21 | 2/1/1/1 | SHIPPED v20 at 3 d |
| B new_series_prior 0.35 / 0.39 / 0.42 / 0.50 | 95.9/95.9/97.3/97.3% | 20–21/21 | 2 | rejected (0.35–0.39 lose vs 23 Oct) |
| C fly_p 0.35 / 0.38 / 0.42 / 0.45 | 94.6/95.9/97.3/95.9% | 20–21/21 | 2–4 | rejected |
Platform basis: "we try to avoid showing too many posts from the same person in a row"; Reels predictions "how likely you are to reshare a reel, watch a reel all the way through, like it" (https://about.instagram.com/blog/announcements/instagram-ranking-explained).
Still FA: market 4 Nov (0.56, new series). Otaku IG n=44: 100% / 0 of 0 / FA 0. Meta ads: not reachable read-only — skipped. vidIQ: no paid calls (credits out since 1 Dec).

## 2026-12-09 — reel-coach (v20 kept; new live_accuracy.py)
Metricool pull 9 Dec 19:30 UTC (IGRE02 is UTC, +3 h). 2 new HTR IG reels (both ~33–36 h):
- song #2 «Please Be a Ten» (EN, AI motion) 8 Dec 10:40 — 225 views, 3-s 55%, 0 sends; reel-check 33% -> right.
- PSA bulk grading $24.99 -> $31.99 news 8 Dec 13:05 — 197 views, 3-s 40.1%, 2 sends, 1 save; no reel-check; v20 low -> right.
Updates: vs 1 Dec 9,142; guess 2 Dec 2,629; sealed-box news 6 Dec 1,497; vs 4 Dec 1,699.
OH: brand 7513169 still returns no rows — no OH data. Meta ads: not reachable read-only — skipped. vidIQ: no paid calls.

Walk-forward HTR IG, n=76 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v20 | 98.7% | 21/21 | 1 | only miss: market 4 Nov (0.56, new series, nothing pre-post separates it) |
| A platform: English-only reel on an Arabic account x0.5 / x0.7 | 98.7% | 21/21 | 1 | rejected — no change (songs already low) |
| B platform (consistency): <2/<3/<4 reels in last 7 d x0.7–0.85 | 98.7% | 21/21 | 1 | rejected — no change |
| C modest-number rule extended to news (<$800 x0.5) | 97.4% | 20/21 | 1 | rejected — loses 30th UPC 17 Nov ($300) |
| D last-3-reels mean 3-s rate <45/48/50 x0.8 | 98.7% | 21/21 | 1 | null — history rows carry no hold field in load_history; retest after wiring |
Also checked: reel_score score_estimate does NOT separate flyers (flyers median 63, flops 61, n=41) — do not use it as a fly signal.
Walk-forward is saturated (20 versions on 76 rows = overfit risk). SHIPPED live_accuracy.py: the % given BEFORE posting vs the result.
Live HTR IG: 18 checked reels · 88.9% · 10/11 flyers · FA 1 (misses: news_ep32 2% -> 1,227; race top5 87% -> 331). 58 rows posted without a check.
Platform basis: sends per reach + watch-through + likes per reach (https://about.instagram.com/blog/announcements/instagram-ranking-explained, https://www.searchenginejournal.com/instagram-algorithm-shift-why-sends-matter-more-than-ever/521389/).
Otaku IG n=44: 100% / 0 of 0 / FA 0.

## 2026-12-10 — reel-coach (v21: evidence fix, no new rule)
Metricool pull 10 Dec 19:20 UTC (IGRE02 is UTC, +3 h). NO new HTR IG reel since 8 Dec (the 18:30 challenges from 4 Dec are still waiting for approval; nothing posted 9–10 Dec).
Updates (10 rows): vs 1 Dec 9,248 · guess 2 Dec 2,669 · vs 4 Dec 1,706 · top10 2 Dec 1,693 · sealed-box news 6 Dec 1,507 · news_ep36 732 · race top5 332 · song #2 235 (final, did not fly) · PSA bulk news 207 (did not fly) · news_ep35 234.
Hour check: the October 10:00 news rows read 07:0x UTC in Metricool = 10:0x Riyadh — hours in the CSV are right.
OH: brand 7513169 absent from getBrandSettings (only hatar_tcg) — no OH data. Meta ads: not reachable read-only — skipped. vidIQ balance 0 (resets 17 Dec) — no platform refs.

Live (saved % before posting, since 10 Nov): 18 checked · 88.9% · 10/11 flyers · FA 1 (race top5 87% -> 332). 13 reels posted without a check in that window.

Walk-forward HTR IG, n=76 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v20 | 98.7% | 21/21 | 1 | |
| hour cap off (evening_from None) | 94.7% | 20/21 | 3 | the hour cap carries real weight |
| evening_from 17 / 14 / 12 | 98.7 / 96.1 / 96.1% | 21/21 | 1 / 3 / 3 | morning-only cap is worse (midday news FA) |
| A platform: learned hour multiplier (smoothed early/late fly-rate ratio, walk-forward; today ~0.26) | 98.7% | 21/21 | 1 | no change — option `hour_learn` left OFF |
| B untested format in that window (< 1/2/3 past rows) -> x0.5/0.6/0.8 | 98.7 / 97.4 / 97.4% | 21/21 | 1 / 2 / 2 | rejected (FA +1, and rests on 0 morning challenges) |
| C hour_x 0.30 / 0.40 / 0.45 / 0.50 | 98.7 / 98.7 / 98.7 / 97.4% | 21/21 | 1/1/1/2 | no change 0.30–0.45 (plateau, not knife-edge) — kept 0.35 |
SHIPPED (not a rule): the hour reason line now counts its evidence from past rows (it said a fixed «1 of 25 / 7 of 17» from 15 Nov; today «4 of 40 / 17 of 36»); live_accuracy.py now prints the slot evidence.
Slot evidence: before 12:00 16 reels (15 at 04–10 h: 10 news, 3 songs, opening, promo, arrival; + the 00:46 fight), median 260, 0 flew, best 856 (news 21 Oct). 12–18 h: 24, median 367, 4 flew. 18 h+: 36, median 524, 17 flew. No play-along challenge has ever been posted in the morning — the morning cap is proven for news/songs only.
Otaku IG n=44: 100% / 0 of 0 / FA 0 — meaningless (no flyers, no new data).

## 2026-12-11 — reel-coach (v21 kept; no new rule; data + live-report fix)
Metricool pull 11 Dec 19:20 UTC (IGRE02 is UTC, +3 h). Metricool account limit: the 10 Dec 18:30 + 20:30 reels failed (ERROR, never posted); the 11 Dec 18:30 vault + 20:30 lab DID publish (< 24 h, next run).
New HTR IG row (~33 h): Squirtle news «كرت سكويرتل واحد انباع بـ $2,440,000 😳 وما ينطلع من أي باكت!» 10 Dec 13:04 -> 176 views, 3-s 29.9%, reach 134, 0 sends, 0 saves. No reel-checks doc (posted without a check); heads-up 7 Dec said 9% -> right.
Updates (10 rows): vs 1 Dec 9,303 · guess 2 Dec 2,678 · vs 4 Dec 1,709 · top10 2 Dec 1,697 · sealed-box news 6 Dec 1,513 · news_ep36 736 · race top5 342 · song #2 244 · PSA bulk news 219 · news_ep35 235.
Otaku Haven: brand 7513169 is BACK in Metricool (getBrandSettings + reels). Added 6 OH rows (2–4 Dec; best: SD-01 guess-the-seconds 422 views, 3-s 52.1%) and final views for 2 rows of 1 Dec. No OH reel after 4 Dec. OH n=50: 0 flyers -> its 100% still means nothing.

Live (saved % before posting, since 11 Nov): 18 checked · 88.9% · 10/11 flyers · FA 1 · 14 posted without a check. Gate 70%: 11 checked reels scored 70%+, 1 did not fly (race top5 87% -> 342).

Walk-forward HTR IG, n=77 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v21 | 98.7% | 21/21 | 1 | (only miss: market 4 Nov) |
| A platform (wired the 3-s hold of past rows): mean 3-s of last 1/2/3 reels (account or same format) < 45/50/55% -> x0.7/x0.8 | 89.6–97.4% | 13–20/21 | 0–1 | REJECTED — every setting loses flyers (a flop before a flyer is normal here) |
| B platform (sends): caption without a send trigger x0.7 / x0.85 | 89.6 / 93.5% | 13 / 17 | 0 / 1 | REJECTED — and the trigger is only written in notes since late Nov (10 rows, 3 weeks): confounded with time |
| B2 challenge WITH a send trigger floor 0.5 / 0.6 | 98.7% | 21/21 | 1 | no change — no ship |
SHIPPED (not a rule): live_accuracy.py now prints the makers' 70% gate (how many checked reels scored 70%+ and how many of those did not fly); 1 new + 10 updated HTR rows; 6 new + 2 updated OH rows.
Observation (1 row, not a rule): the extreme-number floor ($3M+ -> 50%) lifts a reel over the hour cap, but it rests on ONE reel ($5M Pikachu, 8 Nov, 13:00) and no extreme reel was ever posted before 12:00. The 13 Dec 10:00 news (Pikachu fan art $4,026,000, no reel-checks doc) scores 50% only through that floor. Record its result before touching the rule.
Slot evidence: before 12:00 16 reels · median 260 · 0 flew · best 856 (news 21 Oct). 12–18 h 25 · median 336 · 4 flew. 18 h+ 36 · median 524 · 17 flew.
Platform basis for A/B: Instagram ranks Reels on watch-through, sends per reach and likes per reach (https://about.instagram.com/blog/announcements/instagram-ranking-explained).
Meta ads: not reachable read-only this run — skipped. vidIQ: balance 0 until 17 Dec — no platform refs.

## 2026-12-12 — reel-coach (v21 kept; no new rule; 2 new rows + live report defaults to 30 days)
Metricool pull 12 Dec 19:20 UTC (IGRE02 is UTC, +3 h). The 12 Dec 18:30 top10 chart + 20:30 sealed rocket published (< 24 h, next run).
New HTR IG rows (prelim 24h):
- vault guess 11 Dec 18:35 «تقدر تفتح الخزنة؟» (Hadi's face on CAM 01) -> 1,273 at ~28 h, 3-s 55.0%, reach 1,051, 0 sends, 0 saves; reel-check 82% -> RIGHT (flew).
- HTR LAB myth/fact 11 Dec 20:31 «إذا جاب جولدن دون ما بيكون فيه مانجا؟» -> 320 at ~26 h, 3-s 49.6%, reach 254, 1 send; reel-check 71% -> WRONG so far (2 h after the vault, One Piece myth, not a price game).
Updates (11 rows): vs 1 Dec 9,385 · guess 2 Dec 2,682 · vs 4 Dec 1,713 · top10 2 Dec 1,699 · sealed-box news 6 Dec 1,516 · news_ep36 739 · race top5 345 · song #2 248 · PSA bulk 223 · news_ep35 235 · Squirtle 10 Dec 196 (final, did not fly).
OH: 1 new row (ST-30 Luffy & Ace 36% discount, 11 Dec 18:07, 42 views, 3-s 31.6%) — first OH reel in 7 days. OH n=51, 0 flyers: its 100% means nothing.

Walk-forward HTR IG, n=79 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v21 | 97.5% | 22/22 | 2 | FA market 4 Nov (0.56), HTR LAB 11 Dec (0.71 = plain challenge format rate 17/24) |
| A new_series_prior only for price-guess series (other new series 0.2/0.3/0.35/none) | 97.5% | 22/22 | 2 | no change — the lab's 71% is the format rate, not the prior; rejected |
| B platform: 2nd reel the same evening (<= 2/3/4 h after another) x0.5/0.7/0.85 | 96.2–97.5% | 21–22/22 | 2 | rejected — x0.5 at 3–4 h loses top10 26 Nov (3 h after top5, flew); every other setting no change. Same-evening pairs on record: 26 Nov, 1 Dec, 2 Dec both reels flew; only 11 Dec failed |
| C cap 0.35 on a NEW play-along that is not a price game | 98.7% | 22/22 | 1 | NOT SHIPPED — fails the three-reel test: fight 30 Oct and elevator 31 Oct turned out to be price games (scripts in git 2a96200d), so the only non-price first episode is the lab (1 reel), and the stream last-pack hit/no-hit game (28 Nov, 1,502) was non-price and flew |
Observation (1 reel, not a rule): HTR LAB myth/fact flopped as the 2nd play-along of the evening. 13 Dec has the same shape: higher-lower 18:30 then the stream POV call 20:30 (non-price, new series, check 71%). Record its result before any rule.
SHIPPED (not a rule): live_accuracy.py now uses the last 30 days by default ("all" for every row) and prints the window.
Live (saved % before posting, since 12 Nov): 20 checked · 85.0% (17/20) · 11/12 flyers · FA 2 · 14 posted without a check. Gate 70%: 13 scored 70%+, 2 did not fly (race top5 87% -> 345; HTR LAB 71% -> 320 prelim).
Slot evidence: before 12:00 16 reels · median 260 · 0 flew · best 856 (news 21 Oct). 12–18 h 25 · median 336 · 4 flew. 18 h+ 38 · median 524 · 18 flew.
13 Dec 10:00 news (Pikachu fan art $4,026,000) is scheduled with no reel-checks doc; v21 gives it 50% only through the $3M+ floor, which rests on one reel ($5M Pikachu, 8 Nov, 13:00) and no extreme reel was ever posted before 12:00.
Meta ads: not reachable read-only — skipped. vidIQ: balance 0 until 17 Dec — no platform refs.

## 2026-12-13 — reel-coach (v21 kept; no new rule; 2 HTR + 2 OH rows, 6 platform refs)
Metricool pull 13 Dec 19:15 UTC (IGRE02 is UTC, +3 h). Today's 10:00 Pikachu fan-art news, 18:30 higher-lower and 20:30 stream call published (< 24 h, next run). Trial Reels 13 Dec: 9 of 10 PUBLISHED (22:30 still pending at pull time), all < 24 h — no stats yet.
New HTR IG rows (prelim 24h):
- top10 chart 12 Dec 18:32 «$2,500?» + Hadi face (Magnificent Maestros) -> 480 at ~28 h, 3-s 57.1%, reach 381, 0 sends, 3 saves; reel-check 88% -> WRONG so far.
- sealed rocket 12 Dec 20:31 «لو اشتريتها بـ 144 دولار؟» -> 425 at ~26 h, 3-s 60.5%, reach 316, 0 sends, 1 save; reel-check 81% -> WRONG so far.
Updates: HTR LAB 11 Dec 320 -> 763 (day 2, still < 1,000) · vault 1,355 · vs 1 Dec 9,485 · guess 2 Dec 2,685 · others final.
OH: 2 new rows (pixel leader guess 12 Dec 12:07 122 views 3-s 30.2%; ST-33 Kuzan promo 18:07 42 views); ST-30 108 final. OH n=53, 0 flyers: its 100% means nothing.

Walk-forward HTR IG, n=81 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v21 | 95.1% | 22/22 | 4 | FA market 4 Nov, HTR LAB 11 Dec, top10 chart 12 Dec, sealed rocket 12 Dec |
| A platform (sends need a fresh audience): 2nd reel of the evening <= 2 h after another x0.5 | 97.5% | 22/22 | 2 | NOT SHIPPED — fails the three-reel test: it moves only HTR LAB 11 Dec + sealed rocket 12 Dec (2 reels, ONE week). Re-test when the 13 Dec stream call (20:30, 2 h after higher-lower) is final |
| A2 same at <= 3 h x0.5 | 95.1% | 20/22 | 2 | rejected — loses vs 24 Nov + top10 26 Nov (3 h gaps flew) |
| A3 <= 2/3 h x0.7 | 95.1% | 22/22 | 4 | no change |
| B platform (account momentum by views): median views of last 2/3/5 reels < 500/700 -> x0.6/0.8 | 84.0–92.6% | 13–20/22 | 3–4 | REJECTED — every setting loses flyers |
| weekday look (evening reels): Sat 2/7, Sun 2/7, Thu 5/8, Fri 4/6 | — | — | — | not tested as a rule (small cells) |
Observation (2 reels, not a rule): both 12 Dec reels began as motion-only renders (first_render 18–20%) and were lifted to 81–88% by adding a real window/face; both flopped with flyer-level 3-s (57–61%) but reach 316–381. A bolted-on real inset may not count as "real footage". Needs a third reel and a column before testing.
Observation: the 2 h same-evening gap (18:30 + 20:30 schedule) — pairs at 3 h (26 Nov, 1 Dec, 2 Dec) both flew; pairs at 2 h (11 Dec, 12 Dec) the 2nd flopped.
SHIPPED (not a rule): 2 new + 12 updated HTR rows; 2 new + 1 updated OH rows (OH series oh_guess -> ohguess label fix); 6 platform reference rows (vidIQ, balance 2,050).
Platform refs (Instagram TCG outliers last 30 days): 6 of 6 are real footage, 4 of 6 open on a person/hand with a number or a POV line; none is a motion graphic.
Live (saved % before posting, last 30 days): 22 checked · 77.3% (17/22) · 11/12 flyers · FA 4 · 12 posted without a check. Gate 70%: 15 scored 70%+, 4 did not fly.
Slot evidence: before 12:00 16 reels · median 260 · 0 flew · best 856 (news 21 Oct). 12–18 h 25 · median 336 · 4 flew. 18 h+ 40 · median 547 · 18 flew.
Meta ads: not reachable read-only — skipped. Otaku Haven: connected again (brand 7513169 returns reels).

## 2026-12-14 — reel-coach (v21 kept; no new rule; 3 HTR + 1 OH rows, 12 updates, 6 platform refs, first Trial Reel read)
Metricool pull 14 Dec 19:20 UTC (IGRE02 is UTC, +3 h). 14 Dec reels (10:00 ep43, trial batch from 15:45) are < 24 h — next run. vs_2026-12-13 (21:00) never posted (still pending owner approval).
New HTR IG rows (prelim 24h):
- news 13 Dec 10:04 «رسمة معجب لبيكاتشو انباعت بـ $4,026,000» -> 224, 3-s 59.8%, reach 176, 0 sends; NO reel-checks doc; v21 50% (only via the $3M+ floor) -> WRONG.
- higher-lower 13 Dec 18:32 (new series, $879 + Hadi face) -> 2,091, 3-s 69.1%, reach 1,610, 3 sends; reel-check 71% -> RIGHT.
- stream call 13 Dec 20:33 (non-price stream story) -> 565, 3-s 57.9%, reach 449, 0 sends; reel-check 71% -> WRONG so far.
Updates: top10 chart 12 Dec 480 -> 1,344 and sealed rocket 12 Dec 425 -> 1,528 FLEW on day 2 (both checks RIGHT after all; both 24-h reads were wrong). HTR LAB 11 Dec 794 (final-ish, did not fly).
OH: 1 new row (weekend pick-3 promo 13 Dec 12:06, 83 views, 3-s 30.4%); Kuzan 42 -> 108. OH n=54, 0 flyers: its 100% means nothing. SD-01 13 Dec 18:07 (11 views) is < 24 h.

Walk-forward HTR IG, n=84 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v21 | 95.2% | 25/25 | 4 | FA market 4 Nov, HTR LAB 11 Dec, news 13 Dec ($4M fan art 10:04), stream call 13 Dec |
| A extreme $ floor only at 12:00+ | 96.4% | 25/25 | 3 | NOT SHIPPED — moves ONE reel (13 Dec fan-art news); no other extreme number was ever posted before 12:00. Observation, wait for more |
| B platform (fresh audience): 2nd evening reel <= 2 h after another x0.5 | 97.6% | 25/25 | 2 | REJECTED — moves only HTR LAB 11 Dec + stream call 13 Dec; the third same-shape reel (sealed rocket 12 Dec, 2 h after top10) FLEW 1,528, so the 2-h observation is dead |
| B2 same at <= 3 h x0.5 | 95.2% | 23/25 | 2 | rejected — loses vs 24 Nov + top10 26 Nov |
| B3 <= 2/3 h x0.7 | 95.2% | 25/25 | 4 | no change |
| C non-price stream reel (series stream-*, no number on screen) x0.5 | 97.6% | 25/25 | 2 | NOT SHIPPED — only 2 rows exist (11 + 13 Dec, one week); the stream last-pack hit/no-hit 28 Nov (non-price, flew 1,533) is labelled another series. Observation: the 2 non-price stream stories flopped, the 2 price games that week flew |
| C2 x0.6 / x0.8 | 95.2% | 25/25 | 4 | no change |
Lesson for the 24-h read: 2 of the last 5 evening reels crossed 1,000 only on day 2. A 24-h «wrong» is not final until 48 h.
SHIPPED (not a rule): 3 new + 12 updated HTR rows; 1 new + 3 updated OH rows; 6 platform reference rows (vidIQ, 5 credits; 6 of 6 real footage, 4 of 6 open on a $ number or price gap in frame 1).
Live (saved % before posting, last 30 days): 24 checked · 83.3% (20/24) · 14/15 flyers · FA 3 · 13 posted without a check. Gate 70%: 17 scored 70%+, 3 did not fly.
Slot evidence: before 12:00 17 reels · median 255 · 0 flew · best 856 (news 21 Oct). 12–18 h 25 · median 336 · 4 flew. 18 h+ 42 · median 922 · 21 flew.
Trial Reels 13 Dec (shown to non-followers only; NOT in calibration.csv): 10 of 10 posted; 9 read at 24 h+ all passed 1,000 (1,357–2,332), the 10th (22:31) 1,625 at 23.8 h. vs 1 Dec source: send-to-friend hook 1,776 (3-s 68.7%) ≈ challenge «تحداك ٣ من ٣» 1,738; two-choice opener lowest 1,392. guess 29 Nov source: challenge «تحداك ٣ من ٣» 2,332 ≈ number-first «$310 ولا $1,450 ولا $754؟» 2,295; send hook 1,646 and countdown 1,625 lowest. Spread is small and slot hour differs per copy — not a rule.
Meta ads: not reachable read-only — skipped.

## 2026-12-15 — reel-coach (v21 kept; no new rule; label fix + 28 HTR / 1 OH updates + 3 OH rows)
Metricool pull 15 Dec 19:20 UTC (IGRE02 is UTC, +3 h). No normal HTR reel posted on 14 Dec (news ep43 never reached IG; 18:30 top5 not built at 59%; no 20:30). Today's 10:00 news (S$277,000 deposit scam) is < 24 h. The 15 Dec 18:30 guess (reel-check 84%) is neither published nor scheduled. So no new HTR row this run.
Updates: stream call 13 Dec 565 -> 1,306 FLEW on day 2 (reel-check 71% -> RIGHT). higher-lower 13 Dec 2,422. Pikachu fan-art news 13 Dec 237 (final, wrong). 28 rows refreshed.
OH: 3 new rows (SD-01 dare 13 Dec 18:07 98 views 3-s 20.0% · IB-07 guess 14 Dec 12:08 26 views · Magnificent Monsters offer 14 Dec 18:07 15 views). OH n=57, 0 flyers: its 100% means nothing.
LABEL FIX (shipped): stream last-pack hit/no-hit 28 Nov was series "guess" -> "stream-lastpack" (it is a non-price stream game, not the 3-card price guess). Walk-forward unchanged (96.4%, 26/26, FA 3) — fixes the series/fatigue input for the next guess and for any non-price test.

Walk-forward HTR IG, n=84 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v21 (after label fix) | 96.4% | 26/26 | 3 | FA market 4 Nov, HTR LAB 11 Dec, news 13 Dec ($4M fan art 10:04) |
| A non-price play-along (challenge, no $ on screen, series not a price game) x0.5 | 96.4% | 24/26 | 1 | REJECTED — loses stream call 13 Dec (1,306) and stream last-pack 28 Nov (1,533) |
| A2 same x0.6 | 97.6% | 26/26 | 2 | NOT SHIPPED — evidence is split 2 flops (market 4 Nov, HTR LAB 11 Dec) vs 2 flyers (stream call, last-pack); the gain is the threshold, not a pattern |
| A3 same x0.8 | 96.4% | 26/26 | 3 | no change |
| B extreme $3M+ floor capped at 25% before 12:00 | 97.6% | 26/26 | 2 | NOT SHIPPED — still moves ONE reel (13 Dec fan-art news); no other $3M+ number was ever posted before 12:00 |
Observation (now 3 of the last 7 evening reels): top10 chart 12 Dec, sealed rocket 12 Dec and stream call 13 Dec crossed 1,000 only on day 2. A 24-h «wrong» is not a verdict; read at 48 h before telling a maker a format failed.
Live (saved % before posting, last 30 days): 24 checked · 87.5% (21/24) · 15/16 flyers · FA 2 · 13 posted without a check. Gate 70%: 17 scored 70%+, 2 did not fly (race top5 87% -> 349; HTR LAB 71% -> 819).
Slot evidence: before 12:00 17 reels · median 261 · 0 flew · best 856 (news 21 Oct). 12–18 h 25 · median 336 · 4 flew. 18 h+ 42 · median 1,056 · 22 flew.
Trial Reels (shown to non-followers only; NOT in calibration.csv): 14 Dec 10 of 10 posted (15:45–23:15, built from the main chat). 8 read at 24 h+: hilo source — number-first «$879… والثاني أعلى ولا أقل؟» 1,375 and warning «لا تبيع كرتك قبل تعرف سعره!» 1,240 passed 1,000; dare 664, send 671. top10 26 Nov source — question 966 ≈ dare 960, warning 274, send 295 (none passed 1,000). 13 Dec copies at 48 h: countdown «٣ ثواني وتجاوب» 3,461 (best), dare 2,493, number-first 2,482. Observation (2 sources, 2 days, same week): number-first and warning openers placed top-2 on the hilo/guess sources both days; send-to-friend openers placed last 3 of 4 times. Not a rule yet (one week). 15 Dec: 0 trial reels posted.
Meta ads: not reachable read-only — skipped. vidIQ: not used this run (no new refs).

## 2026-12-16 — reel-coach (v22: evidence line only, no number changes; no new rule; 1 HTR + 2 OH rows, 13 updates)
Metricool pull 16 Dec 19:21 UTC (IGRE02 is UTC, +3 h). New HTR row: news 15 Dec 10:04 «عربون ٦ آلاف بس… وطلع بكروت بوكيمون بـ S$277,000» -> 210 views, 3-s 25.4%, reach 168, 0 sends, 0 saves; NO reel-checks doc (بدون فحص قبل النشر). The 15 Dec 18:30 guess never posted (no 20:30 either). 16 Dec 10:00 counterfeit news, 18:30 vs (check 91%) and 20:30 stream reel are all PUBLISHED but < 24 h — next run.
Updates (9 HTR rows from 8 Dec on; final-ish): higher-lower 13 Dec 2,432, sealed rocket 12 Dec 1,593 (11 sends), stream call 13 Dec 1,312, HTR LAB 11 Dec 830 (did not fly).
OH: 2 new rows (pixel deck guess 15 Dec 12:07 29 views; Naruto Mythos box offer 15 Dec 18:12 75 views) + 4 updates. OH n=59, 0 flyers, best ever 422: its 100% means nothing.

Walk-forward HTR IG, n=85 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v21 | 96.5% | 26/26 | 3 | FA market 4 Nov, HTR LAB 11 Dec, news 13 Dec ($4M fan art 10:04) |
| A face floor only from 12:00 | 96.5% | 26/26 | 3 | NOT SHIPPED — no change: no face reel was ever posted before 12:00 (0 reels on its side) |
| B hour_learn (learned hour factor) | 96.5% | 26/26 | 3 | no change |
| C extreme $ floor only at 12:00+ | 97.6% | 26/26 | 2 | NOT SHIPPED — 3rd run in a row it moves ONE reel (13 Dec fan-art news). 15 Dec S$277K is under the floor, so no 2nd reel yet |
| D bare price never extreme (mega off) | 96.5% | 25/26 | 2 | REJECTED — loses Pikachu $5M (8 Nov) |
SHIPPED (v22, not a rule): the face-floor reason now says where its evidence comes from when the reel is posted before 12:00. Why: the three 10:00 news reels scheduled 17–19 Dec carry 75% only through the face floor (without the face: 2%); face reels on record = 10 (8 flew), all at 13:00+; reels before 12:00 = 18, 0 flew. The number is unchanged (no reel to test it on); the maker and owner now see it is unproven for mornings. First real test: 16 Dec 10:00 counterfeit news and 17 Dec 10:00 Espeon (face).
Live (saved % before posting, last 30 days): 24 checked · 87.5% (21/24) · 15/16 flyers · FA 2 · 12 posted without a check. Gate 70%: 17 scored 70%+, 2 did not fly.
Slot evidence: before 12:00 18 reels · median 254 · 0 flew · best 856 (news 21 Oct). 12–18 h 25 · median 336 · 4 flew. 18 h+ 42 · median 1,056 · 22 flew.
Trial Reels 14 Dec at ~48 h (NOT in calibration.csv): 7 of 10 passed 1,000 (24-h read had 2). hilo source: all 5 passed — number-first «$879… والثاني» 1,386, warning 1,260, send 1,207, question 1,189, dare 1,157. top10 26 Nov source: dare «تحداك تعرف رقم ١» 1,221 ≈ hidden-#1 question 1,204; «وش أغلى كرت» 807, warning «شيّك كروتك» 773, send 741. Observation (3 sources, 2 days, one week): send-to-friend openers were last or 2nd-last on 3 of 4 sources; number-first led on the 2 price-game sources at 48 h. Late copies (21:00+) started lowest at 24 h but caught up by 48 h — compare Trial hooks at 48 h, not 24 h. 15–16 Dec: 0 trial reels posted.
Meta ads: not reachable read-only — skipped (the ad-video section the main chat asked for on 16 Dec cannot be filled: calibration_meta_ads.csv has 5 rows from 15 Nov only, no rows for salltak_noface_B5 or HTR_training_days_ad).

## 2026-12-17 — reel-coach (v22 kept; no new rule; 3 HTR + 2 OH rows, 12 updates, live_accuracy usage fix)
Metricool pull 17 Dec 19:25 UTC (IGRE02 is UTC, +3 h). 17 Dec 10:00 Espeon, 18:30 top10 binder, 20:30 stream hot-take all PUBLISHED (< 24 h, next run). Espeon's YouTube copy failed (YouTube daily upload quota).
New HTR IG rows (prelim 24h):
- news 16 Dec 10:06 «1,719,000 كرت بوكيمون مزيف انمسك في حاوية وحدة بميناء روتردام» -> 973 at ~36 h, 3-s 69.9% (best morning hold ever), reach 840, 1 send, 2 saves; NO reel-checks doc (بدون فحص قبل النشر). Best reel before 12:00 on record (old best 856), still under 1,000 — 48 h/7 d decides.
- vs 16 Dec 18:31 (Glaceon/Leafeon · Exodia/Left Leg · Mickey/Minnie) -> 1,375, 3-s 57.0%, reach 1,064, 1 send; reel-check 91% -> RIGHT.
- stream pit-wall 16 Dec 20:32 «الهِت طلع بأي باك؟» -> 353 at ~26 h, 3-s 62.7%, reach 280, 0 sends; reel-check 70% -> WRONG so far (re-read at 48 h; 3 of the last 7 evening reels flew on day 2).
OH: 2 new rows (Kuzan pixel guess 16 Dec 12:05 127 views 3-s 48.1%; ST-35 Sabo offer 18:08 29 views) + 3 updates. OH n=61, 0 flyers: its 100% means nothing.

Walk-forward HTR IG, n=88 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v22 | 95.5% | 27/27 | 4 | FA market 4 Nov, HTR LAB 11 Dec, news 13 Dec ($4M fan art 10:04), stream pit-wall 16 Dec (prelim) |
| A label: all stream-* series as one series «stream» | 94.3% | 26/27 | 4 | REJECTED — loses stream call 13 Dec (fatigue/series rate drags it to 21%) |
| B non-price stream reel x0.6 (after the face floor) | 95.5% | 27/27 | 4 | no change (HTR LAB 0.43, pit-wall 0.44 stay over 0.4) |
| B2 same x0.5 | 95.5% | 25/27 | 2 | REJECTED — loses stream last-pack 28 Nov (1,533) and stream call 13 Dec (1,319). Evidence still split 2 flyers / 2 flops (pit-wall prelim) |
| C platform (sends per reach): caption has no explicit share line («أرسله لخويك»/منشن) x0.7 | 87.5% | 19/27 | 3 | REJECTED — the notes only describe captions from mid-Nov on, so older flyers look «without a share line»; the column would need a real caption backfill first |
| C2 same x0.5 | 83.0% | 15/27 | 3 | rejected |
Observation (not a rule): non-price stream reels at 20:30 — flew: last-pack 28 Nov, call 13 Dec (day 2); flopped: HTR LAB 11 Dec, pit-wall 16 Dec (26 h). Re-test when pit-wall is final and the 17–19 Dec stream reels (hot-take, bloopers, first-card) have 48 h reads.
Observation (1 reel): a no-face morning news with a huge COUNT (1.7M fakes) and a bust story held 69.9% at 3 s and reached 840 — the morning slot is not dead for the right hook. Wait for its 7-day read before touching the hour cap.
SHIPPED (not a rule): 3 new + 9 updated HTR rows; 2 new + 3 updated OH rows; live_accuracy.py prints usage instead of crashing without arguments.
Live (saved % before posting, last 30 days): 26 checked · 84.6% (22/26) · 16/17 flyers · FA 3 · 13 posted without a check. Gate 70%: 19 scored 70%+, 3 did not fly (race top5 87%, HTR LAB 71%, pit-wall 70% prelim).
Slot evidence: before 12:00 19 reels · median 261 · 0 flew · best 973 (news 16 Dec, still growing). 12–18 h 25 · median 336 · 4 flew. 18 h+ 44 · median 1,056 · 23 flew.
Trial Reels: 0 posted 15–17 Dec (last batch 14 Dec). 14 Dec late copies at ~3 d: 741–817, none new over 1,000. 7-day refresh due 20–21 Dec.
Meta ads: not reachable read-only — skipped. vidIQ: not used this run (no new refs).

## 2026-12-18 — reel-coach (v22 kept; no new rule; live_accuracy waits 48 h before calling a flop; 3 HTR + 2 OH rows, 11 HTR + 11 OH updates)
Metricool pull 18 Dec 19:20 UTC (IGRE02 is UTC, +3 h). 18 Dec 10:00 / 18:30 / 20:30 not in the reels list yet (< 24 h) — next run.
New HTR IG rows (prelim):
- news Espeon 17 Dec 10:03 (face + «$1,952,000 على كرت Espeon واحد») -> 1,373 at ~39 h, 3-s 65.7%, reach 1,175, 5 sends, 5 saves; reel-check 75% -> RIGHT. First CHECKED reel before 12:00 to fly.
- top10 binder 17 Dec 18:33 («كرت Slowpoke عادي… بألف دولار؟!», 52.3 s) -> 852 at ~29 h, 3-s 58.8%, reach 668, 0 sends; reel-check 90% -> pending (48 h).
- stream hot-take 17 Dec 20:31 («البرامو مو زي الراير!») -> 692 at ~27 h, 3-s 62.1%, reach 552, 0 sends; reel-check 75% -> pending (48 h).
Updates: news Rotterdam 16 Dec 973 -> 1,120 at ~60 h = FLEW (no reel-check doc), first reel before 12:00 ever to pass 1,000; stream pit-wall 16 Dec 48-h read 547 -> did NOT fly, reel-check 70% WRONG (false alarm); vs 16 Dec 1,531.
OH: 2 new rows (yellow-leader pixel guess 17 Dec 12:10 120; ST-34 Katakuri offer 18:11 108) + 11 updates (Sabo 16 Dec 29 -> 104). OH n=63, 0 flyers, best ever 422: its 100% means nothing. Metricool returns OH again (brand 7513169).

Walk-forward HTR IG, n=91 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v22 | 92.3% | 28/29 | 6 | misses: Rotterdam news 16 Dec (2%, flew); FA market 4 Nov, HTR LAB 11 Dec, fan-art news 13 Dec, pit-wall 16 Dec, top10 binder 17 Dec (prelim), hot-take 17 Dec (prelim) |
| A hour_learn (learned hour factor) | 92.3% | 28/29 | 6 | no change |
| B hour_x 0.35 -> 0.5 | 91.2% | 28/29 | 7 | REJECTED (adds FA guess 15 Nov 16:00; Rotterdam still 3%) |
| B2 hour_x 0.6 | 91.2% | 28/29 | 7 | rejected |
| C new_series_prior 0.40 | 92.3% | 28/29 | 6 | no change |
| C2 new_series_prior 0.35 | 91.2% | 27/29 | 6 | REJECTED (loses vs 23 Oct) |
| D non-price stream reel x0.55 | 92.3% | 26/29 | 4 | REJECTED — loses stream last-pack 28 Nov and stream call 13 Dec |
| D2 same x0.5 | 93.4% | 26/29 | 3 | REJECTED — accuracy up but 2 flyers lost |
Observation (not a rule, 2 reels in one week): the morning slot has now produced 2 flyers — Rotterdam 16 Dec (count + bust story, no face, 1,120) and Espeon 17 Dec (face + $1.95M, 1,373). Both held 65%+ at 3 s. The hour cap still gives a no-face morning news ~2%; it caught Espeon only through the face floor. Re-test when a 3rd morning reel from another week flies.
Observation (non-price stream reels at 20:30): flew 2 (28 Nov, 13 Dec), flopped 2 final (11 Dec, 16 Dec) + 1 pending (17 Dec). Still split; re-test when hot-take, bloopers 18 Dec and first-card 19 Dec have 48-h reads.
SHIPPED (not a rule): live_accuracy.py now puts a checked reel that has not flown and is < 48 h old under «pending» instead of «wrong» (3 of the last 8 evening reels flew on day 2). Rows + updates above.
Live (saved % before posting, last 30 days): 27 checked · 85.2% (23/27) · 17/18 flyers · FA 3 · 2 pending (top10 binder 90%, hot-take 75%) · 12 posted without a check. Gate 70%: 20 scored 70%+, 3 did not fly (race top5 87%, HTR LAB 71%, pit-wall 70%).
Slot evidence: before 12:00 20 reels · median 266 · 2 flew · best 1,373 (Espeon 17 Dec). 12–18 h 25 · median 336 · 4 flew. 18 h+ 46 · median 952 · 23 flew.
Trial Reels: 0 posted 15–18 Dec (last batch 14 Dec, 10/10; lab blocked by 403 per its state doc). No new copy crossed 1,000 (14 Dec: 7 of 10 winners already noted). 7-day refresh due 20–21 Dec.
Meta ads: not reachable read-only — skipped. vidIQ: outlier search costs 5 credits and needs a yes per call — skipped in an unattended run.

## 2026-12-19 — reel-coach (v22 kept; no new rule; 3 HTR + 2 OH rows, 27 HTR + 3 OH updates)
Metricool pull 19 Dec 19:21 UTC (IGRE02 is UTC, +3 h). No 19 Dec reel in the list yet (< 24 h).
New HTR IG rows (prelim):
- deck guide 18 Dec 10:02 «ثمانية عشر ديسمبر… ديكين One Piece جديدة بالإنجليزي!» (face, no price) -> 960 at ~39 h, 3-s 58.8%, reach 813, 3 sends; reel-check 75% -> pending (48 h).
- envelope guess 18 Dec 18:34 «هذا الكرت انباع بمزاد في نوفمبر… وظرف واحد بس فيه سعره الصح!» -> 1,257, 3-s 58.1%, reach 1,068, 4 sends; reel-check 84% -> RIGHT.
- stream bloopers 18 Dec 20:31 «حاول ما تضحك… ثلاث لحظات من الستريم!» -> 1,218, 3-s 65.9%, reach 934, 0 sends; reel-check 75% -> RIGHT.
Updates: top10 binder 17 Dec 852 -> 1,155 and stream hot-take 17 Dec 692 -> 1,161 = both FLEW on day 2 (reel-checks 90% and 75% -> RIGHT). Espeon 1,396; Rotterdam 1,124; vs 16 Dec 1,547; pit-wall 554 final (wrong).
OH: 2 new rows (Yamato pixel guess 18 Dec 12:09 183; ST-27 Teach offer 18:09 27) + 3 updates. OH n=65, 0 flyers, best 423 — its 100% means nothing.

Walk-forward HTR IG, n=94 (FLY_P 0.4):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v22 | 93.6% | 32/33 | 5 | miss: Rotterdam news 16 Dec (2%); FA market 4 Nov, HTR LAB 11 Dec, fan-art news 13 Dec, pit-wall 16 Dec, deck guide 18 Dec (pending, 960) |
| A hour_x 0.35 -> 0.5 | 92.6% | 32/33 | 6 | REJECTED (also: the 3 morning reels at ~1,000 are all from one week, 16–18 Dec — fails the two-week test) |
| A2 hour_x 0.6 | 92.6% | 32/33 | 6 | rejected |
| B face_floor 0.40 / 0.50 | 93.6% | 32/33 | 5 | no change |
| C momentum off | 92.6% | 32/33 | 6 | REJECTED |
| D fatigue_days 3 | 90.4% | 30/33 | 6 | REJECTED |
| E extreme_usd 400000 | 93.6% | 32/33 | 5 | no change |
Observation (non-price stream reels at 20:30, now 4 flyers / 2 flops over 3 weeks): flew last-pack 28 Nov, call 13 Dec, hot-take 17 Dec, bloopers 18 Dec; flopped HTR LAB myth 11 Dec and pit-wall 16 Dec — both flops were guess games (true/false, which pack), the flyers were reactions/emotion except last-pack (a guess that flew). 2 reels on the flop side: not a rule yet.
Observation (mornings): 16, 17, 18 Dec at 10:00 = 1,124 · 1,396 · 960 (pending), all 3-s 58–70%; 13 and 15 Dec = 261 · 232 (3-s 59% / 26%). Waits for a second week before the hour cap is touched.
Live (saved % before posting, since 19 Nov): 31 checked · 87.1% (27/31) · 21/22 flyers · FA 3 · 1 pending (deck guide 75%) · 12 posted without a check. Gate 70%: 24 scored 70%+, 3 did not fly (race top5 87%, HTR LAB 71%, pit-wall 70%).
Slot evidence: before 12:00 21 reels · median 271 · 2 flew · best 1,396 (Espeon 17 Dec). 12–18 h 25 · median 336 · 4 flew. 18 h+ 48 · median 1,158 · 27 flew.
Trial Reels: 0 posted 15–19 Dec (last batch 14 Dec). Batches for 20 and 21 Dec (10 + 10) built and waiting for the owner's «نفّذ». 7-day refresh of 13/14 Dec copies due 20–21 Dec.
Meta ads: not reachable read-only — skipped. vidIQ: outlier search costs credits and needs a yes per call — skipped in an unattended run.

## 2026-12-20 — reel-coach (v22 kept; no new rule; 3 HTR + 2 OH rows, 18 HTR + 2 OH updates; live_accuracy.py reads "since <date>")
Metricool pull 20 Dec 19:25 UTC (IGRE02 is UTC, +3 h). 20 Dec 10:00 / 18:30 / 20:30 are PUBLISHED but not in the reels list yet (< 24 h) — next run.
New HTR IG rows (prelim, all under 1,000):
- news Mega Lucario 19 Dec 10:04 «ستة فبراير ألفين وسبعة وعشرين… Mega Lucario Z ex جاي!» (face, date, no money) -> 621 at ~36 h, 3-s 58.1%, reach 529, 0 sends, 2 saves; reel-check 75% -> pending. Its own doc said week-adjusted 3-4% (4th news+face in 4 days) and it went out anyway.
- sort vs 19 Dec 18:33 «ثلاث كروت… كلها فوق الألفين دولار!» -> 609 at ~29 h, 3-s 56.2%, reach 442, 0 sends, 4 saves; reel-check 91% -> pending. 3 days after vs 16 Dec; mid prices ($2–4K).
- stream first card 19 Dec 20:31 «تذكر أول كرت فتحته بحياتك؟» (Hitmontop) -> 256 at ~26 h, 3-s 51.8%, reach 210, 0 likes; reel-check 75% -> pending.
Updates: deck guide 18 Dec 960 -> 1,238 = FLEW at ~60 h (reel-check 75% -> RIGHT; 8 sends). Envelope guess 1,307, bloopers 1,320, Espeon 1,410, binder 1,159, hot-take 1,185.
OH: 2 new rows (Saturday pick-3 19 Dec 12:08 = 15 views; ST-36 Kid offer 18:07 = 36) + 2 updates (ST-27 Teach 18 Dec 27 -> 125). OH n=67, 0 flyers, best 423 — its 100% means nothing.

Walk-forward HTR IG, n=97 (FLY_P 0.4). The two 19 Dec evening reels (< 48 h) count as non-flyers here for now.
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v22 | 92.8% | 33/34 | 6 | miss Rotterdam 16 Dec (2%); FA market 4 Nov, stream-myth 11 Dec, fan-art news 13 Dec, pit-wall 16 Dec, sort vs 19 Dec (pending), first-card 19 Dec (pending) |
| A soft fatigue 3 d x0.5/0.6/0.7 (v12 knob, removed in v13 on 29 Nov) | 92.8% | 33/34 | 6 | no change (sort vs 0.94 -> 0.56, still over 0.4) — rejected |
| B stream quiz x0.5 (myth / pit-wall / last-pack / first-card = a game, not a reaction) | 94.8% | 32/34 | 3 | REJECTED — loses stream last-pack 28 Nov (flew). Accuracy up only by dropping a flyer |
| C hour_x 0.35 -> 0.5 | 91.8% | 33/34 | 7 | REJECTED (adds FA guess 15 Nov 16:00); the 3 morning flyers are still all from 16–18 Dec |
| D modest_usd 1500 | 90.7% | 31/34 | 6 | REJECTED |
| E momentum_x 0.5 | 91.8% | 32/34 | 6 | REJECTED |
| F template_repeat_days 2 / 4, new_series_prior 0.40, face_floor 0.40, edu_real_prior 0.40, momentum_days 3 | 92.8% | 33/34 | 6 | no change |
Observation (stream quiz vs reaction, 3 reels on the flop side from 2 weeks once first-card is final): flopped myth 11 Dec (843), pit-wall 16 Dec (554), first-card 19 Dec (256 at 26 h); flew last-pack 28 Nov (a guess), call 13 Dec, hot-take 17 Dec, bloopers 18 Dec (reactions). B fails only on last-pack. Re-test when first-card is final and one more stream quiz posts.
Observation (morning, now 3 flyers from one week): Rotterdam 1,124 · Espeon 1,410 · deck guide 1,238 (16–18 Dec), then Mega Lucario 621 (19 Dec, 4th face-news in 4 days). Waits for a second week before the hour cap is touched.
SHIPPED (not a rule): 3 + 2 new rows, 20 updates; live_accuracy.py accepts "since 2026-11-20" (it read the word "since" as the date and silently counted 0 rows).
Live (saved % before posting, last 30 days): 32 checked · 87.5% (28/32) · 22/23 flyers · FA 3 · 3 pending (news 75%, sort vs 91%, first-card 75%) · 10 posted without a check. Gate 70%: 25 scored 70%+, 3 did not fly (race top5 87%, HTR LAB 71%, pit-wall 70%).
Slot evidence: before 12:00 22 reels · median 273 · 3 flew · best 1,410 (Espeon 17 Dec). 12–18 h 25 · median 336 · 4 flew. 18 h+ 50 · median 1,110 · 27 flew.
Trial Reels: 0 of 10 posted 20 Dec (batches 20 + 21 Dec built, never scheduled — no «نفّذ»). 7-day read of 13/14 Dec copies: no change of order; 17 of 20 over 1,000 (best 3,588 «٣ ثواني وتجاوب: A ولا B ولا C؟»).
Meta ads: not reachable read-only — skipped. vidIQ: outlier search costs credits and needs a yes per call — skipped in an unattended run.


## 2026-12-21 — reel-coach (v23: pending reels are not flops + --planned week; no new rule; 3 HTR + 2 OH rows, 18 HTR + 4 OH updates)
Metricool pull 21 Dec 19:21 UTC (IGRE02 is UTC, +3 h). The 21 Dec reels are PUBLISHED but not in the reels list yet (< 24 h) — next run.
New HTR IG rows (prelim):
- news ep49 20 Dec 10:02 «كرت بوكيمون العادي زاد 52% هالسنة… وRiftbound نزل 61%!» (face, percentages only) -> 395 at ~36 h, 3-s 48.7%, reach 341, 0 sends, 0 saves; reel-check 75% -> pending.
- sealed time machine 20 Dec 18:31 «لو اشتريت بوكس بوكيمون بميّة وأربعة وأربعين دولار… كم يسوى اليوم؟» -> 1,406 at ~28 h, 3-s 53.3%, reach 1,164, 2 sends, 2 saves; reel-check 87% -> RIGHT.
- stream react split 20 Dec 20:34 «جالك زارد… كله ex» (real reaction) -> 839 at ~26 h, 3-s 66.8%, reach 702, 0 sends; reel-check 75% -> pending.
Final 48-h reads: sort vs 19 Dec 609 -> 1,328 = FLEW (91% RIGHT); first card 19 Dec 256 -> 570 = did NOT fly (75% WRONG); news Lucario 19 Dec 621 -> 782 at ~60 h = did NOT fly (75% WRONG).
OH: 2 new rows (green-leader guess 20 Dec 12:04 = 116; ST-25 Buggy offer 18:03 = 24) + 4 updates. 69 rows, 0 flyers, best 423 — its 100% means nothing.

SHIPPED (data handling, not a rule; no weight changed):
1. predict.py: a row under 1,000 whose last "Metricool pull" is < 48 h after posting is «pending». It still counts for spacing (fatigue, template repeat) but not for fly-rates, momentum or the walk-forward score. Found by the challenge agent: vs 23 Dec scored 54% on 21 Dec morning because sort vs sat at its 29-h read (609); with settled data it is 94%.
2. reel_score.py --planned YYYY-MM-DD:format:series[:face][:sealed] (repeatable): reels already scheduled before the one being checked. Replayed on the history that existed on 16 Dec: news 19 Dec 75% -> 3% (real 782), news 20 Dec 75% -> 3% (real 395 at 36 h). The template-repeat and fatigue rules were right; the checks made days ahead never saw the week. This does not change past live accuracy.

Walk-forward HTR IG (FLY_P 0.4):
| variant | n | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|---|
| v22 on 20 Dec data | 97 | 92.8% | 33/34 | 6 | before |
| v22, new rows, pending counted as flops | 100 | 93.0% | 35/36 | 6 | same rules, new data |
| v23, 2 pending rows not scored | 98 | 93.9% | 35/36 | 5 | SHIPPED — the +0.9 is only the unscored react split, NOT a better prediction |
Candidates (each alone, n=100):
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| A stream quiz x0.5 (myth / pit-wall / last-pack / first-card) | 95.0% | 34/36 | 3 | REJECTED — loses stream last-pack 28 Nov |
| A2 stream quiz x0.6 | 93.0% | 35/36 | 6 | no change |
| B learned stream-family rate (>= 3 rows) | 93.0% | 35/36 | 6 | no change |
| C face news with no $ number x0.5 | 93.0% | 35/36 | 6 | no change (template repeat already holds them) |
| D hour_x 0.5 / 0.6 | 92.0% | 35/36 | 7 | REJECTED |
| E hour_learn, momentum_days 3, momentum_rate 0.34, template_repeat_days 4 / 5, face_floor 0.40 | 93.0% | 35/36 | 6 | no change |
| F momentum off | 92.0% | 35/36 | 7 | REJECTED |
| G modest_usd 1500 | 91.0% | 33/36 | 6 | REJECTED |
| H new_series_prior 0.35 | 92.0% | 34/36 | 6 | REJECTED |
Observation (stream quiz, now 3 final flops from 2 weeks vs 1 flyer): myth 843, pit-wall 556, first card 570; last-pack flew 1,538. The evidence count passes the three-reel test, but the penalty that works also loses the flyer. Next quiz-type stream reels: GPS 29 Dec.
Observation (morning news back to back): 10:00 reels 16–20 Dec = 1,130 · 1,413 · 1,248 · 782 · 395 (pending). Views fell as the slot ran daily, but the last two also had no $ number and no story — the two causes cannot be separated yet.
Live (saved % before posting, last 30 days): 36 checked · 83.3% (30/36) · 24/25 flyers · FA 5 · 2 pending · 10 posted without a check. Gate 70%: 29 scored 70%+, 5 did not fly (race top5, HTR LAB, pit-wall, Lucario news, first card).
Slot evidence: before 12:00 23 reels · median 275 · 3 flew · best 1,413 (Espeon 17 Dec). 12–18 h 25 · median 336 · 4 flew. 18 h+ 52 · median 1,178 · 29 flew.
Trial Reels: 20 Dec 0 of 10 (never scheduled). 21 Dec batch is out today, first reads 22 Dec. No new copy crossed 1,000.
Meta ads: not reachable read-only — skipped. vidIQ: balance is fine but the outlier search asks for a yes per call — skipped in an unattended run.


## 2026-12-22 — reel-coach (v23 kept; no new rule; 3 HTR + 2 OH rows, 33 HTR + 2 OH updates)
Metricool pull 22 Dec 19:32 UTC (IGRE02 is UTC, +3 h). The 22 Dec reels are PUBLISHED but not in the reels list yet (< 24 h) — next run.
New HTR IG rows (prelim):
- news ep50 21 Dec 10:05 «159,156 نسخة… من كرت واحد بس!» (face, a count, not $) -> 1,185 at ~36 h, 3-s 60.6%, reach 1,041, 0 sends, 0 saves; reel-check 75% -> RIGHT. Walk-forward MISSES it (p=0.02: hour cap x fatigue, face floor blocked by template repeat).
- higher-lower 21 Dec 18:31 «Magic ضد Lorcana… كرت Lorcana أغلى ولا أرخص؟» -> 943 at ~25 h, 3-s 62.7%, reach 767, 0 sends; reel-check 82% -> pending.
- stream diary 21 Dec 20:31 «Pikachu متعبنا نفسيًا يا جماعة الخير!» -> 303 at ~26 h, 3-s 52.8%, reach 241; reel-check 75% -> pending.
Final 48-h reads: news ep49 20 Dec 437 = did NOT fly (75% WRONG); stream reactsplit 20 Dec 839 -> 1,314 = FLEW on day 2 (75% RIGHT).
OH: 2 new rows (naruto pixel guess 21 Dec 12:05 = 191; ST-30 offer 18:13 = 69). 70 rows, 0 flyers, best 423 — its 100% means nothing.

Walk-forward HTR IG, n=101 (FLY_P 0.4): v23 = 93.1% · 36/38 · FA 5 (misses: Rotterdam news 16 Dec 2%, ep50 news 21 Dec 2%; FA market 4 Nov, stream-myth 11 Dec, fan-art news 13 Dec, pit-wall 16 Dec, first card 19 Dec).
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v23 | 93.1% | 36/38 | 5 | — |
| A no fatigue for series "news" (fatigued news flew 5 of 24, unfatigued 2 of 8 — fatigue says nothing for daily news) | 93.1% | 36/38 | 5 | no change (both misses only move 2% -> 5%: the hour cap and template repeat still hold them) — not shipped |
| B template_repeat off | 91.1% | 37/38 | 8 | REJECTED (+3 FA: OP-18 19 Nov, Lucario 19 Dec, ep49 20 Dec) — and it would reverse v20 |
| C hour_x 0.5 | 92.1% | 36/38 | 6 | REJECTED |
| D hour_learn | 93.1% | 36/38 | 5 | no change |
| E fatigue_days 1 | 91.1% | 35/38 | 6 | REJECTED |
| F A + B | 91.1% | 37/38 | 8 | REJECTED |
| G momentum off | 92.1% | 36/38 | 6 | REJECTED |
Observation (big COUNT hook, no $, at 10:00): Rotterdam «1,719,000 كرت مزيف» 16 Dec 1,132 and ep50 «159,156 نسخة» 21 Dec 1,185 both flew, both scored 2% walk-forward, from two different weeks. Only 2 reels — one short of the three-reel test. Big-$ mornings without a count did not fly (fan-art $4,026,000 13 Dec 271; S$277,000 15 Dec 238). Next count-led news decides it.
Observation (morning news run, now 6 days): 16–21 Dec = 1,132 · 1,421 · 1,250 · 797 · 437 · 1,185 → 4 of 6 flew. The two that did not were the only ones with no shock number at all (release date; percentages). The hour cap (24 reels before 12:00, 4 flew, all 16–21 Dec) still rests on a cluster from one run of days.
Live (saved % before posting, since 22 Nov): 39 checked · 82.1% (32/39) · 26/27 flyers · FA 6 · 2 pending (higher-lower 82%, stream diary 75%) · 10 posted without a check. Gate 70%: 32 scored 70%+, 6 did not fly.
Slot evidence: before 12:00 24 reels · median 296 · 4 flew · best 1,421 (Espeon 17 Dec). 12–18 h 25 · median 336 · 4 flew. 18 h+ 54 · median 1,180 · 30 flew.
Trial Reels 21 Dec (10 of 10 posted, Metricool has a permalink for each): only 3 return numbers — 12:00 «Gengar VMAX ولا Rayquaza VMAX؟ صوّت» 1,353 (3-s 54.6%), 19:30 «Jinx ولا Zed؟ عندك ثواني» 490, 21:30 «$576 و Dumbo؟ آخر جولة» 1,359 (3-s 67.0%). The other 7 show 0 views and no 3-s rate in Metricool (not estimated). Winners: hilo1213 -> cold open on the last round; vs1124 -> two-option vote. No 22 Dec batch (lab push 403).
Meta ads: not reachable read-only — skipped. vidIQ: outlier search asks for a yes per call — skipped in an unattended run.


## 2026-12-23 — reel-coach (v23 kept; no new rule; 3 HTR + 2 OH rows, 24 HTR + 3 OH updates)
Metricool pull 23 Dec 19:25 UTC (IGRE02 is UTC, +3 h). 23 Dec reels are < 24 h — next run.
New HTR IG rows (prelim):
- news ep51 22 Dec 10:02 «كرت Beerus بقوة 60,000 🔥» (face; a game stat, not $ and not a count of copies) -> 428 at ~36 h, 3-s 56.4%, reach 377, 0 sends, 1 save; reel-check 75% -> pending (will be WRONG unless it triples by 48 h).
- guess jumps 22 Dec 18:33 «كروت نطّت بسعرها في 2026… تقدر تخمّن كم صارت اليوم؟» + JAN $2,669 -> TODAY $4,141 -> 1,267 at ~28 h, 3-s 55.3%, reach 1,065; reel-check 83% -> RIGHT.
- stream rate10 22 Dec 20:32 «والله جالك Hit!» + Lycanroc + «كم تعطي هالسحبة من ١٠؟» -> 300 at ~26 h, 3-s 48.5% (lowest of the week), reach 252; reel-check 75% -> pending.
Final 48-h reads: higher-lower 21 Dec 943 -> 1,238 FLEW on day 2 (82% RIGHT); stream diary 21 Dec 303 -> 594 did NOT fly (75% WRONG).
OH: 2 new rows (donut pixel guess 22 Dec 12:03 = 181, 3-s 55.6%; IB-07 Rayleigh offer 18:05 = 39). 72 rows, 0 flyers, best 423 — its 100% means nothing.

Walk-forward HTR IG, n=104 (FLY_P 0.4): v23 = 92.3% · 38/40 · FA 6 (misses: Rotterdam news 16 Dec 2%, ep50 news 21 Dec 2%; FA market 4 Nov, stream-myth 11 Dec, fan-art news 13 Dec, pit-wall 16 Dec, first card 19 Dec, stream diary 21 Dec). The drop from 93.1% is one more stream false alarm (diary), not a rule change.
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v23 | 92.3% | 38/40 | 6 | — |
| A stream reel that opens on a question/game x0.5 (last-pack, myth, pit-wall, first card, rate10) | 94.2% | 37/40 | 3 | REJECTED — loses last-pack 28 Nov (same result as 20 Dec; rule needs flyers caught to stay) |
| C learned stream-family rate as a cap (>= 3 past stream rows, Laplace) | 92.3% | 38/40 | 6 | no change (family rate ~0.6 stays above 0.4) |
| D stream-family momentum: last 2 stream reels both flopped -> x0.65 | 92.3% | 38/40 | 6 | no change |
Observation (stream opener): question/game openers 1 flew of 5 (last-pack 1,538; myth 846, pit-wall 558, first card 581, rate10 300 pending); reaction/statement openers 4 of 5 (call 1,338, hot take 1,195, bloopers 1,360, react split 1,351; diary 594). Three weeks, enough reels — but the only penalty that removes the false alarms also loses the one question flyer. Kept as a note to the content maker, not a rule.
Observation (big number at 10:00): Beerus «60,000» (a power stat) did not fly (428). The two count-led mornings that flew were copies/fakes counts (Rotterdam 1,719,000; ep50 159,156). Still 2 reels for the count rule. ep53 24 Dec 10:00 «ثلاث نسخ… كل وحدة بأكثر من مليون دولار» scores 2% (hour cap) — it is the third test.
Live (saved % before posting, last 30 days): 38 checked · 78.9% (30/38) · 28/29 flyers · FA 7 · 2 pending (news ep51 75%, stream rate10 75%) · 10 posted without a check. Gate 70%: 35 scored 70%+, 7 did not fly.
Slot evidence: before 12:00 25 reels · median 317 · 4 flew · best 1,424 (Espeon 17 Dec). 12–18 h 25 · median 336 · 4 flew. 18 h+ 56 · median 1,216 · 32 flew.
Trial Reels 21 Dec at 48 h: 12:00 «Gengar VMAX ولا Rayquaza VMAX؟ صوّت» 1,360 · 19:30 «Jinx ولا Zed؟ عندك ثواني» 490 -> 1,319 (new winner on day 2) · 21:30 «$576 و Dumbo؟ آخر جولة» 1,413. The other 7 still show 0 views in Metricool (not estimated). 22 Dec: no batch. 23 Dec: the 20 Dec batch went out today, first reads next run.
Meta ads: not reachable read-only — skipped. vidIQ: balance 1,939 but the outlier search asks for a yes per call — skipped in an unattended run.


## 2026-12-24 — reel-coach (v23 kept; no new rule; 1 HTR + 2 OH rows, 21 HTR + 3 OH updates)
Metricool pull 24 Dec 19:35 UTC (IGRE02 is UTC, +3 h). 24 Dec reels are < 24 h — next run.
New HTR IG row (prelim):
- news ep52 23 Dec 10:04 «$1,375,000 على بوكس بوكيمون واحد مقفول من 1999!» -> 170 at ~37 h, 3-s 43.9% (lowest since Nov), reach 139, 0 sends, 1 save. NO reel-checks document before posting (11th «بدون فحص»). A shock $ on an iconic sealed box still died at 10:00.
- 23 Dec 18:30 and 20:30: no Instagram reel at all (Metricool shows only the news + 10 Trial Reels; nothing scheduled for 24–26 Dec 18:30/20:30 either). The vs (94%) and stream-reply (75%) checks for 23 Dec never went out.
Final 48-h reads: news ep51 Beerus «60,000» 574 (75% WRONG, false alarm); stream rate10 576 (75% WRONG, false alarm); guess jumps 1,371 (83% RIGHT).
OH: 2 new rows (pixel guess Ace 23 Dec 12:10 = 26; ST-28 offer 18:08 = 36). 72 scored rows, 0 flyers — its 100% means nothing.

Walk-forward HTR IG, n=106 (FLY_P 0.4): v23 = 91.5% (97/106) · 38/40 · FA 7. Errors: 5 of the 7 false alarms are 20:30 stream reels (myth, pit-wall, first card, diary, rate10); misses = 10:00 news 16 Dec and 21 Dec.
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v23 | 91.5% | 38/40 | 7 | — |
| S stream reel with edit score (score_estimate) < 64 x0.5 | would drop pit-wall + rate10 | 38/40 | 5 | REJECTED before shipping — only 2 reels below 64 (fails the 3-reel test) and the cut sits right under last-pack (64); over all evening rows the score has no link to flying (the 9,831 vs scored 59) |
| G hour_learn (hour penalty learned from rows) | 91.5% | 38/40 | 7 | no change |
| T template_repeat_days 2 / 4 | 91.5% | 38/40 | 7 | no change |
| L relabel every stream-* reel from challenge to opening (label rule: challenge = real play-along) | 89.6% | 36/40 | 7 | REJECTED — loses stream-call and hot take (old 5 openings were all Oct flops) |
| L2 relabel only the non-game stream reels | 91.5% | 38/40 | 7 | no change |
Observation (stream opener, now 6 weeks of data): question/game openers 1 flew of 5 (last-pack only), reaction/statement openers 4 of 5. Same as 23 Dec; still no rule that keeps last-pack.
Observation (sealed news at 10:00): $1,375,000 box 170 — the sealed-news floor rests only on 13:00 posts (UPC 1,488, $1.17M box 1,430). 1 morning reel against it; watch ep53 (Pikachu Illustrator x3, 24 Dec 10:00, checked at 2%).
Live (saved % before posting, last 30 days): 40 checked · 75.0% (30/40) · 28/29 flyers · FA 9 · 11 posted without a check. Gate 70%: 37 scored 70%+, 9 did not fly (4 of the 9 are 75% stream reels, 3 are 75% morning news scored on 16 Dec).
Slot evidence: before 12:00 26 reels · median 296 · 4 flew · best 1,425 (17 Dec news). 12–18 h 25 · median 336 · 4 flew. 18 h+ 56 · median 1,220 · 32 flew.
Trial Reels 23 Dec (the 20 Dec batch, 10 of 10 posted per Metricool permalinks): only 2 return numbers — 17:00 «الجولة الأخيرة أصعب وحدة… توصل لها وأنت ٢ من ٢؟» 613 (3-s 60.0%, reach 468) and 21:30 «Blue-Eyes ولا Stardust Dragon؟ صوّت قبل تشوف الجواب» 544 (3-s 61.6%, reach 413); the other 8 show 0 views (not estimated). Same two hook types led on 21 Dec (cold open on the last round 1,413 / 1,319; two-option vote 1,360). Source guess_2026-11-29: all 5 hooks show 0 — no verdict possible.
Meta ads: not reachable read-only — skipped. vidIQ: tools present but the outlier search asks for a yes per call — skipped in an unattended run.


## 2026-12-25 — reel-coach (v24 SHIPPED: no big-$/sealed floor before 12:00; 1 HTR + 2 OH rows, 24 HTR + 4 OH updates)
Metricool pull 25 Dec 19:25 UTC (IGRE02 is UTC, +3 h). 25 Dec news (10:00, fan-art «٢,٠٤٠,٠٠٠ دولار») is < 24 h — next run; Metricool scheduler shows it PUBLISHED on IG, YouTube copy ERROR (daily upload quota).
New HTR IG row (prelim): news ep53 24 Dec 10:03 «Pikachu Illustrator انباع ٣ مرات فوق المليون دولار بأقل من ١٢ يوم!» -> 189 at ~36 h, 3-s 54.8%, reach 150, 0 sends, 0 saves; reel-check 2% -> RIGHT (pending 48 h).
24 Dec 18:30 and 20:30: no IG reel (stream exam 71% and the 23 Dec vs never went out). 25 Dec 20:30 stream ritual (75%) not in Metricool's scheduler or analytics by 22:20.
Final reads: ep52 sealed box 177 (~60 h, no check). 7-day: 18 Dec guess 1,328, bloopers 1,363, deck-guide 1,254.
OH: 2 new rows (YGO box guess 24 Dec 12:12 = 33; ST-24 offer 18:06 = 21); Yamato offer 23 Dec 36 -> 134. 76 rows, 0 flyers — its 100% means nothing.

Walk-forward HTR IG n=107: v23 = 90.7% (97/107) · 38/40 · FA 8. New FA vs yesterday: ep52 sealed box at 10:00 lifted to 60% by the sealed-news floor (learned only from 13:00 posts).
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v23 | 90.7% | 38/40 | 8 | — |
| A every floor (face, extreme, sealed) off before 12:00 | 90.7% | 36/40 | 6 | REJECTED — loses 17 Dec ($1,952,000 + face) and 18 Dec deck-guide (face) |
| A2 extreme + sealed floors off before 12:00, face floor kept | 92.5% | 38/40 | 6 | KEPT (v24) |
| B face floor learned from the same series family (stream-*) | 90.7% | 38/40 | 8 | no change |
| C A2 + fly_p 0.45 | 91.6% | 37/40 | 6 | REJECTED (loses a flyer) |
Three-reel test for A2: morning big-$/sealed reels without a face = fan-art $4,026,000 13 Dec (273), sealed box $1,375,000 23 Dec (177), Pikachu Illustrator x3 24 Dec (189 at 36 h; read again at 48 h — revert v24 if it flies) -> 0 of 3, weeks of 13 Dec and 20 Dec. The only morning big-$ flyer (17 Dec, 1,429) had Hadi's face and stays caught. Not the reverse of a rule from the last 14 days (v19 sealed floor 7 Dec, extreme floor Nov; v22 16 Dec rejected this for resting on one reel — now three).
Observation (count-led morning hook): Rotterdam 1,132 and ep50 1,185 flew, ep53 (count of sales + $1M) 189 did not -> 2 of 3, no rule.
Observation (stream opener): unchanged — question/game openers 1 of 5 flew, reaction openers 4 of 5. 25 Dec ritual opens on a question («فيه أحد غيري ينفخ على الباك؟»).
Live (saved % before posting, last 30 days): 38 checked · 76.3% (29/38) · 27/27 flyers · FA 9 · 10 posted without a check · ep53 2% pending (will be RIGHT). Gate 70%: 36 scored 70%+, 9 did not fly.
Slot evidence: before 12:00 27 reels · median 275 · 4 flew · best 1,429 (17 Dec). 12–18 h 25 · median 336 · 4 flew. 18 h+ 56 · median 1,220 · 32 flew.
Trial Reels 23 Dec batch at 48 h: 17:00 «الجولة الأخيرة أصعب وحدة… توصل لها وأنت ٢ من ٢؟» 613 -> 1,194 (WINNER, cold open on the last round — leads for the 3rd batch running), 21:30 «Blue-Eyes ولا Stardust Dragon؟ صوّت قبل تشوف الجواب» 544 -> 918; other 8 still 0 views in Metricool (not estimated). No batch 24–25 Dec (lab push 403).
Meta ads: not reachable read-only — skipped. vidIQ: outlier search asks for a yes per call — skipped in an unattended run.


## 2026-12-26 — reel-coach (v24 kept; no new rule; 1 HTR + 1 OH row, 17 HTR + 14 OH updates)
Metricool pull 26 Dec 19:22 UTC (IGRE02 is UTC, +3 h). 26 Dec news ep55 (10:00, 3 Neo boxes $1,450,000) is < 24 h — next run.
New HTR IG row (prelim): news ep54 25 Dec 10:04 «٢,٠٤٠,٠٠٠ دولار على رسمة معجب لبيكاتشو!» -> 179 at ~36 h, 3-s 57.2%, reach 153, 0 sends, 0 saves. NO reel-checks document before posting (بدون فحص). 4th morning big-$ reel without a face under 300 (v24 side: fan-art 273, sealed 184, ep53 202, ep54 179).
Final 48-h read: ep53 Pikachu Illustrator x3 = 202 -> reel-check 2% RIGHT. 7-day reads: 19 Dec news 807, sort vs 1,346, first card 599 (final, unchanged verdicts).
Posting gap: no IG reel at 18:30 or 20:30 from 23 Dec to 26 Dec (4 evenings). 26 Dec 18:30 top10 (93%) and 20:30 sealed forecast (87%) not in Metricool's scheduler or analytics; nothing scheduled for 27 Dec (guess 86%, 10:00 pricechart). No maker commits in the repo since 24 Dec 08:57.
OH: 1 new row (pixel guess Buggy 25 Dec 12:04 = 114); no 18:00 offer reel on 25 Dec. 77 rows, 0 flyers — its 100% means nothing.

Walk-forward HTR IG n=108 (1 pending): v24 = 92.6% (100/108) · 38/40 · FA 6. FA: 5 are 20:30 stream reels lifted by the face floor (myth, pit-wall, first card, diary, rate10) + market 4 Nov; misses: 10:00 news 16 Dec (Rotterdam) and 21 Dec (ep50).
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v24 | 92.6% | 38/40 | 6 | — |
| C1 any reel with another reel earlier the same evening (<= 3 h) x0.5 | 90.7% | 31/40 | 1 | REJECTED — loses 7 flyers (the 2-reel evening is not what kills the stream reel: reactsplit, bloopers, hot take, call all flew 2 h after an 18:30 reel) |
| C1b same, stream reels only | 93.5% | 34/40 | 1 | REJECTED — loses 4 flyers |
| C1c same, face reels only | 92.6% | 33/40 | 1 | REJECTED |
| C1d any reel, x0.65 | 92.6% | 38/40 | 6 | no change |
| C2 evening opener with a question mark: floor = learned rate (platform signal: a direct question invites replies/sends) | 92.6% | 38/40 | 6 | no change (evening question openers 14/20 flew, but the FA stream reels are already above 0.4) |
| C2b same as a ratio vs all evening rows | 92.6% | 38/40 | 6 | no change |
| C3 count-led 10:00 news («نسخة/مرات») floor 0.45 | 92.6% | 39/40 | 7 | REJECTED by the three-reel test — only 2 reels on its side (Rotterdam 16 Dec, ep50 21 Dec); ep53 (count of sales) 202 against it |
Observation (stream reels at 20:30): 5 flew / 5 did not since 11 Dec; no pre-posting feature in the CSV separates them (hour, gap to the 18:30 reel, question opener, face all equal). The face floor gives them 71-75%; the honest number for this family is about 50%. Needs a new pre-posting feature (chase-card value on frame 1?) logged by the content maker before a rule can be tested.
Live (saved % before posting, last 30 days): 38 checked · 76.3% (29/38) · 26/26 flyers · FA 9 · 11 posted without a check. Gate 70%: 35 scored 70%+, 9 did not fly.
Slot evidence: before 12:00 28 reels · median 274 · 4 flew · best 1,429 (17 Dec). 12–18 h 25 · median 336 · 4 flew. 18 h+ 56 · median 1,223 · 32 flew.
Trial Reels: no batch posted since 23 Dec. videos/trials/2026-12-26 (top10_2026-11-26 + hilo1213, 10 files) pushed 26 Dec 06:11 but nothing in trial-lab docs or Metricool. 23 Dec batch at ~3 days: last round 1,195 (winner, note already sent), Blue-Eyes vote 919; the other 8 still 0 in Metricool (not estimated).
Meta ads: not reachable read-only — skipped. vidIQ: outlier search asks for a yes per call — skipped in an unattended run.


## 2026-12-27 — reel-coach (v25 SHIPPED: ask-opener cap for 20:30 stream reels; 1 HTR + 2 OH rows, 18 HTR + 2 OH updates)
Metricool pull 27 Dec 19:20 UTC (IGRE02 is UTC, +3 h). 27 Dec: NO IG reel in any slot (10:00, 18:30, 20:30) and nothing scheduled in Metricool for 28 Dec (news ep56 checked 3%; top5 28 Dec gate-fail 61%; stream surgery 27 Dec / player 28 Dec rechecked honestly at 60%).
New HTR IG row (prelim): news ep55 26 Dec 10:03 «٣ بوكسات Neo مقفولة انباعت بـ $1,450,000! أي بوكس تختار؟» -> 559 at ~36 h, 3-s 36.9% (lowest of the month), reach 489, 1 send, 3 saves. NO reel-checks document (بدون فحص). Best of the five morning big-$ reels without a face (273, 184, 202, 179, 559) but under 1,000 — v24 side holds (5 of 5).
Updates: ep54 214 (final 48 h+), ep53 215, ep52 194; 7-day: 20 Dec reels final (news 451, guess 1,506, reactsplit 1,432).
OH: 2 new rows (three-leaders vote 26 Dec 12:07 = 113, 3-s 23.2%; ST-33 Kuzan offer 18:08 = 51). 79 rows, 0 flyers — its 100% means nothing.

New column `opener` (stream reels only, pre-posting, set by the maker): ask = the first line asks the VIEWER to answer/guess/rate; react = his real line/reaction/statement. Labelled from the hook text already in the CSV: ask = lastpack 28 Nov (flew), myth 11 Dec, pitwall 16 Dec, firstcard 19 Dec, rate10 22 Dec; react = call, hottake, bloopers («إيش سويت أنا؟» is him talking to himself, not a question to the viewer), reactsplit (all flew), diary (did not).
Walk-forward HTR IG n=109 (1 pending): v24 = 92.7% (101/109) · 38/40 · FA 6.
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v24 | 92.7% | 38/40 | 6 | — |
| A1 stream ask-opener: cap at learned ask rate (Laplace, >= 3 known rows), after the face floor | 93.6% | 38/40 | 5 | KEPT (v25) — rate10 fixed; firstcard lands on 40% (still a FA) |
| A2 same with the raw rate k/n | 94.5% | 38/40 | 4 | REJECTED — unsmoothed rate on 3–4 rows is a fit, not a rule |
| A3 ask opener x0.6 when the learned rate < 50% | 92.7% | 38/40 | 6 | no change |
| B stream-family momentum (last stream reels 2–6 days old mostly flopped -> x0.65 after floors) | 92.7% | 38/40 | 6 | no change |
Three-reel test for A1: 4 reels on its side (myth 11 Dec, pitwall 16 Dec, firstcard 19 Dec, rate10 22 Dec) from 3 weeks (7, 14, 21 Dec); 1 against (lastpack 28 Nov, which the learned cap never touches because it came first). Not the reverse of any rule from the last 14 days (v24 25 Dec = morning floors; C2 26 Dec rejected, not shipped). Caveat written down: the ask/react label was assigned after the results; it is defined from the opening line only, so the maker can set it before posting (reel_score --opener ask|react).
Platform signal: Instagram ranks Reels on watch time and sends per reach (about.instagram.com/blog/announcements/instagram-ranking-explained; creators.instagram.com/grow/reels-tips) — a viewer asked a question before the reel gives a reason to care swipes in the first seconds (ask openers average 3-s rate 54.4% vs react 59.7% in these rows).
Live (saved % before posting, last 30 days): 36 checked · 75.0% (27/36) · 24/24 flyers · FA 9 · 11 posted without a check. Gate 70%: 33 scored 70%+, 9 did not fly.
Slot evidence: before 12:00 29 reels · median 275 · 4 flew · best 1,429 (17 Dec). 12–18 h 25 · median 336 · 4 flew. 18 h+ 56 · median 1,223 · 32 flew.
Trial Reels: no batch since 23 Dec (lab push 403, 9th time; 26 Dec batch built but not schedulable). 23 Dec batch at ~4 days: last round 1,195 (winner, note sent 25 Dec), Blue-Eyes vote 921; other 8 still 0 in Metricool (not estimated).
Meta ads: not reachable read-only — skipped. vidIQ: outlier search asks for a yes per call — skipped in an unattended run.


## 2026-12-28 — reel-coach (v25 kept; no new rule; 0 new HTR rows, 2 OH rows, 16 HTR + 13 OH updates)
Metricool pull 28 Dec 19:30 UTC (IGRE02 is UTC, +3 h). 27 and 28 Dec: NO normal-slot IG reel on HTR (10:00, 18:30, 20:30) — 2nd and 3rd empty day in a row. Nothing scheduled for 29 Dec at 10:00 / 18:30 / 20:30 (CH-20261229-1830-guess was checked 86% but is not in Metricool). 29 Dec has 10 TRIAL_REEL posts scheduled (11:00–22:30, created 28 Dec 20:47 from the owner's account) with no TR-20261229 documents in trial-lab.
Updates (48 h+ / 7 days): ep55 Neo boxes 559 -> 593 (3-s 37.4%, 1 send, 4 saves; final, did not fly), ep54 214 -> 223, ep53 215 -> 217, ep52 195; 7-day finals 21–22 Dec unchanged verdicts (guess jumps 1,413, rate10 621, diary 644, ep50 1,246).
OH: 2 new rows (Luffy/Ace brothers pixel guess 27 Dec 12:07 = 45, 3-s 21.4%; SD-01 Set Sail offer 18:08 = 54). Kuzan offer 51 -> 133 at 48 h. 80 rows, 0 flyers — its 100% means nothing.

Walk-forward HTR IG n=110: v25 = 93.6% (103/110) · 38/40 · FA 5 (unchanged; ep55 scored as a correct «ما بيفلير»).
| variant | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v25 | 93.6% | 38/40 | 5 | — |
| A template_repeat_days 2 (ep50 21 Dec face news is blocked by the face template 18 Dec) | 93.6% | 38/40 | 5 | no change — ep50 is also 1–2 days after face news 19 and 20 Dec (both flopped), so the block is right |
| A' template_repeat_days 1 / 4 | 91.8% / 93.6% | 38/40 | 7 / 5 | REJECTED / no change |
| B face_floor 0.40 / 0.50 | 93.6% | 38/40 | 5 | no change (learned rate is used once >= 3 face rows) |
| C daily news exempt from fatigue (news is daily by the owner's schedule, so every episode gets x0.35 and only 9 of ~30 news rows feed the rate) | 93.6% | 38/40 | 5 | no change — the before-18:00 hour penalty decides alone (0.02 -> 0.04) |
| D face floor learned from the same series family | 93.6% | 38/40 | 5 | no change |
| E stream reels as one series (family fatigue + family rate) | 91.8% | 34/40 | 3 | REJECTED — loses 4 flyers (reactsplit, bloopers, hottake, call all came one day after another stream reel) |
Observation (morning question hook): 10:00 reels whose first line asks a question flew 2 of 4, but both flyers had Hadi's face (17 Dec, 18 Dec deck guide); without a face 0 of 2 (ep54 223, ep55 593). The face, not the question, is the signal — no rule.
Observation (ep55): the choice question «أي بوكس تختار؟» brought the best saves of the five faceless morning big-$ reels (4 saves, 1 send) but the lowest 3-s rate of the month (37.4%): the question sat after a long number line.
Live (saved % before posting, last 30 days): 35 checked · 74.3% (26/35) · 23/23 flyers · FA 9 · 11 posted without a check. Gate 70%: 32 scored 70%+, 9 did not fly.
Slot evidence: before 12:00 29 reels · median 275 · 4 flew · best 1,429 (17 Dec). 12–18 h 25 · median 336 · 4 flew. 18 h+ 56 · median 1,223 · 32 flew.
Trial Reels: no batch posted 24–28 Dec. 23 Dec batch at ~5 days: last round 1,195 (winner, note sent 25 Dec), Blue-Eyes vote 921; other 8 still 0 in Metricool (not estimated). 29 Dec batch of 10 is in Metricool's scheduler — read it on 30–31 Dec.
Meta ads: not reachable read-only — skipped. vidIQ: outlier search asks for a yes per call — skipped in an unattended run.


## 2026-12-29 — v26 SHIPPED: real rate per kind and time, everything measured at 70%, and gate.py (owner: «صلّح الفاحص», no reel unchecked or under 70% is scheduled, a weak reel is improved until it passes)
What was wrong
1. The pass mark in this log was 0.40, the makers' gate is 0.70. Every variant that moved a reel from 75% to 57% was written down as "no change" (face floor per series family: tested 25 and 28 Dec, "no change" both times). fly_p is now 0.70 in the profile, so walk-forward and live_accuracy.py judge at the mark the makers use.
2. The recurring 75% was the pooled rate of all face reels, applied over the hour, fatigue and series rules. From 17 Dec: 12 reels got 75%, 6 flew.
3. The walk-forward 93.6% (v25) is measured on the reels its 25 versions were tuned on. The saved % before posting is the honest number: 73.5% since 29 Nov.
Model (rules.model = "cell"): account -> kind (play-along / stream / news / ...) -> kind + time of day -> series (play-alongs) or opening line (streams), each pulled to the level above by 3 pseudo-posts, last 45 days, never surer than (flew+1)/(posts+2). Kept: same series within 2 days x0.35, number under $800 x0.5, busy 1-3 s x0.7. Gone for HTR Instagram: face / extreme-number / sealed-news / new-series / explainer floors, momentum, hour factor (the time of day is in the rate itself). v25 rules stay in the profile as rules_v25. Other platforms are untouched (same numbers before and after).
Same 34 reels that had a saved % before posting, 29 Nov - 22 Dec + 24 Dec, each predicted only from earlier reels (the $800 rule counted only after 4 Dec, when it was written):
| | passed 70% | flew | did not | flyers held back | overall right |
|---|---|---|---|---|---|
| saved % at the time (live) | 31 | 22 | 9 | 0 of 22 | 73.5% |
| v26 walk-forward | 16 | 14 | 2 (top5 1 Dec, stream diary 21 Dec) | 8 of 22 | 70.6% |
| v25 walk-forward (tuned on these reels) | 23 | 20 | 3 | 2 of 22 | 85.3% |
So: of the reels it passes, 88% flew instead of 71%. OVERALL ACCURACY DID NOT IMPROVE and 90% overall is not reached: streams (5 of 10) and morning news (3 of 12) are coin-flips with what is known before posting, and v26 says so instead of 75%. v26 is a walk-forward number, not a live one: judge it on the reels posted from 29 Dec on.
Choices tested once, not tuned further: window none/45/30 days and 1/2/3 pseudo-posts (passes 16-21 of 54, never more than 2 of them flops, whatever the choice; 45 and 3 had the lowest log-loss); face as an extra level for news (worse Brier, not used).
What the rows say since 24 Nov: play-along in the evening 20 of 21 flew (median 1,512). Stream 5 of 10. News before 12:00 3 of 12. News 12-18 2 of 8. No play-along was posted between 22 Dec and 29 Dec.
Trial copies (calibration_trials.csv, new): first copy batch of a source 19 of 25 reached 1,000; second batch 2 of 15. On 21 and 23 Dec ten copies went out each day and only 3 and 2 were shown to anyone (the others read 0-2 views, reach 0-1; four of them return 1-2 views, so Metricool does read them). gate.py: a source copied before fails, at most 3 copies a day.
gate.py: check (one reel, says what to change), audit (the whole Metricool schedule; no saved record = fail; every % is recomputed against the week as it stands), fill (what can pass in a slot). Exit 1 = do not schedule. Tests: test_gate.py.
Next runs: compare variants at 0.70, report live accuracy first, and do not add a rule for a single reel. Log each batch of trial copies in calibration_trials.csv after 48 h.


## 2026-12-29 (night) — reel-coach (v26 kept; no new rule; 1 HTR row + 7 updates, 2 OH rows + 11 updates)
Metricool pull 29 Dec 19:21 UTC (IGRE02 is UTC, +3 h). New HTR IG row: news ep56 28 Dec 10:03 «عشرة مليار كرت بوكيمون… انطبعت في سنة وحدة بس!» -> 397 at ~36 h, 3-s 51.5%, reach 349, 0 sends, 1 save; reel-check 3% (news-ep56-20261228) -> right so far (pending until 48 h). 28 Dec 18:30 / 20:30 empty. 29 Dec: news 10:00 (UPS 52 packs, no reel-checks doc and no gate record), guess 18:30 (gate 91%) and heat-check 20:30 (gate 91%) published — read them on 30 Dec. TikTok and YouTube copies of the 29 Dec news show ERROR in Metricool (YouTube: daily upload quota).
OH: 2 new rows (ST-34 pick one 28 Dec 12:07 = 27, 3-s 17.4%; Magnificent Monsters offer 18:08 = 25). 82 rows, 0 flyers.
Walk-forward HTR IG n=110 at the 70% mark: v26 = 75.5% (83/110) · 14/40 · FA 1 · of those it passed 93% flew. Since 29 Nov: 75.6% (34/45) · 14/24 · FA 1.
| variant (each alone, walk-forward, judged at 0.70) | accuracy | flyers caught | false alarms | decision |
|---|---|---|---|---|
| baseline v26 | 75.5% | 14/40 | 1 | — |
| K2 stream opener record used from 2 settled reels (not 3) | 76.4% | 15/40 | 1 | REJECTED — the one gain is bloopers 18 Dec alone (a rule for one reel), and it loosens v25's 3-row minimum shipped 27 Dec (reverse inside 14 days) |
| K3 play-along series record over all time (not 45 days) | 75.5% | 14/40 | 1 | no change |
| K4 platform signal: last reel of the same series kept < 50% past 3 s -> x0.75 | 75.5% | 14/40 | 1 | REJECTED — no verdict changes, Brier worse (0.145 -> 0.147) |
| K4b same at < 55% | 73.6% | 12/40 | 1 | REJECTED — loses 2 flyers |
Observation (share trigger, platform signal "sends per reach"): no normal-slot reel in the CSV opens with «أرسله لخويك»; it sits in the caption body only. The three trial copies that opened with it (21 Dec 11:04, 23 Dec 10:06 and 19:32) got 0 views — not shown at all, so they say nothing about the line. Cannot be tested until a normal-slot reel opens with it.
Observation (where v26 still misses): evening play-alongs on 2 Dec sat at 0.67-0.68 (thin record then), and react-opener streams before they had 3 settled reels (call 0.47, hottake 0.49, bloopers 0.59). Both resolve as records grow; no rule.
Live (saved % before posting, since 29 Nov): 34 checked · 73.5% (25/34) · 22/22 flyers · FA 9 · 11 posted without a check (+ 29 Dec news). Gate 70%: 31 scored 70%+, 9 did not fly.
Slot evidence: before 12:00 30 reels · median 296 · 4 flew · best 1,429 (17 Dec). 12–18 h 25 · median 336 · 4 flew. 18 h+ 56 · median 1,223 · 32 flew.
Trial Reels: 29 Dec batch — 1 of 10 posted (TR-20261229-01, 11:00, under 24 h); 02–10 are drafts by the owner. Gate had given the copy 20% (source copied before). Nothing to read yet.
Meta ads: not reachable read-only — skipped. vidIQ: outlier search asks for a yes per call — skipped in an unattended run.

## 2026-12-30 (night) — reel-coach (v26 kept; gate.py fix for Trial-Reel sources SHIPPED; 3 HTR + 2 OH rows, 8 HTR + 13 OH updates)
Metricool pull 30 Dec 19:35 UTC (IGRE02 is UTC, +3 h). New HTR IG rows: news ep57 29 Dec 10:04 «موظف UPS أخذ ٥٢ باكت…» 282 at ~36 h, 3-s 52.1%, reach 206 — NO reel-checks doc (بدون فحص قبل النشر); guess 29 Dec 18:32 «ثلاث كروت مجموعها فوق $7,000…» 675 at ~28 h, 3-s 44.8% (gate 91%, pending 48 h); heat-check higher-lower 29 Dec 20:34 «Latios نطّ من $1,119 إلى $1,998…» 748 at ~26 h, 3-s 60.8% (gate 91%, pending). Finals: ep56 434 (did not fly, check 3% right), ep55 608, guess jumps 22 Dec 1,418 (7 d), rate10 627 (7 d). 30 Dec: no IG reel in analytics yet (20:30 sealed forecast shows PUBLISHED in the planner).
OH: 2 new rows (red-hair pixel guess 48, Naruto Mythos 24 packs 43); 86 rows, 0 flyers — 100% means nothing.
Live (saved % before posting, since 30 Nov): 35 checked · 74.3% (26/35) · 22/22 flyers · FA 9 · 11 posted without a check (+ ep57 29 Dec).
Walk-forward HTR IG n=111 at 0.70: v26 = 75.7% (84/111) · 14/40 · FA 1.
| variant (each alone, walk-forward, 0.70) | accuracy | flyers | FA | decision |
|---|---|---|---|---|
| baseline v26 | 75.7% | 14/40 | 1 | — |
| L1 account prior 0.50 instead of 0.35 (`cell_prior`) | 75.7% | 14/40 | 1 | no change — no verdict moves |
| L2 drop the play-along evidence cap (k+1)/(n+2) (`cell_cap: false`) | 78.4% | 17/40 | 1 | REJECTED by the 14-day rule: the cap shipped 29 Dec in v26; removing it is its reverse. Gains are 3 reels from 2 weeks (top10 26 Nov 0.64→0.73, vs 27 Nov 0.69→0.81, top10 2 Dec 0.68→0.81) — re-test after 12 Jan if it still holds |
predict.py now reads `cell_prior` and `cell_cap` from the rules (defaults = v26 behaviour, numbers unchanged).
SHIPPED (not a rule, a gate bug from trial-lab 30 Dec): gate.py TRIAL_REEL check accepted any short name. `--source top10` passed 73% though it is top101126 (copied twice before → 20%), and `pricetag1201` passed with no reel behind it. Now check and audit fail a source with no play-along row in calibration.csv and suggest the real names. test_gate.py: 4 new asserts, all pass.
Observation (platform signal, sum vs single jump): guess 29 Dec opened on a SUM of three prices → 3-s 44.8%, the lowest evening guess since Nov; heat-check same night opened on one card's jump in a week → 60.8%. One pair only; wait for 3 reels.
Trial Reels: 29 Dec only TR-01 posted (11:06, top101126 batch 2) → 1 view, reach 1 at ~35 h. No batch 30/31 Dec (repo upload 403). Logged in calibration_trials.csv.
Slot evidence: before 12:00 31 reels · median 282 · 4 flew · best 1,429. 12–18 h 25 · median 336 · 4 flew. 18 h+ 58 · median 1,184 · 32 flew.
Meta ads: not reachable read-only — skipped. vidIQ: outlier search not run in an unattended run.

## 2026-12-31 (night) — reel-coach (v26 kept; no new rule; 1 HTR row + 47 updates, 2 OH rows + 8 updates, 3 platform reference rows)
Metricool pull 31 Dec 19:35 UTC (IGRE02 is UTC, +3 h). 48-h reads: guess 29 Dec 18:32 «ثلاث كروت مجموعها فوق $7,000…» 675 -> 1,260 (FLEW on day 2, 3-s 50.1%, reach 1,053, 1 send, 5 saves, 3 comments) and heat-check 29 Dec 20:34 «Latios نطّ من $1,119 إلى $1,998…» 748 -> 1,261 (FLEW on day 2, 3-s 61.3%, reach 1,073, 0 sends, 1 save) — gate 91% RIGHT on both. ep57 29 Dec final 310 (did not fly, بدون فحص قبل النشر). New row: sealed forecast 30 Dec 20:31 «بوكس بوكيمون واحد صار بسعر سيارة…» 332 at ~26 h, 3-s 47.0%, reach 253, 1 send, 0 saves — gate 91%, pending 48 h, very likely the first false alarm of v26 live. 30 Dec had no 10:00 news and no 18:30 reel (vs checked 94% not posted).
OH: 2 new rows (Naruto last box pick 30 Dec 12:11 = 47; Sabo offer 18:06 = 37); 88 rows, 0 flyers — 100% means nothing.
Walk-forward HTR IG n=114 at 0.70: v26 = 76.3% (87/114) · 16/42 · FA 1 (was 75.7% · 14/40 — the two 29 Dec flyers were caught).
| variant (each alone, walk-forward, 0.70) | accuracy | flyers | FA | decision |
|---|---|---|---|---|
| baseline v26 | 76.3% | 16/42 | 1 | — |
| M1 cell_days 30 (45 now) | 78.1% | 18/42 | 1 | REJECTED — the 2 gains are both 2 Dec (guess 0.67→0.75, top10 0.68→0.75): one week, 2 reels; log-loss over all rows worse (0.4634 → 0.4645) |
| M1' cell_days 60 | 76.3% | 16/42 | 1 | no change |
| M2 platform signal "hook clarity": play-along whose first line is a statement, not a question the viewer answers, x0.75 | 73.7% | 13/42 | 1 | REJECTED — loses 3 flyers (guess 18 Dec, vs 19 Dec, heat-check 29 Dec all opened on a statement and flew) |
| M2' same x0.85 | 76.3% | 16/42 | 1 | no change, Brier worse (0.1411 → 0.1457) |
| M3 fatigue_days 3 / 1 | 74.6% / 76.3% | 14 / 16 | 1 / 1 | REJECTED / no change |
| M4 modest_usd 500 / 1000 | 75.4% / 75.4% | 16 / 15 | 2 / 1 | REJECTED |
Observation (sum vs single jump, 30 Dec): closed — the sum opener (guess 29 Dec) also flew on day 2.
Observation (sealed opener, 1 reel): sealed flyers 12 Dec (1,651) and 20 Dec (1,513) opened on the OLD low price as a question («لو اشتريتها بـ 144 دولار؟»); 30 Dec opened on «صار بسعر سيارة» with no number → 332. Public outliers agree (platform_refs.csv: Sylveon box '2013: $20' 123K, box tag '2021: $120' 206K). One reel against: wait for 3.
Live (saved % before posting, since 1 Dec): 37 checked · 75.7% (28/37) · 24/24 flyers · FA 9 · 11 posted without a check (all morning news). Gate 70%: 33 scored 70%+, 9 did not fly. Pending: sealed 30 Dec 91% -> 332.
Slot evidence: before 12:00 31 reels · median 310 · 4 flew · best 1,439 (17 Dec). 12–18 h 25 · median 336 · 4 flew. 18 h+ 59 · median 1,251 · 34 flew.
Trial Reels: no batch 30–31 Dec (lab push 403 again on 31 Dec). TR-20261229-01 at 48 h: 1 view, reach 1 (written to trial-lab).
vidIQ: outlier search run (5 credits, balance 1,509): 3 rows added to platform_refs.csv. Meta ads: not reachable read-only — skipped.

## 2027-01-01 (night) — reel-coach (v26 kept; no new rule; live_accuracy.py argument fix SHIPPED; 1 HTR row + 7 updates, 2 OH rows + 2 updates)
Metricool pull 1 Jan 2027 19:30 UTC (IGRE02 is UTC, +3 h). 48-h read: sealed forecast 30 Dec 20:31 «بوكس بوكيمون واحد صار بسعر سيارة…» 332 at 26 h -> 1,228 (FLEW on day 2, 3-s 48.9%, reach 1,071, 2 sends) — gate 91% RIGHT, not a false alarm. 7-day finals: guess 29 Dec 1,269, heat-check 29 Dec 1,276, ep54 239. New row: top10 Hyperia City 31 Dec 20:35 «سندريلا بـ936 دولار، وهي مو رقم ١…» 251 at ~26 h, 3-s 52.8%, reach 135, avg watch 4.9 s (lowest avg watch of any evening play-along), 0 sends, 0 saves — gate 91%, pending 48 h; posted on New Year's Eve. 31 Dec had no 10:00 news and no 18:30 reel (top5 Kai'Sa checked 77%, not posted). 1 Jan vs 18:30 and piece-guess 20:30 are under 24 h: read tomorrow.
OH: 2 new rows (last puzzle 31 Dec 12:11 = 28, 3-s 53.8%; Katakuri 18:14 = 12, 3-s 18.2%); 90 rows, 0 flyers — 100% means nothing.
Live (saved % before posting, last 30 days since 2 Dec): 35 checked · 77.1% (27/35) · 24/24 flyers · FA 8 · 11 posted without a check (all morning news). Gate 70%: 32 scored 70%+, 8 did not fly (3 news, 5 streams, all 11–22 Dec). Pending: top10 31 Dec 91% -> 251.
Walk-forward HTR IG n=115 at 0.70: v26 = 76.5% (88/115) · 17/43 · FA 1 · Brier 0.1399 (was 76.3% · 16/42 — the sealed flyer was caught).
| variant (each alone, walk-forward, 0.70) | accuracy | flyers | FA | Brier | decision |
|---|---|---|---|---|---|
| baseline v26 | 76.5% | 17/43 | 1 | 0.1399 | — |
| N1 evening cell split 18–19 h / 20 h+ (four time slots) | 74.8% | 15/43 | 1 | 0.1436 | REJECTED — loses vs 1 Dec and sealed 12 Dec; the thinner cells pull evening play-alongs under 70% |
| N7 evidence cap (k+1)/(n+2) on every kind's cell, not only play-alongs | 76.5% | 16/43 | 0 | 0.1383 | REJECTED — removes the stream-diary 21 Dec false alarm but also holds back the stream-reactsplit 20 Dec flyer; 2 reels, one week; flyers go down |
SHIPPED (not a rule, a tool bug): live_accuracy.py read "--help" (or any non-date) as the start date and printed every row ever as "since --help" (49 checked · 79.6%), a number that looks like the live figure but is not. Now -h/--help prints usage and a non-date stops with a message. Numbers for valid calls unchanged; test_gate.py ok.
Observation closed (sealed opener, 31 Dec): the sealed reel that opened on a statement with no number ALSO flew on day 2 (1,228). The observation had one reel and now has none: dropped.
Observation (New Year's Eve, 1 reel): top10 31 Dec had avg watch 4.9 s and reach 135 at 26 h, far under every evening play-along since Nov. Holiday night, one reel: no rule; read it at 48 h.
Slot evidence: before 12:00 31 reels · median 316 · 4 flew · best 1,439 (17 Dec). 12–18 h 25 · median 336 · 4 flew. 18 h+ 60 · median 1,240 · 35 flew.
Trial Reels: no new batch since 29 Dec (only TR-01 posted; 1 view, reach 1). Nothing new to read.
Meta ads: not reachable read-only — skipped. vidIQ outlier search not run this time (3 refs added 31 Dec).
