# Both passed 10 m. Which signal came first?

31 March 2015, 090a (A) and 090b (B) · 27 December 2026 UTC · @abarsegov with OpenAI Codex · [#3735](https://github.com/DenisSergeevitch/whales2human/pull/3735) · [updated reading](https://github.com/DenisSergeevitch/whales2human/pull/3735#issuecomment-8110324973).

**The pressure and tilt decision on B survives every tested sampling phase. The two animals were in different measured states before the first matched call credited to A on its own tag.** A already met the downward tilt criterion for three consecutive one-second blocks. B met neither movement criterion then. Both met a movement criterion by the forecast. This is compatible with a coordinated descent, an earlier cue, or common circumstances. It gives no estimate of whether the calls improved a forecast.

## How secure is the crossing?

[DP090-01 plan](dip-phase-plan.md) · [measurements](dip-phase.txt). I recovered the B forecast at 27687 s, two seconds before the integer crossing. All 25 listed endings in the cue minute had non-focal labels on B. Using the companion's whole-second depth change as in #3735 gives 10.13 m and the two least negative one-second tilt medians are −22.2° and −11.7°, reproducing the update.

* At ten common offsets through a second, the peak after subtracting the positive part of A's depth increase was **10.10082 to 10.32929 m**. A was interpolated at B time + 1449.72 s. Nearest native and whole-second offsets also gave ten passes each. Using all 10 Hz readings with the original baseline gives 10.12546 m. At native times A first crossed 10 m **2.08 s after B** under this clock estimate. That orders threshold crossings only.
* For each B acceleration sample I bounded the largest tilt for any forward direction on the short arc between the two adjacent stable placements. For a unit acceleration vector, its projection onto the forward direction is a cosine plus a sine on that arc. Check the endpoints and any interior maximum, then take the median of these upper bounds in each second. This permits a different position at each sample. Across the ten offsets the highest upper median was −11.725° (rounded), below −5°. The bound is conditional on the arc and the accelerometer interpretation in [#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765). It does not cover arbitrary tag motion.
* The smallest margin was about 10 cm. These are ten readings of the same dip. A moving animal is an imperfect pressure reference. The planned two-date criterion still fails because 061 has no joint pass.

## Before the first recorded clicks of each matched pair

[DP090-02 plan](dip-chronology-plan.md) · [chronology](dip-chronology.txt) · [DP090-03 plan](dip-guard-plan.md) · [components](dip-guard.txt).

Of the 25 B marks, [#3074](../tools/coda-pairs.md) supplied seven distinct one-to-one links credited focal on A, with no split or doubled click. Fifteen lacked that credit, two failed the link screen and one was unlinked. The credits are annotations. **IDN cannot check the caller here.** In the [initial output](https://github.com/abarsegov/whales2human/blob/94d9ec50e31dff7820d36f13fad7573eb48f6f57/experiments/dip-chronology.txt) I treated zero as an identifier. All 2,353 non-focal records in S19A have zero, as do all 157 unassigned ones. All 1,423 focal records have nonzero values. Correcting this changes the seven literal inequalities to seven missing comparisons. The movement counts are unchanged.

At each local onset I used s = ceil(onset) − 1 and checked a depth rise of ≥1 m since s−5 or median inclination ≤−5° in [s−1,s). The tilt classification uses both lower and upper bounds across the arc. A positive in either test suffices. No pressure sample at or after the local cutoff is used. The axis calibration is retrospective.

| A status | B status | Pairs |
|---|---|---:|
| Positive | Positive | 2 |
| Positive | Clear | 3 |
| Unresolved | Positive | 2 |

No pair had both guards clear at nominal onset. A clear guard means only that neither threshold was reached. Moving the cut one second earlier left one pair unresolved on A and clear on B. **The first pair** stayed positive on A and clear on B, and the last stayed positive on both, with ±1 s shifts and at the end of each coda. For the first, A met the tilt criterion alone in each of three consecutive blocks. B was clear for all three. This also held at the earliest pair among the six meeting the stricter usual_rule. A three-second run of positives occurred for 4/7 on A and 3/7 on B. These blocks use overlapping pressure changes. A grid of 4,097 directions with spacing bounds agreed with the analytic guard for all 46 tag-seconds checked.

There can still be cues before a sustained change. The uninterrupted positive run into the forecast started 8.72 s before it on A and 24 s before it on B. Three pairs finished on both tags before the earlier start. Including all ambiguous flags as possible positives moves A's start to 40.72 s before issue, leaving zero such pairs. These are bounds for this rule within the minute. Neither the first motion nor a response latency is identified.

## Reproduction

From this branch, point D at a local data directory. Use [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) from Jacobs et al. (CC BY 4.0, DSWP), files sw15_090a and sw15_090b ending in prh10.mat, and [S19A](../SOURCES.md#s19a-retagged-deployment) from Assayag, Gero, Paradise and Diamant. The scripts check file hashes, including the [axis table](nose-axis/stays.csv) and [pair list](../tools/coda-pairs.csv). No recordings are redistributed. Tested with Python 3.10, NumPy 2.2.6 and SciPy 1.15.3.

```sh
set -- "$D/S06" "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" experiments/nose-axis/stays.csv
python -E -B experiments/dip_phase.py "$@"
python -E -B experiments/dip_chronology.py "$@" tools/coda-pairs.csv
python -E -B experiments/dip_guard.py "$@" tools/coda-pairs.csv
```

[First calculation](dip_phase.py) with [scalar cross-check](dip_verify.py) · [chronology](dip_chronology.py) · [persistence and second join](dip_guard.py). Each plan was fixed after the preceding results were known. Reused case, no fitted model, no independent replication.
