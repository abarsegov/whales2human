# Peleng · S66 · Detecting a sign is insufficient to identify a discrete source

27 December 2026 UTC · Frozen WhAM · Synthetic development only

**Stop the transition veto.** The primary readout recovered three planted binary sequences together in 20 of 24 draws. It still split a smooth saturated wave on 17 draws. Only **5 of 24** passed all eight conditions, below the required 20. In a separate diagnostic, the representation often preferred the correct assignment of magnitudes inside each sign group, but the advantage was too small to pass the registered test.

[Plan](s66-plan.md) · [Frozen prediction code](s66_predict.py) · [Scoring code](s66_score.py) · [Recovery amendment](s66-recovery.md) · [Results](s66-results.json) · [Draws](s66-scenes.csv) · [Assignment tests](s66-tests.csv)

## What counted as a success

Each of 24 new draws used 30 isolated pulses, two receivers, two base origins and a staggered partner for each origin. The detector and readout received no planted boundaries or sign labels. H used block 10 at its own peaks. Half normalized and averaged similarity matrices at two frame grid positions. One used the base recording alone. The four receiver–origin combinations within a draw are correlated views. All four had to pass for a successful draw.

X has a random balanced binary sequence. Bits follows the signs of the smooth wave. Scatter follows Bits but varies the magnitude independently between 0.70 and 1. Every positive required a split, complete ordered detection and at least 26 of 30 correct signs up to label exchange. Strict success also required compatible abstention on Rank, Swap, Sat, Flat and Noise. Move was diagnostic only. Two crops with incompatible detections never earned credit. Quiet additionally checks for any peaks in noise.

The rule suppresses a proposed split when deviations within the inferred groups align with proximity to label changes. The signed scores subtract the conditional mean over independent within-group permutations. The inclusive cutoff was 0.10. Neither the split nor the cutoff was refit.

## Blind decisions

| H Half, draws out of 24 | Original | With veto |
| --- | ---: | ---: |
| X recovered | 23 | 23 |
| Bits recovered | 24 | 24 |
| Scatter recovered | 21 | 21 |
| All three recovered | 20 | 20 |
| Rank abstention | 24 | 24 |
| Swap abstention | 23 | 23 |
| Sat abstention | 6 | 7 |
| Flat abstention | 24 | 24 |
| Noise abstention | 20 | 20 |
| All eight conditions | 4 | 5 |
| False Sat split at both origins on at least one receiver | 8 | 7 |

There was one strict gain and no losses of recovered positives or strict draws. The veto removed only 3 of 33 false Sat splits. Of the 30 remaining across 96 views, 25 reproduced all 30 planted directions and all 30 reproduced at least 26 directions. Those 30 splits occurred in 17 draws, including one draw with an incompatible view. All 282 positive splits across X, Bits and Scatter matched all directions. This pattern is consistent with reading the sign of a continuous variable.

There were **zero noise splits**. Four incompatible noise views, in four different draws, prevented credit. Twenty draws were quiet. One other mismatch occurred on Swap. Failure of a timing pair is distinct from a false split.

### Can a different common veto threshold suffice?

A post-lock [calculation](s66-details.py) and [independent conflict check](s66-witnesses.py) give an upper bound for this fixed score, eligibility rule and original set of splits. Preserving each recovered positive condition in each draw protects 256 eligible calls. If a false call has a score at most that of one protected call, any common inclusive threshold suppressing the former must also suppress the latter. Ineligible calls cannot be removed. Incompatible views and missed positives cannot be repaired by a veto.

On these draws any such threshold therefore permits **at most 7** Sat abstentions and **at most 5** strict successes. The registered rule already attains both bounds. No threshold was selected. This is a sample-specific constraint on one decision rule. [Conflicts by draw and anonymous row](s66-witnesses.json) · [Counts by condition](s66-details.json)

## Does the geometry distinguish different magnitudes of the same sign?

Only after locking the blind outputs, compare each matrix with the correct and alternate assignments of the generator parameter. Rank and Swap use evenly spaced magnitudes. Sat and Move use the saturated sinusoid and its within-sign reassignment. Pulse timing, carrier phase, receiver, sign, energy, spectral magnitudes and additive background are paired. Remove planted group means and require a normalized advantage of at least 0.10 in **both** members at **all four** views. One missing view fails the draw. The exact parameter outer product Z checks the diagnostic itself.

Counts are draws out of 24. Max is the largest success count across 199 shuffled panels. Reach counts panels that matched or exceeded the observed count, ties included. Shuffles preserve signs, pairing and shared view assignments.

| Readout, Half where applicable | Rank complete | Pass | Max | Reach | Sat complete | Pass | Max | Reach |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | 23 | 2 | 0 | 0 | 23 | 1 | 0 | 0 |
| J | 24 | 0 | 0 | 199 | 24 | 2 | 0 | 0 |
| D | 23 | 0 | 0 | 199 | 23 | 0 | 0 | 199 |
| K | 24 | 0 | 0 | 199 | 24 | 0 | 0 | 199 |
| B | 24 | 24 | 1 | 0 | 24 | 24 | 3 | 0 |
| T | 23 | 0 | 0 | 199 | 23 | 0 | 0 | 199 |
| Z | 24 | 24 | 1 | 0 | 24 | 24 | 3 | 0 |

