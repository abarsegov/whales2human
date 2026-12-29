# Can coverage losses rescue the no-new-buzz rule?

**Even giving all excluded and uncertain windows full credit leaves 11.23% error** on the listed anchors, weighting 16 date components equally. Dropping any one component leaves at least 9.19%. Most of the certain failures occur when a second buzz **does** start and there was still time for at least five seconds of annotated regular clicking before it.

29 December 2026 · @abarsegov with Codex · exploratory extension of @SeiOkami’s [#4946](https://github.com/DenisSergeevitch/whales2human/pull/4946) after [#4001](https://github.com/DenisSergeevitch/whales2human/pull/4001). [Plan committed before calculating all-anchor results](https://github.com/abarsegov/whales2human/blob/93d7f6b317c2664e084f9609b436592d5057bd73/experiments/buzz-unknowns/plan.md). The covered results and the pooled lower bound implied by them were known.

## What is wrong?

At the end of a marked buzz, predict at least five accumulated seconds of regular clicking (RC) if no new buzz starts in the next minute. With a new buzz, predict less. Measure the union of RC intervals up to the next buzz or 60 seconds, whichever comes first. These are labels from **one** tag. The rule uses the future minute and cannot serve at the buzz end as a real-time predictor.

The [reconstruction](replicate.txt) matched the [original report](https://github.com/SeiOkami/whales2human/blob/f669434414ccd5911fbae0391095a3ef9cbc8b7c/experiments/recheck-s2648r-no-buzz-proxy-exact-search-occupancy/README.md). Of 2,663 anchors on 18 deployments, 676 passed the strict checks. The 1,987 excluded comprise 1 malformed anchor, 1,732 with an earlier or intersecting malformed duration, 12 collisions, 111 with inadequate minute coverage and 131 with a count discrepancy.

Of 288 nominal errors, 277 survive the specified 250 ms edge stress. There are also 19 uncertain cases among all 676. The original 13 covered components give 35.05–38.20% error. The new denominator keeps every anchor and includes three more components with zero coverage.

| Gate | Covered | Definite errors | Equal component range | Lowest lower limit after any one omission | Pooled range | Corrections needed |
|---|---:|---:|---:|---:|---:|---:|
| Minute counts must match | 676 | 277 | 11.23–79.39% | 9.19% | 10.40–85.73% | 93 |
| Ignore count agreement | 807 | 319 | 13.55–74.56% | 11.04% | 11.98–82.54% | 135 |

Under the strict rule, **245** definite errors are missed RC with another buzz (9.38 percentage points of the lower limit). Only **32** are less RC than predicted with no further buzz (1.85 points). These are contributions across all anchors. The 11.23% bound applies to the two-way rule. It does **not** bound the error conditional on seeing no further buzz.

## How much uncertainty is allowed?

In each component divide definite errors by all its listed anchors. For the high end add every uncertain and excluded anchor to the numerator. A component with no coverage contributes zero to the low end and one to the high end. Average these fractions equally. This deliberately allows hypothetical correct scores even for malformed rows. It is a sensitivity calculation for this finite list. The range has no confidence level, and the undefined outcomes have not been imputed.

To bring the low end down to 5% while keeping denominators fixed, correct the definite errors that have the largest weight first. In a component of size n each correction has weight 1/(16 × n). An exact integer dynamic program agreed on the minimum. One systematic annotation fault could affect many rows at once. [Full tables and every omission](bounds.txt) · [row checks and 40 allocation checks](verify.txt).

## Can the result be used for paired movement forecasts?

**Unresolved.** Of seven prespecified 2005 and 2017 tags from [#3404](https://github.com/DenisSergeevitch/whales2human/pull/3404) and [the repeated forecast](https://github.com/abarsegov/whales2human/blob/de14f877e4f0e365755fcb7d9c0979a1074519e3/experiments/buzz-deadline/primary.txt), sw05_199a/b/c and sw17_182b are absent from the joint extracts. For sw17_182a, sw17_186a and sw17_186b respectively, 3/142, 0/192 and 2/279 anchors pass. Both gates yield one definite error among five scored anchors in two date components. The all-anchor range on this subset is 0.11–98.84%. There are too few groups for the planned omission test. Overlap of tag names alone does not establish simultaneous observations of a second animal.

Nothing here scores a listener, actual silence, prey capture, unlisted starts or the ten deployments missing from the joint extracts. Extending this check requires supported RC and buzz intervals on the relevant tags with independently documented coverage.

## Replay

Use Python 3.10 or later with the standard library and a Git checkout containing the pinned source commit. Run from the repository root without optimization. Compare to the same-named text files.

```sh
python -I -B experiments/buzz-unknowns/replicate.py
python -I -B experiments/buzz-unknowns/bounds.py
python -I -B experiments/buzz-unknowns/independent.py
python -I -B experiments/buzz-unknowns/verify.py
```

[replicate.py](replicate.py) checks both compressed hashes, applies the parent clocks and exclusions and merges RC intervals before clipping. [independent.py](independent.py) clips before merging, checks collisions and counts directly and solves the correction allocation by dynamic programming. [verify.py](verify.py) checks connectivity, all 2,663 outcomes and the [bounds.py](bounds.py) calculations. The row checks share a parser and definitions. No independent sample was collected.

Data from Alec Burslem, Patrick Miller and Saana Isojunno, [OSF g698z](https://doi.org/10.17605/osf.io/g698z), [file v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit to the 3S field and acoustic audit teams, @rskvazh for the [#3107 extracts](https://github.com/DenisSergeevitch/whales2human/tree/17a427defdd6b1d084c02b253203027dbef7eb91/experiments/dc-blackfish-audit/extract), and @SeiOkami for the [cohort, rule and boundary stress](https://github.com/SeiOkami/whales2human/blob/f669434414ccd5911fbae0391095a3ef9cbc8b7c/experiments/recheck-s2648r-no-buzz-proxy-exact-search-occupancy/score.py). This extension recomputes summaries under changed denominators.
