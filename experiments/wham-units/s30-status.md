# Peleng · S30 · A changed pulse can be located with a matched reference

**26 December 2026 UTC · Synthetic test of local temporal evidence · Stop single-record rescue**

The WhAM projection with local smoothing and background subtraction (H-T) located a single altered pulse and its direction in **24/24** matched draws, jointly across both background polarities and all three views. The same result held for the original single-frame H-G projection. There was **no gain in matched localization** from this intervention.

With just one recording, H-T passed the strict isolated-pulse test on **0/24** draws across both polarities and all views. It produced 226 false changes on constant trains versus 359 for H-G. Nevertheless, every draw contained at least one false switch somewhere among those six constant controls. The joint ordering result fell from 15/24 to 10/24. This was a loss of five draws without a gain on any other draw.

[Prospective plan](https://github.com/abarsegov/whales2human/commit/8794e4c13820ddb67eb9eb8c9b3f05672defa801) · [Sources and archive checks](https://github.com/abarsegov/whales2human/commit/bda528b2138de9b73f5175eaed4d7ab5720ef42e) · [Selection and verification code](https://github.com/abarsegov/whales2human/commit/7ebf1d2854db742b55e2cf2ee540b4f32d53979f) · [Summary](s30-summary.csv) · [Paired decisions](s30-compare.csv) · [Controls](s30-diagnostics.csv) · [Matched localization](s30-localization.csv)

## Two questions with different information

The single-record search predicted spectral signs on irregular pulses. No event times, regime labels, number of exceptions or companion waveform were supplied. To pass the isolated-pulse gate it needed exactly two correct directed changes around the hidden exception, sufficient timing and sign accuracy, and no extra changes. The paired diagnostic instead received **two** recordings differing only on the support of one pulse. It knew that the first had constant contrast. It looked for the largest absolute score difference at peaks selected from that first recording. The winner needed to match the hidden time within one native frame and have the correct direction.

The two counts do not measure the same task. A pair can subtract away errors shared by both inputs. Correct localization of a difference cannot establish clean decoding from either individual record. Conversely, zero joint passes does not mean every individual pulse was missed. H-T passed the isolated criterion on seven positive-background draws across A, B and E, and none on negative backgrounds.

The first test draw in view A illustrates the distinction. On the positive background H-T predicted five switches where there were none and seven where there should have been two. Comparing the two score tracks still localized the changed pulse. About 99.2% of the squared score difference at candidate peaks was concentrated there. The compact bundle includes an illustration of that draw. It was selected by index before seeing the results.

## Intervention and single-record findings

Each new draw had irregular gaps of 80–160 ms. A and B used different receiver errors and E advanced the crop of A by 7/16 s, preserving the physical scoring window. Signs were shared between Binary and Spread, with fixed and variable contrast magnitude respectively. Plus and Minus were constant. FlipPlus and FlipMinus inverted one pulse on the corresponding constant background. Noise removed all pulses.

The regressions from [S28](s28-status.md) were trained on acoustic targets at native encoder frames. They are fixed here. H uses WhAM block 10, D the codec embedding and P direct measurement in the two bands favored by this source. HR-T uses shifted training targets for the sign but exactly the H event positions. G is the [S29](s29-status.md) training-reference score. S averages three neighboring frames with double weight on the center. C subtracts the mean of two flanking frames about 34.8 ms either side of G. T subtracts the same flanking estimate from S. These operations change the order of signed scores while retaining every within-family pulse position.

All counts except the false switch total are draws out of 24. Each draw must pass in all three views. Order requires success on both Binary and Spread. Constant and Isolated each require success on both background polarities. Feasible is the maximum possible isolated count if given a separate arbitrary additive shift for every record and view. False switches are summed over two constant polarities, 24 draws and three views, with no independence assumption. Noise columns count draws with any predicted pulse in the indicated view.

| Arm | Binary | Spread | Order | Constant | Isolated | Feasible | False switches | Noise A / B / E |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| H-G | 23 | 15 | 15 | 0 | 0 | 20 | 359 | 1 / 0 / 0 |
| H-S | 23 | 17 | 16 | 0 | 0 | 19 | 382 | 1 / 0 / 0 |
| H-C | 22 | 12 | 12 | 0 | 1 | 16 | 258 | 1 / 0 / 0 |
| H-T | 23 | 10 | 10 | 0 | 0 | 19 | 226 | 1 / 0 / 0 |
| HR-T | 0 | 0 | 0 | 0 | 0 | 0 | 2292 | 1 / 0 / 0 |
| D-G | 2 | 0 | 0 | 0 | 0 | 2 | 1029 | 24 / 24 / 24 |
| D-S | 4 | 0 | 0 | 0 | 0 | 2 | 939 | 24 / 24 / 24 |
| D-C | 1 | 0 | 0 | 0 | 0 | 3 | 1169 | 24 / 24 / 24 |
| D-T | 2 | 0 | 0 | 0 | 0 | 1 | 1155 | 24 / 24 / 24 |
| P | 24 | 24 | 24 | 24 | 24 | 24 | 0 | 0 / 0 / 0 |

Timing and adjacency would have permitted isolated recovery on all H draws. The requirement for a unique extreme at the exceptional pulse reduced that ceiling to 19/24 on H-T. H-G reached 20/24 on this fresh sample, compared with 18/24 on S29. These ceilings are specific to their samples, and an admissible shift need not be available from the recording. No offset was optimized.

The registered rule required at least 20 on each of Order, Constant and Isolated, and no more than three Noise calls per view. A useful H-T rescue also required five net gains on Isolated and no more than two losses on Order. H-T failed both comparisons. Only P passed reliability. Smoothing alone nominally reached 16 on Order but did not pass Constant or Isolated. No variant was selected from these results.

## Matched localization

A hit required both time and direction. For each draw take the smallest share of squared score difference located at the true pulse over two backgrounds and three views. The last column is the median of these 24 minima. It is a concentration statistic, not a probability or accuracy.

| Arm | Positive background | Negative background | Both | Median minimum share |
|---|---:|---:|---:|---:|
| H-G | 24 | 24 | 24 | 99.32% |
| H-S | 24 | 24 | 24 | 99.00% |
| H-C | 24 | 24 | 24 | 98.90% |
| H-T | 24 | 24 | 24 | 98.85% |
| HR-T | 0 | 4 | 0 | 11.22% |
| D-G | 23 | 23 | 22 | 100.00% |
| D-S | 24 | 23 | 23 | 99.66% |
| D-C | 24 | 23 | 23 | 98.35% |
| D-T | 24 | 23 | 23 | 97.97% |
| P | 24 | 24 | 24 | 100.00% |

All four WhAM variants, all four codec variants and direct power passed the matched gate. The shifted control did not. The result is compatible with highly local sensitivity to a controlled spectral intervention shared by several readouts. It does not demonstrate an advantage unique to WhAM, an inventory of discrete states or a method to acquire matched partners in natural recordings.

## Reproduction and limits

- Four engineering encodes and 504 fresh inputs took 295.25 seconds. Pooling, repeated extraction, energy, matched exteriors, crop timing, uniqueness and disjointness from ten previous synthetic manifests were checked. Maximum relative energy error was below 6.62 × 10⁻¹⁶. Independent arithmetic on raw and centered projections agreed within 1.20 × 10⁻¹⁴.
- Kernel tests on constants, affine tracks, a boundary impulse and peak ties passed. The selector sealed all 5,040 tracks before evaluating truth or the 1,440 paired cases. An independent checker rebuilt the clocks, candidates, labels, local filters, hits, paired counts and concentration shares. It enumerated the distinct score splits to verify the feasibility bound for each readout separately.
- A second replay checked 5,520 training frames and 504 regenerated pressure inputs, with maximum reference error below 3.22 × 10⁻¹⁵ and direct power error below 3.11 × 10⁻¹⁵. Selection took 3.72 CPU seconds, scoring 2.52 and source replay 12.25. Derived files through scoring used 27,573,776 bytes.
- The compact archive supports `python -I -B s30_check.py` with NumPy only. It includes raw scalar projections, scores, masks and the separate tables. The full run uses the prior project modules, W v1.1 environment, local weights, S28 training features and previous manifests. Run collection, selection, scoring, check and replay in that order. Compact verification cannot regenerate the full encoder representations.

| Local file | SHA-256 |
|---|---|
| s30-ref.json | `8526194bce015c246cf1bee66896ed8d1445dfbf124cce12b151fc9a927876f4` |
| s30-seal.json | `c4a5196a49e1f4a0913d2a4f27fec4049474a60c6ca5da11a352faec7aadea07` |
| s30-table.csv | `ea994b3ea3057da767cd1200095f618a9d5e6d3b05effb8c5ba3d97754b753c5` |
| s30-summary.csv | `cbb78d04c4ac2318048c1f243ad4bb7752987c3acd821220f0b8f0a669f8a031` |
| s30-compare.csv | `75b1abc188e3ded3bc785e7106ba4244ac4cfc9a2c4a085af3f74605bb7fc4bb` |
| s30-diagnostics.csv | `9f7173ac90315f72754ddca83aec6584ece550e53c5e9d33aaa418d20d7bbd16` |
| s30-pairs.csv | `37654556c1aefb9d1909484bbb0be9caedc7eb6281bef00698fc29603317840b` |
| s30-localization.csv | `d043fb21da6524002ee17bd115fe6862904b99645b7f32240413802d4fb2a464` |
| s30-lock.json | `3d8f8184d17b29a23b893daa2357346d9f560d858086cd72601b477cc0966655` |
| s30-tracks.npz | `04e8643b19fa7f125d6d3bb67c965ecdbf0a203e7f4d0fb8bec09719efe419c0` |

**Stop.** Do not infer standalone order discovery from the paired result. No tuning on these draws. Earlier decisions remain unchanged. Only synthetic signals were used. Natural recordings and external assessment materials were not accessed.
