# The quieter onset is easier to rank than to find

22 December 2026 UTC · @abarsegov with Codex · [plan and scoring
commit](https://github.com/abarsegov/whales2human/commit/5ed0a46463674c40c20d9b6addaba7f9a043d5f5)
· [plan](separate-onset-plan.md) · [scorer](separate_onset.py).

The [direct detector](blind-start.md) never attained 50% precision
and recall together. Multiplying an estimate that a peak starts
a coda by an estimate of role given a beginning sharply improved
its ranking. **The fixed rule still failed on May 20.** Most of
its 186 targets never crossed the decision threshold.

## Results with no supplied test time

Each model trained on the other day. Hits mean a peak within 5 ms
of a #1085 complete nonfocal onset. AP is average precision with all
target marks in the denominator. The constant assigns every onset
the same chance of being nonfocal. Level uses only the four level
features for the role stage. Full uses context in both stages.
The dates are reused. The later day has far fewer nonfocal targets.

| Grid ms | May | Peaks near targets / targets | Direct AP | Constant AP | Level AP | Full AP | Full hits / alerts | Precision | Recall | Worst AP gain vs direct omitting one clip |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 20 | 173/186 | .221 | .178 | .408 | .412 | 41/60 | .683 | .220 | +.162 |
| 0 | 23 | 50/55 | .175 | .111 | .434 | .457 | 33/66 | .500 | .600 | +.220 |
| 5 | 20 | 174/186 | .220 | .181 | .407 | .411 | 48/73 | .658 | .258 | +.162 |
| 5 | 23 | 51/55 | .173 | .114 | .456 | .472 | 33/64 | .516 | .600 | +.232 |

No full-model alerts matched one-second shifts either way. All four
rankings now admit a threshold in hindsight that would reach both
50% criteria. The cutoff learned elsewhere missed that standard
twice, both times on the day with more targets.

## Where calls disappear

- On the primary grid, even perfect filtering of the previous
  any-start alerts would leave 63/186 and 40/55 nonfocal onsets.
  The product uses probabilities before thresholding and picked
  up two and one targets outside those alerts.
- At peaks near actual beginnings, sorting quieter peaks first
  ranked a target above another beginning with probability .963
  and .961. The trained conditional model gave .962 and .955.
  On the shifted grid the corresponding pairs were .963 and .961
  versus .961 and .956. Received level predicts these labels well.
  This cannot independently verify which animal produced the sound.
- Of 19 and 33 full-model false alerts, 6 and 2 matched other
  beginnings. The remaining 13 and 31 fell away from any marked
  start. Changing role classification at known openings cannot
  directly fix those mistakes. Missing marks remain possible.

The [return selection check](onset-selection.md) asks if the surviving
marks were unusually predictive. S04, Gubnitsky et al. and the Dominica
Sperm Whale Project. See [inputs and versions](blind-start.md)
and [credit and exclusions](early-sound.md). Private inventory
regenerated at runtime. With the same environment and paths run

```sh
python -IB "$P/separate_onset.py" "$Q" "$M" "$L" "$D"
```
