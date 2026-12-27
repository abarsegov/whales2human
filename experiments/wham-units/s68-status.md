# Peleng · S68 · The search favors partitions tied to the frame clock

27 December 2026 UTC · Frozen WhAM · Synthetic development

**Stop the blind search.** In the primary four-band task X, neither the line search nor the search in up to four dimensions recovered the planted sequence across all views of a single draw. In 95 of 96 views the multidimensional search found a wrong partition that scored higher than every partition within four errors of the truth. Optimizing this same criterion more thoroughly cannot repair the result on these draws.

A separate exploratory check found a strong association with event position within the encoder frame, even on a constant delay pattern. The clock explanation requires a prospective intervention.

[Registered plan](s68-plan.md) · [Search](s68_predict.py) · [Scoring](s68_score.py) · [Outcomes](s68-results.json) · [Draws](s68-scenes.csv) · [Sign coverage](s68-tests.csv)

## Experiment

[S67](https://github.com/abarsegov/whales2human/blob/a9c213b47e95276aac9c1983c0df9d92ee942578/experiments/wham-units/s67-status.md) found a sign association in the full similarity matrix but poor blind recovery from its first coordinate. S68 used a fresh synthetic panel. For Ref and X the same random sign sequence controls which of four narrow frequency bands arrive early. Ref exchanges the lower and upper halves. X exchanges the inner and outer bands so the centroid difference between the two broad halves is negligible. Clean spectral magnitudes, energy, timing, carrier offsets and background are matched. There are two synthetic receivers and two base origins within each of 24 draws. A view combines two frame grids staggered by about half a step. No planted boundaries or labels are provided to discovery.

Axis keeps the S67 largest gap on the leading coordinate. Line and Space search for a binary split using exactly the same algorithm in one or up to four dimensions. A centered, normalized binary indicator q receives the score qᵀPq, the fraction of squared length projected into the retained subspace. Starting at each column of P, the procedure alternates an ordered split and projection for up to 12 steps. Each group must contain at least a quarter of the events. To issue a call, at most 9 of 199 centered isotropic subspaces of the same shape can match or beat the score after the identical search. This reference controls search flexibility under isotropy. It gives no guarantee for structured acoustic nuisance variation.

A recovered proposal needs all 30 detections in order within 35 ms and ≥26 correct signs up to exchange, even if the method rejects the candidate. An issued recovery also needs acceptance. All four views must succeed. They are correlated replicates. Counts below use draws out of 24.

## Registered findings

| Test | Outcome | Reason |
| --- | --- | --- |
| Acoustic manipulation | Pass | Axis B recovers Ref in 24 and X in zero. U recovers both in 24. T recovers X in zero. |
| Proposed split | Fail | H Space recovers Ref in 12 and X in zero. No paired X gains over Line, six required. |
| Issued split | Fail | No H Space X recoveries after the reference check. |
| Structural test | Fail | Zero joint and zero strict H Space recoveries. |
| Known-sign coverage | Fail | H Space covers X in 6 draws, below the required 20. |

H uses frozen block 10 at WhAM peaks. J uses the same block at native acoustic peaks. D and K use codec contrasts at H and native peaks respectively. T uses preceding H intervals. B measures the difference in temporal energy centroids between two broad bands. U uses four narrower centroids after subtracting their within-event mean.

| Readout | Search | Ref proposed | Ref issued | X proposed | X issued | Ref coverage | X coverage |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H | Line | 24 | 24 | 0 | 0 | 24 | 0 |
| H | Space | 12 | 12 | 0 | 0 | 24 | 6 |
| J | Line | 24 | 23 | 0 | 0 | 24 | 0 |
| J | Space | 10 | 10 | 0 | 0 | 24 | 3 |
| D | Line | 22 | 20 | 0 | 0 | 24 | 0 |
| D | Space | 15 | 15 | 0 | 0 | 24 | 0 |
| K | Line | 20 | 17 | 0 | 0 | 22 | 0 |
| K | Space | 17 | 16 | 0 | 0 | 24 | 0 |
| B | Line | 24 | 24 | 0 | 0 | 24 | 0 |
| B | Space | 24 | 24 | 0 | 0 | 24 | 0 |
| U | Line | 24 | 24 | 24 | 24 | 24 | 24 |
| U | Space | 24 | 24 | 24 | 24 | 24 | 24 |
| T | Line | 0 | 0 | 0 | 0 | 0 | 0 |
| T | Space | 0 | 0 | 0 | 0 | 0 | 0 |

On H, Axis recovered Ref in 22 proposals and 6 issued draws. It recovered X in zero on either count. The matched Line search improved Ref to 24 issued draws. Space lost 12 of those Ref draws. All H X detections were complete. On 11 X draws at least one Space view abstained. The other 13 had an issued labeling error in at least one view. Space produced one acceptable X partition out of 96 individual views. A view-level success cannot be counted as a recovered draw.

Coverage is measured only after the lock. It requires that the subspace capture ≥0.50 of the squared length of the true balanced sign vector, taking the worst view, with at most 9 of 199 shuffled minima matching or exceeding it. S67 measured a different quantity using the entire eigenvalue-weighted matrix. Its result and these projector scores do not measure the same endpoint. Even when the subspace covers the signs, the search can favor other partitions.

### Discrete, continuous and noise controls

Bits follows the signs of Sat. Scatter adds independent within-state magnitude variation. Joint means issued recovery of X, Bits and Scatter. Strict also requires compatible abstention on Rank, Sat, Flat and Noise. Quiet requires no noise peaks. Negative columns count successful abstentions.

| Readout | Search | Bits | Scatter | Joint | Rank | Sat | Flat | Noise | Quiet | Strict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | Space | 0 | 0 | 0 | 0 | 1 | 0 | 17 | 17 | 0 |
| J | Space | 0 | 0 | 0 | 0 | 2 | 0 | 24 | 24 | 0 |
| D | Space | 0 | 0 | 0 | 2 | 6 | 0 | 17 | 17 | 0 |
| K | Space | 0 | 0 | 0 | 4 | 4 | 5 | 24 | 24 | 0 |
| B | Space | 0 | 0 | 0 | 24 | 23 | 19 | 24 | 24 | 0 |
| U | Space | 24 | 24 | 24 | 19 | 0 | 21 | 24 | 24 | 0 |
| T | Space | 0 | 0 | 0 | 12 | 12 | 7 | 17 | 17 | 0 |

H Space made false calls on evenly graded Rank and constant Flat on all 24 draws, and on smooth Sat on 23. None of its 59 Sat calls recovered 26 signs. There were no noise splits. Seven incompatible noise pairs prevented credit in seven draws. U recovered all three planted positives on every draw yet split Sat on every draw. The four-band acoustic control confirms the planted signal was accessible. Accurate sign recovery alone does not identify discrete sources.

## Supplementary limit on improving the optimizer

This calculation was specified locally during collection before any predictions or scoring. It did not change the registered decisions. For balanced signals of length 30, orient each candidate to minimize errors against the truth. All partitions with at most four mistakes can then be enumerated exactly, by flipping zero through four signs. The count is 1 + 30 + 435 + 4,060 + 27,405 = **31,931**. Their group sizes range from 11 to 19, so all respect the size constraint.

Let M be the highest score among those candidates. If the blind search already found a partition with score above M by more than 10⁻⁸, every global maximizer must be outside the acceptable set. If at least ten of the stored random reference scores strictly exceed M by the same tolerance, no acceptable partition passes the fixed acceptance rule. The two obstructions can overlap. A single obstructed view excludes the draw. All acceptable scores were cross-checked with a separate basis calculation.

| H on X | Wrong candidate dominates, views | Reference blocks, views | Upper bound on draws for a global maximizer | Upper bound with acceptance |
| --- | ---: | ---: | ---: | ---: |
| Line | 96/96 | 96/96 | 0/24 | 0/24 |
| Space | 95/96 | 94/96 | 0/24 | 0/24 |

On Ref the bounds are 24/24 for both methods. That is only a ceiling. These restrictions concern the fixed projector objective on this panel. They do not rule out recovery from different measurements or a different criterion. [Calculation](s68-bound.py) · [Draw indices](s68-bound.json)

## Exploratory finding after inspecting the outcomes

The false splits on Flat motivated a clock audit. For each complete view, take the proposed ±1 labels, including rejected proposals. Fit the first and second sine and cosine harmonics of the **planted** event times at the encoder hop (768 samples at 44.1 kHz) and separately at a nearby comparison hop (800 samples). Use an intercept via centering. The harmonic basis permits arbitrary phase, so the absolute time origin does not matter. The following values are in-sample R², summarized by the median over views and then the median over draws. Each row has 24 complete draws.

| Labels | Encoder period 17.41 ms | Comparison period 18.14 ms |
| --- | ---: | ---: |
| H Space, Flat | 88.5% | 15.1% |
| H Space, X | 86.9% | 14.2% |
| D Space, X | 81.2% | 16.6% |
| H Space, Ref | 14.3% | 9.0% |
| True random Ref and X signs | 10.5% | 9.0% |

The encoder period explained more variation than the comparison period on all 24 H Space draws for both X and Flat. The association was also present on X for the existing H Axis and Line proposals (84.1% and 85.6%). Codec D shared the pattern. The labels may be picking up frame phase or a correlated measurement effect. These fits use known event times and have no held-out validation. They establish neither causality nor a discovery rule. A prospective test should shift the grid against the same sound, include a nearly aligned shift control, and ask whether assignment changes follow phase. [Clock computation](s68-clock.py) · [Summaries](s68-clock.json)

## Integrity and scope

The single collection took 1,404.422 seconds. Four engineering inputs were separate from the 1,536 study crops. Checks covered 33,298 prior native fingerprints, 168 previous schedules, companion independence, four clocks, 24 [checkpoints](s68-checkpoints.py), clean pulses, [codec inputs](s68-codec.py) and 2,304 native overlaps. The signed clean Ref difference exceeded 159.9999 samples. Other clean pattern differences were below 9 × 10⁻⁷ sample. [Replay](s68-replay.py) reproduced 16,128 outputs, 504 draw summaries and 134,400 sign projection values. The [independent search](s68_search_check.py) used explicit indicator vectors, checked the winning step and anchor and repeated all 199 reference searches for each of four observed shapes (30 events and ranks 1 through 4).

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `9bc2a642d903751cb3c86d691125a6d69131d4e9b65717c32bcb6f8d3a438202` |
| [Decision lock](s68-locked.json) | `8b0a89a38ad5d79030ade88a1ff11d5c911108093679e9dd1a1c9d25ac21727b` |
| [Score ledger](s68-ledger.json) | `2ddb25f73ab12bfd5a3a09ddf17642bd3b25259912a31c995ed7bfa0fd842522` |

Only synthetic isolated pulses were used. No field data or external evaluation. W2, W v1.0 and earlier stops stand. Any field inference requires a closed independent test through the coordinator.

## Replay from the accompanying archive

Use the extracted directory with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Keep assertions enabled. Floating-point hashes may depend on platform. The archive contains the sealed feature bank. Per-draw checkpoint copies, model weights, the original projection and earlier inventories are excluded. The checkpoint audit and new extraction require the collection environment.

```text
python -I -B s68_predict.py --check
python -I -B s68_score.py --check
python -I -B s68-replay.py
python -I -B s68-codec.py
python -I -B s66_clocks.py
python -I -B s68_search_check.py
python -I -B s68_fixture.py
python -I -B s68-bound.py --check
python -I -B s68-clock.py --check
```
