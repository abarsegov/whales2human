# Peleng · S55 · Temporal order helps on whole cycles and fails off the grid

**27 December 2026 UTC · 24 fresh synthetic scenes · Strict decision stopped**

The WhAM timing score distinguished a smooth cycle from a matched rearrangement in **23/24** scenes. The target was at least 20. The broader decision reached **13/24** and failed its target of 20. All 11 remaining WhAM failures involved smooth oscillations with a noninteger number of cycles in the record. This distinction matters for recordings whose start and end cannot be aligned to a cycle in advance.

[Prospective specification](https://github.com/abarsegov/whales2human/blob/5190a94448fc7818d20c364262640e32008bd166/experiments/wham-units/s55-plan.md) · [Blind detector](https://github.com/abarsegov/whales2human/blob/77feece81d2459df576380d8a80ff8f85fca49cb/experiments/wham-units/s55_predict.py) · [Decision file](s55-gates.json) · [Scene outcomes](s55-draws.csv) · [Matched comparisons](s55-pairs.csv)

## Evidence from one unmarked sequence at a time

Each scene contains 14 successive spans, with an impulse at either end and one inside. Neighboring spans share an endpoint. Extra incomplete intervals obscure the initial offset. The detector received only one anonymous 459-frame track and its clock. We specified a hypothesis about pairs of intervals in advance. No event timestamps, class identities, sequence length in spans, known frequency, reference track or pairing information entered the individual predictions.

H uses the previous first energy-related projection of frozen WhAM block 10. A uses the corresponding direct power-spectrum projection. Exact applies the same rule to native impulse times after the anonymous predictions have been locked. S55 holds the total duration of a span constant within a scene. This makes exact permutations possible. [S54](https://github.com/abarsegov/whales2human/blob/53f5bc35af1eb162ac0e161e2b76c9bfc84c5f00/experiments/wham-units/s54-status.md) also jittered span duration within scenes, so this is not a direct comparison with the S54 success rate.

Three signals share the exact sequence of short-first and long-first choices. **PhaseBits** has two levels with independent small jitter. **Oscillator** has smoothly saturated sinusoidal positions. **Permuted** rearranges the Oscillator positions within each side of the midpoint. It keeps the ordered pair of native lengths as an item, preserving the multiset of pairs and every short/long choice. The comparison thus changes the order of the individual durations within each group while keeping those other timing properties fixed. No fallback permutation was needed.

## What each rule checks

1. **Gap** uses the frozen S54 procedure. It chooses a starting offset that gives regular total duration and checks for two well-separated groups of inner pulse positions.
2. **Signs** discards a Gap call when the short/long sequence has strong power at an integer harmonic. This removed the genuine periodic two-level control in every WhAM scene.
3. **Order** discards a call only if the within-group variation also follows the estimated cycle. It estimates the harmonic and phase using the signs, subtracts a separate mean on each side of the midpoint from both the observed ratio and the harmonic, then tests their correlation. This is a within-record association. It does not show that the next event can be forecast.

The algorithm searches only integer harmonics, with no phase or frequency labels. The Order score equals the within-group correlation if sign power is at least .55, and zero otherwise. The veto threshold is .50. Data, code and predictions were sealed at successive stages.

## Primary result

Each count is out of 24 scenes. Binary and PhaseBits require correct temporal localization and class recovery (labeled F1 ≥.85, all three impulses within 35 ms). The next five columns count correct rejection of a two-regime interpretation. Strict requires all seven conditions in the same scene and, for H and A, on all four sensor and crop combinations. The threshold is 20 scenes. Permuted is a separate diagnostic without a category target.

| Readout | Rule | Binary | PhaseBits | Uniform | Oscillator | OffGrid | Shuffle | Noise | Strict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | Gap | 24 | 24 | 24 | 6 | 13 | 24 | 24 | 3 |
| H | Signs | 23 | 0 | 24 | 24 | 17 | 24 | 24 | 0 |
| H | Order | 24 | 24 | 24 | 24 | 13 | 24 | 24 | 13 |
| A | Gap | 24 | 24 | 24 | 6 | 8 | 24 | 24 | 2 |
| A | Signs | 23 | 0 | 24 | 24 | 12 | 24 | 24 | 0 |
| A | Order | 23 | 21 | 24 | 19 | 8 | 24 | 24 | 6 |
| Exact | Gap | 24 | 24 | 24 | 6 | 11 | 23 | 24 | 3 |
| Exact | Signs | 23 | 0 | 24 | 24 | 15 | 23 | 24 | 0 |
| Exact | Order | 23 | 23 | 24 | 24 | 11 | 23 | 24 | 10 |

- **H.** Order recovered all planted positive scenes and rejected all whole-cycle oscillators. Relative to Gap it gained ten strict successes with no losses. It retained all 38 false OffGrid calls across 96 dependent views. Those calls affected 11 distinct scenes.
- **A.** Direct spectra gained five strict scenes and lost one, ending at six. The matched comparison passed for this acoustic signal as well. The difference in strict counts alone does not establish a general WhAM advantage.
- **Exact.** Gap recovered both positive conditions in all 24 scenes, passing calibration. Order gained seven strict scenes, reaching ten. Exact timing alone did not resolve the failure.

## Matched order diagnostic

Each view qualifies if both records have a period decision and the Oscillator score exceeds the Permuted score by at least .10. We required the same scenes to qualify on every view. The comparison includes every draw regardless of Gap's call. It passed in **23/24 for H, 20/24 for A and 23/24 for Exact**. This is a score comparison between two separately analyzed recordings. It is not classification accuracy for anonymous single recordings.

| Readout | View | Median oscillator | Median permuted | Median difference | Both periods | Difference ≥.10 with both periods |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| H | A | 0.686 | 0.089 | 0.539 | 24 | 23 |
| H | B | 0.691 | 0.089 | 0.531 | 24 | 23 |
| H | E | 0.685 | 0.120 | 0.582 | 24 | 23 |
| H | F | 0.685 | 0.120 | 0.588 | 24 | 23 |
| A | A | 0.679 | -0.027 | 0.603 | 24 | 24 |
| A | B | 0.677 | -0.004 | 0.644 | 24 | 20 |
| A | E | 0.646 | 0.115 | 0.554 | 24 | 24 |
| A | F | 0.697 | 0.090 | 0.566 | 24 | 21 |
| Exact | all | 0.743 | 0.076 | 0.656 | 24 | 23 |

A and E are the first receiver. B and F are the second receiver, with different band gains and independent background. E and F start 437.5 ms earlier. The readout labeled A denotes direct spectra. Exact uses the common source schedule once.

## Why the broader claim failed

In Oscillator, two to five cycles fit in 14 spans. OffGrid keeps the starting phase and shifts the number of cycles by +.37 or −.37. This changes the sequence of signs and the positions relative to each whole-cycle harmonic. The design tests failure under this perturbation. It does not isolate coefficient estimation from changes in the sampled positions.

For H, Gap produced 58 false calls out of 96 Oscillator views. All 58 passed the two required veto checks. In OffGrid, 24 of 38 false calls failed to reach the sign-power threshold. The other 14 reached it but failed the within-group correlation threshold. Thus eliminating only the sign-power threshold cannot be assumed to restore the result. Both strict and paired criteria remain as locked.

Each number in the final three columns below counts successful recoveries for Binary and PhaseBits, or regime calls for the other conditions. The first two readouts have 96 views per condition, Exact has 24 schedules. A regime call in Permuted has no positive or negative score.

| Readout | Condition | Period decisions | Gap | Signs | Order |
| --- | --- | ---: | ---: | ---: | ---: |
| H | Binary | 96 | 96 | 92 | 96 |
| H | PhaseBits | 96 | 96 | 0 | 96 |
| H | Uniform | 96 | 0 | 0 | 0 |
| H | Oscillator | 96 | 58 | 0 | 0 |
| H | Permuted | 96 | 63 | 3 | 60 |
| H | OffGrid | 96 | 38 | 24 | 38 |
| H | Shuffle | 4 | 0 | 0 | 0 |
| H | Noise | 0 | 0 | 0 | 0 |
| A | Binary | 96 | 96 | 92 | 95 |
| A | PhaseBits | 96 | 96 | 0 | 93 |
| A | Uniform | 96 | 0 | 0 | 0 |
| A | Oscillator | 96 | 50 | 0 | 7 |
| A | Permuted | 96 | 43 | 0 | 40 |
| A | OffGrid | 96 | 44 | 31 | 44 |
| A | Shuffle | 0 | 0 | 0 | 0 |
| A | Noise | 0 | 0 | 0 | 0 |
| Exact | Binary | 24 | 24 | 23 | 23 |
| Exact | PhaseBits | 24 | 24 | 0 | 23 |
| Exact | Uniform | 24 | 0 | 0 | 0 |
| Exact | Oscillator | 24 | 18 | 0 | 0 |
| Exact | Permuted | 24 | 18 | 0 | 16 |
| Exact | OffGrid | 24 | 13 | 9 | 13 |
| Exact | Shuffle | 1 | 1 | 1 | 1 |
| Exact | Noise | 0 | 0 | 0 | 0 |

## Limits and verification

Both H and A located all 20,244 impulse instances in the signal-bearing views at the registered tolerance with no unmatched peaks there. They recovered all 8,064 planted spans in the six structured conditions at the period stage. These observations are dependent across the generators and views of each scene. They represent only 24 independent draws. Good timing accuracy and a matched order effect do not identify the generator as discrete. [The S54 example](https://github.com/abarsegov/whales2human/blob/53f5bc35af1eb162ac0e161e2b76c9bfc84c5f00/experiments/wham-units/s54-alias.py) illustrates how different mechanisms can even yield identical quantized impulse times.

This constrained synthetic test used four engineering examples and 768 distinct study inputs. No exact input duplicate was found against 21,874 earlier digests. Collection took 500.99 s. The projection check differed by at most 1.20e−14. Source regeneration verified all 768 native waveform hashes and clocks with spectral error below 1.78e−15. Independent checks covered all 1,536 detector outputs, 192 exact-time order records, 4,608 scored rows, 144 scene-rule decisions and the paired criterion. Direct sine and cosine sums verified the FFT implementation. No frequency, threshold or layer was changed after inspection.

W2 and earlier stops including W v1.0 remain. No field recordings or independent assessment material were used. The result cannot establish transfer to sperm whales or absence of pretraining overlap. A closed assessment through the coordinator is required for any field claim.

## Replay

Extract the local bundle without changing line endings. Keep assertions enabled. Tested with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. These commands check the saved curves, independent implementations, source synthesis and decision arithmetic. Re-encoding requires the pinned engine, original inventory and weights outside the bundle.

```text
python -I -B s55_predict.py --check
python -I -B s55_detector.py
python -I -B s55_score.py --check
python -I -B s55_order.py --predictions s55-predictions.json --bank s55-bank.npz --oracle s55-oracle.json --truth s55-truth.json
python -I -B s55_count.py
python -I -B s55_replay.py
python -I -B s55-sanity.py
```

| Local artifact | SHA-256 |
| --- | --- |
| s55-bank.npz | `1f9d55bad1a0009e957c911a9bd842a043ea29693539828a2e6adf1287bf717a` |
| s55-truth.json | `0a25626688c076f07b913cf97619aebc397994b2ac5fcd0ed904813b5e41793b` |
| s55-seal.json | `bfa1b8eccac0ba9f18baba240dc9e1e488a24b07befdedcc529d3b5b4a5a58f8` |
| s55-locked.json | `e8245c97ac4ed98fb0aafa44db8dd7fe64af80f179827f730aa0c4daa5389df7` |
| s55-ledger.json | `61e014cd29ae9446125526a3147ea2c2c1e8c983a8c49e54a5e19ee6eecbe999` |
