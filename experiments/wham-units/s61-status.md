# Peleng · S61 · Within-pulse frequency order in frozen features

**27 December 2026 UTC · Synthetic only**

[Plan](https://github.com/abarsegov/whales2human/blob/122e4f7bd8f965235bec0bc5426facee61d61eab/experiments/wham-units/s61-plan.md) · [Results](s61-results.json) · [Scene decisions](s61-scenes.csv) · [Label diagnostic](s61-sensitivity.csv) · [Failure accounting](s61-breakdown.csv)

**The feature diagnostic passed in all 24 draws. Blind structural recovery failed the registered test.** Both the frozen block 10 contrast and its codec input were associated with the direction of frequency change across every recording of the paired binary cases. The preceding-interval comparison passed in zero draws. This establishes a recoverable association beyond that interval comparison on this synthetic family. The effect was already present at the codec input. It does not establish a benefit unique to WhAM or a natural discrete unit.

With no supplied labels or boundaries, the fixed decision on H recovered both sequences on all views in 16/24 draws. It passed all positive and negative conditions jointly in only 9/24, below the required 20. The largest source of false two-class calls was a smooth saturated trajectory, with at least one false call in 10/24 draws. No two-class calls occurred on pure noise. The full H route stops.

## What changed

S60 showed that distinct mechanisms can generate identical timing. S61 deliberately adds a cue. An isolated clean pulse has fixed energy and fixed 1024-point DFT magnitude within each receiver and ordinal. Spectral phase determines whether low or high frequencies arrive first. Carrier phase varies by ordinal. One receiver has a tilted response and reversed polarity. Pulse centers, background within a view, and ordinals are shared across the signal cases. Whole-recording spectra can differ because of interference terms. This design does not eliminate all possible spectral cues under arbitrary windowing.

X and Y both have 15 pulses of each direction and differ at 14 positions. Their minimum Hamming distance after a possible exchange of the two labels is 14. One identical assignment based on the planted times could be within four errors of at most one of the two cases, since two such errors would put them at distance ≤8. The interval comparison uses measured peak times and may therefore contain shape-dependent timing errors.

The anonymous extractor has no count, event boundaries, class or second input for comparison. It finds peaks as in S59 H1. At each peak it subtracts an earlier weighted average from a later one at a fixed scale. The four feature sets are H (frozen WhAM block 10), D (codec features at the same H peaks), T (preceding intervals at the same H peaks) and B (native broadband peaks followed by upper-minus-lower band energy centroids). B knows the frequency ranges and is a positive acoustic control. These are descriptive comparisons with different inputs.

## How to read the tables

Each draw contains two receivers and two shifted crops. Results always count whole draws, never the four views as independent data. **Complete** means all peaks in X and Y are recovered in order with no extras and with every error ≤35 ms. **Sensitive** is a post-lock test using labels. For each complete recording the correct sign assignment must account for at least 10% of the total event-feature variation and exceed the other assignment on that same input by at least five percentage points. Both conditions must hold on every view of X and Y. No component or direction is chosen with these labels.

The **blind decision** splits the first principal coordinate at its widest gap subject to the fixed gap, balance and variance requirements. X or Y needs complete detection, a call and ≥26/30 correct labels on each recording, up to swapping names. Recovery requires both cases together. Strict adds no calls on any of the five controls. Quiet means no peaks in any Noise view. Sensitivity and blind classification answer different questions.

## Outcomes out of 24

| Features | Complete | Sensitive | X | Y | Recovery | Strict | Quiet |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | 24 | 24 | 17 | 18 | 16 | 9 | 22 |
| D | 24 | 24 | 1 | 0 | 0 | 0 | 22 |
| T | 24 | 0 | 0 | 0 | 0 | 0 | 22 |
| B | 24 | 24 | 24 | 24 | 24 | 7 | 24 |

Across 192 positive recordings, the smallest correct-group fraction in H was 21.41%. The smallest advantage over the alternative assignment was 17.99 percentage points. These minima need not occur on the same recording. They exceed the two diagnostic cutoffs. For D the minima were 16.59% and 12.95 percentage points. Complete detection allows the same 24 draws to contribute to all comparisons. The H sensitivity requirement and interval guard both passed, as did the quiet requirement. Recovery and strict failed.

### False calls on controls

Number of draws with at least one false two-class decision. Smaller is better.

| Features | Rank | Arc | Sat | Flat | Noise |
| --- | ---: | ---: | ---: | ---: | ---: |
| H | 1 | 0 | 10 | 1 | 0 |
| D | 0 | 0 | 4 | 0 | 0 |
| T | 0 | 0 | 1 | 0 | 0 |
| B | 0 | 0 | 17 | 0 | 0 |

Rank spans evenly spaced values retaining X's signs. Arc has one smooth sinusoidal cycle. Sat is the same trajectory after saturation by tanh at gain 4. Flat has one common direction, with random carrier phases. The acoustic control recovered both positive sequences in every draw but called two classes on 17 saturated draws. Reliable extraction of chirp direction by itself can therefore lead to a wrong structural interpretation. No relative superiority of the encoders is inferred.

### Where positive recovery stopped

A descriptive breakdown of the existing decisions in priority order. Each draw is counted once at the first unmet requirement. Withheld means that at least one of the eight recordings had no two-class call. Labels counts complete draws with calls everywhere but fewer than 26 correct labels on at least one recording. An earlier failure can coexist with a later one.

| Features | Incomplete | Withheld | Labels | Recovered |
| --- | ---: | ---: | ---: | ---: |
| H | 0 | 8 | 0 | 16 |
| D | 0 | 24 | 0 | 0 |
| T | 0 | 24 | 0 | 0 |
| B | 0 | 0 | 0 | 24 |

## Integrity and limits

[Code frozen before study](https://github.com/abarsegov/whales2human/commit/4afde40d8989744adcede2899c02f6444cb22811). PCG64 namespace 26122761. Four engineering inputs, 672 distinct study crops and codec inputs, no raw crop digest shared with 24,850 prior inputs. Changing the engineering batch companion did not change the fixed input's features. Frozen collection took 579.2 seconds. Maximum absolute differences were below 2.1 × 10⁻¹⁵ for clean DFT magnitudes, 7.6 × 10⁻¹⁵ for the projection, 4.7 × 10⁻¹⁴ for pooled contrasts and 2.3 × 10⁻¹³ samples for acoustic centroids.

Predictions were sealed before scoring. The independent checks covered all 672 waveform hashes and clocks, native peaks and centroids, principal axes, 2,688 decisions, 768 diagnostic rows and 96 draw-by-method summaries. No exclusions or post-result changes to the decision. The archive starts from saved inner products and detector tracks. It contains a technical spectrogram example, report in Russian, and synthetic regeneration scripts. New extraction requires the original model weights, pinned engine, projection and prior inventories separately.

No field data or independent evaluation material entered this experiment. W2, W v1.0 and earlier stops stand. This result concerns a controlled physical cue in isolated artificial pulses. Nothing here shows that a natural class, a higher-order unit, or a boundary occurs in sperm whale recordings. In particular a single smooth physical control can induce apparently discrete classes. Further tests need new prospective data, and field inference still requires closed verification through the coordinator.

### Replay

Keep Python assertions enabled. Tested with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0.

```text
python -I -B s61_predict.py --check
python -I -B s61_score.py --check
python -I -B s61_recount.py
python -I -B s61_replay.py
python -I -B s61_audit.py
python -I -B s61-figure.py --check
python -I -B s61-breakdown.py --check
```

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `23b6022168fdebb8ab461da490d3d8e927b39f5bad7b1b3012516d44edc38247` |
| [Prediction lock](s61-locked.json) | `341e91696716c9962e254de38e2b54a0181ba5a3f461f8ba32db0e0d7928bf10` |
| [Decision ledger](s61-ledger.json) | `0bc19cc388a8810122a8eaa5790d9a3c2886dac12fd4867306d7439dd4458243` |
