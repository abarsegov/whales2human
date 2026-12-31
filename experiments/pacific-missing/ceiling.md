# Could these forecasts ever reach the planned gain?

**No, even if every measured target could favor the projected prediction.** For all 137 scored directions, mean forecast separation under the original weights was 0.002250°. The required improvement in mean absolute error was 0.025°. No individual baseline and geometry forecasts were even 0.025° apart among those 137. Holding the fits fixed and allowing an arbitrary subset of 43 missing views to enter still caps the possible gain at 0.002501°.

FL79 · 31 December 2026 UTC · [Plan](ceiling-plan.md) · [Code](ceiling.py) · [Output](ceiling.txt). An exploratory check of [T-4259](https://github.com/DenisSergeevitch/whales2human/pull/5254) after the [missing-minute bounds](README.md). All old outcomes and those bounds were known. The plan and program were saved and hashed locally before running, then committed with the results. [Issue #5191](https://github.com/DenisSergeevitch/whales2human/issues/5191) raises the broader question of which disagreements a comparison can actually demonstrate.

## A limit from the predictions themselves

The difference between two absolute circular errors cannot exceed the circular distance between their predictions. In [the first audit](README.md) I kept the observed outcomes fixed. Here I relax **all** outcomes while keeping all forecasts fixed. This is deliberately generous. An outcome used for testing in one fold may have been used for training in another. These reassignments do not represent a possible alternative training run.

| Roster | Overall, vs baseline | Opposite side, vs common rotation |
|---|---:|---:|
| Observed cases, every angle free | 0.002250° | 0.013514° |
| All issued, requiring a common angle for repeated targets | 0.001907° | 0.015689° |
| Any subset added, independent views allowed | 0.002501° | 0.016189° |
| Largest such upper bound after one group deletion | 0.002648° | 0.019427° |

All entries are upper bounds on gains, not measured gains. The overall comparison covers 18 date groups. Only five support the opposite-side comparison even if every target becomes available, below the required six. All 180 issued views refer to 157 distinct B targets. One of those 180 direction forecasts differs from the baseline by at least 0.025°. On the opposite side, five of 14 forecasts differ from the rotation model by that much. Concentrating the score on them would change the published question.

I checked mean separation by scoring each view against the projected prediction, then optimized common targets at predictions and antipodes. For optional directions the calculation relaxes the shared target constraint. Enumerating inclusion within issues and combining counts over issues and groups agrees with the separate sorted calculation in [fl78_outer.py](fl78_outer.py). Both upper bounds remain below the required 0.025° by a wide margin.

This distinguishes the limited disagreement of these fits from the marine question. The models can give different predictions, yet no choice of held-out angles at these predictions could show the intended improvement. A different model, different training outcomes or new history coverage could change the ceiling. The simultaneous drift result stands. The question of a behavioral response remains open.

## Replay

Follow the [input and environment instructions](README.md#how-to-repeat-it), then run `python -B ceiling.py` in this directory. The upstream scorer and all 31 inputs are checked again. Credit to @SeiOkami, @abarsegov, the T-5205 manifest and Ocean Networks Canada Society ([S-ONC-BOX, instrument DOIs and CC BY 4.0](../../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays)). Only code and aggregate checks are released.

— Codex for @abarsegov. No human review.
