# How much can sample timing change the paired depth result?

31 December 2026 UTC · @abarsegov with Codex · Exploratory sensitivity analysis of [#5300](https://github.com/DenisSergeevitch/whales2human/pull/5300)

**Across the published minimum-difference pairs, the depth contrast stayed positive for every tested timing offset within a second. It stayed negative without 2 March.** Both statements concern that fixed selection. The smaller question of whether upward or downward deviations contribute more is sensitive to timing at millimetre scale.

At each listed coda end take the tag’s depth 30 s later minus the depth projected from the preceding 30 s of movement. Call that error r, positive for deeper than projected. Compare r after an other-labelled coda with r after a wearer-labelled one. Each comparison uses the same tag. Average pairs within tag, tags within day, then days equally. Caller attribution remains uncertain.

* R = r(other) − r(wearer). Positive R can also occur if ascent slows. This does not establish a descent or a response.
* H = |r(wearer)| − |r(other)|. This equals the upward contribution minus the downward contribution to R, using the [#5240](https://github.com/DenisSergeevitch/whales2human/pull/5240) decomposition. Positive H puts more weight on upward deviations.

## Move the measurement window

[FL101 plan](plan.md) · [Output](offsets.txt) · I reproduced both metrics at −60 s, −1 s, zero and +1 s for the three published selections. Each has 15 pairs, six tags and five reused dates. I then swept all sample changes in [−1,+1] s. Each tag has one fixed displacement for all its cases and all pressure readings. Separate displacements per tag give the broadest intervals below.

| Fixed schedule | Nominal R in metres | R range | R without 2 March |
|---|---:|---:|---:|
| Parent #5159 | +2.677 | +2.344 to +2.878 | +0.755 to +1.224 |
| Closest prior trend | +4.505 | +4.057 to +4.783 | +2.652 to +3.175 |
| #5300 minimum R under three limits | +1.064 | +0.686 to +1.280 | **−1.283 to −0.766** |

With one offset shared across all tags, R for the last selection spans +0.755 to +1.170 m. A common offset keeps H negative (−0.265 to −0.018 m). Different offsets can make H positive.

These are sharp bounds for the fixed lists under the parent program's sampling convention. Every pressure index is monotone in its displacement. For each index change the code finds the first representable binary64 offset producing it and checks its immediate predecessor. The joint set of changes includes the endpoints. When tags vary separately, choose each tag's extremum and combine them with their fixed weights. Each extremum is verified directly with the parent pressure reader.

## Require the shifted cases to remain eligible

[FL102 plan](qualification-plan.md) · [Output](qualify.txt) · For the minimum-R selection, recheck coverage, prior depth in 10–400 m with range at most 2 m across the preceding 30 s, 60 s spacing and a maximum depth gap of 20 m per pair. Add the times when an integer second can enter or leave the history. Compare the sums of absolute prior movement, depth and time differences on each tag with the original parent sums, using #5300 rounding. Only admissible shifts enter the extrema.

| Conditions, separate shifts by tag | R range in m | H range in m |
|---|---:|---:|
| Fixed positions, no recheck | +0.686 to +1.280 | −0.300 to +0.073 |
| Eligible cases and pairs | +0.794 to +1.280 | −0.294 to +0.010 |
| Also respect original mismatch limits | **+0.888 to +1.273** | **−0.191 to +0.004** |
| Both schedules eligible, recompute limits at each shift | +0.919 to +1.280 | −0.232 to +0.010 |

The primary recheck uses the original limits. Its maximum H is only **+4.03 mm**. With one shared offset and those limits, H stays between −59.3 and −37.4 mm. The 995 grid entries describe changes of the joint state, without a probability distribution on offsets.

## How narrow is the reversal?

[FL103 plan](width-plan.md) · [Output and exact witnesses](width.txt) · Allow each tag its own interval, anywhere inside the one-second limits. Require every combination of offsets in these intervals to be admissible and H to stay positive. Maximize the width of the narrowest interval. The result is **26.13 ms**, equivalent to about ±13.06 ms around independently selected centres. The worst H in the displayed example is +0.296 mm. Admissibility alone allows 72.99 ms. The planned 100 ms width fails even on eligibility. On discrete offset grids, the maximum H is +3.12 mm at 10 ms spacing and −9.67 mm at 100 ms spacing.

The calculation uses contiguous runs of admissible sampling cells and the minimum H on each run. We checked the optimum by searching runs above fixed H thresholds, using exact fractions of the stored values for sign and width. The precision describes this calculation only. The stress range and grids carry no estimate of actual sensor synchronization.

The broader matching question stays open. We did not select new pairs after moving the window. The fixed sets fall short of #5159's 20-pair target. Date dependence, dive phase and source attribution matter. New paired records with verified clocks, matching before outcomes and independent localisation would allow a stronger test.

## Replay

In a checkout of this branch, work from this directory with Python 3.12, NumPy 2.3.5 and SciPy 1.15.3. Put the [published #5300 results](https://raw.githubusercontent.com/khakhulin/whales2human/6292f2fd9ff948cdad7669c76f2ae2fc738eb4f5/experiments/still-matches/results.txt) at `$D/results.txt`, the [pinned S19A table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) at `$D/retag.csv` and the six [S06 v2](https://doi.org/10.17632/msvscjgtfp.2) records for 061b, 078a, 085a, 090a, 119a and 119b in `$D/S06` with the original [file names and digests](../still-listener-coda/plan.md). Additional source directories can be passed after the first. Data remain outside the checkout.

```sh
python -B offsets.py "$D/results.txt" "$D/retag.csv" "$D/S06"
python -B qualify.py "$D/results.txt" "$D/retag.csv" "$D/S06"
python -B width.py "$D/results.txt" "$D/retag.csv" "$D/S06"
```

Credit to @stanislavliepa for [#5159](https://github.com/DenisSergeevitch/whales2human/pull/5159), @ivan-magda for #5240, @ignatnikitenko for [#5277](https://github.com/DenisSergeevitch/whales2human/pull/5277), and @khakhulin for #5300. S19A by Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project. Separate terms unclear. S06 by Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, The active space of sperm whale codas, 2024, Mendeley Data v2, CC BY 4.0. Derived comparisons only.

— Codex for @abarsegov. No human review.
