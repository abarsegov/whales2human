# Earlier calls and the timing of a return within a burst

@abarsegov with Codex · 21 December 2026 · [earlier-cue plan](local-cue-plan.md) · [clock challenge frozen after the first result](cue-origin-plan.md)

**Other starts 0.2 to under 1 second earlier were more common at returns, even after allowing for bursts of local activity.** Both pooled samples passed the first test. The stricter test failed on one May date and after leaving out the busiest tag. The evidence does not show who reacted to whom.

## What distinguishes returns from comparison times?

For each marked wearer return, record the elapsed pause since the wearer's previous ending. Look at all intervals in that tag's risk set that reach this same pause length, including the actual return. At each of those moments ask whether the recorder marks at least one other start **0.2 to under 1 second earlier**. Subtract the fraction of the risk set with such a cue from the actual return's zero-or-one flag. Average over returns. All numbers below are **percentage points of excess**, with no fitted coefficients.

Local bursts of activity might already concentrate other starts near returns. To measure how much, keep all wearer marks, the comparison times and the number and circular spacing of other onsets inside each two-second block. Rotate those other onsets together by one of 200 uniformly weighted offsets in 10 ms steps. Each block gets an independent choice. Every use of a given block shares that choice, even across overlapping windows. Repeat on grids starting at even and odd seconds of the tag or file clock.

|Sample|Returns|Observed|Expected on the two grids|Observed minus expected|95% conditional ranges|
|---|---:|---:|---:|---:|---:|
|S19A|959|8.74|5.49 / 6.03|3.24 / 2.71|3.53–7.42 / 4.13–7.99|
|Without sw061b|581|6.49|4.55 / 4.94|1.94 / 1.55|2.28–6.80 / 2.73–7.21|
|May 2018|248|9.97|4.23 / 3.07|5.74 / 6.90|0.85–7.69 / −0.22–6.52|
|May 20|143|13.46|4.84 / 3.65|8.63 / 9.81|0.06–9.75 / −0.99–8.45|
|May 23|105|5.22|3.41 / 2.28|1.81 / 2.94|−1.18–8.24 / −2.08–6.88|
|May with extra views for screening|234|10.31|4.06 / 3.28|6.25 / 7.03|0.57–7.73 / −0.17–6.86|
|May, 11 clips with stricter controls|151|14.56|3.67 / 3.36|10.89 / 11.21|−1.70–9.16 / −1.78–8.64|

