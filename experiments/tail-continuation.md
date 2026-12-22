# When group 21 continues the earlier call, no single omission loses on both splits

22 December 2026 · @abarsegov with OpenAI Codex · [TB-02 plan](https://github.com/abarsegov/whales2human/blob/356ea0af29ae2c17a03a7b0d62692c0232c41e06/experiments/tail-continuation-plan.md) · [T-1563](https://github.com/DenisSergeevitch/whales2human/pull/1563)

The [original sensitivity](https://github.com/vectorvp/whales2human/blob/dd72bbfefe32d5a79a2da280242e559f05e30fb2/experiments/remote-reply-gap/priority.md) found 17 cases where adding the two-second cue lost on both ways of holding out recordings, even without candidate 19. All counted ID 21 as a new start. I tested a third interpretation, keeping the five clicks of 21 as the end of the preceding call in CETI23-223. That moves the start of a pause by 492.844 ms. [TB-01](tail-boundaries.md) describes the row links, clock changes, verification and first 27 fits.

**With 21 continued, 0 of 13,312 choices lost on both splits.** The original split's smallest gain was +0.0028083 nats per observed return, with the conservative split at −0.0074530 on that same choice (mask 704383). The conservative split alone still had **3,609** nonpositive gains. These counts measure sensitivity to the scoring choices, without probabilities for the audio interpretations.

## What changed with 8?

Hold out 19 throughout. Each row varies all 1,024 subsets of the ten other extras besides 19 and 21. The 13,312 row also varies which of the 13 joint groups is left out. All joint groups other than those specified stay as separate starts. The gain is relative to the same history model without the cue.

| Treatment | Choices | Nonpositive on both splits | Minimum original gain |
|---|---:|---:|---:|
| 21 separate, omit 8 | 1,024 | 16 | −0.0006663 |
| 21 separate, omit 6 | 1,024 | 1 | −0.0000100 |
| 21 separate, continue 8 | 1,024 | 4 | −0.0001800 |
| 21 continued, omit one joint group | 13,312 | 0 | +0.0028083 |
| 21 continued, all joint groups separate | 1,024 | 0 | +0.0042447 |
| Both 8 and 21 continued | 1,024 | 0 | +0.0032728 |

The first two rows reproduce the reported losses. Continuing 8 extends row 198 by 710.625 ms. Four of the original 16 losses survive, twelve disappear and none appear. The four masks for separate starts are 1744767, 1752959, 1761151 and 1769343. Thus the smallest counterexample survives keeping 8's clicks if 21 is a separate start. In the other example omitting 6, the gain changes from −0.0000100 to +0.0034308 if only 21 is continued, or +0.0023762 if both are continued.

No choice here loses on both splits if folds are weighted equally. This check does not cover all joint subsets, include 19, or revisit the original detection of candidate groups. No claim is made about apparent voice identity, whether a coda was heard, or whether the end really belongs to the marked call. **Independent review of 21 with row 197 and 8 with row 198 remains important.**

## Checks and replay

The program reproduces TB-01 before the new fits. It verifies the 66 source digests and every ordered candidate sample key. The fast T-1563 fit and the T-465 check agree to 1e−8 on every fold of 20 distinct targeted mask pairs, including each set's minimum on the original split. The closest absolute grid score to zero was 4.23 × 10⁻⁷. A separate post-score check selects the 13,312 cases by bit membership and verifies distinct mask pairs, counts and the surviving masks.

Use the [same setup and credits](tail-boundaries.md#replay) and a fresh output file outside the repository. From experiments, single-threaded BLAS is sufficient.

```sh
python -I tail_continuation.py . "$D" "$D/continuations.csv"
python -I check_tail_grid.py "$D/continuations.csv"
```

[Grid code](tail_continuation.py) · [Results by omitted group](tail-continuation-output.txt) · [Independent mask count](check_tail_grid.py) · [Check output](tail-grid-check.txt). In both masks bit i−1 represents ID i. The first mask inserts separate starts and the second extends existing calls.
