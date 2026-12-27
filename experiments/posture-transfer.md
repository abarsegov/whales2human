# A score tie hides different movements on the three dates of one wearer

27 December 2026 UTC · @abarsegov with OpenAI Codex · [#3767](https://github.com/DenisSergeevitch/whales2human/pull/3767) · exploratory measurement audit.

**The forecast gains are real arithmetic savings, but their timing is fragile.** Four comparisons on the repeated wearer tie at the published increment even though the underlying contrasts differ. With the original history, no increment that keeps all posture forecasts physically feasible gives a strict later advantage across all largest disjoint selections. Shortening one history creates a narrow exception that disappears when all windows move 0.1 s later.

## Why the earlier and later scores can tie

[PT-01 plan](posture-transfer-plan.md) · [results](posture-transfer.txt). This is a post-result sensitivity check of the [#3767 reconstruction](https://github.com/ormeilu/whales2human/blob/4b3ad42aaf336ab881ba853129c48f7cd9a60f0f/experiments/posture-once/README.md), following [#3721](https://github.com/DenisSergeevitch/whales2human/pull/3721). I reproduced all 31 matches, the two absolute errors .18632034 and .17687397, and the 18 ways of selecting six comparisons with disjoint measured spans. At the original .024 increment, ten selections favor the post-call window, six tie and two favor the earlier one.

Each pair compares a 1+1+3 mark on the recorder with another five-click type in the same bout and putative caller role. Posture is the belly-down projection of gravity. D is the difference between the two posture forecast residuals over five seconds after the marks. Y is the analogous contrast one window earlier. For a positive increment h the reduction in absolute error is

```
G(h,D) = |D| − |D−h| = 2 min(h, max(0,D)) − h
T(h)   = G(h,D) − G(h,Y)
```

When D and Y both exceed h, the rule awards the same saving h however different the two residuals are. If both are nonpositive it loses h either way. I counted each distinct pair that appears in at least one largest measured selection once for this table.

| March 2015 | Selectable pairs | Ties at .024 | Ties at every h>0 | D below Y | D above Y |
|---|---:|---:|---:|---:|---:|
| 2 | 11 | 5 | 5 | 4 | 7 |
| 19 | 2 | 2 | 0 | 1 | 1 |
| 26 | 1 | 1 | 0 | 0 | 1 |
| 31 | 1 | 1 | 0 | 1 | 0 |

The last three dates share one wearer. **All four of its selectable pairs tie at .024, yet two have a larger later residual contrast and two have a smaller one.** The signed date-balanced D−Y ranges from −.110003 to −.028324 over the 18 selections. That is a diagnostic of the raw contrast, not a loss comparison.

## Testing all positive increments without fitting one

For each selection, average within date then equally across dates. Require both G and T strictly positive in every selection. The rules are piecewise linear, so all admissible intervals can be found without a grid. Two implementations agreed using exact rational arithmetic after rounding residual contrasts to ten decimal places. The central endpoints moved less than 1e−8 with nine or eleven places.

| Windows | Selections | Common range of h for both conditions, open endpoints |
|---|---:|---|
| Measured spans | 18 | (.071072, .266297) |
| Same and both shifts of 0.1 s | 60 total | (.081852, .231780) |
| Repeated wearer alone | 2 | (.068662, .268707) |
| Other date alone | 9 | Empty |
| Including 30 s matching history | 6 | Empty |

These ranges summarize previously inspected cases. The selections overlap. Neither the 18 nor the 60 are independent tests and no new h is proposed.

## Which part of the history matters?

[PT-02 plan](posture-overlap-plan.md) · [results](posture-overlap.txt). Removing March 26 alone leaves **no positive h** that gives a strictly positive timing advantage in every remaining selection. This holds also at each one-sample shift. Each other single-date omission leaves a nonempty central range. A second enumeration of the largest sets agreed with #3767.

Every comparison uses a 30 s history for matching. Only the March 26 pair uses it directly in both numerical forecasts because both marks follow a recent call credited to the wearer. Requiring disjoint predictor inputs gives exactly the 18 remaining choices obtained by dropping March 26. Requiring disjoint matching histories too leaves six of those choices.

On March 26 there are 27.1 s between the measured spans. The **last 29 of the 50 post-mark samples** of the earlier observation also enter the 300-sample reference of the later observation. With the half-return forecast their combined weight is 29/600. They are in the past when the later prediction is made. The overlap makes the two measurements dependent.

## Keeping the comparison and removing only the overlap

[PT-03 plan](posture-range-plan.md) · [results](posture-range.txt). The later mark was the 1+1+3 target. Excluding the 29 shared samples from its earlier baseline leaves 271 samples and preserves the state match.

| March 26 reference | D after | Y earlier | D−Y | Saved after | Saved earlier |
|---|---:|---:|---:|---:|---:|
| 300 samples | .282775 | .068662 | .214113 | .024 | .024 |
| 271 samples | .271702 | .057589 | .214113 | .024 | .024 |

The same baseline change enters both residuals. It cancels in their difference. Both still exceed .024. The overlap alone therefore cannot explain the original tie. Removing the **pair** has a different effect because a whole date is lost.

### Individual posture predictions have an upper limit

The [parent plan](https://github.com/ormeilu/whales2human/blob/f71ec64ea5e2d726192f644832835dd9bdefe708/experiments/roll-return/plan.md) explicitly adds the increment to the target forecast without clipping. The paired difference is a valid quantity to score. Interpreting each individual prediction as a projection of gravity also requires that it stay at or below 1. None of the 11 unique selectable targets exceeded 1 at .024 in either window. Across them the largest increment keeping every prediction feasible was **.065452**, smaller than the .071072 lower endpoint above.

I then capped each target forecast at 1 separately for its two windows. With the original 30 s history **no positive increment** earned a timing advantage in every selection. This also held at each one-sample shift, and with March 26 omitted. The original .024 results are unchanged.

### Challenge to the exception

[PT-04 plan](posture-clock-plan.md) · [results](posture-clock.txt). Trimming only the shared 29 samples *and* capping predictions left a narrow qualifying interval on the nominal clock. We therefore repeated this combination under the two existing clock offsets, recomputing matches. The same March 26 mark was the later target in each case. Subtracting the shared sum and updating both predictions agreed with direct sample exclusion.

| Uniform window shift | Selections | Range satisfying G and T after trimming and capping |
|---|---:|---|
| −0.1 s | 18 | (.060604, .073401) |
| None | 18 | (.061138, .068081) |
| +0.1 s | 24 | Empty |
| All three together | 60 total | Empty |

At .024 every selection still saves .012 to .016 against the baseline. The gain over the earlier control ranges from −.004 to +.004 across offsets. The fixed rule did not establish a timing-specific response. These shifts test sensitivity and do not estimate actual clock error.

## Limits and reproduction

Same previously studied recordings, four dates contributing centrally, one repeated wearer on three of them. The estimated body frame uses retrospective calibrations. The earlier comparison partly conditions on the movement being predicted. Role annotations do not establish the caller or reception. A transfer test needs independently recorded wearers with verified sources, stable axes, matched earlier movement and disjoint forecast histories. No raw data are redistributed.

Use Python 3.10, NumPy 2.2.6 and SciPy 1.15.3. Set D to a data directory with [DSWP S19A](../SOURCES.md#s19a-retagged-deployment) from Assayag et al. and [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) from Jacobs et al. (CC BY 4.0) under S19A/ and S06/ as in [inputs.sha256](same-call/inputs.sha256). Six prh10 recordings are required for 106a (2014), 061b, 078a, 085a, 090b and 100b (2015). The reader can also take missing MAT files from the last directory argument. Use a fresh worktree with LF files.

```sh
git fetch https://github.com/ormeilu/whales2human.git 4b3ad42aaf336ab881ba853129c48f7cd9a60f0f
git -c core.autocrlf=false worktree add --detach ../pt-reader 4b3ad42aaf336ab881ba853129c48f7cd9a60f0f
for name in transfer overlap range clock
do
    python -E -B "experiments/posture_$name.py" ../pt-reader "$D" "$D/S06"
done
```

[Intervals](posture_transfer.py) · [absolute-error verifier](posture_verify.py) · [overlap](posture_overlap.py) · [bounded forecasts](posture_range.py) · [clock check](posture_clock.py). Each plan was fixed after the preceding result was known. The original reader checks all seven data hashes. The helper code and tables used here matched the pinned parent. Exact open intervals appear in the text outputs. All printed decimal endpoints in the report are rounded.
