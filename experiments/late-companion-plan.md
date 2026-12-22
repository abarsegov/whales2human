# LC-02 · Does a late click on A warn that B is about to pause?

22 December 2026 UTC · @abarsegov with OpenAI Codex

I have seen the [late-click association](https://github.com/boris-timofeenko/whales2human/blob/5744e649eb1773869625fd288db5cbe699f8960b/theories/current/late-click.md) by @boris-timofeenko, [#1762](https://github.com/DenisSergeevitch/whales2human/pull/1762) on the final intervals of a series and the [checker](https://github.com/boris-timofeenko/whales2human/blob/5744e649eb1773869625fd288db5cbe699f8960b/experiments/late-click/check.py) for [#1767](https://github.com/DenisSergeevitch/whales2human/pull/1767). Our [LC-01](lc1.txt) retained a median ratio of 3.82 for a pause on the **same tag** using ten prior intervals. [#775](https://github.com/DenisSergeevitch/whales2human/pull/775) and [#799](https://github.com/DenisSergeevitch/whales2human/pull/799) did not transfer tempo and widening gaps to another tag over ten seconds. [NG-01](https://github.com/abarsegov/whales2human/blob/2dc5e22a2facff33506074c87653b8c0cab360a5/experiments/next-tag-gap.md) failed to transfer pauses already underway. The new question is whether a click that is already late, before an established pause, gives B advance warning at its current click.

**Prediction.** If the warning transfers beyond the whale's own rhythm and persistent dive context, a late click on A should predict higher risk of a ≥3 s gap following B's current click, improving held-out log loss both over B's own lateness and over an older A cue. A positive own-tag control but a failed cross-tag rule would separate useful information about the same animal's next gap from a transferable forecast. All dates reused. Exploratory analysis without a discovery or independence claim.

## Data and clocks

Use the source and clock restrictions of [the #1755 plan](https://github.com/AndreyBobrov/whales2human/blob/696253c0f50e5d799fc388c293a342afa9d718c3/experiments/one-sonar/plan.md) and [builder](https://github.com/AndreyBobrov/whales2human/blob/696253c0f50e5d799fc388c293a342afa9d718c3/experiments/one-sonar/score.py), including @Danikanik's [clocks and hunt definitions](https://github.com/AndreyBobrov/whales2human/blob/696253c0f50e5d799fc388c293a342afa9d718c3/experiments/companion-stop/companion_stop.py) and [groups](https://github.com/AndreyBobrov/whales2human/blob/696253c0f50e5d799fc388c293a342afa9d718c3/experiments/hunt-together/hunt_together.py). Original [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt by Tiago A. Marques and the DTAG field and annotation teams. SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. After the header read whitespace-separated row, second, tag, depth. Strip tag quotes, read times and depths as float64 (NA depth NaN), sort unique times within tag keeping the first depth. Use these groups with seconds added to the local tag time, forming every ordered pair inside each row in turn.

| Deployment | Suffix and shift |
| --- | --- |
| sw14_119 | a 0, b 1870.17 |
| sw15_061 | b 0, c 3833.84 |
| sw15_078 | a 0, b 1224.22, c 2466.84 (c through 16316 local inclusive) |
| sw15_078 | c 2466.84 (c from 16376 local inclusive), d 3053.39 |
| sw15_090 | a 0, b 1449.72 |
| sw15_091 | a 0 (from 6432 local inclusive), b 2011.47 |
| sw18_140 | a 0, b 2093.46 |
| sw21_215 | a 0, b 13570.05 |
| sw02_254 | a 11h09m24s, b 10h28m51s, c 10h34m15s. All from 15h20m00s on the shared clock inclusive |
| sw19_241 | a 0, b 4230 |
| far sw17_182 | a 0, b 1283 |
| far sw17_186 | a 0, b 21907 |

Otherwise require local seconds ≥0. Compute intervals from retained **local** times before adding the shifts to query the other stream. Do not splice across groups. Distinct B triggers can repeat across A partners on one date. In every fit exclude the entire held encounter including every direction.

## Eligibility

1. In each retained list, call an interval usual if 0.2–2.5 s inclusive. At every click compute consecutive usual intervals ending there. Require ≥10 on B at trigger t (including the just-ended interval). Trigger depth is finite and ≥200 m. Require t+3 ≤ the last listed B time. A real outcome is the first B interval after the trigger ≥3 s, counting **every** other interval as negative. No future gap eligibility, future speed, dive length or retrospective silence condition.
2. On the common clock take the last A click at or before c = t−3 s and separately c−60 s. At **both** cutoffs, require that click to be no older than 2.5 s, with finite depth ≥200 m and ≥10 consecutive usual intervals completed. Require t ≤ last listed A time as a coverage proxy. No other censoring. The clocks and lists were estimated offline. Three seconds is a buffer against shared detections within the 2.5 s clock screen of #1755, not a known transmission time.
3. Use the #1767 checker warning at all three marks, strictly latest interval >1.05 times median of the preceding five (excluding the latest). For B also record the same ratio for the penultimate interval shifted back one click.

## Comparisons and decision

Merge sw15_090 and sw15_091 in one held group following the [encounter caution in #1744](https://github.com/DenisSergeevitch/whales2human/pull/1744). Other dates stand alone. Fit four nested logistic models on all other near groups and evaluate the entire held group. Training weights are one per directed trigger. Sum negative log likelihood plus half the squared slopes. Do not penalize the intercept. No other standardization. Solve by Newton with backtracking. Stop on nonconvergence or inconsistent labels.

- Base R uses an intercept, natural log of B's consecutive usual count and its square, depth of B in thousands of m and its square, log median of B's ten latest intervals and log((ninth minus second smallest of ten)/median + .01).
- Own B adds the binary warning on B and the natural log ratios on B for the last and penultimate interval, clipped to [−.5,.5] with their squares, following #1767. Old S adds only the A warning from the minute-earlier cutoff to that model. Current N adds the specified current A warning to S.
- Give mean per-row log loss (natural units) by group, then average groups equally. Give gains R−B, B−N and S−N per 1,000 forecasts. Show state counts, current A coefficients, Brier score, group signs, omissions from the held scores, and a descriptive t interval across the group differences S−N (two-sided 95%, df groups−1). The interval does not handle overlapping training sets, unobserved encounters or adaptive choice of hypothesis.
- Require ≥6 supported near groups and support on every near group (both outcomes and both current A warning states). Require R−B positive on average and on at least two thirds of groups as a positive control. A support or positive-control failure is inconclusive. For cross-tag support require both B−N and S−N positive in the same two thirds of groups (round up), both positive on average and under every single-group score omission, and a positive current A slope on at least two thirds of training folds. Otherwise this cross-tag rule fails.

## Challenges and audits

- Refit separately with 21 prior intervals for all three marks as implemented by #1767, with zero A buffer (c = t, potentially affected by simultaneous copies), and with 15 s buffer. Recompute opportunities. For a duplicate-trigger challenge retain only B triggers with exactly one eligible A in the primary sample. Test the two far dates with one model trained on all primary near opportunities. Give raw warned and unwarned counts broken down by B warning. Never pool these challenges to rescue a failed rule.
- Verify the A lookups on a deterministic subsample by bisect on the prefixes, compare the direct horizon label against the gap label, and compare raw late flags with sorted five-gap medians. Check held-group exclusion and a fixed synthetic positive case. Use eight groups with 4,000 rows each from default_rng(176702). Per group draw six independent standard-normal baseline columns, five standard-normal own columns, independent stale and current Bernoulli(.2) indicators, then Bernoulli outcomes with log odds −3 + first own column + 1.5 times current A. Require mean gains R−B, B−N, S−N positive with all current slopes positive.

Shared phase, missed clicks, tag clocks and cue eligibility can all alter scores without a response. A duration shift outside these filters might still matter. The tag detects a click, without telling us which other whale heard it.
