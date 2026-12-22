# NG-01 · Does an elapsed gap on A help predict the very next interval on B?

22 December 2026 · @abarsegov with OpenAI Codex

**Prediction.** If pauses on one tag warn of a new pause on its companion beyond shared slow state and the companion's own history, an indicator for five elapsed seconds without a listed A click should raise forecast risk and lower held-date log loss for the gap after B's current click, even after allowing for A's state one minute earlier.

This is exploratory. [#1755](https://github.com/DenisSergeevitch/whales2human/pull/1755) compared gaps already in progress. Our [OS-01/02](hunt-phase.md) found strong attenuation with local rates, and terminal overlap hinged on one 2021 date. I know those results, the author's new phase comparison and the direction of the following results. [#775](https://github.com/DenisSergeevitch/whales2human/pull/775) and [#799](https://github.com/DenisSergeevitch/whales2human/pull/799) found that transferring tempo or widening gaps hurt forecasts of the next ten seconds, including intervals over 1.5 s. [#832](https://github.com/DenisSergeevitch/whales2human/pull/832) predicted after an interval was already overdue. [#1141](https://github.com/DenisSergeevitch/whales2human/pull/1141) had sparse first long intervals. [#1229](https://github.com/DenisSergeevitch/whales2human/pull/1229) concerned hunt ends, [#1255](https://github.com/DenisSergeevitch/whales2human/pull/1255) neighbours on landers. Here every eligible B click triggers one prediction before the new gap is known. No new dates, confirmatory significance, or inference that the animals heard each other.

## Inputs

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

Otherwise retain local times ≥0. Never join a tag across groups. Times are float64 in seconds after adding shifts. Absolute timestamps and recording periods use the tag lists, not recordings known to be continuous. No retrospective hunt, future depth, gap-bracketing or overlap test for eligibility. Clocks and tag assignments were developed offline on these reused records.

## Prospective cutoffs

At each B click t, use A through c = t−3 s, to avoid seeing a copy of the trigger close in time. A second view uses c−60. The three-second buffer exceeds the 2.5 s matching tolerance of #1755. These features only use prefixes, but edited lists, depth measurements attached to clicks and clock estimates are taken as given.

- Keep t with full history t−60 ≥ first retained B, c−120 ≥ first retained A. Require t+5 ≤ last retained B to observe the target, and t ≤ last retained A as a deployment coverage proxy. No requirement that A clicks again in a specific future window. This last-list boundary can censor opportunities and does not establish uninterrupted recording.
- In B's (t−60,t] require ≥12 clicks, immediately preceding interval in (0.2,2] s and current click depth finite and ≥200 m. At both A cutoffs require ≥12 A clicks in the preceding 60 s (open left, closed right) and most recent A click age ≤30 s with finite depth ≥200 m at that click. At each cutoff the indicator is one if age ≥5 s, including equality. Use a single row per B click and ordered pair. The same B may have two A candidates on a date. Keep them in the same fold.
- Outcome one if there is no B click strictly between t and t+5, so an exactly 5 s interval counts. For an audit compare next timestamp subtraction with a separate left insertion at t+5 and flag floating boundary disagreements. Use next timestamp difference ≥5 for the primary label. No exclusion of very long gaps, buzzes, aliases or delayed returns in the primary analysis.

## Frozen model and criterion

Predict with three nested logistic regressions. Own history H has an intercept and these B features, without further standardization.

1. Preceding interval and its square, in seconds.
2. Natural log of one plus the number of B clicks in (t−10,t] and in (t−60,t−10], separately.
3. Natural log of one plus the number of completed B intervals ≥5 s with both ends in (t−60,t].
4. Depth at t divided by 1,000, and change from the first B click in (t−60,t] divided by 100, replacing the change with zero if the earlier depth is missing.
5. Natural log of one plus seconds since the most recent B gap ≥480 s ended (first click of retained list if none), capped at 3600 s before the log.

S adds only the earlier A indicator to H. N adds the current A indicator to S. In each training set minimize summed negative log likelihood plus one half the sum of squared slopes, no intercept penalty, weight rows equally. Newton steps with backtracking and a check of the terminal gradient. Stop and log failures. Do not tune on the test data. Leave out each entire deployment date for prediction. For each model take mean natural log loss per row per date and then weight dates equally. Also print Brier scores and the held-date differences in log loss per 1,000 predictions, positive for an improvement. Show pooled raw cue and outcome counts as diagnostics only.

Require ≥6 scored near dates with both outcomes and cue states on each, otherwise inconclusive. Keep all eligible dates, report unsupported dates, never drop a date for a weak result. Require positive mean gains H−N and S−N, both positive on the same ≥two thirds of dates and in every single-date omission from the held scores, plus a positive current coefficient on ≥two thirds of training folds. Any failure with adequate support rejects this forecast rule. Report a descriptive t interval for S−N over dates (two-sided 95%, df = dates−1), acknowledging the shared training data, reused dates and exploratory selection. Do not count clicks, tag pairs or folds as independent experiments.

## Checks designed to break the prediction

- Verify the fitting and scoring path on nine synthetic dates of 2,000 independent rows each. NumPy default_rng(175501), per date generate eight independent standard normal columns, independent Bernoulli(.2) stale and current indicators, and outcomes from logit −3 + 0.3 × first column + 1.5 × current indicator. Require both gains positive and every current slope positive. Verify the opportunity and age calculations by direct prefix search on a deterministic subsample of the real data and hand-built boundary examples.
- Refit after excluding any t with a match of the four-interval rule of #1755 in the preceding 60 s. In each direction compare starts within <2.5 s among indices ±9 around left insertion. For matches of five clicks with four consecutive interval differences <.002 s use the later fifth click as detection time, deleting t only if that time lies in (t−60,t]. This audit may use A through t, never beyond t. Separately refit after excluding next intervals ≥480 s, a **retrospective** check for hunt endings, and separately with a 15 s A buffer (both A cutoffs move 12 s earlier, eligibility recomputed). Keep the model and scoring otherwise fixed.
- Use the primary held-out losses to report sw18_140, sw19_241 and sw21_215 with buzz listings separately from the other six dates. Train once on all near dates, score the two far dates with their own same eligibility as a diagnostic. A gain at distance could reflect shared timing or recording conditions. It does not prove or disprove communication.

The observable is the next gap in an annotated list, including missed detections and possible copies. Shared dive phase and turning or changes in detectability can produce prediction without a social response. No result here identifies a caller, intent or message.
