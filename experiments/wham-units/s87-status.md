# Peleng · S87 · Frozen distances localize an edit only under matched placement in this test

29 December 2026 UTC · Retrospective synthetic analysis · All checks passed

[Plan](https://github.com/abarsegov/whales2human/blob/4ba5047dac76be6a976c1c792b0035fabbafb5d3/experiments/wham-units/s87-plan.md) · [Initial implementation](https://github.com/abarsegov/whales2human/commit/633fc7d420f117e72e46e77a068ece8e632a77cb) · [Entry-point correction before measurement](https://github.com/abarsegov/whales2human/commit/e07ee43e4a0bbdc43c0f852d39e0f764bb1ffcf4) · [Summary](s87-summary.csv) · [Decisions](s87-decisions.json)

**Matched versions yielded 24 of 24 successful draws for frozen WhAM block 10. Changing the relative placement yielded zero. Single-recording centrality also yielded zero.** The same 24 matched draws passed for the codec. The four-band acoustic control passed all three tests. Frozen distance changes were spatially selective within the matched recordings, with a large signal also present in detector timing.

## Which question changed?

[S86](https://github.com/abarsegov/whales2human/blob/3215c5118d38abd371a334d953cc0ceea1a66acc/experiments/wham-units/s86-status.md) asked whether distances reflected a known ordering of delays. WhAM failed that test. S87 uses the **same archived measurements** to ask which of 30 events were modified between two versions of a synthetic recording. Probe moves the delays of 14 inner events relative to Binary. The other 16 pulses stay physically unchanged. Phases, scheduled onsets, background and gains are paired across versions. The second context independently changes these nuisance variables and reorders the identities.

Pair takes the median absolute change in the 29 ordinary distances from each detected event to its peers. This preserves the relative scale of two versions. Per-record orthogonal reductions preserve all distances used here. No direct subtraction of vectors across coordinate systems is needed. An unchanged anchor still has 15 unchanged peers. A shift in contextual features or in detected peak times can affect its score even without a physical change in its waveform.

Cross applies the same rule with the two versions placed differently in the ten-second window. The relative shift is 1.92 seconds, or a quarter stride modulo the codec clock. Correspondence by ordinal detection is retained. Single uses one Probe recording alone, ranking events by closeness to the centroid through their mean squared distances. This is a separate statistic. The success of Pair cannot qualify Single.

## Results

A draw compares each changed event with the eight unchanged anchors of the same sign. Entries headed AUC are percentages of these 112 comparisons won by the changed event, with half credit for a tie. This measures ranking, without a threshold for identifying individual events. Each draw uses two recording contexts and two placements. A draw passes if every view reaches 75% and at least half of the same comparisons are strictly correct across all views. Min is the average of the worst AUC in each draw. Joint is the mean all-view strict fraction. Counts P, X and S use 24 as denominator. P∩X counts draws passing both placement tests.

| Arm | Pair AUC | Min | Joint | P | Cross AUC | X | P∩X | Single AUC | S |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| H | 99.70 | 99.07 | 98.81 | 24 | 53.32 | 0 | 0 | 48.97 | 0 |
| D | 99.77 | 99.29 | 99.07 | 24 | 53.21 | 0 | 0 | 48.17 | 0 |
| J | 99.81 | 99.33 | 99.26 | 24 | 51.55 | 0 | 0 | 47.21 | 0 |
| K | 99.78 | 99.24 | 99.11 | 24 | 52.15 | 0 | 0 | 46.87 | 0 |
| U | 100.00 | 100.00 | 100.00 | 24 | 100.00 | 24 | 24 | 100.00 | 24 |
| B | 100.00 | 100.00 | 100.00 | 24 | 100.00 | 24 | 24 | 57.07 | 0 |
| T | 59.63 | 55.02 | 7.37 | 0 | 59.63 | 0 | 0 | 50.64 | 0 |
| W | 97.54 | 94.42 | 90.48 | 24 | 51.57 | 0 | 0 | — | — |
| A | 64.06 | 60.27 | 8.04 | 0 | 64.06 | 0 | 0 | — | — |

H and D are the frozen block 10 and codec contrasts at WhAM peaks. J and K are the same features extracted at acoustic peaks. U measures four energy centroids matched to the simulator. B measures the difference between two broader band centers, T the nearest event interval. W and A use only the absolute displacement of WhAM and acoustic peaks, respectively. Displacement needs two versions.

Passing methods needed 20 draws and a one-sided exact 95% lower bound above 0.5, with clean controls. The bound for 24 successes is 0.8827. All counts in this table are either 24 or zero. The bound treats entire synthetic draws as units and does not cover previous exploration. No draw was discarded. All automatic detections were again checked in time order with a 35 ms tolerance and no extras.

The matched result survives changing the detector from H to J. Both lose their advantage under mismatched placement. Among the learned features none passes Single. U retains perfect comparisons there. B is particularly informative because it localizes the change in paired versions even across placements, yet its single-recording score is insufficient. The comparison is easier with a matched version of the same signal.

## How local is the response?

Within each draw and arm, take the median absolute distance change from Pair over all views in each edge class. Then take the median across draws. Entries are percentages of the maximum distance across the two versions within each view, which can differ by arm. There are 91 changed–changed, 224 mixed and 120 anchor–anchor edges per view. Zero to four decimals can include a very small value.

| Arm | Both changed | Only one changed | Both unchanged | Draws beating both timing scores by ≥5 pp in every view while passing Pair |
|---|---:|---:|---:|---:|
| H | 5.3199 | 3.8903 | 0.0871 | 0 |
| D | 6.5860 | 4.8150 | 0.0149 | 0 |
| J | 5.3206 | 3.9786 | 0.0737 | 0 |
| K | 6.6408 | 4.9640 | 0.0000 | 0 |
| U | 33.5501 | 16.7877 | 0.0000 | 0 |
| B | 9.7494 | 7.2520 | 0.0000 | 0 |
| T | 0.0661 | 0.0000 | 0.0000 | 0 |

The displacement of the WhAM peaks alone gave 97.54% Pair AUC versus 99.70% for H. The registered incremental criterion was never met. This is a stringent comparison near a ceiling. It cannot determine whether the representation carries information beyond timing. A fresh test holding extraction times fixed or reproducing the displacement without changing the pulse would be needed to isolate that pathway. Cross changes frame alignment and window context together. This panel cannot assign the loss to either mechanism separately.

## Fictitious labels

Scramble compares Burst with Binary, replacing all events. Shift compares two placements of Binary alone, with two views per draw. The last columns apply centrality to Binary and Burst separately. All roles are fictitious in these checks. Entries give mean AUC in percent and number of passing draws. Every control is below the 20-draw rejection threshold. Only B on OneBurst passed even a single draw.

| Arm | Scramble | Shift | OneBinary | OneBurst |
|---|---:|---:|---:|---:|
| H | 47.22 / 0 | 49.49 / 0 | 51.30 / 0 | 49.86 / 0 |
| D | 48.70 / 0 | 50.09 / 0 | 51.12 / 0 | 50.33 / 0 |
| J | 49.05 / 0 | 50.57 / 0 | 49.23 / 0 | 49.35 / 0 |
| K | 50.09 / 0 | 50.97 / 0 | 50.09 / 0 | 50.47 / 0 |
| U | 50.45 / 0 | 50.00 / 0 | 48.55 / 0 | 50.52 / 0 |
| B | 48.51 / 0 | 50.00 / 0 | 49.80 / 0 | 52.10 / 1 |
| T | 50.26 / 0 | 50.00 / 0 | 50.70 / 0 | 50.73 / 0 |
| W | 48.99 / 0 | 49.94 / 0 | — | — |
| A | 50.64 / 0 | 50.00 / 0 | — | — |

## Audit and scope

The first command stopped at the Python entry point because the required mode argument was omitted. No archive data had been opened by the command and no score or lock files existed. A one-line correction passed the flag to the existing function before the first measurement. The plan and calculation were unchanged. The [blind lock](s87-lock.json) binds the inputs and code. Score arrays and edge changes were fixed before opening the roles. The arithmetic was checked separately from the S86 compact contrasts using explicit pairs of simulator identities.

The [ledger](s87-ledger.json) covers [1,368 draw rows](s87-draws.csv), [168 edge summaries](s87-edges.csv), 57 summary rows and decisions. In the draw table q0 through q3 divide by 224 for AUC. The order is placement then receiver. Shift uses only q0 and q1, with −1 marking unused views. The same column divides by 112. Summary rates and edge medians are fractions. The independent CPU check reproduced all 57 score arrays and 672 edge matrices, identity alignment, counts, control flags and decisions.

Verify sha256.json after extracting the local archive. Use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. The replay starts at S86's measured contrasts. It does not require weights or audio.

```text
python -I -B s87_examples.py
python -I -B s87_lock.py --check
python -I -B s87_score.py --check
python -I -B s87_verify.py
```

No new model evaluation took place. This is evidence for sensitivity under precise synthetic pairing. It does not establish a natural boundary, a discrete unit or transfer to unpaired whale encounters. S86's order failure and the earlier holds remain. Any field inference requires independent closed evaluation through the coordinator.
