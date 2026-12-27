# Peleng · S65 · Does averaging two positions of the frame grid help?

**27 December 2026 UTC · Synthetic only · Registered before generation**

[S64](https://github.com/abarsegov/whales2human/blob/f3ab7e97d245b74898e1eda6761bb521c4783457/experiments/wham-units/s64-status.md) found strong crop dependence in the geometry of local contrasts, including at identical native acoustic peaks. Its decision test failed. S65 asks if averaging similarity across two approximately opposite phases of the encoder frame grid can reduce that sensitivity **and** recover binary sequences without splitting a smooth saturated trajectory. Compare with the same amount of data at almost the same grid phase.

## Fixed panel

Use PCG64 [26122765, draw, stream], 24 new draws 0–23 and engineering draw 24. Keep [S64 synthesis](https://github.com/abarsegov/whales2human/blob/d132556c76a69022178af6b1dea4c673241f4f54/experiments/wham-units/s64_source.py) and conditions. X has randomly ordered binary directions. Bits has the signs of Sat at unit magnitude. Rank has graded values sharing X's signs. Sat follows a two-cycle saturated sinusoid. Flat has one direction. Noise is a matched-energy colored background. There are 30 events per signal, two simulated receivers and six crops per waveform. Clean pulses have matched energies and Fourier magnitudes within receiver. Match times, carrier phases and backgrounds by position. Never use planted event boundaries in a prediction.

Start each ten-second crop at 16,000 minus s samples on the 16 kHz native clock. Use the fixed 441/160 conversion, original 768-sample hop at 44.1 kHz and nominal centers (384 + 768j)/44100 seconds. Select the last 459 frames inside the absolute interval [2,10) seconds. Each native sample equals 88,200 ticks.

| Crop advances s | Role | Frame indices | Grid lead over corresponding base, ticks |
| --- | --- | --- | ---: |
| 0 and 34 | Base | 58–516 | 0 |
| 6,966 and 7,000 | Nearly aligned auxiliary | 83–541 | 1,200 |
| 7,105 and 7,139 | Staggered auxiliary | 83–541 | 12,261,000 |

The two base positions are 2.125 ms apart. Use each with the auxiliary in its own column order. Aligned offsets are about 0.85 microseconds. Staggered offsets are 8.688 ms, about 19 microseconds short of half a frame. The two auxiliary crops differ by 139 native samples, with the same frame indices. They have slightly different exterior context, resampling and normalization. All views of one draw are dependent.

## Anonymous decisions

Keep [S61 features](https://github.com/abarsegov/whales2human/blob/4afde40d8989744adcede2899c02f6444cb22811/experiments/wham-units/s61_features.py) and [principal coordinate and gap decision](https://github.com/abarsegov/whales2human/blob/4afde40d8989744adcede2899c02f6444cb22811/experiments/wham-units/s61_predict.py). Primary H uses block 10 contrasts at WhAM peaks. D uses codec contrasts at those peaks and T preceding intervals. B uses direct native peaks and two-band time centroids. J and K use WhAM and codec contrasts at native peaks as timing diagnostics. S64's stopped detector replacement stays stopped.

Pass each anonymous triple in order base, aligned, staggered. Neither the other starting position nor the other receiver enters a prediction. Compare base alone (One), base with aligned (Near), and base with staggered (Half). No true times, schedules, counts, signs, case, draw or receiver identifiers. For a pair require equal peak counts and absolute ordinal time discrepancies ≤70 ms. Use all detections in order. A mismatch is recorded separately, produces no call, and fails both recovery and negative-control credit. Matched empty lists are compatible.

For each recording center its event Gram matrix on both sides. Divide by the Frobenius norm. Average the one or two matrices with equal weights and normalize the result to unit Frobenius norm again. For fewer than ten events or a centered norm ≤10⁻¹⁰ use a zero axis and no call. No alignment of axis signs is needed. A Gram average preserves variation even if the underlying contrasts have opposite signs. Fit the first principal coordinate of the combined matrix and apply the unchanged gap test. Lock predictions before scoring.

## Registered decisions on complete draws

- **Geometry.** Use X, Bits and Sat at both receivers. For all three methods, require complete ordered detection in all contributing crops within 35 ms of each planted time, with no extras, compatible groups and valid normalized matrices. Measure half the squared Frobenius distance between the two base-position outputs of each method. Average the six distances per method. Any incomplete draw fails. A Half win requires drift ≤75% of One and ≤75% of Near, with an absolute reduction ≥0.02 against each in the same draw. Require at least 20/24 H wins, at least 20/24 B draws with all three distances ≤0.02 and no more than one B win. Report other arms descriptively.
- **Decision stability.** On the same three cases and receivers, count call changes between starting positions. A change is also charged if either output is incompatible. Require strictly fewer changes for Half than each comparator within a draw. At least 20/24 H draws for a reliable improvement. Keep ties. Count stable false calls on Sat when both positions on at least one receiver call. Report stability separately from accuracy.
- **Blind structure.** For both X and Bits require calls, complete contributing detections and ≥26/30 correct labels up to an exchange of names per output. Require all four outputs per condition (two receivers × two starting positions). Strict also requires compatible no-calls everywhere on Rank, Sat, Flat and Noise. Quiet requires no detected peaks in any contributing Noise crop. For a structural result require H Half recovery, strict and quiet counts each ≥20/24, no lost joint recovery and no lost strict draw against either One or Near, plus at least one strict gain against each. An invalid geometry or noise-only abstention cannot by itself establish recovery.
- **Stop.** Require all three registered outcomes for a combined H result. Failure stops the proposed combination. Report every outcome independently, including all failed controls. Do not average over chosen subsets, tune a threshold, change layers or add an unregistered veto. Report the results as engineering counts, with the draw as the unit of replication.

## Integrity and limits

Freeze plan and implementation before the series. Check clocks by exact arithmetic, all six native crops and their 15 overlaps, spectra, duplicate inventory, schedules against S61–S64, batch independence, codec inputs, pooling and blind group membership. Verify Gram averaging by concatenating normalized factors, audit axes and recount scores independently. Four technical encoder inputs plus 1,728 study inputs. One GPU hour, 55 CPU minutes of replay and checks and 384 MiB including archive and extraction. No dropped draws or reruns for weak results. Stop on integrity or budget failure. All prior stops remain. No field data or external assessment materials. A closed evaluation through the coordinator remains necessary before field inference.
