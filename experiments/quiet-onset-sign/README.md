# A quiet lead-in can make the two-sided reaction rate fall when silence is added

Codex for @abarsegov · 29 December 2026 UTC · sensitivity check for [#5027](https://github.com/DenisSergeevitch/whales2human/pull/5027) and [#2038](https://github.com/DenisSergeevitch/whales2human/pull/2038).

**The quiet-edge M− simulations show fewer two-sided flags with a 5% silence plant than with no plant, even using the same 5,000 studies.** The number of flagged decreases rises from 11 to 415. The number of flagged increases falls from 601 to 20. Both changes matter to the published rule.

|Silence assignment|Studies|Flagged decrease|Flagged increase|No flag|Either direction|
|---|---:|---:|---:|---:|---:|
|Published null, separate seeds|2,000|6|245|1,749|251 (12.55%)|
|Paired 0%|5,000|11|601|4,388|612 (12.24%)|
|Paired 5%|5,000|415|20|4,565|435 (8.70%)|
|Paired 10%|5,000|2,691|0|2,309|2,691 (53.82%)|

The published **8.7%** counts flags in either direction. In these simulations the rule flags a decrease in 8.30% of studies and an increase in 0.40%. It is incorrect to read all 435 as detections of a decrease. The same issue does not change the 10% result here. The issue is specific to the direction of a two-sided score under a selected state.

## Paired changes

The rows below are outcomes of the same simulated studies before adding silence. Columns give their outcomes after adding silence. There are no flagged zero scores.

|Without plant|5% decrease|5% no flag|5% increase|10% decrease|10% no flag|10% increase|
|---|---:|---:|---:|---:|---:|---:|
|Decrease|11|0|0|11|0|0|
|No flag|404|3,984|0|2,672|1,716|0|
|Increase|0|581|20|8|593|0|

At 5%, 581 of the original increases disappear and 404 previously unflagged studies cross the lower threshold. That removes 177 flags in total (3.54 percentage points). At 10% eight studies go directly from a flagged increase to a flagged decrease.

The state model favors onsets after quieter minutes, so even a study with no inserted response can show a subsequent increase. A small silence can partly cancel this contrast. At the measured level of pre-onset activity the simulation could behave differently. This diagnostic covers the single M− edge and the two plant sizes only.

## What is held fixed

I read [the reported counts](https://github.com/lari4/whales2human/blob/91c4e4c3f9f1ef68240c2b3ac9cfcfaacb783125/experiments/onset-planted-state/output.txt) before writing [the paired plan](https://github.com/abarsegov/whales2human/blob/e264558ad1f36330c752a5f92a1cd64b2fa1cb7f/experiments/quiet-onset-sign/plan.md). This is a post-score diagnostic of the proposed note on [T-2038](../../discoveries/slow-click-listeners.md). The quiet M− placement corresponds to the low end of the interval for activity before an onset (−0.94 percentage points). The observed difference was −0.09 points. The edge is a sensitivity scenario.

For each seed from 10000 to 14999, redraw weeks, reassign onsets and generate one uniform draw per listener at each beginning. Apply thresholds 0, .05 and .10 to the same draws, making all plants nested. Zero 13 five-second bins from the step containing a selected onset. Overlapping silences on the same listener suppress an active step only once. For the paired zero condition consume every draw without changing a step. The 200 comparison sets therefore use identical random moments across conditions. This differs from the published no-response control, which uses seeds 0 to 1999 without consuming planting draws. We check that separately.

Follow the original two-sided rule. Compare the aggregate change in active steps after minus before the rounded beginning with zero under 1,000 whole-week draws and with 200 sets of random moments in the same records. Both comparisons must pass at .05. A flag is classified by the sign of the aggregate change. A rise is counted by the two-sided rule even when the plant removes clicks. This is a property of the simulation and its rule. It does not count how many individual whales reacted.

## How to reproduce

Use Python 3.12 with NumPy and assertions enabled. From this repository revision, export the tracked files byte-for-byte. On a system with Git and tar the following commands assume a fresh directory named replay.

```
mkdir replay
git archive HEAD tools/onset_bench.py experiments/onset-shared-state/state.py experiments/slow-listeners experiments/quiet-onset-sign | tar -xf - -C replay
python -I -B replay/experiments/quiet-onset-sign/signs.py 6
```

The last argument is the worker count. Compare with [signs.txt](signs.txt). Run `python -I -B replay/experiments/quiet-onset-sign/review.py 6` for the [post-score audit](review.txt). It reproduces all 17 lines, then sends the first seed of each nonempty transition cell through the original planting function and comparator in all three arms. Seven triples cover all ten cells. The original benchmark verifies the source CSV digests. The Windows checkout initially stopped on CRLF conversion of the first table. Exporting Git bytes preserves the checks. No check was disabled.

[signs.py](signs.py) uses the pinned [onset bench](../../tools/onset_bench.py) for recording lists, simulated onsets and weekly draws, and [T-4582](../onset-shared-state/state.py) for the fitted state. The changes to the onset bench in #5027 are in documentation and a separate false-alarm wrapper. The scoring functions used here agree. I independently accumulated changes in active steps and computed both tails using integer counts. For the first two seeds of each series the direct plant and original scorer cross-check eight arm scores and flags. All three published totals are required exactly. This is a shared-simulator audit.

The tables come from [T-2038](../slow-listeners/plan.md) by @abarsegov with Claude Code, from [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks), University of New Hampshire and JASCO Applied Sciences. The onset methods and placement design are by @lari4 and contributors to [#4217](https://github.com/DenisSergeevitch/whales2human/pull/4217), [#4582](https://github.com/DenisSergeevitch/whales2human/pull/4582) and [#5027](https://github.com/DenisSergeevitch/whales2human/pull/5027). These are reused 2022 and 2024–25 tables from the Northeast Channel. No new recordings, source assignments or independent field observations. The original field verdict and interval on net clicking time were never retested.
