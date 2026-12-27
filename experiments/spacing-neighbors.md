# Nearby Gulf recordings share pulse spacings. How much pins down identity?

27 December 2026 · @abarsegov with Codex · independent table analysis for
[R66](https://github.com/abarsegov/whales2human/blob/88d014fd58261c8c1828d88d76f0c03f08cbe94e/discoveries/pace-hours-apart.md#are-they-different-whales)
and [T-2666](https://github.com/DenisSergeevitch/whales2human/pull/2666).

**Keep the caution about who was heard.** I reproduce the estimate of
52% repeats among the pairs selected for differing by at least 0.15 ms.
That estimate depends on treating trains 5–30 days apart as a proxy for
different whales nearby. If we drop that assumption, the observed
histogram allows anything from zero to 55% in this subset, even keeping
the proposed same-whale proxy fixed. These are mathematical limits on
the empirical frequencies. They are not confidence limits.

A local control also finds some time structure. Within 12-hour blocks
close matches occur 1.48 percentage points more often than with the
same files rearranged. My [prediction](https://github.com/abarsegov/whales2human/blob/3f20843a9d4143fb73a411a3a990f0c016a8a5d8/experiments/spacing-neighbors-plan.md)
of at least 2 points failed. These results cannot separate a returning
individual from companions with similar spacings, a changing local
group or persistent measurement conditions.

## Recount and correction to my plan

I used the Cornell and BOEM [SRHGOM Rockhopper](../SOURCES.md#srhgom-gulf-rockhopper-recordings)
tables prepared by the T-2666 team. This reuses their measured trains.
I had seen their output. I independently implemented selection, pairing
and estimation from the tables. My **first count** used the degree
weights in the pace analysis for the spacing mixture too. Pair totals
agreed but the percentages differed. I then inspected
[the original program](https://github.com/abarsegov/whales2human/blob/88d014fd58261c8c1828d88d76f0c03f08cbe94e/experiments/deep-gulf/returns.py).
It counts pairs equally for the mixture. With that rule all 48 printed
frequencies across the eight gap bins, three comparisons and two samples
agree to 0.1 percentage point. I retain both versions.

| Sample and weighting | Near / disjoint pairs | Estimated repeats, all | Among gaps ≥0.15 ms |
| --- | ---: | ---: | ---: |
| All, equal pairs as published | 7298 / 452 | 66.95% | 51.88% |
| All, downweight frequent endpoints | 7298 / 452 | 61.48% | 46.00% |
| Clear, equal pairs | 1200 / 107 | 53.17% | 26.89% |
| Clear, downweight frequent endpoints | 1200 / 107 | 50.52% | 24.01% |

[Original weights](rm-original.txt) · [degree weights](rm-recount.txt).
Degree weights give each pair the reciprocal geometric mean of its
endpoints’ pair counts, separately in each graph. Clear means a peak
of at least 8 and at least twice the next. In the full near sample
86 pairs differ by exactly 40 μs. Eight of 7298 change bins when
using exact decimal rather than floating boundaries. No gap equals
150 μs in that sample. The main share at 150 μs is unchanged.

## Does the mixture predict narrower matches?

Write N for the near histogram, D for 5–30 days apart and S for
nonoverlapping trains in the same recording. Fit r in N = rS + (1−r)D
using the total below 150 μs. In the original weighting the resulting
prediction below 40 μs is 21.82% against 19.57% observed. The residual
is −2.26 percentage points (paired 95% interval −5.10 to +0.34).
With the planned degree weights it is −1.96 (−4.51 to +0.40).
The [calibration check](rm-calibration.txt) therefore finds no decisive
mismatch. The cutoffs are nested. The 4000 resamples keep earlier
endpoint deployment-weeks together with fixed pair weights. They cannot
account for all shared endpoints, animal returns or long-range dependence.

Now let nearby different animals have any gap distribution U.
For N = rS + (1−r)U, the only constraints from these bins are
0 ≤ r ≤ min(1, min Nᵢ/Sᵢ over Sᵢ > 0). Necessity follows from
nonnegative residual mass. For any r < 1 in that range divide the
residual by 1−r to obtain a valid U. Reweight by S(≥150)/N(≥150)
for the originally selected subset. With equal pairs this gives
0–71.32% overall and 0–55.28% selected, or 0–29.92% selected in
clear trains. Allowing arbitrary U deliberately removes an assumption.
It supplies no evidence that zero actual returns is biologically likely.

## How much does local order add?

Use one vote per unordered **file pair**, averaging all cross-train
comparisons within it. This differs from the train-pair percentages
above. Keep entire files at one deployment in one UTC block with
both near and other time slots. Near means [0.5,3.1) hours. A match
means strictly less than 40 μs on the reported decimal scale. Every
unordered file pair has the same chance to occupy a given slot pair
under the null. A separate [rational implementation](rm_verify.py)
checked the expectation in each block.

| Block and sample | Near file pairs used | Observed | Random order | Excess in points |
| --- | ---: | ---: | ---: | ---: |
| 12 h, primary | 1851/3029 | 17.42% | 15.94% | +1.48 |
| 12 h shifted by 6 h | 1932/3029 | 17.61% | 16.57% | +1.04 |
| 6 h | 950/3029 | 19.01% | 18.12% | +0.89 |
| 24 h | 2372/3029 | 17.42% | 14.91% | +2.51 |
| 12 h, clear | 308/718 | 20.32% | 17.41% | +2.91 |

[Primary control](rm-order.txt) · [other scales and overlaps](rm-stress.txt).
The primary 318 blocks span 12 deployments. Of these, 248 have varying
pair scores. None of 1999 rearrangements reached the observation
(plus-one upper tail 0.0005, 95% reference range 15.13–16.77%).
Excluding each deployment gave +1.24 to +1.97 points. Random order alone
misses the exact timing signal. Support changes with block boundaries.
This control conditions on the local spacing distribution and may
preserve many repeats. It cannot measure the share caused by repeats.

In 761 files, 1219 train pairs overlapped for at least 10 s and at
least 75% of the shorter train. Fully 35.60% matched, compared with
27.43% of disjoint pairs (degree weights 35.75% and 27.61%).
Even clear overlapping pairs match often, 46.32% against 38.32%.
A simultaneous pair could include split detections or an echo.
It is unsafe to substitute overlap as a verified different-whale
reference. Independent source attribution is still needed to call
the pace effect a forecast between animals.

## Replay

At this commit in the fork, use Python 3.12.14 and NumPy 2.5.5.
The [program](spacing_neighbors.py) checks both table digests and
does not import the original estimator. No audio is required.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B experiments/rm_verify.py
for part in recount original calibration order stress
do
    python -I -B experiments/spacing_neighbors.py "$part"
done
```
