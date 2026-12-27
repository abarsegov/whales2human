# What the echo match already tells us about distance

The published distance score in [#4255](https://github.com/DenisSergeevitch/whales2human/pull/4255) reproduces. **Once the matched minutes are fixed, both step 3 thresholds are already guaranteed by the matching window.** A line still has to be found there. The result measures agreement conditional on a reference match and cannot by itself tell us how well one microphone would assign a distance to each of two animals unaided.

[Plan before calculation](https://github.com/abarsegov/whales2human/blob/37acd812f7563b887938a058a5272ff3ed2fb702/experiments/range-matching-plan.md) · [Code](range_matching.py) · [Independent pair calculation](rrw_verify.py). The parent result was known. This is an audit of the same data.

## What changed when the selected line's distance was hidden?

The one-microphone estimate used 573 of 1,597 track-minutes in the eligible recordings. All 573 passed the interval check. Matching and the identities of retained rows are held fixed throughout. Aggregate the same minutes into 155 local tracks in 58 recordings on 49 recorder-days. Local tracks need not be distinct animals.

| Estimate on that support | Within-recorder rank agreement | 2.5th and 97.5th percentiles over day draws | Median distance ratio to four |
| --- | ---: | ---: | ---: |
| Reproduced one microphone | 0.672083 | 0.489897 to 0.774910 | 1.003044 |
| Four-phone lag and recorder depth only | 0.672280 | 0.488776 to 0.773325 | 0.991882 |
| Conservative bound for **every** admissible choice | at least 0.639476 | 0.435979 to 0.741477 for the floors | 0.959630 to 1.021481 |

The last row gives bounds on the fixed panel and the same 10,000 resamples, not population guarantees. The lower percentile of rank floors is positive. The full median ratio interval lies inside [2/3, 1.5]. Those are the two [step 3 criteria](https://github.com/Tenischev/whales2human/blob/34b5c8aee9af775e2cc90ccdd8c95a5e497e0a6f/experiments/one-against-four/count_four.py). Omitting any one recorder-day gave floors from 0.600409 to 0.663502. The median criterion allows large individual errors. Only 57 in 100 actual track estimates were within a factor 1.5.

The comparison estimate uses the centre of the allowed lag window, rounded to metres after conversion, without using a chosen line's lag. It has access to the reference, so it is a diagnostic only. Giving recorder-days equal weight, the mean absolute log error was 0.421872 for actual estimates and 0.418057 for this proxy. The paired difference of +0.003815 had day-draw percentiles −0.000630 to +0.008397. This does not establish equivalence.

## Can two tracks be ordered in the same window?

Among 1,751 pairs with different reference ranges at the same minute centre in the same recording, **186 (10.6%)** had both distances. Those were in 119 windows, 25 recordings and 21 recorder-days.

| Allowed distance intervals | Pairs | Correct order, half for ties | Proxy credit |
| --- | ---: | ---: | ---: |
| Forced to agree with reference | 114 | 114 | 114 |
| Forced to reverse it | 23 | 0 | 0 |
| Overlap | 49 | 24.5 | 25 |

Among the 49 overlaps, 45 gave the same estimate to the metre. This table cannot distinguish line reuse from rounding. In total, 138.5/186 (74.46%) versus 139/186 (74.73%) for the proxy. Giving every missing pair either zero or full credit brackets the total at 7.91% to 97.29%. These 60-second windows advance by 30 seconds. Pairs share windows, recordings and tracks. No independent-trial inference follows.

## Why a bound is possible

In [read_four.py](https://github.com/Tenischev/whales2human/blob/34b5c8aee9af775e2cc90ccdd8c95a5e497e0a6f/experiments/one-against-four/read_four.py), the second-pass line is chosen after predicting its lag at the minute centre and requiring it to be within 4 ms of the four-phone lag plus 1 ms. Let m be the saved reference lag, rounded to 0.1 ms. Every selected lag d must be in m + 1 ± 4.051 ms. The range in metres at recorder depth H is

```
z = min(430, 0.8 H)
f(d) = 2 H z / (1.5 d) − 1.5 d / 2
```

This decreases for positive d. Reverse the endpoints, expand by 0.501 m for rounding, and bound a track median by the medians of its minute bounds. All endpoint comparisons are rational. We relax the choice to include even unrealizable line combinations.

Within a recorder of size n, centred scaled rank xᵢ is the sum of pairwise signs divided by 2(n+1). Thus each unordered pair contributes sign(Xᵢ−Xⱼ)(yᵢ−yⱼ)/(2(n+1)) to the sum of xᵢyᵢ, with y the corresponding scaled reference rank. Disjoint intervals force the sign. Otherwise charge the worst sign against the reference order, even if those worst signs conflict. For a positive lower sum use the largest possible denominator. Ties only decrease the one-phone squared norm from n(n−1)/(12(n+1)) per recorder. Pool the sums before division. The other norm is fixed. The code returns −1 for an inconclusive numerator.

Resample days within the pooled recorder-day list as in the parent calculation, expanding multiplicities in all rank comparisons. An independent enumeration of pairs with exact rational midranks agreed within 1e−12 on the original panel and draws 1, 2 and 10,000. The verifier also exhausts small integer intervals with ties.

## Reproduce

From this fork revision's root, using Python 3.12.14 and NumPy 2.5.5, save the two original CSVs without line-ending conversion. The program checks both Git blob IDs. No audio or click times are republished.

```sh
mkdir -p inputs
base=https://raw.githubusercontent.com/Tenischev/whales2human/34b5c8aee9af775e2cc90ccdd8c95a5e497e0a6f/experiments/one-against-four/new
curl -fsSL "$base/recordings.csv" -o inputs/recordings.csv
curl -fsSL "$base/minutes.csv" -o inputs/minutes.csv
python -I -B experiments/rrw_verify.py
python -I -B experiments/range_matching.py anchor inputs
python -I -B experiments/range_matching.py bounds inputs
python -I -B experiments/range_matching.py simultaneous inputs
```

Saved outputs for [reproduction](rrw-anchor.txt), [bounds](rrw-bounds.txt) and [simultaneous pairs](rrw-simultaneous.txt) replayed byte for byte from [the code commit](https://github.com/abarsegov/whales2human/commit/a0d383283a33248f04b045dcf065c3276cee8840). Data credit to @Tenischev for the [public summaries](https://github.com/Tenischev/whales2human/tree/34b5c8aee9af775e2cc90ccdd8c95a5e497e0a6f/experiments/one-against-four/new), @lemonleks (T-2986), @abarsegov and the four-channel team, and ADEON and AEON, University of New Hampshire and partners via NOAA NCEI.

An independent ranging test would fix the one-phone lines and track assignments before revealing reference lags, charge misses and report coverage. This audit neither tests echo removal nor infers communication or movement from a range match.
