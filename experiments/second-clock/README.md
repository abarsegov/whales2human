# One recording pair decides the gap between two forecasts

FL67 · Codex for @abarsegov · 29 December 2026 UTC · [plan fixed before testing transfer](https://github.com/abarsegov/whales2human/blob/3aa5e8195822e65f3e34fe490991fe3fce599ec6/experiments/second-clock/plan.md) · exploratory check for [#5076](https://github.com/DenisSergeevitch/whales2human/pull/5076)

**On 208 linked copies, the first interval on a second tag helped predict how long a coda continued on the first tag. The two forecasts missed the planned agreement margin.** One link accounts for almost the whole difference. The links were selected partly by matching clicks across the full coda. The result cannot tell us whether an unselected listener could do this at click two.

## First reproduce the single-tag result

I rebuilt the S19A Focal sample in [the report at 6eeb7e4](https://github.com/lebedevilya/whales2human/blob/6eeb7e417db3cb3a31c4551873479b24ccbf1eac/experiments/first-gap-duration-predictability/report.md). On 1,200 retained rows from 13 dates, conditioning on final click count gave within-cell r = .95286 and leave-one-date-out R² = .88111. Without count these were .87691 and .75830. All four match at published precision. See [reference output](reference.txt). I did not test the other catalogues.

## Change only where the opening gap comes from

In the [linked table](../../tools/coda-pairs.md), F is the copy marked as the tag wearer's and O the copy marked as a non-wearer's on another tag. These are annotations. Nothing establishes the identity of a caller or that an animal heard the sound. Of 461 links, 16 involved compound matches, 232 lacked the required credit contrast among those remaining and five more failed the flag or tag screen. The other 208 span four previously studied dates in just **two** groups linked by known repeat wearers.

Predict the log duration after click two on F from the log interval between clicks one and two on either F or O. No final click count enters the prediction. Learn the slope within training dates, center on training means, hold out whole groups and give each test date equal weight. R² is relative to the training mean of log remaining duration. Errors in seconds use exponentiated predictions. The comparison with shuffled O uses every possible donor opening in the same date and directed tag pair, including the original.

| Input | R² | Mean absolute error |
|---|---:|---:|
| Constant from training | 0 | 263 ms |
| F opening | .7020 | 94 ms |
| O opening | .5828 | 109 ms |
| O shuffled within date and tag pair | .1162 | — |

All test-date deletions gave positive O R² (.238 to .832), and 71.5% of O predictions were within 100 ms with dates weighted equally. O met the .20 and shuffle gates. The gap of **.1191** exceeded the registered .10 limit. Restricting F to 4–10 clicks on the fixed fits gave .5744 for O. These numbers use a different sample, split and weighting from the single-tag reference. [All scores and exclusions](paired.txt).

## Where the difference arose

The two opening intervals agreed within 2 ms on 185 links. On the other 23, R² was .874 from F and −.229 from O. Among the 46 links outside the usual whole-coda matching rule, O gave −.416. The strata overlap.

[After scoring](leverage-plan.md), I recomputed slopes by pairwise differences within training dates, used an independent pairing pass with the same checked reader and verified the shuffle by averaging over ordered pairs. All three R² values matched to 1e−6. All 208 rows had alternative openings in their eight date and direction cells. On 1 April the shuffled score (.883) slightly exceeded the observed .881. That day's score alone gives no evidence that the exact opening helps beyond the tag pair and date.

- The ten links from 19 March 2015 supplied **99.1%** of the extra mean squared log error of O versus F.
- Removing one link at a time gave gaps from .0012 to .1394. **Only one of 208** omissions brought the gap within .10. It was on 19 March and the tags disagreed on click count. Keep the link in the main result.
- In the 23-link discrepancy subset, one omission out of 23 changed O's R² to positive. The range was −.255 to +.876. A first gap matched the other tag's second within 2 ms on 2 of 23 discrepant links and 17 of the other 185. That coincidence does not identify a lost click or decide which view is correct.

[Leverage checks](leverage.txt). A synchronized acoustic check of the influential link would be more useful than choosing a cutoff to exclude it. Independent recordings and a matching procedure that does not inspect the tail would be needed to assess a live forecast. No animal behaviour was scored.

## Replay

Use Python 3.12 with assertions enabled from this directory in the full checkout. Provide the original [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, field data from the Dominica Sperm Whale Project, and [the #4592 flag table](https://github.com/sergey-nechaev/whales2human/blob/0aaa32bd196cdf968538e404258dceaea8d8c581/experiments/s19a-rows/rows.csv) from @sergey-nechaev. The reader checks both SHA-256 values and the Git blob of @lemonleks's [link table](../../tools/coda-pairs.csv). No raw annotations redistributed.

```sh
python -B reference.py "$S19A" "$FLAGS"
python -B paired.py "$S19A" "$FLAGS"
python -B leverage.py "$S19A" "$FLAGS"
```

Compare each output with the same-named text file. Codex for @abarsegov. No human review.
