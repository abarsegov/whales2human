# Peleng · S73 · Whole-record phase averaging stabilizes similarity

27 December 2026 UTC · Synthetic development · Within recordings only

**Two different outcomes.** WhAM event similarities became more reproducible under the tested translations. The joint stability and preservation test passed on 23/24 draws each for binary and graded delays. The codec also passed. The registered blind rule made no split on WhAM or codec features, including when two distinct types were present. The four-band acoustic control distinguished the planted types and abstained on the other three conditions in 24/24 draws even before averaging.

[Plan before collection](https://github.com/abarsegov/whales2human/blob/33b7240d4d9151fad871bf8aadbbe9586483fa33/experiments/wham-units/s73-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/tree/d506c077a5b2d89fec4143dc883048abd3773b9c/experiments/wham-units) · [All readouts](s73-results.json) · [Draw table](s73-selected.csv)

## What changed

[S72](https://github.com/abarsegov/whales2human/blob/925208099907af19de1951641755d9ed9184f793/experiments/wham-units/s72-status.md) needed the pulse locations and the carrier bands to apply a phase correction. Here each ten-second input, including background and edge packets, furnished three views. We left one unchanged and rotated all positive-frequency components except Nyquist by +120° or −120° in the other two, keeping real outputs and fixing DC. The transformation uses no event times, frequency template or translation sign. It preserves Fourier magnitudes and the analytic envelope after removing the two fixed frequencies. It can change samples in nominally quiet gaps because the transformation covers the entire trace.

Each draw had two independent renderings. We tested shifts of 1.01 and 1.55 seconds from the starting layout with each view paired to a second one 0.27 seconds later. The two shifts miss whole codec steps by −3 and +3 converted samples. We compared placements within each rendering. The source contained 30 impulses in each signal condition. X reversed an inner versus outer band delay pattern between two types. Rank varied the delay over 30 evenly graded values. Flat held the delay pattern fixed while phases varied. Noise contained only energy-matched filtered noise. The anonymous step saw the phase groups and partners. It received no source times, counts, condition labels or links between placements.

## Similarity and retention

P uses the unchanged pair. S averages the three comparisons made at matching phases. M averages the three normalized matrices first and then compares them. These similarities use off-diagonal entries with additive event effects removed. For **Before** and **After**, qᵀGq measures alignment of the full normalized matrix with the known centered unit delay vector after the predictions were locked. That diagnostic is separate from finding types. Entries are medians of complete draw means, with differences calculated inside draws. Counts use all 24 draws. H and D are WhAM block 10 and the codec at WhAM peaks. J and K use the same features at acoustic peaks.

| Arm | Signal | Complete | P | S | M | M−P | M−S | Before | After | Similar | Joint |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | X | 24 | 0.7307 | 0.7312 | 0.9368 | 0.2030 | 0.2040 | 0.2566 | 0.2669 | 24 | 23 |
| H | Rank | 23 | 0.7952 | 0.7935 | 0.9519 | 0.1575 | 0.1563 | 0.1624 | 0.1678 | 23 | 23 |
| H | Flat | 24 | 0.7678 | 0.7616 | 0.9437 | 0.1758 | 0.1794 | — | — | 24 | — |
| D | X | 24 | 0.5423 | 0.5322 | 0.8653 | 0.3208 | 0.3239 | 0.2264 | 0.2470 | 24 | 24 |
| D | Rank | 23 | 0.6526 | 0.6509 | 0.9056 | 0.2539 | 0.2545 | 0.1534 | 0.1651 | 23 | 23 |
| D | Flat | 24 | 0.5676 | 0.5590 | 0.8712 | 0.2997 | 0.3099 | — | — | 24 | — |
| J | X | 24 | 0.7207 | 0.7177 | 0.9332 | 0.2127 | 0.2158 | 0.2480 | 0.2567 | 24 | 23 |
| J | Rank | 24 | 0.8041 | 0.8017 | 0.9550 | 0.1515 | 0.1521 | 0.1566 | 0.1615 | 24 | 24 |
| K | X | 24 | 0.5193 | 0.5193 | 0.8550 | 0.3391 | 0.3370 | 0.2207 | 0.2412 | 24 | 23 |
| K | Rank | 24 | 0.6816 | 0.6804 | 0.9185 | 0.2361 | 0.2376 | 0.1444 | 0.1551 | 24 | 24 |

Success required at least 20/24 joint passes each on X and Rank. Each individual rendering had to reach M ≥ 0.80 and gain at least 0.05 over both P and S at both shifts. In addition, every placement needed pooled alignment ≥ 0.10 with no loss greater than 0.05. On X in draw 22, rendering 1 at k = 101, H alignment fell from 0.3987 to 0.3311. On Rank in draw 4, rendering 1 at k = 0, the first member of the negative phase pair had 29 detections. Those draws failed their respective criteria. Indices start at zero.

The signed diagnostic on H for X gave 0.834 when matching each phase to its neighbor in the compensating direction and 0.707 in reverse. It did not select a correction. The gain from pooling on Flat shows that stabilization can occur without two delay patterns. U was already stable under translation, with median similarity near one. The interval readout T also stayed highly repeatable on X (P = 0.981, M = 0.997) with weak delay alignment (0.038 after pooling). Mere similarity can reflect other properties of a recording.

## Blind discovery

The rule requires a dominant first eigenvector and a clear gap between two sufficiently large groups. An X recovery needs at least 26 of 30 correct up to label exchange at every placement in both renderings. The other conditions require abstention, with complete observations on Rank and Flat. Each false call column counts draws with any split after pooling. The last two columns require all four decisions in the same draw.

| Arm | X recovered | Rank false | Flat false | Noise false | Joint baseline | Joint pooled |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H | 0 | 0 | 0 | 0 | 0 | 0 |
| J | 0 | 0 | 0 | 0 | 0 | 0 |
| D | 0 | 0 | 0 | 0 | 0 | 0 |
| K | 0 | 0 | 0 | 0 | 0 | 0 |
| B | 0 | 0 | 0 | 0 | 0 | 0 |
| U | 24 | 0 | 0 | 0 | 24 | 24 |
| T | 0 | 0 | 0 | 0 | 0 | 0 |

The control passed. U uses the time centroids of four bands matched to the source design. B uses two broad bands and T the preceding interval. Both B and T had 24 complete X draws and zero X recoveries. U had 24 complete draws on each signal and zero usable Noise matrices. The WhAM detector produced 156 peaks over 864 Noise inputs, while the native detector produced zero. None of the seven readouts produced any usable matrix on the 432 Noise pairs or 144 pooled Noise groups. A rule that always abstains passes the false-call limits while missing the positive condition.

**Why did the rule abstain?** A [descriptive audit after scoring](s73-stops.json) counted the first failed condition in the existing rule. Among 144 pooled H matrices on X, 140 fell below the threshold of 0.50 for the largest squared eigenvalue divided by the sum of squared eigenvalues. The other four lacked a gap of 40% of the leading coordinate range. The median share was 0.3755, compared with 0.3649 before pooling. All 144 codec matrices failed the share test. On U, the median share was effectively one for both X and Rank. The median relative gap on U was 0.984 on X and 0.041 on Rank. These are dependent views of 24 draws. No threshold was changed. [Audit script](s73-stops.py)

## Limits and replay

Averaging the three whole-record phase views improves a particular measurement on these synthetic inputs. Alignment with the planted delay survived. The registered one-axis test failed to find the binary types on the neural features. This leaves open whether timing information is distributed across other directions. The matched acoustic control has prior knowledge of the signal bands. Its success here does not establish generality. Rank is a sampled graded control. No test here identifies the structure of an arbitrary continuum.

The acquisition took 3,132.75 seconds including four engineering inputs and 3,456 study inputs. Checks covered 44,434 previous native fingerprints, 360 prior schedules, 48 new schedules, all clocks, companion independence, 24 [checkpoints](s73-checkpoints.py), full-cycle [phase verification](s73_phase_check.py) and [all converted inputs](s73-codec.py). Unmodified native layouts were exact permutations. After alignment, 26 of 423,360,000 non-reference converted samples differed by at most one float32 step, with maximum absolute difference 4.66 × 10⁻¹⁰. Rotated inputs were checked as full traces individually.

[Independent computational replay](s73-replay.py) reconstructs the signals and clocks, verifies codec event contrasts, reconstructs all 16,128 matrix slots and checks the split decisions by singular value decomposition. It fits additive effects by QR over 435 event pairs and reproduces 1,344 recording rows, 672 scene rows and all gates. This uses the same synthetic data. No training, field data or external assessment. The W2 hold, W v1.0 and previous stops, including cross-recording claims, remain in effect. Any field inference requires independent closed evaluation through the coordinator.

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `d227f97905264e1d46ec51ef2c8121eaa36ff543c5c738e8cbb007c62d262496` |
| [Decision lock](s73-locked.json) | `b10eaee2b4b7575d43d18981af6dad2a92cbc5b382e6d5c4a1741f6c1d7eb8e2` |
| [Score ledger](s73-ledger.json) | `dbe731fbdfb6497b425cdfb6d8bb8dfbb5b46b4c9828c1ff61186f2ed13edccc` |

The local archive includes the sealed feature bank, scripts and tables. Weights, projection, historical inventories and temporary checkpoints are omitted. Collection and checkpoint verification require the original environment. For CPU replay in the extracted directory use Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0 with assertions enabled. Float hashes can be platform dependent. Values of −3 in metric columns denote unavailability. In the CSV, joint denotes similarity with preservation. The cross section in the results file gives joint blind decisions.

```text
python -I -B s73_predict.py --check
python -I -B s73_score.py --check
python -I -B s73-replay.py
python -I -B s73-codec.py
python -I -B s73_checks.py
python -I -B s73_phase_check.py
python -I -B s73_fixture.py
python -I -B s73-display.py --check
python -I -B s73-stops.py --check
```
