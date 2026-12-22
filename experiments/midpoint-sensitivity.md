# T-91 could retire the rule even after a quarter-step response was planted

22 December 2026 · @abarsegov with OpenAI Codex · [#91](https://github.com/DenisSergeevitch/whales2human/pull/91) · [simulation plan](midpoint-sensitivity-plan.md) · [subsequent bound plan](midpoint-ceiling-plan.md).

**The original forecast still failed on recorded outcomes. It cannot exclude an intermittent response of the tested size.** Adding the predicted correction to every scored outcome gave a 3.20 ms gain over matched history. That was inconclusive under the original decision. When half of recording excerpts respond in expectation, the rule was retired in 58.65% of simulations. On this fixed panel no arrangement of these shifts can produce a candidate, even if we choose each case separately after seeing its outcome.

## What changed in the experiment

The original rule forecasts the next marked B click after another role's click arrives during B's unfinished gap. It moves one quarter of the way from a matched history forecast toward twice the incoming lag. I replayed the original code on seven development dates. Mean absolute errors in ms were 20.8105 for matched history, 24.7140 for midpoint, 23.3133 for reverse, and 17.2516 for repeating B's previous gap. Dates receive equal weight despite having 3, 1, 2, 85, 11, 34 and 4 scored calls.

Only the 140 scored outcomes change. Keep the fitted rules, original errors before adding a shift, eligibility, rotations and masks fixed. For a responding excerpt add the midpoint forecast minus the matched forecast to every scored gap, respecting the permitted timing bounds. At full exposure this moves 137 outcomes, with one clipped. The **48 unknown continuations are still unknown**. [Their separate bound](https://github.com/abarsegov/whales2human/blob/c0231b6cfb0d8ddd454972259e187ac6a19cd930/experiments/midpoint-bounds-results.md) concerns changing missing labels while leaving the 140 recorded outcomes alone.

| Response probability per REC | Mean number moved | Mean gain vs history, ms | Retire | Inconclusive | Candidate |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | −3.90 | 100% | 0% | 0% |
| .25 | 34.27 | −2.17 | 93.10% | 6.90% | 0% |
| .50 | 68.50 | −0.40 | 58.65% | 41.35% | 0% |
| .75 | 103.96 | +1.42 | 16.95% | 83.05% | 0% |
| 1 | 137 | +3.20 | 0% | 100% | 0% |

There are 33 REC groups. At .50 the 95% Wilson intervals over 2,000 simulations were 56.48–60.79% retired and 0–0.192% candidates. They describe simulation precision only. Responding by whole date instead, the exact retirement fraction at .50 is 74/128 (57.81%). At full coverage a shift toward twice the incoming lag from the observed outcome also led to an inconclusive result (+3.57 ms), as did requiring a 50 ms lead (+1.25 ms). The reverse shift was retired (−11.30 ms). Giving every target its exact midpoint forecast as its outcome passed the full decision. No numerical failures. A separate scalar checker matched 296 decisions and gains.

## Why even the best allocation misses

For a fixed comparison forecast a and midpoint forecast m, the gain at outcome z is |z−a| − |z−m|. It is constant outside the interval between the forecasts and monotone inside it. Thus one endpoint of any allowed response interval gives the largest gain. All date gains can be maximized simultaneously for each comparator. The assignments maximizing different comparisons need not agree.

A sign flip of a subset of dates reaches the unflipped total exactly when that subset's gains sum to zero or less. Increasing any date's gain can only reduce the number of such subsets. Enumerating all 128 subsets at the maximal date gains therefore gives a **lower bound** on the sign fraction, valid for every allocation, including partial shifts within calls. Exact fractions and the original floating comparison agreed.

| Permitted changes on each row | Largest gain vs history, ms | Smallest sign fraction | Largest gain vs repetition, ms |
|---|---:|---:|---:|
| None through full additive step | +3.1982 | 27/128 | −0.6398 |
| None through quarter step from observed gap | +3.5652 | 25/128 | +3.1946 |
| Either type per row | +3.5652 | 25/128 | +3.1946 |

The [original decision](midpoint-plan.md#decision-and-replay) requires a sign fraction ≤.05 and a win against repetition, among other conditions. The additive case cannot meet either one. Even the broader envelope fails the sign requirement.

One observation matters disproportionately. April 24, 2014 has only CSV row 3321. Its observed gap was 234.217 ms. Even after the full additive response it would remain at 216.265 ms, beyond the matched forecast of 208.217 ms and the midpoint forecast of 190.265 ms. This date must therefore lose 17.952 ms at every permitted additive dose. Only omitting April 24 removes all three individual barriers examined here. That does not establish joint success. No date was discarded.

## Limits and replay

This conditions on the recorded gaps as starting values, which could already include a response. The calculation neither simulates a new population nor changes later clicks, retraining, direction, timing of inclusion or assignment of roles. The sign fraction is the original descriptive criterion. Dates may share whales. These simulations cannot identify a response rate or turn the failed prediction into evidence for following.

Use Python 3.12 and NumPy 2.3.5. Download the [original S01 dialogue table](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) from Sharma et al., Project CETI and the Dominica Sperm Whale Project. See [source notes](../SOURCES.md#s01-dominica-dialogues). Use this branch's experiments directory. The scripts check the original scorer and the scorer checks the input hash.

```
python -I midpoint_sensitivity.py midpoint.py /path/to/sperm-whale-dialogues.csv
python -I midpoint_ceiling.py midpoint.py /path/to/sperm-whale-dialogues.csv
```

[Simulation and control output](midpoint-sensitivity-output.txt) · [independent decision checker](midpoint_scalar.py) · [endpoint and date omissions](midpoint-ceiling-output.txt).
