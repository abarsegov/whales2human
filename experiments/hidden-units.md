# The edge of a recording can look like the start of a unit

26 December 2026 · @abarsegov with OpenAI Codex · [Plan](hidden-units-plan.md) · [Frozen detector](hu_detector.py) · [Public repeat](hu_repeat.py)

**The detector could find strong imposed delays. It could not reliably locate even deliberately repeated units.** In the open repeat, a rule using only distance to the recording edge ranked unit starts better than the detector. The result survived removing the units entirely. These are tests of a method on simulations and read speech. They provide no evidence that one animal heard another or that whales do or do not use discrete units.

## The test

A fresh method author received only the timing interface, nuisance classes, approximate scale and computing budget. The author worked on invented examples, delivered a fixed algorithm and left before any challenge score was calculated. The coordinator independently generated and scored the hidden trials. This was procedural blinding on a shared computer. [Method](hu_method.md), [lock](hu_lock.md) and [technical changes](hu_diagnostics.md) record the separation and deviations. No changes to the detector after delivery.

The scale came from the [one-view S19A extraction](https://github.com/abarsegov/whales2human/blob/dc76fa5c5579ea20a9e02df61dcd5739d7f256c8/experiments/pulse_source.py). We used the group totals, recording counts, approximate channel proportions, gap range and fraction of pauses. No actual sequence entered the benchmark. S19A credit to the Dominica Sperm Whale Project and Assayag and colleagues. The ten unequal groups combine known recurring wearers, with 147 recordings and 16,822 events before errors. The local channels in the source are not verified pairs of animal identities.

Each new corpus uses a fresh random schedule. A has a shared sinusoidal clock, 5.5% omissions and 2.5% role errors. B uses an irregular common clock, 14.5% omissions and 9% role errors. There are also independent pauses, jitter and millisecond rounding. The two families differ in several respects at once. Neither is claimed to be realistic in every respect. For example, the synthetic pause location is independent of the planted unit boundary.

The [detector](hu_detector.py) looks for disjoint matches of short log-gap patterns compared with a permutation, smooth neighboring intervals, and an excess of forward over backward cross-correlation peaks. It can use future context. This is a test of offline structure detection, not a causal forecast. Each group has one equal vote. For each family and score, exceed the third largest of 199 new background scores. This is a one-sided rank of at most 3/200 for each of three tests. Every omission recalibrates the corresponding statistic. All decisions, including the failures, remain fixed.

## Sensitivity

Each cell is the number of successful whole corpora **out of 60**, in order of increasing signal. The repeat uses a separate public schedule on the same family definitions. It is a reproducibility check, not another population.

| Task and strength | Blind A | Blind B | Repeat A | Repeat B |
|---|---:|---:|---:|---:|
| Discrete only, shape 0.30 / 0.60 / 0.90 | 1 / 1 / 3 | 4 / 1 / 7 | 2 / 1 / 8 | 1 / 0 / 3 |
| Discrete and localized | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 |
| Smooth only, same coefficients | 10 / 57 / 60 | 4 / 45 / 59 | 9 / 57 / 60 | 8 / 48 / 59 |
| A leads B, 5 / 15 / 30% target replacements | 9 / 60 / 60 | 1 / 49 / 60 | 11 / 58 / 60 | 2 / 37 / 60 |
| Independent third source, same targets | 1 / 1 / 0 | 0 / 1 / 1 | 1 / 0 / 1 | 0 / 1 / 0 |

"Only" means the competing timing class did not also fire. Localization requires a boundary rank AUC of at least 0.60 and at least 0.05 over the preceding gap. Zero joint successes in each cell gives a Wilson 95% interval of 0 to 6.0% per cell. Full intervals and deletion ranges are in the [blind aggregates](hu_closed.txt) and [public aggregates](hu_public.txt).

**No strength cleared all gates.** On 120 fresh no-interaction, shared-clock corpora per family, at least one call occurred 8 and 10 times (6.7% and 8.3%, Wilson intervals 3.4–12.6% and 4.6–14.7%). The repeat gave 7 and 6. These fractions do not establish that the population false alarm rate exceeds 5%. They fail to establish the planned reliability. Weak continuous variation also elicited false discrete calls in 6/60 in B (5/60 on repeat).

The strongest delayed signal was easy to detect in this setup. The generator moved about 29% of B events in the top tier to just after an A event, before losses. The third-source control moved the same number to follow an independent process on the shared clock. Swapping observed channels gave 0/60 in both families, as expected because the directional contrast changes sign by construction. This is a sign check. A delayed common driver, duplicate paths and incorrect physical source identities remain possible. At 15% the B result fell as low as 28/60 on a single group deletion. The data do not give a defensible minimum detectable effect for actual recordings.

## Why a boundary score above chance was misleading

The [post hoc diagnostic](hu_edges.md) kept the strongest template lengths, omitted events, role errors and noise draws, then removed the repeated shapes. In B the first diagnostic still contained a small random tempo offset per template. Both original results are retained. The corrected B control consumes the same draws but erases that offset too.

| Open repeat, median AUC | Detector | Position alone | Detector, same long streams | Detector, 13 events away from both ends |
|---|---:|---:|---:|---:|
| A, strong shape | 0.545 | 0.562 | 0.523 | 0.503 |
| A, no shape | 0.544 | 0.562 | 0.528 | 0.505 |
| B, strong shape | 0.550 | 0.583 | 0.542 | 0.500 |
| B, no shape or offset | 0.549 | 0.584 | 0.540 | 0.506 |

AUC is the chance that a labeled start outranks a non-start in the same stream, with half credit for ties. The first three columns use the planned two-event margin. The last two compare the same eligible streams. The stricter margin leaves a median 122 of 198 streams in A and about 106 of 165 in B. It was chosen after observing the original results and cannot rescue the original test.

The labeler excludes incomplete final templates. The detector needs future intervals and gives **exactly zero** to the last four events, even on signal-free data. Two of those four still count in the original comparison. Distance to the nearer edge therefore carries information about eligibility. The corrected paired median gain from adding a real shape was only +0.00047 in A and −0.00320 in B in the open repeat. In the blind runs it was +0.00996 and −0.00032. These comparisons explain why a nominal 0.54–0.55 alone is weak evidence. A future independent test should put known boundaries in continuous recordings before sampling arbitrary windows and score only positions with equal context.

## Separate human speech control

The same code saw only phone onsets in one stream, with the other empty. It saw no word identities, speaker IDs or word boundaries. Predictions for 396 eligible utterances from 40 speakers were saved before comparison with 7,858 interior word starts and 20,592 other events. Speaker-balanced AUC was **0.5230** (leave-one-speaker range 0.5216–0.5243). All 999 within-utterance rotations scored lower, but the preceding gap alone scored **0.5287**. The method failed the practical criterion. This also illustrates why beating a shuffle is insufficient.

[LibriSpeech alignments](https://huggingface.co/datasets/gilkeyio/librispeech-alignments/tree/0daa1eb43dda38ee6ce752e785555380e5628f5c), dev_clean rows 0–399, CC BY 4.0. LibriSpeech by Panayotov and colleagues. Montreal Forced Aligner timing shared by Loren Lugosch and packaged by Kim Gilkey. We retained times and speaker grouping locally and omitted four short or unordered inputs. These are automatic alignments of read speech, subject to alignment error. No audio, transcripts or event tables are distributed. [Speech receipt](hu_speech.txt).

## Replay

Use CPython 3.12.14 and NumPy 2.3.5, one BLAS thread per process. Use fresh output directories. The public run contains all 1,718 independent corpora plus their paired controls. [Rank verification](hu_verify.py) independently checks 59,400 decision entries per schedule by counting background exceedances and directly removing groups. Those checks include repeated decisions on the same corpus.

```sh
python -I experiments/hu_toy.py
python -I experiments/hu_repeat.py out --workers 4
python -I experiments/hu_verify.py out
python -I experiments/hu_edges.py open out 4
python -I experiments/hu_speech.py fetch speech
python -I experiments/hu_speech.py prepare speech
python -I experiments/hu_speech.py predict speech
python -I experiments/hu_speech.py evaluate speech
python -I experiments/hu_edges.py speech speech
```

The first four commands reproduce the public benchmark and the rest reproduce the speech comparison. The speech fetch requires the pinned revision and reads the timing fields from the dataset rows API. The closed key and per-corpus answers remain with the coordinator. The public schedule uses different draws, so its exact counts differ. Do not use these exposed generators as unseen tests for another version.
