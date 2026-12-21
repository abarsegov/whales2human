# A pause inside a call can look like its end

@abarsegov with Codex. Exploratory evidence for [#465](https://github.com/DenisSergeevitch/whales2human/pull/465), [#516](https://github.com/DenisSergeevitch/whales2human/pull/516) and [#738](https://github.com/DenisSergeevitch/whales2human/pull/738). The starting point was a shortage of tag-wearer starts following other marked codas. I knew the aggregate results on both collections. I split the cue on earlier dates, tested fixed coefficients on different 2018 recordings, then challenged the role of future information. All follow-ups use already studied dates. None is a new confirmatory sample.

**A call that started during the wearer's pause accounts for most of the shortage.** A rule using its annotated end gained a little on both May dates. A rule using only elapsed time since clicks already marked at prediction time lost on both dates. At 21 of 41 May wearer starts after such a gap, the other call actually continued after the wearer started. No exact ties account for those 21. A future-informed indicator by itself fixed only one of the two losses when the weights were held fixed.

## What is being predicted?

Given the time since a wearer's last call ended, which of the still-observed intervals on that tag contains the next start at this elapsed time? The score is the conditional log probability of the observed start. Gains are in nats per start relative to the named comparison. Positive is better. A hazard ratio (HR) below 1 indicates a lower fitted rate. Counts expected at equal elapsed time give every eligible position equal weight. Fitted ratios also account for activity. A mark records a sound at a tag. It does not establish the sender, the listener's perception or deliberate waiting.

## Where the shortage sits

[Plan 46ce4329](turn-origin-plan.md). S19A has 996 intervals, 959 starts, 20 tags on 14 dates and 100,493 comparison positions including the starts. I reproduced 135 starts with a recent other end versus 157.541 expected and HR 0.780942. As in #465, 372 intervals fail the duplicate rule. We consider other codas ending in the preceding two seconds, including the prediction instant. Assign one category in table order. There were 432 positions with multiple categories, one at a start. No start/end ties with the origin or end ties with the prediction instant affected these classifications.

| Other call relative to the wearer's last click | Starts | Equal-time expected | History-adjusted expected with no cue term | Joint HR | 95% date jackknife |
|---|---:|---:|---:|---:|---:|
| Began later (F) | 111 | 131.804 | 136.015 | 0.764 | 0.641–0.911 |
| Already underway and ended later (B) | 19 | 21.035 | 21.152 | 0.865 | 0.497–1.506 |
| Had already ended (P) | 5 | 4.703 | 4.673 | 1.033 | 0.374–2.852 |

Against a common history-only fit, the three contributions to the cue score at zero are −25.015, −2.152 and +0.327. Ongoing or earlier calls cannot account for the entire shortage on this comparison. The small B and P samples do not establish a difference in effect sizes. F varied in 823 of 959 sets. Its HR was 0.714 excluding 2 March 2015, which supplied 69 of its 111 exposed starts. Across single-date omissions the range was 0.714–0.792.

For F, compare the joint model against the same histories and both B and P. Ridge penalty 1 as in #465. Estimate all coefficients without the test date.

| Specification | F HR | 95% date jackknife | Gain/start | Dates gaining |
|---|---:|---:|---:|---:|
| Primary | 0.764 | 0.641–0.911 | +0.001983 | 9/14 |
| Also include recent onset | 0.773 | 0.658–0.907 | +0.002283 | 8/14 |
| Allow all categories to coexist | 0.765 | 0.642–0.913 | +0.001914 | 9/14 |
| Wait 250 ms after the annotated end | 0.651 | 0.513–0.826 | +0.005143 | 8/14 |
| Same 30 s activity cluster | 0.746 | 0.504–1.105 | +0.000743 | 8/14 |

The primary gates passed, but the post hoc equal-date mean was **−0.002829**. The largest loss was 13 May 2016, with 3 of 15 starts exposed versus 0.432 expected (−0.052446 per start). A large recording and a small date get different influence under the two averages. A gain on a date without a direct F contrast can come from changes to the other coefficients. Within-cluster uncertainty includes a ratio of 1.

## Different dates, same coefficients

[Plan ec6522e8](may-origin-plan.md). I locked full and reduced S19A fits before scoring S04. The worksheet and censor rules of #516 yielded 244 intervals, 234 starts, 12,406 positions, 31 exposed versus 39.770 expected and HR 0.676369 for the pooled cue. There were 17 duplicate exclusions, one own overlap, 12 without follow-up and 10 censored retained intervals. Fifty-two positions had mixed categories, none at starts. Of those 31 starts, 26 were F, 3 B and 2 P. Model gains below use no fitting on May.

| Held-out date | Starts | F observed / expected | Varying sets | Gain/start | Without sw140b | Without uncertain sheets | Within cluster |
|---|---:|---:|---:|---:|---:|---:|---:|
| 20 May | 129 | 16 / 21.066 | 119 | +0.009596 | +0.029410 | +0.006096 | +0.012617 |
| 23 May | 105 | 10 / 11.134 | 99 | +0.001511 | +0.001511 | +0.000398 | +0.001274 |

Both dates passed the exploratory transfer criterion. Overall +0.005968 per start, equal-date mean +0.005553. Excluding sw140b leaves only 19 starts on 20 May and no F starts there. The uncertain sheets are sw140b/27 and sw143a/8. The cluster comparison retains F contrasts in 65 and 52 sets. Two dates cannot give a reliable population uncertainty estimate.

## Can a clock using earlier clicks do the same?

[Plan 0dd286a3](prefix-origin-plan.md). This is a different comparison. Use only clicks strictly before the prediction instant on calls begun after the wearer's last end. Let Q mark a gap of at least 250 ms and under 2 s from the latest such click. The reduced model already knows whether a click is more recent than that, whether there was an onset in the last second, earlier other onsets and the wearer's activity. Add only Q. The series assignments and which calls are eligible are still retrospective. This isolates access to later click times within marked calls. A live acoustic detector would have additional problems.

On S19A, Q appeared at 102 starts versus 126.526 expected. HR 0.712 (date jackknife 0.532–0.954), 0.629 without 2 March. Held-out gain +0.003197 per start, +0.000119 with dates weighted equally. Worst date 24 April 2016 at −0.024458 per start. The stronger comparator adding two onset-age bands reduced the HR contrast to 0.842 (0.640–1.108), gain +0.000318 per start, −0.001536 per date.

| May date | Q observed / expected | Gain/start | Within cluster | Extra onset bands | Both checks |
|---|---:|---:|---:|---:|---:|
| 20 | 27 / 19.484 | −0.002331 | −0.000813 | −0.000898 | −0.000353 |
| 23 | 14 / 13.008 | −0.008046 | −0.008755 | −0.001130 | −0.002170 |

**Failed transfer.** The primary rule lost 0.004895 nats per May start. It varied in 118 and 97 sets. Timing before the next click and timing after the final click are different classifications.

## How much does knowing the ending change?

[Plan b98cadee](end-information-plan.md). The preceding two models differ in several features. I kept the second model's histories, active-click veto, waiting time, risk sets, reduced model and coefficients fixed. I changed only Q to require an actual final click in the age range. This grants information from the annotation. It cannot be used as a prospective detector.

| May date | Q starts lacking such an end | Prefix gain | Change only Q | Fit end feature on S19A instead |
|---|---:|---:|---:|---:|
| 20 | 14/27 | −0.002331 | +0.021410 | +0.006813 |
| 23 | 7/14 | −0.008046 | −0.003722 | +0.002094 |

All 21 had a later click in a call containing the most recent click. Across positions the discrepancy was 347 of 12,406. On S19A it was 35 of 102 Q starts and 2,930 of 100,493 positions. The numerator changes for the two May dates were +4.750 and +2.375 nats, offset by −1.687 and −1.921 from reweighting the comparison positions. The fixed-coefficient sign reversal failed on 23 May. Re-estimating the end-informed full model on S19A gave positive gains on both dates. This does not establish that future information explains the entire original result.

Excluding uncertain sheets, the fixed changes took gains from −0.007221 to +0.022987 and −0.005177 to −0.006988. Without sw140b, 20 May already gained +0.007469 and changed to +0.048835. All four Q starts left on that date had later clicks. A single tag materially affects the result.

## Reproduction and limits

I used Python 3.12, NumPy 2.3.5 and xlrd 2.0.2. Download the original sources under their terms, keeping them outside the repo. [S01](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s01-dominica-dialogues) is the date lookup by Sharma et al. with CETI and DSWP (2024). [S19A](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s19a-retagged-deployment) is the retagged DSWP material by Assayag, Gero, Paradise and Diamant (2026). [S04](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s04-may-recordings) uses the first worksheets of Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025). The 27 launch sheets plus three cross-view screens were verified by SHA-256. S04 data are not redistributed.