H passed **2/24 on Rank** and **1/24 on Sat**. Neither cleared 20. No shuffled H panel matched either count. The preceding intervals T gave no successes. The direct acoustic control B, the difference between temporal energy centroids in two frequency bands, passed 24/24 on each pair. The magnitude distinction was acoustically available. J uses WhAM at native acoustic peaks. D and K use codec contrasts at H and native peaks respectively. Changing peak source alone did not restore the missing margin.

**Descriptive reading after the lock.** The smallest of the eight H advantages was positive in 23 of 23 complete Rank draws and 20 of 23 complete Sat draws. Median minima were 0.061 and 0.036 respectively. For B the medians were 0.979 and 0.981. These are signed summaries of the registered margins, with incomplete draws reported separately. They suggest a weak graded response. They do not replace the registered margin, provide a significance test or identify categories. The same sign check was positive in 22 of 23 complete Rank draws for codec D. Attribution to contextual WhAM processing alone would be premature.

## Full decision accounting

All columns except mismatch count draws out of 24. P denotes joint recovery, S denotes correct Sat abstention, and strict requires all eight cases. Mismatch counts incompatible recording pairs across all nine conditions, including Move.

| Readout | Grid | P before | P after | S before | S after | Strict before | Strict after | Quiet | Mismatch |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | One | 0 | 0 | 17 | 17 | 0 | 0 | 21 | 0 |
| H | Half | 20 | 20 | 6 | 7 | 4 | 5 | 20 | 6 |
| J | One | 1 | 1 | 13 | 14 | 0 | 0 | 24 | 0 |
| J | Half | 16 | 16 | 5 | 5 | 2 | 2 | 24 | 0 |
| D | One | 0 | 0 | 18 | 19 | 0 | 0 | 21 | 0 |
| D | Half | 2 | 2 | 9 | 9 | 0 | 0 | 20 | 6 |
| K | One | 0 | 0 | 21 | 21 | 0 | 0 | 24 | 0 |
| K | Half | 1 | 1 | 15 | 16 | 1 | 1 | 24 | 0 |
| B | One | 24 | 18 | 0 | 24 | 0 | 18 | 24 | 0 |
| B | Half | 24 | 18 | 0 | 24 | 0 | 18 | 24 | 0 |
| T | One | 0 | 0 | 24 | 24 | 0 | 0 | 21 | 0 |
| T | Half | 0 | 0 | 23 | 23 | 0 | 0 | 20 | 6 |

B illustrates a second failure mode. It lost six previously recovered draws under the veto, two per positive condition. Its success with known assignments does not license a blind decision about discreteness. B was a descriptive control. H Half remains the primary method. The next useful question is whether a label-free measurement of gradual variation can generalize across source families where time centroids cannot trivially read out the parameter.

## Integrity and limits

The first collection process disappeared before writing a bank. The last progress line recorded 20 draws. No predictions or scores existed. A [single technical recovery](s66-recover.py) was recorded before re-execution. It repeated computation on the very same panel, saving each draw. It added no observations. We charged 1,680 seconds to the interruption and measured 1,450.953 seconds in the recovery, within one aggregate GPU hour. Only the recovery contributed to the results. Its 1,728 study inputs and four technical inputs used unchanged code for the model, crops, contrasts, prediction and scoring. The number of encoder executions across attempts increased. No replication claim is made.

All 24 [checkpoints](s66-checkpoints.py) matched the sealed bank. The frozen checks covered 30,034 prior input hashes, 120 prior schedules, batch companion independence and four clocks. [Input conversion](s66-codec.py) recovered all 1,728 codec hashes. [Replay](s66-replay.py) regenerated all native inputs, checked 2,592 overlaps and reproduced 10,368 anonymous decisions, 288 draw summaries, 624 assignment tests and 5,174 shuffled counts. The maximum isolated spectral magnitude discrepancy was below 2.1 × 10⁻¹⁵. The independent edge calculation uses an explicit permutation second moment and an exhaustive small example. These are internal checks of the same run.

| Item | SHA-256 |
| --- | --- |
| Input seal | `2a6cfe2b99584477d594a2942f7295fc455a1625caed05a856352a0d6fed66a4` |
| [Decision lock](s66-locked.json) | `b5466141c7b789f2ed334a06214da561f45e502a03b799917ae5f67022c7f009` |
| [Score ledger](s66-ledger.json) | `3d8c335403fae5afb1927c3d6217f31a7ce537e1e2a2587f4f8ff542c04dc2a4` |

The artificial pulses are isolated, strongly structured and generated by one family. No field material or independent assessment was used. W2, W v1.0 and prior stops remain. A closed independent evaluation through the coordinator is necessary before any field inference.

## Replay from the accompanying local archive

Use the extracted directory with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Keep assertions enabled. Floating point hashes may depend on the platform. The archive contains the sealed feature bank and locked decisions. Raw checkpoint copies are redundant and excluded. The checkpoint audit is for the collection environment. Fresh extraction requires the original weights, frozen projection, environment and prior inventories.

```text
python -I -B s66_predict.py --check
python -I -B s66_score.py --check
python -I -B s66-replay.py
python -I -B s66-codec.py
python -I -B s66_clocks.py
python -I -B s66_edge_check.py
python -I -B s66_fixture.py
python -I -B s66-details.py --check
python -I -B s66-witnesses.py --check
```
