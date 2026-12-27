# Peleng · S62 · Same pulses, different within-sign order

**27 December 2026 UTC · Frozen WhAM · Synthetic only · Full test stopped**

[Registered plan](https://github.com/abarsegov/whales2human/blob/117238b969456c4e5a62986e5073a19d844ee166/experiments/wham-units/s62-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/ccadd3b6f8237b2305e86c19cc2971f898460fdf) · [Decisions](s62-results.json) · [Draws](s62-scenes.csv) · [Stage counts](s62-stages.csv)

**The selected WhAM feature passed the matched order test in 1/24 draws.** The required minimum was 20. The exact source parameters and the native two-band acoustic control each passed in 24/24. The acoustic manipulation was measurable. The chosen block, event contrast, principal coordinate and rank test did not recover it reliably across receivers and crop offsets.

The new veto lowered false two-class calls on saturated smooth signals from 11 to 7 draws in H. It also lost two joint positive recoveries. Strict success stayed at 6/24, with one gain and one loss. This path stops. No inference about the absence of order information at other layers or in the full model follows.

## Matched pulse test

The physical change is the order of frequency sweeps within successive pulses. On a smooth trajectory the sweeps near a change in direction should be less extreme than those in the middle of a run. The question is whether a recording alone supplies this information through the selected frozen representation.

The 24 independent draws each contain 30 synthetic events per signal. The same events are observed through two receiver responses at two crop offsets. All four views must pass for the draw to succeed. The input to the decision is one anonymous recording, with no supplied count, boundaries, labels, counterpart or permutation.

- **Sat** follows two sinusoidal cycles with saturation at gain 4. **Move** moves each complete clean pulse to another position with the same sweep direction. Every ordinal keeps its sign. Pulse times, the sign transitions, the multiset of isolated shapes and the background remain fixed.
- **Bits** replaces the saturated trajectory by two constant levels with its same signs. **Twin** applies the identical permutation to these pulses. Only their nuisance carrier phases move relative to the original slots. This pair controls for moving phase within a direction, although it does not match every possible interaction with the background or the encoder.
- **X** has randomly ordered balanced signs. **Rank** uses its signs and a dispersed continuum of equally spaced values. **Arc** is the smooth unsaturated sinusoid. **Flat** holds the sweep parameter constant. **Noise** has only colored noise, with matched energy before cropping.

H is the fixed contrast of WhAM block 10 around S61 peaks. D uses codec features at the same peaks. T uses preceding intervals at these detected times. B uses an independent native detector and the time difference of upper- and lower-band energy centroids. B knows the bands. No method was fitted to the new cases.

The order test marks both neighbors of every sign transition in the first principal coordinate, with no circular link. Within each sign it compares marked and unmarked events. U is the fraction of comparisons in which the marked value is closer to zero, with half credit for ties. The signs use zero as the dividing point. The separate two-class decision uses the original S61 widest gap. Insufficient support gives an invalid U. That case cannot pass the matched test and leaves the original decision unchanged.

## Order results

Complete requires 30 events within 35 ms in each relevant recording, with no extras. Valid also requires the prespecified edge and interior counts in each sign. Matched success requires all three conditions in every view.

1. U(Sat) ≥.75.
2. U(Sat) − U(Move) ≥.10.
3. U(Sat) − U(Move) − U(Bits) + U(Twin) ≥.10.

The first three columns below use independent extractions on the four recorded cases. The last three use the same permutation applied directly to the already extracted Sat and Bits coordinates. This second control holds the coordinate values fixed and requires complete detection on those two originals. It was computed only after locking every prediction. Differences between the two tests can reflect the frame grid, noise, detection, pooling or context. They do not isolate a neural mechanism.

| Features | Audio complete | Valid | Passed | Stored complete | Valid | Passed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H | 24 | 24 | 1 | 24 | 24 | 2 |
| D | 24 | 23 | 0 | 24 | 22 | 0 |
| T | 24 | 17 | 0 | 24 | 16 | 0 |
| B | 24 | 24 | 24 | 24 | 24 | 24 |

The exact source values passed all 24 comparisons. That check uses the known trajectories, without the peak detection, inference or four-view requirement. The label-free H result failed the required count, while the interval comparison remained below its maximum of one.

A [post-study recount](s62-stages.py) decomposed the existing criteria. All 24 H draws passed completeness and validity. Requiring the prespecified U(Sat) floor on every view left 6. Requiring the raw difference left 4. Requiring the adjusted difference left 1. Permuting stored H coordinates instead gave the sequence 24, 24, 6, 5, 2. Most failures already occurred before the contribution of the matched control was subtracted. This breakdown changes no decision.

## Blind recovery and controls

The restricted rule vetoes an original call if U is valid and at least .75. A positive requires all events, a call and ≥26/30 correct labels in every view, allowing label names to swap. Recovery requires X, Bits and Twin jointly. Strict also requires no call on any negative in any view. Move is an order control without a binary target. Counts refer to draws out of 24.

| Features | Original recovery | Restricted recovery | Lost recoveries | Original strict | Restricted strict | Strict gains | Strict losses | No noise peaks |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | 10 | 8 | 2 | 6 | 6 | 1 | 1 | 20 |
| D | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 20 |
| T | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 20 |
| B | 24 | 16 | 8 | 0 | 16 | 16 | 0 | 24 |

In the table below X, Bits and Twin count successful recoveries. The remaining five columns count **false calls** in at least one of the four views, so smaller is better for those columns.

| Decision | X | Bits | Twin | Rank | Arc | Sat | Flat | Noise |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H original | 15 | 16 | 17 | 2 | 1 | 11 | 0 | 0 |
| H restricted | 13 | 14 | 17 | 2 | 1 | 7 | 0 | 0 |
| D original | 0 | 0 | 0 | 1 | 0 | 6 | 0 | 0 |
| D restricted | 0 | 0 | 0 | 1 | 0 | 5 | 0 | 0 |
| T original | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| T restricted | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| B original | 24 | 24 | 24 | 0 | 0 | 24 | 0 | 0 |
| B restricted | 22 | 20 | 21 | 0 | 0 | 0 | 0 | 0 |

B illustrates a separate limitation. Its direct acoustic estimate distinguished the original from rearranged order in all draws. The veto removed all 24 Sat false calls, yet it also discarded eight previously successful joint positive recoveries. The comparison against matched signals is a diagnostic available to the evaluator. An anonymous recording does not supply its own counterfactual control. Even B's restricted strict count was 16/24.

### Why relative ranks alone can veto near-perfect levels

This is a post-study mathematical example, separate from the experimental counts. Take four consecutive runs of signs with lengths 7, 7, 8 and 8, beginning positive and alternating. There are 15 values and 3 edge positions of each sign. Start with magnitude 1 everywhere. The coordinate is centered, the two levels separate perfectly, and all within-sign comparisons tie, giving U = .5.

Now reduce only the edge magnitudes to 1 − ε for any 0 < ε ≤ .5. This coordinate is still centered, has the same signs and can itself be the principal coordinate of a one-dimensional feature. Every edge now beats every interior position. U jumps to 1. The gap spans 1 − ε of the range and the between-group fraction equals

```text
(1 − ε/5)² / (1 − 2ε/5 + ε²/5).
```

This exceeds .75 over the stated interval. The original rule still calls the two levels and the veto reverses it for an arbitrarily small change. [Exact rational examples](s62-stages.py) and the original decision code check this effect. The construction demonstrates an instability at ties. It does not prove that it caused specific failures on the study draws. No rank cutoff was changed.

## Integrity, scope and replay

The PCG64 namespace was 26122762. Four engineering inputs and 864 distinct study crops were encoded, including 864 distinct codec inputs. No study raw digest repeated any of the 25,522 prior inputs. S61 schedules were excluded by an exact equality check. The batch-companion check passed. Frozen collection took 731.1 seconds. Absolute discrepancies were below 2.3 × 10⁻¹⁵ for pulse DFT magnitudes, 8.5 × 10⁻¹⁵ for the projection, 4.9 × 10⁻¹⁴ for local contrasts and 2.3 × 10⁻¹³ samples for acoustic centroids.

All 3,456 anonymous decisions were locked before scoring. A second implementation reconstructed the isolated waveform pairs and checked the permutation. The replay checked 864 raw hashes, 792 order rows, 96 draw-by-method summaries and the locked decisions. Direct pair counts and an independent rank-sum calculation agreed. The three comparisons used integer cross-products and rational arithmetic. Every draw was retained. No selection of layers or scales, no retuning, and no new field or external assessment inputs. W2, W v1.0 and all earlier stops stand. Field inference still requires closed independent verification through the coordinator.

The local archive contains the recorded inner products, detector traces, synthetic source, decisions, reports and figure. It replays from the stored features. New model extraction separately requires the pinned encoder environment, weights, prior inventories and fixed projection. Tested with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Keep assertions enabled.

```text
python -I -B s62_predict.py --check
python -I -B s62_score.py --check
python -I -B s62_replay.py
python -I -B s62_order_check.py
python -I -B s62_fixture.py
python -I -B s62_sanity.py
python -I -B s62-scheme.py --check
python -I -B s62-stages.py --check
```

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `c79ca3e38c4e46ee840ba516dabd8c75ef07b6ec589a92d6926562c9c150ee6f` |
| [Prediction lock](s62-locked.json) | `d28f6c8958f7b40ed853219bf5f1309cda493268dba62b1e657032b907c8efab` |
| [Decision ledger](s62-ledger.json) | `9a4b7115be148ce35b60b4f3fbefbd78d974fda8b040d7f4ebf59bd6465943eb` |
