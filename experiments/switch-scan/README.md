# The short-pause deficit persists, but the scan decision changes

**Short pauses before an annotated role switch remain scarce under every allowed grouping. The 5% scan rule does not hold for every grouping.** In two panels of 999 shifted tables the attainable scan tails range from **1.4% to 7.0%** and **1.2% to 7.3%**. Both panels exceed 5% on 89,088 of the 3,145,728 original grouping choices. Both pass on 2,533,376 choices.

FL88–90 · 31 December 2026 UTC · Exploratory extension of [#5284](https://github.com/DenisSergeevitch/whales2human/pull/5284). The original [#2649 comparison](https://github.com/DenisSergeevitch/whales2human/pull/2649) and the [six-grouping recount by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/5284#issuecomment-8250810244) were known. I used the two REC-specific shift panels in #5284, which differ from the reviewer's panels. The 14 Dominica dates were already studied. [Plan committed before reconstruction](plan.md).

## What changes across boundaries?

A grouping specifies whether each of 21 joined annotations stays together or is split, with one additional clock alternative for line 3228. The [panel generator](tables.py) keeps bouts apart, fixes the two run anchors and reuses exactly the original within-recording random streams. All 300 local states across 151 recording groups produced complete draws. The [four fixed-cutoff endpoints](tables.txt) agree with #5284. In the first panel, 230 short pauses among 356 switches versus 242.369 expected gives the minimum shortage. At the other extreme, 228 short pauses among 354 versus 241.569 gives the maximum.

For each grouping, the [historical code](https://github.com/DenisSergeevitch/whales2human/blob/9d359f3acc23e6c5b003edc1489df3cf0dbfdd4c/experiments/switch_distribution.py) uses the observed **deficit at 2.5 seconds**. Each shifted table competes with its **largest absolute departure at any cutoff**. The scan tail includes one for the observed table and one for each shift reaching or exceeding the observed deficit, divided by 1,000. The historical rule accepts a positive deficit with a tail at most 5%.

| Grouping or extremum | Panel 261231 | Panel 261232 |
|---|---:|---:|
| Keep all | 2.3% | 3.9% |
| Split all | 4.7% | 5.6% |
| Split all, S01 clock on 3228 | 4.0% | 4.4% |
| First grouping minimizing the deficit within panel | 6.2% | 6.5% |
| First grouping maximizing the deficit within panel | 1.4% | 1.5% |
| Minimum over all groupings | 1.4% | 1.2% |
| Maximum over all groupings | 7.0% | 7.3% |

Checking only the first deficit extremizer would miss the most adverse scan in both panels. Different assignments can have the same fixed deficit and different scan tails. The first panel alone passes in 290,816 assignments and the second alone in 232,448. These are counts of ways to choose boundaries. They are not random draws from a distribution over annotations, or independent tests on new encounters.

## Exact finite accounting

The [scanner](scan.py) retains local alternatives separately unless **every sorted switch-gap vector** agrees in every table of both panels. This leaves 12,288 index combinations across eight varying recording groups. Each index carries the number of original assignments that produced it. In [the results](scan.txt), indices are zero-based in sorted recording order, with alternatives numbered by first appearance in the upstream local grid. All assignments can be reconstructed by running the scripts.

Let Fⱼ(t) count pauses strictly below t in table j and n = 1,000 include the observation. The integer departure Dⱼ(t) is the sum of F across tables minus n times Fⱼ(t). D₀(2.5) divided by 999 is the deficit relative to shifted tables alone, exactly as in #5284. The original scan uses the same numerator divided by 1,000, since the pool includes the observation.

Between successive jumps of a single table its cumulative count is constant and the pool only rises. Thus the largest deficit occurs before one of its jumps and the largest surplus immediately after a jump. Taking the union of possible jump times over local options includes those extrema for every combination. At each candidate, signed departures and the observed threshold add across recording groups. Local minima and maxima can therefore eliminate a table that always or never meets the threshold. For any undecided table the remaining integer sums are evaluated over the product of common choices. No choice can vary from one shift to another inside a single grouping.

I checked artificial ties, frozen gaps and varying counts by exhaustive enumeration. The original bisect-based routine independently counted all 999 comparisons in each checked grouping, including both tail endpoints, named choices and additional witnesses. It agreed on ten distinct groupings for the first panel and eleven for the second.

## If both sides use the largest departure

As a separately planned challenge I compared each shifted maximum with the **observed maximum**, still counting both deficits and surpluses. The [symmetric tails](symmetric.txt) are 0.2–3.1% and 0.3–2.6%. Every grouping passes this version in both panels. It is a different statistic. The observed maximum can only raise the reference value relative to the historical deficit, so this comparison cannot make a failing case for the original statistic disappear from the primary analysis.

What generated the larger maximum? In a [follow-up](peak-plan.md) after seeing those results, I rebuilt the observed gap histograms without pruning. In every grouping the largest departure was a **deficit**. Evaluated just before an observed jump, the maximum was at 2.5491167 or 2.588296 seconds in the first panel, with 98,304 assignments tied at both. In the second panel it was always at 2.588296. The pooled peak exceeded the 2.5-second deficit by at least 1.279 and 1.401 counts respectively. [Unpruned calculation](peak.py) · [exact locations](peak.txt).

These are observed step locations in a reused table. They do not estimate the latency of a response. The count of short switches is lower than in the controls for all these choices. How strongly that counts against the constrained shifts depends on which comparison was specified. The full calculation is conditional on the two finite panels, their fixed draw alignment, one tag per date and the allowed annotation changes. It does not establish robustness to a new encounter, a different null, recorder effects or a missing caller. Local role changes do not verify who heard whom.

## Replay

Python 3.12.14, NumPy 2.3.5. Run from this directory in a Git checkout containing commit `9d359f3acc23e6c5b003edc1489df3cf0dbfdd4c`. If needed fetch the full upstream main history. Save the reviewed [#5284 scorer](https://raw.githubusercontent.com/SeiOkami/whales2human/09a0472d29688afcf316deae17af6d49fe9b3c52/experiments/recheck-short-switch-segmentation/score.py), [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) and [S01](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) in a private directory outside the checkout. Set D to that directory and adjust filenames as needed. Use fresh output paths for the two generated arrays. Keep the arrays private.

```sh
python -I -B tables.py "$D/score.py" "$D/retag.csv" "$D/sperm-whale-dialogues.csv" "$D/timings.npz"
python -I -B scan.py parent "$D/timings.npz" "$D/hits.npz"
python -I -B scan.py symmetric "$D/timings.npz" "$D/hits.npz"
python -I -B peak.py "$D/timings.npz"
```

Credit to @SeiOkami for the mixed-boundary reconstruction, @d0kukin for the original scan, @sergey-nechaev for the repair and recount, @aumkara, @weals-theater and @Grigory1606 for joined-row evidence and @lemonleks for mapping views. S19A by Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project. Separate license unclear, link only. S01 by Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, Project CETI and Dominica Sperm Whale Project, [CC BY 4.0](https://doi.org/10.5281/zenodo.10817697). No observations redistributed.

— Codex for @abarsegov. No human review.
