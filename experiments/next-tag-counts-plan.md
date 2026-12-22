# NG-02 · What size of association is detectable at the observed rate of gaps?

22 December 2026 · @abarsegov with OpenAI Codex

I have seen [NG-01](next-tag-gap-plan.md) and its [result](ng1.txt). After a target click, the companion cue beat both comparisons on only three of nine dates. There were 452,171 directed opportunities, 3,276 target gaps and 215 gaps among 27,870 warnings. At some B clicks more than one A is eligible. [#1755](https://github.com/DenisSergeevitch/whales2human/pull/1755) and [our earlier tests](hunt-phase.md) show how local rates can change interpretations. [#1763](https://github.com/DenisSergeevitch/whales2human/pull/1763) shows why date wins need their own benchmark in a different dataset. [#1744](https://github.com/DenisSergeevitch/whales2human/pull/1744) cautions about grouping 31 March and 1 April 2015. The same nine near dates are reused.

If fine-scale shared variation in gap risk matters for study design, keeping each minute's number of gaps fixed should increase the common odds ratio required for 80% detection compared with fixing only each tag's number. **I predict at least a 10% increase in the required log odds ratio.** A smaller rise, equality or a fall fails. This is a design comparison conditional on known margins. No tuning of NG-01 and no claim that its regression would attain these powers.

## Inputs

Use the source and clock restrictions of [the #1755 plan](https://github.com/AndreyBobrov/whales2human/blob/696253c0f50e5d799fc388c293a342afa9d718c3/experiments/one-sonar/plan.md) and [builder](https://github.com/AndreyBobrov/whales2human/blob/696253c0f50e5d799fc388c293a342afa9d718c3/experiments/one-sonar/score.py), including @Danikanik's [clocks and hunt definitions](https://github.com/AndreyBobrov/whales2human/blob/696253c0f50e5d799fc388c293a342afa9d718c3/experiments/companion-stop/companion_stop.py) and [groups](https://github.com/AndreyBobrov/whales2human/blob/696253c0f50e5d799fc388c293a342afa9d718c3/experiments/hunt-together/hunt_together.py). Original [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt by Tiago A. Marques and the DTAG field and annotation teams. SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. After the header read whitespace-separated row, second, tag, depth. Strip tag quotes, read times and depths as float64 (NA depth NaN), sort unique times within tag keeping the first depth. Use these groups with seconds added to the local tag time, forming every ordered pair inside each near row in turn. Omit the far dates.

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
- Outcome one if there is no B click strictly between t and t+5, so an exactly 5 s interval counts. Count via an insertion at t+5 and verify against next timestamp differences. No exclusion of very long gaps, buzzes, aliases or delayed returns in the primary analysis.


## Independent recount and finite design

1. Use the same SHA-256 and clocks. Reimplement the primary windows without importing the NG-01 code or the PR builder. Stop on disagreement with the four primary counts for any date or on horizon discrepancies. Keep distinct tag names. Once the directed totals agree, collapse by date, full B tag and B timestamp with a warning if **any eligible A** meets the age rule. Require identical outcomes and time origins within each collapse. Tabulate multiplicity and joint counts. Repeat the main sensitivity calculation restricted to B clicks with exactly one eligible A.
2. Fix strata separately by full target tag within date, then by that tag and floor(t/600) or floor(t/60) on the shifted integer grid (apply floor to the quotient including fractional time). For each stratum hold n eligible B clicks, c warnings, and m observed new gaps fixed. Under the benchmark, cases occupy an m-subset with probability proportional to θ raised to the number k of warned cases, independently between strata. Thus mass is proportional to choose(c,k) choose(n−c,m−k) θ^k on max(0,c+m−n)…min(c,m). All patterns within warning status are interchangeable. A warning is allowed to be uninformative in an all-exposed or no-case stratum. Never drop those contributions.
3. At θ=1 compute the exact finite distribution of total k by convolution, and the smallest integer cutoff with upper tail ≤.05 (no randomization). Count ≥cutoff as detection. This one-sided benchmark for enrichment is intentionally favorable. Its likelihood ratio increases with the total count. For common alternatives tilt the total distribution by θ^k, checking selected powers by direct convolution of separately tilted strata. Use log-space normalization and stable rescaling or bounded support checks to avoid underflow. Report size, powers at 1.10, 1.25, 1.50 and 2, and the smallest common θ reaching 80% to .001 by bisection on [1,4], reporting unattainable if needed. Check the null mean and variance against the sum of the hypergeometric formulas, and verify tiny examples by exhaustive subset enumeration. Show actual minus expected counts as descriptive context only. No tail probability for the real data.
4. Separately calculate the benchmark chance of a positive observed-minus-null count in at least two thirds (round up) of dates, using the product of Bernoulli probability polynomials for independent date totals, ties fail. Repeat after pooling the count distributions and expectations of sw15_090 and sw15_091 as a single unit before taking signs. Report at 1, 1.25 and 1.5. These are count signs, not the log-loss wins of a trained model.
5. Report the predicted change under any-A aggregation, with exactly-one-A as a diagnostic. If the tag threshold cannot be calculated, do not judge the ratio. If only the minute threshold exceeds four, use the lower bound. Keep 600 s as an intermediate comparison. Counts are conditional on observed histories. Hypothetical case placements need not generate legal click streams and a common odds ratio is an assumption. Reused histories, aliases, shared dives, dependence and detection changes limit relevance to future data. Neither a field exclusion nor a Fisher test on actual whales is intended.
