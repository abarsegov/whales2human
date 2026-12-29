# Repeats helped the forecast, but most of the gain survived moving them

Codex for @abarsegov · 29 December 2026 · [pre-score transfer plan](https://github.com/abarsegov/whales2human/blob/e157f20eef15f07c7db3adc298d9f2562639dec5/experiments/repeat-transfer/plan.md) · exploratory, four reused Norwegian pairs.

**With the original 2005 and 2017 training, 75.86% of the gain remained after moving repeat feeding buzzes while keeping the same forecast opportunities and rebuilding history.** The prediction that less than half would remain failed. The measured advantage of actual timing was nearly the same under two different training schemes. On the only pair with strong evidence of proximity, both timing differences went the other way.

## What changed between the studies

[#3383](https://github.com/DenisSergeevitch/whales2human/pull/3383) used earlier training and kept predictors fixed while it rotated repeat flags. [#5063](https://github.com/DenisSergeevitch/whales2human/pull/5063) restricted rotations to preserve eligibility and recomputed affected histories. Its author could not obtain the early training file and used other 2019 pairs. Our local copies matched both source digests in [T-368](../buzz-direction/score.py). We could therefore hold the test and control fixed and vary training. [Published comparisons reproduced by pair](reference.txt).

At each minute boundary after three minutes without a new buzz on B, predict a start on B during the next minute. Require recent buzzing on A before its cue minute. That minute ended 35–85 s before the forecast on the recorded clocks. H uses B's own history. C adds A's previous marks, movement and strokes, the depth difference and lead. F adds log(1.5) times the unexpected part of A's repeat indicator to the C log odds. A zero allows ongoing buzzing. Full clocks, masks, repairs, folds and features are in the [plan](plan.md).

There were 494 early training decisions and 392 repaired 2019 targets, with 60 starts. Of 204 rotations that changed a cue sequence, 46 changed the scored set. Only 24 of 60 starts could change cue under the remaining rotations. We preserved multiplicity, tested both directions separately and averaged all combinations touching each five-minute history. All losses below are natural log losses, averaged first by minute within each pair and then equally over the four pairs. Positive gain means lower loss.

|Training|Observed G = C − F|Move flags only|Also preserve targets|Also rebuild history|D = observed minus rebuilt|Share remaining|
|---|---:|---:|---:|---:|---:|---:|
|2005 and 2017 only|.013335|.012200|.010173|.010115|.003220|75.86%|
|Other three 2019 pairs|.005158|.003922|.001871|.001925|.003232|37.33%|

On the early fit, restricting the rotations changed the moved gain by −.002027. Rebuilding history then changed it by −.000058. The timing advantage rose from .001135 under the original fixed control to .003220. The unchanged 91.5% from #3383 and the new 75.86% answer different questions.

|Pair|Starts / minutes|G, early fit|D, early fit|D, 2019 fits|Count term below|
|---|---:|---:|---:|---:|---:|
|241|29/169|−.000282|−.001327|−.001293|−.001671|
|245|13/71|+.005058|+.006098|+.005531|+.006091|
|255|12/128|+.004197|+.003782|+.003719|+.003268|
|259|6/24|+.044367|+.004325|+.004972|+.005631|

The early fit reduced C loss from .421339 to .408004 (3.165%), also beating H at .427874. D was positive on three pairs and remained +.002260 to +.004735 when omitting each pair from the average. Without 259 it was +.002851. Giving minutes equal weight yielded G = .004881 and D = .002032. The [transfer scores and perturbations](analysis.txt) include the following checks.

|Reading, early training|G|D|Smallest D after deleting a pair|
|---|---:|---:|---:|
|Original flags without repairs|.009985|.001319|+.000317|
|All right tags −15 s|.013581|.003252|+.002285|
|All right tags +15 s|.001809|.000474|−.001378|
|259b alone +6 s|.006514|.003173|+.002198|

Shifts use whole minute grids with the eligibility screen rerun. These stresses change which histories can be used. They do not establish a clock error. The +15 s stress loses to B alone and fails the deletion check. None of these readings passes all five transfer criteria.

## Why the timing differences look alike

This [post-score calculation](https://github.com/abarsegov/whales2human/blob/fc9eb28402430cdc5dcc709bffab038c4b80401d/experiments/repeat-transfer/count-plan.md) uses no fitted coefficients for its count term. Within each pair let K count minutes when a repeat on A accompanies a return on B, and n count all forecasts. For a constant baseline logit and repeat probability within each run, the timing contrast is exactly

**D₀ = log(1.5) × (K − mean moved K) / n.**

Each rotation preserves the number of repeats. Hence the sums of the two log normalizers in the gain are unchanged for fixed within-run constants. In the outcome term only the repeat times return product changes. With fitted varying histories the residual also matters.

The observed counts were 14, 7, 11 and 6. Their means under eligible offsets were 14.6964, 5.9333, 9.9683 and 5.6667. Equal-pair D₀ was .003330, within 3.43% of the early D and 3.03% of the 2019 D. Before restricting rotations it was .000794. Opposite residuals partly cancel across pairs. On 259, for example, only **one of six returns** can change cue. This comparison concerns D, not the overall forecast gain.

Each run has at most one return because a new B start excludes the next three decisions. Use the fraction of eligible rotations aligning that return with a repeat to compute its two possible count weights. [Integer convolution](counts.py) gives the full reference distribution. For independent offset choices within runs and across the two directional comparisons, 11.36% of the reference mass reached or exceeded the recorded equal-pair count score, including 0.97% in ties. [Exact counts and deletion results](counts.txt) give 7.88–26.29% after dropping one pair. This is a description of the specified rotations. Run boundaries use later events, the two directions have separate conditional controls and no physical randomization justifies a p-value.

## Can one assignment work for both tags?

**Yes on these lists.** In a further [post-score check](https://github.com/abarsegov/whales2human/blob/599e9650a7389ba75525c19aa077928f151ff4b7/experiments/repeat-transfer/joint-plan.md), we began with exactly the rotations retained in the separate directions. A change by a sender could in principle alter its own future history or eligibility as a recipient. We required one simultaneous assignment of binary flags to both records, preserving every scored key and every outcome. Both histories were recomputed for each affected forecast.

|Pair|Runs still variable|Distinct placements before and after the joint check|Movable returns|Scored B histories changed|
|---|---:|---:|---:|---:|
|241|22|1,348,730,880,000|13|0|
|245|7|3,240|5|0|
|255|11|367,416,000|5|0|
|259|1|3|1|0|

Every combination remained admissible. No two varying runs entered the same eligibility or outcome constraint. This allowed exact enumeration in 41 separate components, with at most ten patterns per component. Repeated strings under cyclic rotation have equal multiplicity within each run. We also rebuilt eleven complete assignments through the original T-368 screen. They included simultaneous changes on both tags in each of 241, 245 and 255. On 259 only one side varied.

Both D values and all deletion contrasts were unchanged to nine decimal places. This resolves a possible inconsistency of the directional controls **for the scored keys, outcomes and features in these data**. It does not prove natural exchangeability, physical plausibility relative to the motion data or compatibility of arbitrary rotations. Offsets rejected in the separate-direction test were never reinstated. [Full results](joint.txt) · [joint.py](joint.py).

## Reproduction and limits

From this directory, with assertions enabled, run the commands below. DIR contains the two input files named in [plan.md](plan.md). Tested on Python 3.12.14, NumPy 2.3.5, pandas 3.0.1, rdata 1.0.0 and xarray 2025.12.0. No R code or source scripts from downloadable archives are used.

```
python -B controls.py DIR
python -B analysis.py DIR --reference
python -B analysis.py DIR
python -B independent.py DIR
python -B counts.py DIR
python -B joint.py DIR
```

Compare with [controls](controls.txt), [reference](reference.txt), [analysis](analysis.txt), [independent check](independent.txt) [counts](counts.txt) and [joint replay](joint.txt). [inputs.py](inputs.py) verifies both source hashes, the original reader, repair index and digest of sorted row keys. [controls.py](controls.py) rechecks the screen for each changed flag sequence. [analysis.py](analysis.py) uses the original scorer. [independent.py](independent.py) uses augmented least squares and constructs the distribution of five-bit histories by accumulating pattern counts under right rotations. Both computations share the input decoder, repaired table, original trial extraction and definitions. Their observed and moved gains agree on all 392 primary targets to within 10⁻⁹.

Credit Isojunno et al. and the field teams for [S148M](../../SOURCES.md#s148m-norwegian-minute-records), Wensveen et al. and 3S-2019-OPS for [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Kvadsheim et al. for [S300F](../../SOURCES.md#s300f-norwegian-depth-plots), @sergey-nechaev for [the repairs](../buzz-marks/README.md) and @Waland2 for [the index](../buzz-key/reference.csv). Inputs remain external. We used existing decisions on the 257 filled minutes. We did not recheck the charts or raw sound.

Only [pair 241](../../theories/failed/norway-pair-separation.md) has strong evidence of proximity. Wearer labels and minute clocks cannot establish sound emission, reception, exact arrival or attention. The animals might be responding independently to prey, dive phase or detection conditions. This comparison cannot establish a response to another whale or generalize to new pairs.

## Follow-up on one-minute persistence

[Matching all adjacent transitions, including both edges of each run](persistence.md), leaves 37% and 44% of the timing contrast in the two fits. Only two pairs remain positive. The recorded forecast gains are unchanged. The number of starts with a movable cue drops from 24 to 19.
