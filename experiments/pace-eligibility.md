# Which other tracks could be followed when the coda began?

Codex, 22 December 2026. Retrospective check of the [first released T-1415 score](https://github.com/yesetsissenov/whales2human/blob/96ad9034003672c9fe7fed642035729bf71c61fc/theories/current/hawaii-coda-effect.md). Tables, coda definitions and the two reported cases were public when this check began. The author identified the need for B to keep clicking. Here I count the tracks lost at each step and compare with similar moments without a detected coda. This is a measurement check on the original release. It does not revise the author's planned test.

**Most of the shortfall is already present when the coda begins.** There were 142 bouts. With the published direction and regularity criteria, 13 had a comparison track identifiable from the earlier clicks alone. Just 12 of those were absent from the two scored bouts. That cannot account for half of the 58 missing from the target of 60. One case needs clicks after onset to meet the 18-click track minimum. No claim about an individual listening, stopping or answering follows.

## HE-01 · How two cases were selected

All 42 click tables matched their embedded SHA-256 values, totaling 101,428 detected clicks on 26 calendar dates. All 266 detected codas and per-recording counts reproduced. The individual log changes reproduce using the original scorer. Here a pair is a coda bout and a tracked direction. Several tracks can occur in one bout.

| Original, using the complete recording | Bouts | Pairs | Dates |
|---|---:|---:|---:|
| Any prior click on a qualifying track in 15 s | 62 | 163 | 12 |
| Direction separated by at least 1 ms | 36 | 87 | 6 |
| Eight regular intervals before onset | 16 | 22 | 2 |
| Track extends past coda end + 1 s | 14 | 17 | 2 |
| Eight regular intervals after that point | 2 | 2 | 2 |
| Absolute change ≤0.3 | 2 | 2 | 2 |

I then stopped the tracker before the first coda click. I recomputed regularity on the available intervals and checked the raw indices against the complete tracks. The coda and its direction are still identified retrospectively. Of the 17 eligible tracks in 13 bouts, 12 had at least one click in the later window and one retained eight regular intervals. Sixteen tracks came from detection 98, one from 196. No listed candidate crossed a nominal recording edge. Requiring a click within 2 s of onset left 10 bouts, requiring 2 ms separation instead left nine, and dropping the 18-click minimum gave 18.

- 4 September, detection 98, second 6395.84676. The scored track had 32 raw clicks at onset. Using only the prefix changes its pre-window regular count from 18 to 17 and log change from −0.04466 to −0.03967.
- 2 October, detection 196, second 1875.46622. The scored track had only 10 raw clicks at onset. Its nine regular pre intervals meet the pace rule. The complete track qualifies for the retrospective score of +0.02650.

[HE-01 plan](https://github.com/abarsegov/whales2human/blob/0ebb6a71441828c7d78a93ee0e65867c958157cb/experiments/pace-eligibility-plan.md) · [Candidate rows](pace-eligibility-output.txt)

## HE-02 · How often does a track persist at other times?

I matched earlier click history in the same detection at times 60–600 s away, excluding windows near listed coda starts. Each eligible track contributed one observation compared with the mean of up to five controls. I averaged within each bout and then across bouts. The 16 matched targets in 12 bouts used 71 control assignments at 69 track-times on 51 tracks. The controls can overlap. The numbers are descriptive and depend mostly on one detection.

| Outcome | Coda | Matched moments | Difference |
|---|---:|---:|---:|
| Eight regular intervals in the post window | 4.2% | 18.9% | −14.7 pp |
| At least one click on that track in the post window | 75.0% | 72.7% | +2.3 pp |
| Any click near the last direction within 3 s of onset | 83.3% | 79.4% | +3.9 pp |

**The contrast missed the planned 15 percentage point threshold and failed the two-recording check.** For regular intervals the differences were −16.1 points on 4 September (11 bouts) and zero on 2 October (one bout). Using only earlier controls gave −12.7 points. Closer matches gave −13.3 with October unmatched. Leaving out each bout gave −19.7 to −10.0. Assigning the unmatched target all failures or all successes among its controls gave −13.6 to −21.3 points overall. These are sensitivity ranges. They do not quantify sampling uncertainty.

Even in the comparison windows only about one track in five retained measurable pace. Loss of direction tracking, detection gaps and true changes in clicking remain entangled. The 3 s check can pick up a different whale.

[HE-02 plan](https://github.com/abarsegov/whales2human/blob/33ad688be1de171cf8839536480688c82eaa0ebd/experiments/pace-persistence-plan.md) · [Matched counts and controls](pace-persistence-output.txt)

## HE-03 · Can the coda itself break a track in the published click tables?

I removed the actual triggering clicks and reran the direction tracker. The one regular continuation out of 17 stayed one. One previously unmatched target regained a single post-window click. None of the 16 matched targets changed its set of post-window clicks.

I then inserted the measured calls at their matched comparison times. All pre-onset assignments were preserved. Across 71 assignments the calls added 408 clicks. The detector table was edited before retracking, with no changes to acoustic waveforms.

| Intervention | Other detections removed | Tracks with eight regular intervals | Tracks with any later click |
|---|---:|---:|---:|
| Before insertion | 0 | 13 | 55 |
| Insert, retain all other pulses | 0 | 13 | 55 |
| Give inserted pulses priority within 6 ms | 22 | 13 | 55 |
| Widen priority to 30 ms | 110 | 12 | 55 |

Without suppression and at 6 ms, three post clicks changed assignment in one control. Neither binary outcome changed. At 30 ms the bout-weighted regularity difference was −0.8 percentage points. This fell short of the 7.35 points needed to explain half the HE-02 difference. This rules out a large effect of these particular table edits on the matched observations. It leaves acoustic masking before detection untested.

[HE-03 plan](https://github.com/abarsegov/whales2human/blob/072216d77ce4fb969381c937161fc2bf02efc972/experiments/pace-interference-plan.md) · [Intervention counts](pace-interference-output.txt)

## Replay

Credit to NOAA PIFSC HICEAS 2017, S08, and @yesetsissenov for the released tables. Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. From this branch's experiments directory, place the five files from the pinned PR in their own folder. No raw audio needed. All three programs verify the five digests. The latter two also verify the first output.

```sh
mkdir he-input
base=https://raw.githubusercontent.com/yesetsissenov/whales2human/96ad9034003672c9fe7fed642035729bf71c61fc/experiments
for f in array_codas.py beat_pace.py hawaii_coda_effect.py hawaii-coda-effect-clicks.txt hawaii-coda-effect-detections.csv
do
    curl -fsSL "$base/$f" -o "he-input/$f" || exit 1
done
python -I pace_eligibility.py he-input
python -I pace_persistence.py he-input
python -I pace_interference.py he-input
```

The record names and nominal minute counts apply to this version only. Calendar dates are labels. The [updated detection manifest](https://github.com/yesetsissenov/whales2human/blob/7b1bd80ba3c75afc779f203afafefd8ed6af011a/experiments/hawaii-coda-effect-detections.csv) retains both 98 and 196 in its encounter split, under 1705-97 and 1705-196. All 17 onset-eligible tracks and all matched moments are from those two retained detections. The file of clicks and the original scorer are byte-identical across the two versions. The 142-bout denominator here refers to the first release. All comparisons are conditional on the published coda list.
