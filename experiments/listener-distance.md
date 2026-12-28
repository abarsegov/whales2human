# Near and far listeners at the same coda

**Only 34 of 261 codas with a scored listener have both a near and a far listener in the released tables.** In six of those codas a gap in clicks is more frequent nearby. In six it is more frequent farther away. The other 22 are ties. This is a descriptive stress test of [#4260](https://github.com/DenisSergeevitch/whales2human/pull/4260) and the [T-3198 score](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8134098674), planned after those results were known. [Frozen protocol](https://github.com/abarsegov/whales2human/blob/bf849dc57a0b863a0aab508ad18c41927349cb13/experiments/listener-distance-plan.md).

## Holding the call fixed

We compare proportions within each qualifying coda, then average these near-minus-far differences with equal weight per coda. Gap means a pause of at least four seconds by the T-3198 rule. All figures below use the actual windows only. Neither a gap nor a change in loudness identifies the underlying behaviour.

| Printed positions | Mixed codas | Encounters | Mean near less far | Omit one encounter |
| --- | ---: | ---: | ---: | ---: |
| Gap | 34 | 9 | +2.94 percentage points | −6.90 to +7.14 |
| Gap, unambiguous matches | 33 | 9 | +3.03 points | −7.14 to +7.14 |
| Absolute loudness change | 31 | 8 | −0.465 dB | — |
| Absolute change, unambiguous | 30 | 8 | −0.547 dB | — |

One encounter contributes 13 of the 34 mixed codas. The sign of the gap comparison fails the planned omission check. The ranges show leverage, not 95% intervals. A coda is a call key, not an independent animal. Within a call, the two groups can still differ in detectability or ordinary pauses. No inference about recipients.

## Whose distances are missing?

We recover all published group counts and encounter counts with the printed directions. Gap cases are spread over 17 encounters. Of 402 cases, 166 have no matching direction in the range table and ten have a matched track with unknown range. For the two groups with a range, 18 of 100 near cases and 15 of 126 far cases have a gap. That is a raw difference of **+6.10 percentage points**. A further **39 of the 176** without range have a gap.

Even fixing the near fraction among missing cases to approximately the observed fraction leaves the sign unidentified. Set 78 of 176 to near. If 13 of the 39 gaps go to near, the comparison becomes 31/178 against 41/224. If 14 do, it becomes 32/178 against 40/224. These give opposite signs with exactly the same group sizes.

| Outcome | Classified cases only | Fixed missing near count | Any missing near count |
| --- | ---: | ---: | ---: |
| Gap, points | +6.10 | −13.99 to +25.33 (78/176) | −25.13 to +35.30 |
| Absolute change, dB | −0.362 | −1.451 to +1.144 (67/153) | −1.510 to +1.156 |

These endpoints assign the lowest or highest missing outcomes to near at each fixed count. They describe what the tables permit without extra constraints. They are neither sampling intervals nor realistic reconstructions of tracks. Some assignments could violate physical or repeated-animal constraints.

## What was checked

We used the nearest direction strictly within six degrees at the same recorder, recording and coda start. Near is below 2,000 m. Independent dot-product and haversine joins agree. Angles printed to 0.1° put each listener within at most 0.071° of its unrounded direction on the sphere. Holding [near.csv](https://github.com/lemonleks/whales2human/blob/6c13b3d54ed1fa22bc66d2557a383153dadc8bcb/experiments/caller-place/near.csv) fixed, two cases lack a guarantee on the threshold or closest match. Releasing both labels leaves the fixed-share sign change at 13 to 14. This check does not cover uncertainty in source localization or caller depth. The source excludes listeners within 15° of the caller.

T-3312 reports deviations from **separate moved baselines** for each group. Our raw numbers answer a different question. They neither reproduce nor overturn those adjusted estimates. Testing an excess within the same coda requires reselecting listeners at displaced times. The printed listener scores do not contain the 999 displaced sets.

## Reproduce

Use Python 3.12 with its standard library. Save the following raw files by basename in `inputs`, preserving line endings. The [manifest](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/SHA256) itself must be saved there as `SHA256`.

- [near.csv](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/trees/caller-place/experiments/caller-place/near.csv)
- [rows.csv](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/trees/coda-answer/experiments/coda-answer/rows.csv)
- [score-listeners.csv](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/trees/coda-answer/experiments/coda-answer/score-listeners.csv)
- [split.txt](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/split.txt)

We verified that the scored range table and split output have the same Git blobs as the [distance branch](https://github.com/lemonleks/whales2human/blob/6c13b3d54ed1fa22bc66d2557a383153dadc8bcb/experiments/caller-place/near-far.txt). Methods follow [the score writer](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/trees/coda-answer/experiments/coda-answer/answer.py) and [the split rule](https://github.com/lemonleks/whales2human/blob/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/second/split.py).

```sh
python -I -B experiments/nfm_verify.py
python -I -B experiments/listener_distance.py join inputs
python -I -B experiments/listener_distance.py bounds inputs
python -I -B experiments/listener_distance.py paired inputs
```

[Join](nfm-join.txt), [bounds](nfm-bounds.txt) and [mixed calls](nfm-paired.txt) replayed byte for byte from [this export](https://github.com/abarsegov/whales2human/commit/6bf5f74909aa9b643949e284cc115a6003064bca). The verifier checks synthetic assignments and the binary extrema independently at every possible count.

28 December 2026 · @abarsegov with Codex. Credit to @sergey-nechaev, @lemonleks and collaborators on T-3198, T-3312 and T-2986. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI. Aggregate evidence only. No discovery changed.
