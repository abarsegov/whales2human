# Which conclusions depend on the definition of a return?

[Plan](https://github.com/abarsegov/whales2human/blob/c4f6c6a495d17d7df72f5f94c9327d4d4738cb56/experiments/run-ranking-plan.md) after the [detection audit](return-clicks.md), before scoring these endpoints. Exploratory reuse of two pairs, one per date. Same #1116 forecasts throughout. A run of detected clicks and an annotated return to regular search are distinct outcomes. We did not impute the latter.

## Two specific annotations determine the July 1 clock conclusion

Keep #1116's known labels and ask how correcting the clocks changes the gain from following the other tag's change in peak click rate. Compare C minus F Brier loss on the same B events on each clock. Positive change means the signed update does better relative to context after the clock correction. Use the same outcome on both clocks.

On July 1 (42 common events) the sign is **negative if either 182a_4 or 182a_30 is early and positive if both are late**. This holds whichever label 182a_25 takes and with the other sixteen missing outcomes free. Enumerating the relevant assignments gives the following changes, rounded to nine decimal places. The two extrema over the other sixteen agree at this precision.

| 182a_4 | 182a_30 | 182a_25 late | 182a_25 early |
|---|---|---:|---:|
| late | late | +.002783002 | +.000859925 |
| late | early | −.001063152 | −.002986228 |
| early | late | −.001063152 | −.002986228 |
| early | early | −.004909305 | −.006832382 |

For a blinded audio review, one confirmed early return at either of the two decisive keys would settle this sign. Confirming a late return at only one would leave it open. The click list has marks at both, and no qualifying run at either, so it cannot settle the annotated outcome.

## Different outcome on all corrected cases

Use the [five-mark run](return-clicks.md) as an outcome in its own right, starting within two seconds of the end of B's buzz. The signed rule F changes context C by +.05 for a partner peak-rate rise, −.05 for a fall and zero for a tie. R always raises C by .05. Probabilities are clipped as in #1116. These predictions were trained on the pause outcome, with no refit or calibration to runs. H uses own history. Loss at constant .5 is .25 in every row. All scores give equal total weight to each wearer within date. Negative R−F favors R.

| July | Rule | Runs | H | C | F | R | R−F | Clock change in C−F |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | Main | 17/50 | .212540 | .210852 | .213200 | .202443 | −.010756 | +.002783 |
| 1 | Narrow | 10/50 | .143140 | .143975 | .152180 | .147875 | −.004305 | −.002986 |
| 1 | First | 9/50 | .132847 | .135613 | .140592 | .141126 | +.000534 | −.004909 |
| 5 | Main | 18/72 | .192759 | .201457 | .199480 | .187504 | −.011976 | −.001827 |
| 5 | Narrow | 14/72 | .152799 | .161754 | .157926 | .153728 | −.004198 | −.001827 |
| 5 | First | 15/72 | .168229 | .175851 | .172763 | .165232 | −.007531 | +.000446 |

The last column uses only the 42 and 71 common B cases, all other columns use all corrected rows. Under the main rule R wins on both dates and on each wearer separately (a/b on July 1 −.018167/−.003346 and July 5 −.013801/−.010150). The prediction of negative clock changes on both dates fails. Shifting the detection boundary by ±100 ms reproduces both main rows. Narrowing the gaps to 0.3–1.5 s changes the July 1 clock sign. Requiring the first post-end mark to start the run changes the July 5 clock sign and reverses R versus F on July 1. Even there H beats F. F loses to H in all rows. These are sensitivity checks with different outcome frequencies, not independent replications.

## Keep the original target and withdraw disputed labels

Leave the 55 unknowns free. Also allow either outcome at every known label disputed by the main rule, or by at least one of the five rules. Keep every target in the denominator. For each contrast take the smaller and larger weighted term for each unresolved B, then sum those minima and maxima separately. No one completion needs to attain both contrasts' extrema.

| July | Freeing disagreements with | Unknown corrected / common | Range R−F | Range of clock change |
|---|---|---:|---:|---:|
| 1 | None | 24 / 19 | −.068394 to −.005918 | −.006832 to +.002783 |
| 1 | Main | 26 / 21 | −.068394 to −.005918 | −.006832 to +.002783 |
| 1 | Any rule | 32 / 26 | −.068394 to +.002147 | −.014525 to +.002783 |
| 5 | None or main | 31 / 31 | −.035385 to −.008272 | −.001832 to −.001827 |
| 5 | Any rule | 38 / 37 | −.035385 to +.003950 | −.001832 to +.000446 |

The two main discrepancies leave #1116's upper bounds intact. The broader withdrawal loses the guarantee on both dates. Disagreement between rules does not establish an annotation error. Presence in S429C is detection evidence only, with shared tags, potential reuse and tag-specific count differences. A missing run cannot establish silence or absence of a search train. This comparison does not identify a response mechanism or validate a caller.

## Reproduce

Use the [same inputs, pinned parent scripts, credits and environment](return-clicks.md#replay-outside-the-source-data-directories). Run from this branch.

```sh
python3 -I experiments/run_ranking.py "$P" "$D/S101B/Data_Sheet_1.ZIP" \
  "$D/S148M/Manuscript_mtab_etab.Rd" "$D/S299R/Supplement_data.csv" "$D/S429C/clall.txt"
```

The script checks the original bounds, direct and factored loss differences, paired versus separate clock scoring and wearer weights. The conditional bits are 4, 25, 30 in that order. Run columns after day and rule are positives, H C F R, R−F pooled and on a and b, common C−F on the original clock, corrected clock and change.