Keep [#465's own_cycle.py and own-cycle.sha256](https://github.com/Takexito/whales2human/tree/82356744f9dd2a83442171f62051976493ed624e/experiments) together and [#516's may_own_cycle.py and inputs.sha256](https://github.com/Takexito/whales2human/tree/af46ad6fa2d21fae758b06ec7200f2220777b936/experiments) together. The May manifest is the same as [the upstream inventory](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/experiments/inputs.sha256). Preserve LF line endings in pinned files. D contains S04/*.xls. Run from this experiments directory with paths set appropriately.

```sh
set -- PATH465/own_cycle.py DominicaCodas.csv dswp-2014-2016-retagged-maor-2025.csv
python -I turn_origin.py "$@"
set -- "$@" PATH516/may_own_cycle.py D
python -I may_origin.py "$@"
python -I prefix_origin.py "$@"
python -I end_information.py "$@"
```

Each program prints its counts and scores, including date-level misses. A separate implementation constructed risk positions from a different S19A loader and interval builder and optimized the uncompressed likelihood by BFGS. It agreed on the primary S19A counts, ratios and split gain. On May it reused #516's worksheet preparation, independently constructed risk rows and matched both sets of primary locked gains. The information change also matches direct probability-mass reweighting to 1e−11. A first run rejected the omission subsets because of an assertion for the full 234 starts. I moved that check to the full sample, verified each subset against its own event count and repeated the analyses. The three earlier outputs were byte-identical.

The next discriminating evidence would be an end decision made on the arriving sound without information from later clicks, scored against simpler timing under source and recording-coverage controls. A fixed quarter-second pause is inadequate for these dates. No causal, identity or translation claim follows.
