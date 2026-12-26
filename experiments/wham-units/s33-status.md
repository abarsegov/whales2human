# Peleng · S33 · Conditioning removes drift alarms and loses true pairs

**26 December 2026 UTC · New synthetic recordings · Stop both grouping claims**

For the frozen WhAM acoustic projection, preserving adjacent transition counts eliminated all **17/24** false-call draws on drift and **12/24** on matched rearrangements. The same change lost 18 true-pair successes without a gain on any other draw, leaving **3/24**. With perfect sign and time observations the new rule still detected only **12/24** planted pairs. Neither the full grouping test nor the narrower pair control passed for any readout.

These are two limitations. The conditional test has little power on some short sign sequences even before any acoustic estimation error. The WhAM readout also loses reproducibility where the direct acoustic comparator succeeds, particularly on triples. No assertion about a natural discrete inventory follows.

[Plan locked before generation](https://github.com/abarsegov/whales2human/commit/3483b5b413f7b448bbe2b8241c1605477c92e4f8) · [Generator and acquisition](https://github.com/abarsegov/whales2human/commit/4644557d41c767df3e12af8db681dd7173f2c0d0) · [Two counting implementations and scoring](https://github.com/abarsegov/whales2human/commit/8878aa38e49047594d88a199077a8e66eca9f01d)

## What changed

We used independent draws from the [prospective protocol](s33-plan.md). Only the reference distribution for the test statistic changes between the two arms of this comparison. **Fair** repeats the S32 binomial test. **Conditional** uses the exact distribution on sign sequences with the observed first sign, sign counts and number of adjacent changes. The same recording, peaks, signs, candidate lengths 2–4, starting offsets, minimum of six complete blocks, tie order, two-sided statistic and nine-way correction are used in both. The largest majority among products need not correspond to the smallest conditional tail. A candidate can change even when the input signs do not.

The primary H-G projection is a linear readout of frozen WhAM block 10, using S28 acoustic supervision and the S29 global sign reference. Shifted training targets HR-G, codec D-G and direct band power P provide comparisons. No event times or grouping labels enter candidate selection. The separate oracle sees true times and signs but still has to find the grouping. This tests a particular family of product rules at one scale, with known carrier bands. It leaves other possible forms of structure open.

**Pair** copies one sign to its neighbor within a hidden disjoint partition. **Reorder** redraws signs in the four-second scoring interval uniformly conditional on the transition counts of Pair. Timing, gain, carrier phases, receiver noise and outer context are shared. As a result the context outside the scored interval still contains pairs. This control is exact for the original in-window sign sequence. Encoding the waveform, finding peaks and predicting signs can change its distribution. **Binary** and **Exact** have identical hidden three-sign product rules with constant and continuously varying contrast magnitudes respectively. **Broad** has a smooth dependency within triples. Coin and IID have independent signs with the corresponding constant and variable magnitudes. Drift has slowly varying contrast without planted groups. Noise is the projected pulse-free background.

## Why the conditional test can distinguish persistence from pairing

Let a sign list have length L, T changes, M symbols opposite to its initial sign and R = T + 1 runs. A global sign reversal leaves the minority product count unchanged, even for odd block lengths. We can therefore start with a positive sign and use M negative signs. The initial sign and T determine the switches in each direction and the terminal sign. Together with M they determine the two self-transition counts. Conversely the initial sign and the four transition counts determine this class of sequences.

The number of sequences in it is

```text
C(L−M, ceil(R/2)) × C(M, floor(R/2))
C(s,r) = choose(s−1,r−1) for s ≥ r ≥ 1
C(0,0) = 1, with zero for impossible compositions.
```

The calculation allocates the symbols to positive-length runs of each sign, then alternates those runs. Under a homogeneous first-order Markov sign model, every member has the same likelihood conditional on these counts. For each candidate k,a we count how many members have a minority count of block products no larger than observed. The tail includes ties. Bonferroni over all nine candidate partitions controls a single ideal list under this null. It does not guarantee control for four related views, thresholded Gaussian AR(1) sequences, context-dependent projection errors or an adaptive search over other rules.

**Example checked in both exact implementations.** For 32 positive signs, or for eight repetitions of ++−−, all 16 products of aligned pairs are positive. Fair gives both a tail of 2/65536. Conditional gives the constant list a tail of one because it is the only possible path. In the second case there are choose(15,7)² = 41,409,225 paths. To make every aligned product positive with 15 switches, every inter-pair boundary must switch. All negative products would require at least 16 switches. Exactly one admissible path is as extreme, so the tail is 1/41,409,225. The conditional test can preserve strong evidence of a specific arrangement even when it suppresses apparent pairs in unbroken runs.

## Interpretation of counts

The primary endpoint is correct group length, orientation and group F1 ≥ .90 **with** a call in every view of a draw. All member times must match within one native frame, about 17.4 ms. A and B differ in receiver error, E and F move the A and B crops 437.5 ms earlier. They are scored independently and are not independent samples. The oracle uses a single sequence. A false-call draw needs just one declaration on an ungrouped control. The stricter criterion on positives and looser one on false alarms challenge reproducibility. All entries below count draws out of 24.

## Results on the same new inputs

The arrow goes from Fair to Conditional. The first three columns give correct joint detections. The last five give any-view false calls. The change in the rule is assessed within S33. Counts from the earlier S32 bank do not enter this comparison.

| Readout | Pair | Binary | Exact | Drift | Reorder | Coin | IID | Noise |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| H-G | 21 → 3 | 1 → 1 | 0 → 0 | 17 → 0 | 12 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| HR-G | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | 0 → 0 | 2 → 1 | 0 → 0 |
| D-G | 0 → 0 | 0 → 0 | 0 → 0 | 8 → 0 | 9 → 2 | 2 → 2 | 4 → 4 | 0 → 0 |
| P | 24 → 12 | 24 → 23 | 23 → 22 | 17 → 0 | 10 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |
| Oracle | 24 → 12 | 24 → 23 | 24 → 23 | 17 → 0 | 10 → 0 | 0 → 0 | 0 → 0 | 0 → 0 |

The grouping criterion required at least 20/24 detections on **each** of Pair, Binary and Exact and at most 3/24 false-call draws on **each** control. The separate check required at least 20 Conditional Pair detections, at most three Conditional Drift and Reorder calls each, and at least five fewer Drift calls than Fair. Every readout missed the pair target under Conditional. No other arm can rescue H-G. See [complete counts](s33-summary.csv), [matched changes](s33-changes.csv) and [gates](s33-gates.csv).

### Where detections were lost

- **WhAM pairs.** Before the threshold, H-G correctly located the rule in all views of 24 draws with Fair and 17 with Conditional. After thresholding these counts were 21 and 3. With Conditional, 31 of the 96 related views were correct detections. Even removing the threshold while keeping the selected partitions and orientations could not reach the 20-draw requirement. The 96 views do not constitute 96 independent draws.
- **True signs.** Conditional selected a correct pair partition and orientation in 23/24 oracle sequences. Only 12 passed the call requirement. In a descriptive check, read the saved conditional numerator at the actual offset for k = 2 and divide by the saved path count, keeping the same 1/180 cutoff. All planted pair products were positive, yet exactly 12 true offsets could pass. The other 12 tails ranged from .00736 to .11143. This attributes missed detections to limited evidence even with the correct candidate in hand. The one case that selected length four instead also had an insufficient true pair score. This diagnostic did not change any call.
- **Triples.** With Conditional, H-G located Binary in every view on 16/24 draws and Exact on 2/24. It detected only 1 and 0 respectively. Direct power P located both on 24/24 and detected 23 and 22. In the smooth Broad control, H-G located one draw and P located six, with no joint detections for either. Broad has planted dependence and did not count against the false-call budget.
- **Negative controls.** Of 36 H-G Fair calls across the separate Drift views, 34 chose positive-product pairs. Of 24 Reorder calls, 22 did the same. All were suppressed by Conditional. H-G had no candidate in any Noise view. Zero calls on this background cannot establish rejection of richer noise sources.
- **Matched contrast.** The admissible sign sequences for Reorder ranged in number from 2,100 to 64,128,064. None of the sampled rearrangements was identical to its Pair source. As a descriptive cross-check, 10 Fair H-G draws both detected Pair jointly and remained silent on Reorder in all views, compared with three Conditional draws. For the oracle the corresponding counts were 14 and 12. A detector can appear sensitive to planted pairs while also firing on related controls.

## Audit and reproduction

Four engineering encodes and 864 distinct study inputs took 489.125 s. All 24 draws had nine sources and four views. Neither earlier tracked inputs nor within-study duplicates were reused. The engineering pair and temporal pooling agreed exactly. The maximum disagreement between implementations of the linear projection was below 1.38 × 10⁻¹⁴.

The primary integer calculation propagates counts by last sign, partial block parity, negative count, switch count and completed negative products. The independent implementation enumerates transitions of whole blocks and packs generating-polynomial coefficients in sufficiently wide integer lanes. Exhaustive short paths checked the first implementation. The independent audit verified exact counts for all 29,411 eligible partitions across 3,456 blind sign lists and 216 oracle lists. It also recomputed both sets of masks and decisions, all 6,912 blind and 432 oracle rows, transitions, paired changes and gates. Separate replay checked 5,520 training frames and all 864 native inputs. Reference, acoustic, mark and pressure errors were below 3.3 × 10⁻¹⁵.

Selection, proposals and scoring used 10.16 CPU seconds, verification 17.53 and full source replay 27.55. The data files through scoring occupied 37,429,637 bytes. The predeclared budget was respected. With fresh outputs, the prior W v1.1 environment, earlier manifests, training cache, code and local weights, run each of these scripts with Python `-I -B` in sequence.

```text
s33_collect.py
s33_select.py
s33_propose.py toy
s33_propose.py
s33_score.py
s33_check.py
s33_replay.py
```

The local compact archive supports `python -I -B s33_check.py` with NumPy only and the bundled s33_exact_check.py. This reproduces decisions starting from saved projections. Recomputing the neural features requires separate local weights and training artifacts.

| Artifact | SHA-256 |
|---|---|
| s33-seal.json | `8f18394836aeca152bf0b4b0cd07a07ddbe30055d12ae52737bad5c489885ba7` |
| s33-tracks.npz | `4fcef84c48deef13d310cad0b0b3ca1d5faccee6d31003456f99778d12ae1ae0` |
| s33-proposed.json | `3ebc4583b364293cdad676842e86441f17e571ecdbcabef031c3649f94b7607d` |
| s33-truth.csv | `5b3146461cc544223e17fd52c65cc47c7a38e90766dd65d4c2a7ec0370e59641` |
| s33-results.csv | `80b9a9b69ed2b06858b59f5edab3d71feeddd7077906a1c67a7d162b589be2e9` |
| s33-summary.csv | `db477b5dda6569d869f8d7682bc3c3ebf210728425afdcaf0fbb85dbde57db8b` |
| s33-pairs.csv | `d68ebc6dc8cf1a2b35698b568e28a51ce0e6c53f8eb6f56784700b59fb794155` |
| s33-changes.csv | `d1cc939fccafd2e4d4e5680219e95d2b5d6f02515b16a588ca07827d0ea97954` |
| s33-ledger.json | `35a0fef874c1e0f5fb4b974abd5347168f0b69ab31db784d85e9f8fd3c571eda` |

**Decision.** Stop both claims without retuning. The short observation interval limits pair evidence even at the true offset. Testing whether additional independent groups can supply that evidence would require fresh sources and a new protocol. Earlier stops remain. No field data or independent assessment materials were used.
