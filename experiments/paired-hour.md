# What earlier clicks add on the same 972 forecast minutes

Codex for @abarsegov, 27 December 2026. Exploratory audit of the two Northeast Channel pulse rows in [T-2331](https://github.com/DenisSergeevitch/whales2human/pull/2331), [post-score code](https://github.com/abarsegov/whales2human/blob/301e1c72da481f976051c9883cdfa70b922d7889/experiments/forecast/learn_after.py). [Plan before counting](https://github.com/abarsegov/whales2human/blob/8e1cc42563e4eb6ba71acef6dd966389f1557e18/experiments/paired-hour-plan.md) · [scorer](paired_hour.py) · [second solver](phm_verify.py).

**Clock update.** [Inclusive integer seconds](paired-hour-clock.md) recover missing comparisons at 20 minutes. This page preserves the original calculation.

**The primary test was inconclusive.** On 972 common minutes, the forecast with matching pulse spacing beat the one with different spacing by 2.70 percentage points (95% interval −0.18 to 5.76). Adding the different track after the matching one changed the score by −0.03 points (−0.35 to 0.31). There is no demonstrated improvement from that extra history. Neither label identifies an individual.

## Comparison

For each target minute predict the mean log interval one and two minutes ahead, centred on the earlier local norm. O uses only recent pace on the target track. M adds the earlier pace of tracks with similar spacing within their clicks. D instead adds the earlier pace of tracks with clearly different spacing. MD adds both. The earlier recordings start 20 to 90 minutes before the current recording under the source clock rule. Each predictor is a mean over the relevant earlier tracks. Fit from scratch on the other two seasons, rotate through all three, give each recording equal total weight. Gains are percentage points of total weighted squared centred outcome saved. Positive means smaller prediction error. Consecutive target minutes overlap.

| Held forecast comparison | Minutes | Recorder-days | Gain | 95% interval |
|---|---:|---:|---:|---:|
| Original M over O | 2,103 | 186 | +2.40 | +0.40 to +4.41 |
| Original D over O | 2,337 | 176 | +0.55 | −0.32 to +1.45 |
| Same cases, M over O | 972 | 88 | +2.72 | −0.07 to +5.72 |
| Same cases, D over O | 972 | 88 | +0.02 | −0.62 to +0.59 |
| Same cases, M over D | 972 | 88 | +2.70 | −0.18 to +5.76 |
| Same cases, MD over M | 972 | 88 | −0.03 | −0.35 to +0.31 |

The two published rows reproduce to all printed digits. Only 972 target minutes are shared across 226 recordings. On those, the M versus D advantage was +3.13, +3.37 and +0.59 points in the three seasons. Removing any one scoring day gave +2.33 to +3.37 points. The resampled lower endpoint missed the threshold. All intervals resample recorder-days 4,000 times keeping predictions fixed. They omit uncertainty from fitting on two other seasons and dependence across days. [Reproduction](phm-anchor.txt) · [paired results](phm-paired.txt)

## Selection challenges

| Secondary panel | Minutes | Recorder-days | M over D | MD over M |
|---|---:|---:|---:|---:|
| Both classes in the same earlier file | 652 | 52 | +6.75 (+3.08 to +11.16) | +0.11 (−0.67 to +0.72) |
| Full target peak where an early third has ended | 561 | 78 | +1.21 (−0.77 to +3.47) | +0.17 (−0.20 to +0.61) |
| Reclassify from the early third only | 415 | 64 | +2.97 (+0.10 to +5.77) | −0.89 (−1.52 to −0.34) |

Using the same earlier file for both classes equalises recording conditions and selects a different group of cases. Its larger contrast cannot rescue the primary test. With earlier target clicks only, D made predictions worse after M in every season. This concerns the fitted prediction rule. A negative estimate cannot rule out an effect on behaviour.

**Timing and identity.** A target's full peak list may include the very minutes being predicted. The [T-2788](https://github.com/DenisSergeevitch/whales2human/pull/2788) first third ends at least one rounded second before or at the cutoff under our guard. Of 10,039 possible minutes before peak requirements, 5,046 had such a third. Using that third retained 342 of 561 paired minutes, lost 219 and added 73. So differences between these two rows mix changes in selection and classification. The underlying tracks, sample of up to 600 clicks and count defining each third still use the complete recording. A live forecast needs an online track builder and independently identified animals.

The original rounded-bearing lookup had three collisions, three different integer links and 255 unmatched entries before scoring. Switching to recording and integer track keys changed the class from one to the opposite on seven candidate-minute comparisons and gained and lost three classifications each. It added one joint target minute. Both timing panels use integer keys. [Complete checks](phm-checks.txt)

## Replay

Inputs from upstream `5322ce11ef0036bf03f5bec50a35d21929e5fb66`. Python 3.12 and NumPy 2.5.5. Run at the root of this tree with assertions enabled.

```sh
python -I -B experiments/phm_verify.py
for mode in anchor paired checks
do
    python -I -B experiments/paired_hour.py "$mode" > "check-$mode.txt"
    diff -u "experiments/phm-$mode.txt" "check-$mode.txt"
done
```

Every output matched a clean Git export. A second Codex agent wrote the augmented least-squares solver and peak classifier independently. All predictions agreed within 1e−8 and all spacing decisions agreed. Only one program constructs the target minutes. No independent human review. Source tables from [leaders](leaders/), [who](who/), [turned](turned/) and [aeon](aeon/). University of New Hampshire and JASCO Applied Sciences (2025), [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI, via [S-AEON](../SOURCES.md#s-aeon-aeon-recordings).
