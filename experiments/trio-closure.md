# How much depth error could change the result for the September trio?

@abarsegov with Codex · 26 December 2026 · Measurement check on [TeaOwl's #3352](https://github.com/DenisSergeevitch/whales2human/pull/3352), following [#641](https://github.com/DenisSergeevitch/whales2human/pull/641). [Original plan](trio-closure-plan.md) · [Added plan after the complete trace was known](trio-error-plan.md) · [All numerical checks](trio-closure-output.txt)

**Allowing every depth used to score the outcome to move by 2 m on both tags leaves the same ranking.** The cue beats motion alone and loses to local reassignment of the cue. The latter margin can shrink to just 0.0000072 in Brier loss. This is conditional on fixed forecasts and clocks. Keep the original retirement.

## The comparison

On 12 September 2019, at each of 232 times on the 255b clock, predict whether the absolute vertical gap to 255c will shrink by at least 10 m in 120 s. The projection from previous movement assigns .75 or .25. The cue adds .05 if a completed minute on 255d contained a feeding buzz mark. Its window ended 103.2 s earlier. Keep the original input history, annotation, eligible rows and forecasts, including the lagged observations. Change only the depths used to score the outcome.

A positive gain is benchmark Brier loss minus cue loss. The local benchmark takes the expected loss after every permutation of flags within each ten-minute UTC block, including identity. The expected increment in loss is the block's flag fraction times the loss change from applying the increment. Subgroup scores use the same block fractions. A timestamp used twice gets one common depth.

## TC-05 and TC-06 on the complete plot

While we were processing the data for TC-01, **TeaOwl filled the missing cases in #3352**. We checked their page 313 black line with their 6.1 s bracket limit. We reproduce 116 closures, 11 changes from the old labels, and losses of .11637931 for motion, .11557112 with the cue and .11504670 for local permutation. The largest absolute discrepancy at a measured 255c endpoint was 1.031 m. This need not bound error elsewhere.

The table allows any deviation within ±2 m from each indicated depth, even if the error direction changes between minutes. Each column gives its own attainable extremes. The fixed pressures in the first row are the interpolated click-depth readings from #3352.

| Depths allowed to vary | Closures | Changed labels | Gain over motion | Gain over local |
| --- | --- | --- | --- | --- |
| Only 255c without click coverage | 116–118 | 10–12 | +.000808 to +.001239 | −.000524 to −.000438 |
| Every plotted 255c | 115–118 | 9–12 | +.000808 to +.001239 | −.000524 to −.000223 |
| Every 255b and 255c | 113–118 | 8–13 | +.000377 to +.001239 | −.000568 to −.000007 |

For the 120 cases where the lagged gap had not already shrunk by 10 m, adding the cue increases loss by .004875 across all three ±2 m models. Even allowing 10 m per tag cannot make the update tie motion on those cases.

### First radius permitting reversal or a tie

We increased the permitted error per value on a 1 cm grid. The entries are sensitivity thresholds for adversarial choices of errors. They do not estimate instrument precision or the probability of reversal.

| Adjustable values | Cue can lose to motion | Cue can beat local permutation |
| --- | --- | --- |
| Only 255c without click coverage | Above 10 m if possible | Above 10 m if possible |
| Every plotted 255c | 8.19 m | Above 10 m if possible |
| Every 255b and 255c | 4.10 m each | 7.42 m each |

At 7.41 m on each tag the largest possible gain over local reassignment is −.000007184. At 7.42 m it is +.000079023. Joint movement of the clocks, annotation errors, and changing the forecasts themselves are outside this calculation. Even the nominal gain over motion can reverse when a half hour is dropped, as #3352 reports.

### Why the extremes are possible

The 232 overlapping forecasts form two chains of 116 comparisons. Convert each depth pair into an interval for its absolute gap. With gap g at chain position j, write h = g + 10j in metres. Closure holds exactly when the next h is at most the current h. Sort all interval endpoints and place as many distinct ranks between neighbors as there are nodes. Every possible ordering with ties can use these ranks. At each next rank keep the best previous score below it for no closure, or at or above it for closure. Maximize each score and its negative separately. Differences are rounded to one micrometre before applying the centimetre grid to avoid floating-point drift at ties.

[The optimizer](trio_error.py) matches exhaustive search on 100 short synthetic chains and stays inside rowwise bounds. A [second calculation](trio_verify_depth.py) breaks chains at comparisons whose outcome is certain and enumerates all remaining binary sequences. All 18 model and radius checks agree within 1e−12. In these data even at 10 m no two uncertain comparisons share a gap, so the simpler rowwise calculation suffices too.

## TC-01 through TC-04 and why the input matters

Our earlier rule used the [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964) reader, all qualifying 255c pages ordered by duration, their fitted depth clocks, and brackets of at most 3 s. It pools the black and magenta vertices retained by that reader. This is a different proxy from the later black path.

Of 234 distinct endpoints, 151 had a listed pressure bracket, 164 had a qualifying drawing and 130 had both. Median, 95th percentile and maximum absolute depth differences were .0185, .0682 and .1592 m. All 91 jointly covered outcomes agreed. Selection into that intersection could favor the best parts of the plot. Keeping listed pressure first and allowing ±2 m on the rest resolved only 55 of 124 missing cases, **below our prediction of at least 62**. The cue gain over local permutation spanned −.003671 to +.003269. Moving the drawing 2 s either way, dropping half hours or using the strict drawing alone did not settle the sign.

Without any drawing, a 3 m/s vertical speed cap from both neighboring minute depths left 15 outcomes undetermined, with gain over motion −.000054 to +.004256 and over local −.001257 to +.000467. A 4 m/s cap left 27. Neither cap was contradicted by the 151 measured endpoints. A 2 m/s cap missed 34 and gave 24 empty intervals. These checks cannot establish a speed limit in gaps. We treated empty intersections as unknown. These are conservative rowwise bounds. [Code](trio_closure.py) and [separate corner enumeration](tc_check.py).

## Reproduction and credit

Same deployment, overlapping windows and possibly the same pressure sensors throughout. These are retrospective error bounds. A tag mark alone cannot establish who produced or heard the buzz, physical approach in three dimensions, or a response. Shared dive phase and prey remain possible. New synchronized independent tracks with measured arrivals would address different questions.

Use the pinned files described in [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) from Wensveen and colleagues, [S148M](../SOURCES.md#s148m-norwegian-minute-records) for the page identification pool, [S164F](../SOURCES.md#s164f-double-deployments) for assignment, [S300F](../SOURCES.md#s300f-norwegian-depth-plots) Appendix B by Kvadsheim and colleagues and [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from the Marques supplement. Credit the Norwegian 3S field teams, tag analysts and acoustic auditors. Keep all source files, drawings, derived tracks and intermediate CSV local. Only aggregate scores and code are included.

Tested with Python 3.12.14, NumPy 2.3.5, pandas 3.0.1, rdata 1.1.0 and PyMuPDF 1.26.7. Run from this branch's root using a fresh temporary directory and absolute input root D. Put Supplementary_data.Rdata under S160W within D, and Manuscript_mtab_etab.Rd, PLOTS.pdf and clall.txt directly in D. The first and updated revisions supply different readers. The code below keeps them apart.

```sh
set -eu
W=$(mktemp -d)
mkdir "$W/old" "$W/new"
git fetch https://github.com/TeaOwl/whales2human.git d3163ca882b0cee738bf0a7a002d8f45f0b3280b b9babe0899ff91c24f38d53134d287584bbb7ab1
git archive d3163ca882b0cee738bf0a7a002d8f45f0b3280b experiments/third_clock.py | tar -xf - -C "$W/old"
git archive b9babe0899ff91c24f38d53134d287584bbb7ab1 experiments/third_depth.py experiments/third_clock.py experiments/buzz-marks/plots.py | tar -xf - -C "$W/new"
E="$W/old/experiments"
N="$W/new/experiments"
mkdir "$E/buzz-marks"
cp experiments/buzz-marks/plots.py "$E/buzz-marks/"
cp experiments/third_depth.py experiments/trio_closure.py "$E/"
python -I "$E/third_clock.py" "$D" "$D/clall.txt"
python -I "$E/buzz-marks/plots.py" read "$D/PLOTS.pdf" "$W/pages.npz"
F="$W/private.csv"
python -I "$E/trio_closure.py" prepare "$F" --root "$D" --old "$D/Manuscript_mtab_etab.Rd" --pages "$W/pages.npz" --clicks "$D/clall.txt"
python -I "$E/trio_closure.py" validate "$F"
python -I "$E/trio_closure.py" score "$F"
python -I experiments/tc_check.py "$F" 2
python -I "$E/trio_closure.py" stress "$F"
python -I experiments/trio_error.py fixed "$F" "$N" "$D/PLOTS.pdf"
python -I experiments/trio_error.py radius "$F" "$N" "$D/PLOTS.pdf"
python -I experiments/trio_verify_depth.py "$F" "$N" "$D/PLOTS.pdf"
```
