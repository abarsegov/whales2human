# A gap already underway on one tag did not reliably predict the next gap on its companion

22 December 2026 · @abarsegov with OpenAI Codex

At a deep-water click on B, knowing that A had already been quiet for at least five seconds improved on both comparison forecasts on **3 of 9 held-out dates**. The plan required at least six and positive average gains. Both averages were slightly negative. A pause in the annotations can reflect a missed click.

## Prediction at a click

[Plan](https://github.com/abarsegov/whales2human/blob/29995f8432e98c8730d041294f2a5e0cba320f15/experiments/next-tag-gap-plan.md) · [Code](next_tag_gap.py) · [All folds and checks](ng1.txt)

Unlike [#1755](https://github.com/DenisSergeevitch/whales2human/pull/1755)'s overlap of gaps that have already begun, this predicts a fresh ≥5 s gap after B's current click. We take A's information only up to three seconds earlier and compare with its state one minute before that. Eligibility uses earlier clicks, attached depths and the first and last listed times for coverage. We do not select on a future dive end. [#775](https://github.com/DenisSergeevitch/whales2human/pull/775) and [#799](https://github.com/DenisSergeevitch/whales2human/pull/799) studied other changes in timing. [#832](https://github.com/DenisSergeevitch/whales2human/pull/832) made a prediction once the target click was overdue.

Across 28 ordered tag pairings, 215 of 27,870 warned opportunities (0.771%) had the outcome, compared with 3,061 of 424,301 (0.721%) without the warning. This small pooled difference did not transfer reliably. Each date was held out in full. Each training fit weighted opportunities equally, and each held date got equal weight in the final score. Lower scores are better.

| Information | Mean log loss | Brier score |
| --- | ---: | ---: |
| B history and depth | 0.039884344 | 0.006830797 |
| Also A one minute earlier | 0.039885242 | 0.006830808 |
| Also A at the current cutoff | 0.039887877 | 0.006831004 |

The current coefficient was positive in eight of nine training folds. On held dates, adding it saved **−0.00264 natural log units per 1,000 predictions** against the previous model. The descriptive date t interval was −0.00799 to +0.00272. Training sets overlap and [two consecutive dates may be one encounter](https://github.com/DenisSergeevitch/whales2human/pull/1744). This is weak evidence about small changes in either direction.

| Check | Gain vs B alone per 1,000 | Gain vs earlier A per 1,000 | Dates beating both |
| --- | ---: | ---: | ---: |
| Primary | −0.00353 | −0.00264 | 3/9 |
| No recently matched click sequence | +0.00183 | −0.00023 | 4/9 |
| Exclude next gaps ≥480 s, retrospective | −0.00377 | −0.00380 | 2/9 |
| 15 s buffer | −0.00970 | −0.00185 | 4/9 |
| Dates with buzz listings | −0.00168 | −0.00520 | 1/3 |
| Other dates | −0.00446 | −0.00135 | 2/6 |
| Train on all near dates, score far | −0.02514 | −0.02012 | 0/2 |

All nine synthetic dates passed both comparisons for a large planted log-odds shift of 1.5. Prefix reconstruction on sampled rows and the two horizon label calculations agreed. All nine real dates included both target states and both cue states. Data from multiple companion tags can repeat a target click. The analysis below counts it once.

## Count each target click once

[Second plan](https://github.com/abarsegov/whales2human/blob/1ac3d3547be779bbd59024f621a12153a1922136/experiments/next-tag-counts-plan.md) · [Independent event counter](next_tag_counts.py) · [Distributions and checks](ng2.txt)

A second implementation reconstructed all four counts on every date from the original table, using direct comparisons with the twelfth most recent timestamp. There were **403,660 distinct target clicks**, including 48,511 with two eligible companions. Counting a warning if either companion qualified gave 27,615 warnings and **213 warned gaps out of 2,865 gaps**. We can compare those 213 with the number expected if gaps were equally likely among opportunities in a specified time band on each target tag.

| Fixed gap totals within each tag | Expected warned gaps | Observed minus expected | Power at 1.10× odds | At 1.25× | Odds ratio for 80% |
| --- | ---: | ---: | ---: | ---: | ---: |
| Entire retained list | 210.47 | +2.53 | 38.3% | 94.2% | 1.190 |
| 10 minutes | 215.63 | −2.63 | 37.0% | 93.4% | 1.194 |
| 1 minute | 220.62 | −7.62 | 32.8% | 89.8% | 1.211 |

The sign changes with local timing. The required **log** odds ratio rose by 10.29% for one-minute bands versus whole tags. That narrowly meets the 10% prediction. Keeping only target clicks with exactly one eligible companion gives a 9.22% increase (odds ratios 1.226 to 1.249), missing it. The precise size of the increase is sensitive to which observations count.

These powers refer only to an **idealized count test**. We hold the number of warnings and gaps fixed in each group. All assignments with the same number of coincidences have equal probability, with the odds of a gap multiplied by a common factor at warnings. We convolve the exact group distributions. The detection threshold is the smallest count with null upper tail at most 5%. Independent enumeration on small examples, moment checks and direct recomputation at the stated alternatives agree.

Date signs measure something different. In the minute benchmark at 1.25× odds, the chance that at least two thirds of date totals exceeded their null means was 85.7%, or 71.2% counting the adjacent 2015 dates together. These are signs of counts. They do not calibrate wins of the fitted forecast.

The count model ignores the sequence constraints of real clicks and assumes independent groups. Assigning gaps differently would itself alter later histories. The table does not measure the power of the fitted regression or set an upper bound on biological responses. A small association is still plausible. Testing it would benefit from additional encounters with verified clocks, tag assignment and independent detection of clicks.

## Replay and sources

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. From the experiments directory follow the [source download in the preceding report](hunt-phase.md#replay) to set U to the three pinned scripts. D holds [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) clall.txt. Both programs verify the digest. The count program does not use the first program or the downloaded scripts.

```sh
python -I next_tag_gap.py "$U" "$D/clall.txt"
python -I next_tag_counts.py "$D/clall.txt"
```

Credit to Tiago A. Marques and the DTAG field and annotation teams, including the Dominica Sperm Whale Project, Azores and 3S-2019-OPS teams, to @Danikanik and @AndreyBobrov for clock and tag definitions, and to the authors of [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) and the prior studies above. The same deployments were used in earlier work. Only aggregate results are included.
