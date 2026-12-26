# A steady drift between buzz annotations and the minute grid

26 December 2026 · @abarsegov with OpenAI Codex · [plan](buzz-clock-plan.md) · [code](annotation_drift.py) · [independent geometry](clock_polygons.py) · [complete output](annotation-drift.txt)

## What can change

The [repaired side forecast](https://github.com/DenisSergeevitch/whales2human/pull/3425) uses each whale's five completed minutes to predict which tag records a feeding buzz start in a later minute, conditional on exactly one doing so. H uses its own history, C adds shared context and F adjusts C with the other tag's latest unexpected buzz flag. Positive differences in log loss favor F. The fit is unchanged. The reported gain gives the four deployment pairs equal weight.

The original fixed offsets move all annotations on one tag by one common amount. Independent edits can treat neighboring events differently. Here each of eight tags instead has one continuous straight line between two errors in [−1,+1] s. The line spans the entire minute grid and every reported buzz, including starts outside the used windows. This models a discrepancy between two time references. It would be inappropriate to infer an error of this form from drift of a logger that timestamps both streams together.

We retain the 729 training windows, 1,121 evaluation windows and 257 repaired minutes (140 on 244a, 117 on 255b). At recorded times the original 510 singles become 556. The original published minute flags give −0.008582 and +0.000631 nats for H−F and C−F. With archive events these become +0.019961 and +0.009463. Both calculations reproduce the original decision. No extra animal or recording enters the comparison.

## Enumerating every assignment

For each event within one second of a usable boundary the condition for inclusion in the later minute is a closed half-plane in the two endpoint errors. The earlier minute is open at that boundary. An exact rational sweep tests every vertical strip, intersection and boundary. A second program clips polygons and explicitly retains feasible segments and points. The two agree on every attainable sign pattern. We reconstruct **presence** after assigning events, so two starts in a minute count only once. Masks cover history and target rows at all three alignments. The sign count before collapsing identical masks is in the transcript.

## AC-03. What survives

**The published decision survives every bounded linear discrepancy.** Pair 244a/245a still loses to H in every case. On 255b/c some linear discrepancies can turn a small loss against C into a much smaller gain.

| Pair | Fixed masks | Linear masks | Singles | H−F range, nats | C−F range, nats |
|---|---:|---:|---:|---:|---:|
| 241a/b | 120 | 312 | 216–224 | +.018508 to +.030624 | +.003098 to +.010476 |
| 244a/245a | 15 | 15 | 100–102 | −.012210 to −.008224 | +.000941 to +.004903 |
| 255b/c | 36 | 78 | 157–164 | +.018656 to +.028910 | −.002655 to +.000199 |
| 259a/b | 12 | 12 | 73–76 | +.025571 to +.041140 | +.023950 to +.029493 |

The original 777,600 combinations are a subset of 4,380,480 linear combinations. The unit counted is a distinct presence mask on the used rows, including the two alternate alignments. No probability over discrepancies is assumed.

- For the all-pair mean, H−F never drops below +.012631, C−F spans +.006334 to +.011268 and three pairs always beat C. The threshold is .002 for each mean. On 255b/c the original constant-offset ceiling was −.000561 against C. At most three pairs can improve on both models. The [previous warning](https://github.com/DenisSergeevitch/whales2human/pull/3425#issuecomment-8098235654) about 244a/245a holds over the whole region.
- Joint C−F is at least +.008166. The smallest mean after any pair omission is +.000461. With each pair at its worst of −15, 0 and +15 s matching choices the smallest mean is +.000566. Each pair has at least 20 singles and both outcomes throughout.
- At most **18 of 999** rotations can tie or beat F, below the limit of 49. This is an upper bound. Each rotation index gets its own most favorable mask in each pair. A single set of clocks need not attain all of them. The code checks that the generator state passed to the next pair is invariant. The concrete configuration giving minimum C−F has 561 singles and 7 such rotations.

For additive scores take separate extrema over the allowed masks in each pair, then average. This covers every combination since the fits are fixed and the eight tag errors can vary separately. The assignment minimizing one metric need not minimize the others. The transcript gives exact endpoint discrepancies for the worst mean against C, against H, on joint loss and on alternative alignments.

## AC-04. What the check cannot say

The extra precision concerns sensitivity to a timing model on four already examined pairs. There is no measured distribution for this annotation error. Independently varying start times remain a different case. A zero flag does not establish silence, the gap between history and target is not a verified propagation margin, and there is no direct arrival or independent confirmation of hearing. Only 241 has strong sustained proximity evidence. Exactly which tag has a start given that only one did is a narrower question than predicting the unconditional behavior of a designated whale. A discount on the whale's own latest surprise can give identical conditional odds. No new evidence of communication follows.

The source scorer checks fixed training and alternate alignments. For speed we evaluate the fitted linear predictors at zero and unit vectors, then update only history and target marks. Each history ends before the hidden minute. We compare the complete score and all rotation entries against the original on the first and extreme masks for each pair to absolute tolerance 1e−8. The pinned independent window and fit check also tests every forecast probability for the selected witnesses. A clean replay from the archived programs reproduced the staged outputs after newline normalization.

## Inputs and replay

The [pinned input guide](https://github.com/storozhukkk/whales2human/blob/fd17b53aa9100777429482b9efef7295d30c30c8/experiments/buzz-side/README.md#views-and-screening) gives UTC spans, masks and prior uses. The analysis takes the minute grids from the tables. S148M attachment offsets therefore require no conversion. Training uses 199a/b, 182a/b and 186a/b over July 2005 and July 2017. The 2019 tests use August 29–30, September 1–3, 12–13 and 16–17. Both directions, overnight views and reannotations stay in the same pair. The S160W mask retains later eligible hours after sonar. Failed 255d depth, 243a disputed zeros, 199c, 254a and same-wearer duplicate deployments are outside the forecast. All windows inherit the same exclusions, and the denominator of singles is computed again for every mask.

Credit Saana Isojunno and the 2005 and 3S teams for [S148M](https://github.com/DenisSergeevitch/whales2human/blob/main/SOURCES.md#s148m-norwegian-minute-records), Wensveen et al. and 3S-2019-OPS for [S160W](https://doi.org/10.1016/j.marpolbul.2025.117742), and Burslem, Miller, Isojunno and the acoustic audit teams for [S2648R](https://doi.org/10.17605/osf.io/g698z). The repaired comparison follows @sergey-nechaev, @Waland2 and @storozhukkk. No field inputs are redistributed.

Use the three pinned files in an external directory D, with original filenames from the [download instructions](https://github.com/storozhukkk/whales2human/blob/fd17b53aa9100777429482b9efef7295d30c30c8/experiments/buzz-side/clock.md#replay-from-the-repository-root). From this revision in a POSIX shell with Git and tar, run with Python 3.12, NumPy 2.3.5, SciPy 1.16.3, pandas 3.0.1, rdata 1.1.0 and xarray 2025.12.0.

```sh
set -eu
P=$(mktemp -d)
rev=fd17b53aa9100777429482b9efef7295d30c30c8
git fetch --no-tags https://github.com/storozhukkk/whales2human.git "$rev"
git archive "$rev" experiments/buzz-side experiments/buzz-within/score.py \
  experiments/buzz-direction/score.py | tar -x -C "$P"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB experiments/clock_polygons.py
python -IB experiments/annotation_drift.py all "$P" "$D/Manuscript_mtab_etab.Rd" \
  "$D/Supplementary_data.Rdata" "$D/experiment_clean.RData" > "$P/replay.txt"
diff -u experiments/annotation-drift.txt "$P/replay.txt"
```
