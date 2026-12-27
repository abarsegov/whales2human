# Could the two tags' disagreements explain the failed movement forecast?

DVW-01 to 03 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · Measurement audit on previously studied Dominica records

**The eleven observed disagreements could erase at most 0.39% of the extra squared error in the fixed forecasts.** All came from a single day. The paired records leave the two groups accounting for 90% of the total error increase unchecked. The planned test of stability across encounters was inconclusive.

[Protocol before pairing](https://github.com/abarsegov/whales2human/blob/0df6721f6b43271b33f7a5c4579aaa5823273631/experiments/deadline-views-plan.md) · [Clocks](deadline-views.txt) · [Agreement](dvw-compare.txt) · [Loss bounds and refits](dvw-bound.txt) · [Original forecast](deadline-depth.md)

## What counted as agreement?

Suppose the first two marks were 300 ms apart. By 600 ms from the start, had the tag recorded a third? Each annotation sets its own deadline from its own first gap. We checked this yes/no answer for openings attributed to another whale. The forecast target is a log transformation of the size of the wearer's vertical acceleration over seconds two to four after onset, estimated from pressure. The baseline already has depth and movement history, the first gap and recent marked activity. We reused the [original folds and weights](deadline-depth-plan.md).

[#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074) uses multiple click times when finding repeats. Starting from its pairs could favor agreement. [#3447](https://github.com/DenisSergeevitch/whales2human/pull/3447) masked click three in five-click calls and compared the order across calls. Here we used only the **first timestamp** to match each row. Neither gap, call length, wearer assignment nor movement entered the link rule.

On each same-day tag pair we held alternating five-minute blocks of the alphabetically first tag aside. We estimated the clock difference on the remaining blocks using a peak in start-time differences against the full other record. Five of 20 fits passed the prespecified checks. With a 200 ms tolerance we retained only pairs where neither onset had any other possible match. Two independently written programs agreed on all five sets of links, including both control shifts.

Of 396 candidate links, 275 were isolated and 274 of those also appeared in #3074. Moving the clock by 30 seconds in either direction left nine isolated links each way. That clears our plausibility check. It does not establish that the two marks refer to the same animal or even the same call. We reused second-tag starts during clock fitting. These are offline comparisons of existing annotations.

## One day supplied every matched test case

We could compare 127 of 819 forecasts. They represent 87 distinct links, with 40 used in both directions. All were on 31 March 2015. There were no ties or missing second intervals among these comparisons.

| Original deadline | Other tag late | Other tag on time |
| --- | ---: | ---: |
| Late | 40 | 6 |
| On time | 5 | 76 |

Agreement was 116/127 (91.34%), versus 54.02% expected for random reassignment within date. Both classes cleared 80%. The threshold of two linked groups with at least ten cases each **failed**. With the day's group removed, zero comparable forecasts remained. If every missing comparison could be made, the possible count of agreements spans 116 to 808 out of 819.

The fraction was 44/49 within 10 ms of the deadline and 72/78 farther away. At 100 ms matching tolerance it was 54/61, at 400 ms 114/121. Wider tolerances can remove ambiguous pairs. Restricting the catalog to isolated endpoints gave 170/179. The one main link absent from the catalog accounts for two of the eleven disagreements.

## How much could 11 changes buy?

Mean squared error was .619530 with history and .633326 after adding the timing bit. Keeping the trained predictors fixed, we allowed an observer who knew the outcome to select the lower squared error independently on each disputed forecast. With fixed positive weights, the largest possible reduction is the sum of the positive weighted improvements. Exhausting all 2,048 subsets confirmed that bound. Allowing separate choices on the two directions of a link gives the observer extra freedom.

| Permitted changes on held data | Best MSE | Difference from history |
| --- | ---: | ---: |
| None | .633326 | +2.227% |
| Any subset of the 11 disagreements | .633273 | +2.218% |
| Any of the 127 paired decisions, including agreements | .632800 | +2.142% |
| Any of the 819 decisions | .590797 | −4.638% |

Only five observed switches help. Together they remove .00005328 of the .01379570 excess. Even allowing changes to every matched bit in the more permissive catalog panel of 179 decisions leaves a 1.395% loss. Across the entire panel of 819, the 13 most favorable switches fall short, while 14 could break even. This last number measures leverage with the answers in hand. It estimates neither an error rate nor achievable prediction.

The comparison leaves a large blind spot. Group 61 contributes .006399 and group 91 contributes .006030 of the original .013796 excess. Neither had a paired held forecast in the main check. All 11 disagreements fell in group 78, where the bit had slightly helped overall. The [pressure fault on 119b](https://github.com/DenisSergeevitch/whales2human/pull/3815) at 1,021.2–1,021.3 s is already in the [pinned mask](../tools/s06.py). [DPL](deadline_depth.py) rejects overlapping pressure inputs and outcomes with a one-second margin on each side.

**Separate training sensitivity.** Substituting every available partner decision, including on earlier training dates, changed 11 of the 819 held bits and one of the 69 training-only bits. Refitting on the original schedule gave a 2.49% loss. The narrower and wider matches gave losses of 2.65% and 2.60%. Isolated catalog links gave 2.48%. These replacements use a second full annotation in hindsight. They keep the first gap, issue time, eligibility and pressure features unchanged. They place no general bound on retraining with different openings or corrected clocks.

The observed deadline differences alone cannot rescue the fixed forecast. Correlated annotation errors, unobserved discrepancies on the remaining 692 decisions, source attribution and uncertainty in movement measurements remain open. A stronger check needs independent marks and synchronized movement on other dates, especially the high-loss groups. No inference about perception, caller identity or response follows.

## Replay

Use the external files and Python environment in the [DPL instructions](deadline-depth.md#replay). Set D to the directory containing s.csv and S06. From this fork revision, use a clean archive to preserve the pinned LF digests.

```sh
set -eu
tmp=$(mktemp -d)
git -c core.autocrlf=false archive HEAD tools/s06.py tools/coda-pairs.csv \
  experiments/heard-call.sha256 experiments/behaviour-labels/deployments.csv \
  experiments/nose-axis/stays.csv experiments/deadline_depth.py \
  experiments/dpl_forecast.py experiments/dpl_check.py \
  experiments/deadline_views.py experiments/dvw_reference.py \
  experiments/dvw_compare.py experiments/dvw_bound.py | tar -xf - -C "$tmp"
python3 -E -B "$tmp/experiments/deadline_views.py" "$tmp" "$D"
python3 -E -B "$tmp/experiments/dvw_reference.py" "$D/s.csv"
python3 -E -B "$tmp/experiments/dvw_compare.py" "$tmp" "$D"
python3 -E -B "$tmp/experiments/dvw_bound.py" "$tmp" "$D"
```

[S19A](../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project, retagged by Assayag, Gero, Paradise and Diamant. [S06](https://doi.org/10.17632/msvscjgtfp.2) by Jacobs et al., v2 CC BY 4.0. [T-3074](../tools/coda-pairs.md) by @lemonleks, S06 masks and DPL source credits as linked above. Aggregate results only. A separate Codex worker implemented the decimal clock verification.