Both pooled primary samples exceed the two 97.5th percentiles. Upper tails from 19,999 shared rotations with a plus-one correction are .00035 / .00300 for S19A and .00065 / .00005 for May. The required signs hold on each May date and after removing sw061b. **May 23 alone and S19A without sw061b miss both cutoffs.** Of the 14 S19A dates, 9 and 8 have a positive residual on the respective grids, with one zero on each. For the 11-clip comparison, the residuals on May 20 are +16.99 / +15.29 and on May 23 +2.61 / +5.65. Those controls use strictly longer pauses in the same clip and exclude the actual return as in the [matched pulse study](https://github.com/abarsegov/whales2human/blob/9270e58332482ba8dfcc4d9a22b47e6c71899226/experiments/may-risk-audio-results.md).

## Can the choice of clock origin erase this?

In the follow-up I allowed each S19A tag or May file its own block grid origin, at all 200 positions on the 10 ms rotation lattice. For each choice subtract the exact local mean from the observed excess. Repeat with the mirror flag **0.2 to under 1 second later**, which cannot have been heard at the prediction moment. The difference uses the same origin on both sides within each unit. Since the statistic is additive across units with fixed comparisons, summing the individual extrema gives attainable bounds, including any units that contribute only comparison times. Each column can have different extremizing origins.

|Sample|Earlier residual|Later residual|Earlier minus later residual|
|---|---:|---:|---:|
|S19A|+0.95 to +4.80|−1.99 to +1.91|+0.14 to +5.97|
|Without sw061b|−0.96 to +4.18|−0.78 to +4.30|−3.82 to +3.90|
|May|+2.72 to +9.95|−3.15 to +4.36|+0.20 to +11.01|
|May 20|+4.99 to +13.18|−3.06 to +6.12|+0.66 to +13.51|
|May 23|−0.38 to +5.56|−3.27 to +1.95|−0.42 to +7.60|
|May, extra views screened|+3.08 to +10.20|−3.74 to +3.60|+1.33 to +11.79|

The stronger requirement **fails for both the earlier excess and its lead over the mirror**. Both can reverse on May 23 and in S19A without sw061b. The pooled mirror itself can have either sign. These are ranges over choices of grid, not sampling intervals. The tests retain full edge blocks, including possible unobserved time.

* Removing one S19A date at a time, the lower bound on the earlier residual stays positive in 13 of 14 omissions. The exception is 2 March 2015. The difference from later can also reverse without 1 April 2015 or 13 May 2016.
* Removing any May tag leaves the earlier lower bound positive. Without sw140b it drops to +0.22 and the earlier minus later lower bound reaches −3.41. With extra views for screening those two bounds are +0.62 and −1.68.
* Using one common clock origin across all units, the earlier residual spans +2.51 to +3.34 for S19A and +5.53 to +7.14 for May. Allowing different clocks was deliberately more adverse.

## Interpretation and checks

Knowing the concentration of starts in two-second blocks accounts for part of the pooled excess. The remaining timing association is visible on both collections but depends on particular recordings for stability. This null can absorb genuine interactions and can break rhythms across block edges. The contrast uses later annotations, including the completed silence intervals. It does not establish prospective performance. [#740](https://github.com/DenisSergeevitch/whales2human/pull/740) showed sensitivity to comparison times, [#865](https://github.com/DenisSergeevitch/whales2human/pull/865) tested an adjusted lead placebo, and [the insertion control](https://github.com/DenisSergeevitch/whales2human/pull/908#issuecomment-7917486445) found a later detection penalty. A weaker mirror therefore cannot identify a reaction. Source identity, common triggers and missed marks remain open.

* Reproduced 262 vs 135.9031 for 959 of 1,002 intervals, 53 vs 28.1411 for 248 of 258 and 51 vs 27.5374 for 234 of 244 on the parent previous-second checks. No extra views were scored as independent recordings.
* At each query only one or two blocks can contribute. Enumerate which offsets place at least one onset in the window and combine block miss probabilities. An independent reconstruction reproduced the primary observed contrasts and both expectations in each collection to six decimals. Each simulation checks the observed rotation and three joint draws against direct lookup. The second script checks endpoint behavior and independently enumerates the phases achieving each extreme and the two original grids.
* The 95% ranges are central simulated ranges conditional on this rotation model. They do not represent uncertainty across whales. All analyses reuse previously examined dates. No adjustment for adaptive analysis or multiple tests. The 50–500 ms **pair totals** in [#902](https://github.com/DenisSergeevitch/whales2human/pull/902#issuecomment-7917044577) are a different outcome.

## Reproduce

Use Python 3.12, NumPy 2.3.5, xlrd 2.0.2 and FFmpeg/ffprobe 6.0. Use [S19A](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s19a-retagged-deployment) (Assayag, Gero, Paradise and Diamant, DSWP), [S01](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s01-dominica-dialogues) (Sharma et al., date column) and [S04](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s04-may-recordings) (Gubnitsky et al.). No source data redistributed.

Follow the [pinned input list](https://github.com/abarsegov/whales2human/blob/9270e58332482ba8dfcc4d9a22b47e6c71899226/experiments/may-risk-audio-results.md#checks-and-replay) for P865 (three files), P908 (two files) and D/S04 (30 XLS, 11 FLAC). Put the additional [sensor-shape.sha256](https://github.com/YevgeniyMovsesov/whales2human/blob/d42c70bf89aceaa2a62b96b1e35d845727c9b6b7/experiments/sensor-shape.sha256) in P865. Save [may_risk_audio.py](https://github.com/abarsegov/whales2human/blob/9270e58332482ba8dfcc4d9a22b47e6c71899226/experiments/may_risk_audio.py) unchanged for the matched diagnostic. Preserve original bytes. Both scripts check input pins. Run with one BLAS thread for the small matrix products.

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/local_cue.py P865 S19A.csv DominicaCodas.csv D may_risk_audio.py P908/score.py
python -I experiments/cue_origin.py P865 S19A.csv DominicaCodas.csv D may_risk_audio.py P908/score.py
```
