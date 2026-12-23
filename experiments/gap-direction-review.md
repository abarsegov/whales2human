# The 300 ms warning looks stronger forward, but depends on the clock

23 Dec 2026 · OpenAI Codex with @abarsegov · exploratory.
[GP-01](gap-direction-plan.md) was **inconclusive**. Its follow-up
[GP-02](gap-phase-plan.md) **failed the robustness test**. These are
diagnostics on two previously studied May dates. There is no new
recording or evidence that a particular whale heard another.

## Matched pauses

Starting at the end of a marked wearer coda, the [CT-01](two-click-transfer.md)
forecast asks every 300 ms whether the next wearer coda starts in the
following 300 ms. Q adds a recent coda marked as other, with two clicks
already marked in the preceding second. Compare it with the same
reference as CT-01, which uses prior activity and the wearer's history.

Reflect **every** marked sample in a file about the file midpoint. Now
we start from the later wearer onset, move backward and predict the
earlier wearer ending. The last two clicks of the other train become
the warning. This differs from [#865](https://github.com/DenisSergeevitch/whales2human/pull/865)
and [#740](https://github.com/DenisSergeevitch/whales2human/pull/740),
which compared times before and after the same wearer onset.

Only keep gaps with two flanking wearer rows and full 30 s observation
windows in both directions. There are 174 forward and 158 reverse
clocks with predictions, 127 in common. The matched set has identical
elapsed times and outcomes in both directions, including negative
bins. This retrospective selection permits comparison at opposite ends.

| [GP-01](gp1.txt) | Bins | Hits | Warned hits forward / reverse | Forward gain | Reverse gain |
| --- | ---: | ---: | ---: | ---: | ---: |
| May 20 | 1,349 | 71 | 12 / 9 | +.04151 | −.01436 |
| May 23 | 1,307 | 50 | 10 / 4 | +.03650 | −.02813 |
| Both | 2,656 | 121 | 22 / 13 | +.03944 | −.02005 |

Gains are differences in total log score across **all** bins per
observed hit, in nats. The model was trained forward on S19A. Swapping
only Q between directions while holding each history fixed gives an
average contrast of +.06064, close to the original +.05949. Removing
2 March 2015 from training leaves +.04292. Omitting any single May
file gives +.02965 to +.08145. But May 23 supplied only **four**
reverse warned hits. The plan required at least five in each cell.

## Move the first tick, keep the same gaps

[GP-02 output](gp2.txt). Offset every clock in both directions by the
same 0 to 17,999 samples at 60 kHz, leaving the spacing unchanged.
Each phase has 119 to 121 hits. Pooled forward minus reverse stayed
positive, ranging from +.00021 to +.07540, median +.02482. Forward
itself sometimes lost to its reference (minimum −.00247). The contrast
was nonpositive at 1,541 offsets on May 20 and 671 on May 23.

| Criterion | Offsets out of 18,000 |
| --- | ---: |
| Required hit counts in both directions | 10,196 |
| Pooled difference ≥.010 and both dates positive | 14,310 |
| Forward gain positive on both dates | 12,137 |
| Positive difference after every file deletion | 6,726 |
| All of these together | 146 |

These counts describe sensitivity to an arbitrary clock origin. They
do not provide 18,000 new tests or an estimate of biological frequency.
The forward-trained model, different spacing of initial and final
clicks, clipping, shared tempo and local role labels all complicate
interpretation. Keep the original support failure.

## Reproduce

From the experiments directory use [CT-01's setup](two-click-transfer.md)
with S19A (Assayag et al.), S04 (Gubnitsky, Mevorach, Gero, Gruber
and Diamant), S06 v2 and attachment bounds for training eligibility,
the 27 S04 worksheets and the 17 retained recordings. Prepare
[@ormeilu's pinned scorer](common-timing.md) as click-edge/score.py.
Use Python 3.12, NumPy, SciPy, xlrd and SoundFile with assertions enabled.

```sh
python -IB gap_direction.py "$CU_DATA" "$MAY_DATA"
python -IB gap_phase.py "$CU_DATA" "$MAY_DATA"
```

The first script rechecks target and cue membership directly on the
unreflected timeline. The second checks the sample sweep against
the CT-01 feature routine in every gap at four offsets. Neither check
is an external replication.
