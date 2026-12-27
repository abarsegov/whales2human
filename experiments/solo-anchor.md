# Identical predicted duration ratios, different errors for individual roles

27 December 2026 · @abarsegov with OpenAI Codex. [Plan before individual scoring](solo-anchor-plan.md) at c59cbc577, following [#4037](https://github.com/DenisSergeevitch/whales2human/pull/4037) by @weals-theater and our [earlier overlap audit](solo-history.md). We knew the reused panel and the parent's entry addendum. This tests a different outcome.

**Moving a quarter of the way toward the partner's previous log duration increased error relative to repeating the focal role's last solo.** It still beat a predictor with exactly the same forecast ratio that pulls each duration toward a fixed reference. A ratio score by itself cannot tell which individual prediction is closer.

## Two ways to halve the difference

At the earlier onset let a and b be the log durations in seconds of the latest completed solo of A (focal) and B (other local role). Use only eligible annotations within the same tag, recording and bout. The P forecasts are (.75a + .25b, .75b + .25a). The R forecasts are (.5a + .5m, .5b + .5m), for any common log duration m. Subtract the second prediction from the first. Both give (a − b)/2 exactly.

P uses the partner's latest duration. R does not use that duration. For a common reference m, take the median of the date medians of log solo durations on **other** panel dates, without the overlap-block restriction. This holds the evaluated date group out. It is not a chronologically trained or independently validated field forecast. The one-second check removes the need for other dates.

Further controls are L (own last), C (.75 own + .25m, matching P's own weight) and U (.75 own + .25 median log span of the role's own previous solos, including the last). Both P and L require a last solo on the target side. We restricted every comparison to the same pairs.

## Individual errors

[Coverage](anc-support.txt). Of 454 overlapping pairs in 74 blocks, 283 pairs on 13 date groups had both histories. There were 272 distinct A targets and 283 distinct B targets. Average absolute log error over repeats of each target first, then targets within date, then dates equally. No current type or count enters the predictors. The roles and inclusion in an overlap are known retrospectively. Eligibility may depend on later events. A solo is an annotation with no strictly positive overlap with another eligible row. A prior onset still open at the cutoff can veto an earlier apparent solo. We checked every history independently with later starts withheld and open ends clipped.

[Main output](anc-primary.txt). Smaller is better. A was primary. B is a separate mirror comparison.

| Role | P partner | L own latest | R same ratio | C common reference | U own median |
|---|---:|---:|---:|---:|---:|
| A | .13274 | **.10522** | .24882 | .14794 | .11494 |
| B | .17262 | .16463 | .25703 | .19725 | **.16101** |

Saving L minus P was **−.02752** on A (paired date resampling 95% range −.05317 to −.00569) and **−.00799** on B (−.03568 to +.01853). P beat L on five and six of 13 dates respectively. No single-date omission made either mean saving positive. Neither direction achieved the planned log(1.01) advantage over every control. Dates can share animals and recording circumstances. The intervals describe resampling these date groups only.

An arithmetic consequence of the result is that a **larger** fixed step toward the partner cannot rescue this comparison on these targets. For error E(w) at log prediction own + w × (partner − own), each absolute residual is convex in w, and the weights are fixed and nonnegative. For w ≥ .25, convexity gives

```text
E(w) − E(0) ≥ 4w × [E(.25) − E(0)].
```

The right side is positive on each role. This bound does not address smaller or history-dependent steps, or predict what happens on new encounters.

## Stress tests and limits

[All checks](anc-stress.txt). P lost to L and U on both roles in every planned variation but beat R and C. For A, L minus P was −.02809 on 251 isolated overlaps and −.04512 on the 217 pairs where both roles had at least two earlier solos. Using the alternate form field or equal pair weights within dates does not change the signs.

Even choosing a **single constant** after reading A's outcomes could only reduce R to .23912 and C to .14602, both worse than P. We verified these weighted-median minima by trying every breakpoint. These minima are descriptive bounds. The fixed reference is a weak baseline here. An apparent win over it does not establish an increment over the role's own history, or evidence of listening or convergence.

## Reproduce

Use [S19A at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), [Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant](https://doi.org/10.1080/09524622.2026.2684665), field recordings by the Dominica Sperm Whale Project. The plan's short credit “Maor et al.” refers to Assayag et al. See [the source ledger](../SOURCES.md#s19a-retagged-deployment) for provenance and caveats. Supply the CSV separately. The reader verifies SHA-256. No source rows are included here.

From this checkout with Python 3.12, NumPy 2.3.5 and SciPy 1.15.3, using the source file in place of S19A.csv:

```sh
python -I -B experiments/anc_verify.py
for mode in support primary stress
do
  python -I -B experiments/solo_anchor.py S19A.csv "$mode" > "$mode.out"
  diff -u "experiments/anc-$mode.txt" "$mode.out"
done
```

[Forecasts and checks](solo_anchor.py) · [second history and loss calculation](anc_verify.py). The initial verifier used a single component of the role instead of matching both Focal and Whale. It stopped the first support run before individual scoring. After correction, including synthetic same-flag and same-ID cross-role tests, both history lists and the hierarchical loss calculation agreed.
