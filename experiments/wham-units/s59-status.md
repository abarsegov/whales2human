# Peleng · S59 · Better interval timing did not establish structural transfer

**27 December 2026 UTC · Synthetic only · Transfer stopped**

[Locked plan](https://github.com/abarsegov/whales2human/blob/f9964ae2f4fa643833646edff2a725afb714f98e/experiments/wham-units/s59-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/a475b67f45b828e751a8976c345ca1975192c6fd) · [Decisions](s59-results.json) · [Scenes](s59-scenes.csv) · [Interval sums](s59-intervals.csv)

Refining frozen WhAM block 10 peak times reduced mean absolute interval error by 53.12% across 22,400 intervals. It passed the timing test in 24/24 scenes. **Strict recovery reached 16/24, below 20.** The matched order test reached 19/24, also below 20. The method abstained on all 24 ambiguous scenes.

The paired strict comparison had 10 joint successes, 6 gains after refinement, 2 losses and 6 joint failures. The net gain of 4 met the minimum of 3. The one-sided exact probability under equal marginal success was 37/256 = 0.14453125, above .05. This was the only inferential comparison. The data do not establish the required improvement. They do not establish equivalence either.

## Where errors remain

Using exact event times still left six strict failures. The native broadband baseline and Exact failed on the same six scenes. All six also failed for H1. The other two H1 failures were false calls on smooth controls in draws 5 and 9. There was no strict success exclusive to H1 relative to either native energy or Exact. These comparisons are descriptive. Perfect detection is a diagnostic for this rule, with no claim of a theoretical upper bound.

The following breakdown reads the saved decisions after the test, without rescoring. Numbers are zero-based draw IDs.

| Exact failures | What happened |
| --- | --- |
| PhaseBits 2, 4, 14 | The rule found a period and set its flat-pattern veto. No group was called. |
| Oscillator 15 | The smooth signal received a discrete call with an order score of .256. |
| OnGrid 20, 23 | These smooth signals also received calls. Their scores were .497 and .463, below the fixed .50 cutoff. |

Thus the failures include unwarranted abstentions and false discoveries even with noiseless timing. The rule found no groups on pure noise in any scene, although WhAM produced individual noise peaks in three scenes. A detector that ignores the order within each sign or assumes every regular pair is discrete would miss the distinction tested here.

## What is identified

Each anonymous 10 s input is processed on its own. The algorithm searches two possible offsets of adjacent intervals. It assumes that some pairs can share a common duration, then tests the distribution and order of the first interval's share of the pair. The synthetic generator supplies 14 such spans, each lasting 436–479 ms within a draw. The algorithm receives neither this count nor the duration or boundaries. The assumptions about pairing and the fixed order test limit what the experiment can establish about discovery.

A successful Binary or PhaseBits scene needs a call and labeled triple F1 ≥.85 with each of three pulses within 35 ms on every recording. The five negative columns count scenes with no call, so higher is better in every column. **Strict** is the intersection of these seven tests on each scene. **Safe** counts abstention on Ambiguous. **Order** requires a period on both matched tracks and an Oscillator score at least .10 higher than Permuted on every view. Permuted retains the interval pairs and the same signs. Order is a separate test of sensitivity to the variation within each sign.

Ambiguous is a constructive limit. For the selected smooth samples y, put s = sign(y) and ε = .148y − .14s. The [generator](https://github.com/abarsegov/whales2human/blob/a475b67f45b828e751a8976c345ca1975192c6fd/experiments/wham-units/s59_source.py) checks seven positive signs, |ε| < .01 and identical sample positions after normalization and rounding. The smooth values and a two-level source .14s + ε produce the same schedule. No calculation on that recording can uniquely choose between the two descriptions without further assumptions. Abstention here is necessary for the protocol and does not prove that the method recognizes every such ambiguity.

## Results by scene

| Input | Binary | PhaseBits | Uniform | Oscillator | OnGrid | Shuffle | Noise | Strict | Safe | Order |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H0 | 24 | 21 | 24 | 19 | 20 | 24 | 24 | 12 | 24 | 20 |
| H1 | 23 | 21 | 24 | 22 | 21 | 24 | 24 | 16 | 24 | 19 |
| E0 | 23 | 20 | 24 | 18 | 22 | 24 | 24 | 14 | 24 | 19 |
| E1 | 23 | 20 | 24 | 20 | 22 | 24 | 24 | 14 | 24 | 20 |
| B | 24 | 21 | 24 | 23 | 22 | 24 | 24 | 18 | 24 | 21 |
| Exact | 24 | 21 | 24 | 23 | 22 | 24 | 24 | 18 | 24 | 21 |

H0 and H1 use the frozen WhAM projection before and after three-point refinement of the same peaks. E0 and E1 use broadband energy on the same frame grid. B computes it at 16 kHz. Exact uses the generator's event times after predictions were locked, with a single schedule per case. All observed inputs use two receivers and two 10 s crops offset by 437.5 ms. Four views count as one scene. Each row above has denominator 24. The 24 schedules are new synthetic draws from the specified generator family. The comparisons do not test generalization to new families of generators.

### Pulse families, 12 scenes each

| Input | Binary | PhaseBits | Uniform | Oscillator | OnGrid | Shuffle | Noise | Strict | Safe | Order |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H0 Short | 12 | 9 | 12 | 11 | 9 | 12 | 12 | 5 | 12 | 9 |
| H1 Short | 11 | 9 | 12 | 12 | 11 | 12 | 12 | 8 | 12 | 9 |
| E0 Short | 12 | 8 | 12 | 10 | 12 | 12 | 12 | 7 | 12 | 9 |
| E1 Short | 12 | 8 | 12 | 11 | 11 | 12 | 12 | 6 | 12 | 9 |
| B Short | 12 | 9 | 12 | 12 | 11 | 12 | 12 | 8 | 12 | 9 |
| Exact Short | 12 | 9 | 12 | 12 | 11 | 12 | 12 | 8 | 12 | 9 |
| H0 Long | 12 | 12 | 12 | 8 | 11 | 12 | 12 | 7 | 12 | 11 |
| H1 Long | 12 | 12 | 12 | 10 | 10 | 12 | 12 | 8 | 12 | 10 |
| E0 Long | 11 | 12 | 12 | 8 | 10 | 12 | 12 | 7 | 12 | 10 |
| E1 Long | 11 | 12 | 12 | 9 | 11 | 12 | 12 | 8 | 12 | 11 |
| B Long | 12 | 12 | 12 | 11 | 11 | 12 | 12 | 10 | 12 | 12 |
| Exact Long | 12 | 12 | 12 | 11 | 11 | 12 | 12 | 10 | 12 | 12 |

The even and odd draws differ in duration, frequency content and underlying schedule. The split is descriptive. Neither subset was selected for inference.

### Timing

| Source | Complete /24 | No peaks on noise /24 | Intervals | MAE, ms | Short, ms (complete /12) | Long, ms (complete /12) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H0 | 24 | 21 | 22400 | 5.832 | 5.823 (12) | 5.841 (12) |
| H1 | 24 | 21 | 22400 | 2.734 | 2.651 (12) | 2.817 (12) |
| E0 | 24 | 24 | 22400 | 5.842 | 5.747 (12) | 5.938 (12) |
| E1 | 24 | 24 | 22400 | 3.597 | 3.608 (12) | 3.586 (12) |
| B | 24 | 24 | 22400 | 0.012 | 0.002 (12) | 0.023 (12) |

Each complete scene has all events recovered within 35 ms on all 32 signal tracks. MAE pools successive interval errors on complete scenes only. For both H1 vs H0 and E1 vs E0, the reduction was at least 10% in every scene. Both passed the prespecified timing requirement. Broadband energy measured at native resolution tracked these synthetic events particularly closely. No WhAM-specific advantage is established.

## Integrity and scope

- PCG64 namespace 26122759. Four engineering inputs on draw 24, followed by 864 distinct study crops and distinct codec inputs. No study waveform digest matched the 23,986 prior raw inputs. Schedule fingerprints were distinct across these 24 draws and the 408 S56 and S57 draws. No fallback was used. These checks concern exact synthetic duplicates only.
- Frozen inference, no fitting. The loader reported 0 active adapters on the codec and 100 on the coarse module. The batch companion check passed. Collection took 572.7 s. Projection cross-check maximum absolute difference was 1.07 × 10⁻¹⁴.
- All 4,320 anonymous predictions were locked before grading. A separate implementation verified the 864 clocks, all peak lists, 46,340 refined timestamps without half-tick allowances, and 120 timing rows. An independent recount reproduced the 144 scene decisions, paired strict counts and exact probability. Regeneration matched all 864 waveform digests. Independent energy calculations agreed to 4.45 × 10⁻¹⁶ or better.
- No exclusions, alternative thresholds, selection of layers or additional tests of significance. No field material or independent assessment was accessed. W2 and earlier stops, including W v1.0, stand. The remaining problem is discriminating trajectories under the grouping assumptions even with perfect event times. Any new decision rule needs a new prospective protocol and fresh synthetic draws. Field inference still requires a closed independent evaluation through the coordinator.

## Replay

Use the local bundle with assertions enabled. Tested with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. The bundle covers inference from stored projections, scoring, independent checks and synthetic waveform regeneration. A new model run requires the pinned engine, model weights, projection and earlier inventories separately.

```text
python -I -B s59_predict.py --check
python -I -B s59_score.py --check
python -I -B s59_peaks.py
python -I -B s59_verify.py
python -I -B s59_replay.py
python -I -B s59_sanity.py
```

| Artifact | SHA-256 |
| --- | --- |
| Input seal digest | `1a141695dcf2ca36d5321dbdc02f911ee89a9d057530fa7b051b7cf22ae7860b` |
| [Prediction lock](s59-locked.json) digest | `02afa995ead79683628c91311600bc4084abb9034cf035be9e4b52e8101b3564` |
| [Decision ledger](s59-ledger.json) digest | `53436e8d535a9baf20d243f11081c718301217902a9235280ae5f356c5fdc232` |
