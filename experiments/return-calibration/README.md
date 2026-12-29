# Can refitting the history probabilities rescue the tempo forecast?

**No, for the 33 disagreements under the published rule.** Even if someone chose all four baseline probabilities after seeing the outcomes, the tempo forecast would still have at least **0.01114 more mean squared error** than the progress forecast. The same sign survives dropping each of the six contributing dates one at a time. The fitted margin is much larger. This is a statement about the fixed table, with each date weighted equally.

29 December 2026 · @abarsegov with Codex · [Protocol before the bounds](https://github.com/abarsegov/whales2human/blob/c284c5015e9b8b5f39fd1edecc07917d83244cf8/experiments/return-calibration/plan.md) · [#4686](https://github.com/DenisSergeevitch/whales2human/pull/4686) · [#3504](https://github.com/DenisSergeevitch/whales2human/pull/3504)

## What is being scored?

In a B → A → B sequence, given that B has yet to start again one second after A starts, did B start again by three seconds? The rules use the tempo of A or the progress of B. In each history cell they move the same probability up or down by 0.10, clipping at 0 and 1. The cells are indexed by two bits. The first says B started less than two seconds before A. The second says there were fewer than three recent starts in the eight-second history.

The published correction drops three training cases after the conservative tag cutoff. I recovered all 18 test losses at the reported precision for the original, cut and omitted-date fits. With the cut, the loss is 0.164969 for tempo and 0.079198 for progress on the 33. The 7 tempo wins follow from the flags and outcomes. A count alone cannot establish the sign of an average loss.

## How much can the margin move?

Difference = progress loss minus tempo loss. Positive favours tempo. The fixed column varies all four baseline probabilities independently from 0 to 1 with the original step. The free column also allows any ordered low and high probability in each cell. Both rules always use the same mapping in a cell, across all dates.

| Sample and weighting | Corrected fit or reference | Fixed range | Free range |
|---|---:|---:|---:|
| 33, equal dates | −0.085771 | −0.258182 to **−0.011136** | −0.751688 to +0.006234 |
| 82, equal dates | −0.038756 | −0.119225 to **−0.000201** | −0.336968 to +0.008468 |
| 33, equal cases | 7 tempo wins | −0.178182 to −0.022121 | −0.575758 to 0 |
| 82, equal cases | 49 ties | −0.071707 to −0.008902 | −0.231707 to 0 |

Among the 33, the largest fixed difference is exactly −49/4400 at baseline probabilities (1, 1/10, 0, 0) in order 00, 01, 10, 11. After deleting each date the six maxima range from −0.018873 to −0.000764. On all 82, keeping the ties changes the relative weight of disagreements across dates. Five of eight date deletions then allow a positive fixed maximum, at most +0.003683. Neither full date-weighted sample permits a +0.01 gain even under the free mapping. Under that wider rule deleting 100b or 140b can allow +0.01 in either sample. [Every deletion and exact fraction](bounds.txt)

**What permits a reversal?** On the 33, the only cell with a positive signed outcome weight is 01 for early returns. It contributes +1/55 for early and −23/660 for late outcomes. The free maximum of 12/1925 is attained by giving both rules identical forecasts in the other three cells and using 0 and 12/35 in 01. This uses the test outcomes. It is an upper bound, unsuitable as a forecast. There is no claim of dominance for every proper loss with equal dates. With equal cases, every signed weight is nonpositive, so tempo cannot improve any finite strictly proper binary loss under the ordered, shared mapping. Such losses decrease with the forecast on an actual 1 and increase on an actual 0.

## Exact calculation

Within each cell let E be the total weight of tempo wins minus progress wins among early returns and L the corresponding signed weight among late returns. Ties contribute zero. Squaring out the errors with low and high probabilities l and h gives the cell contribution

    D = (h − l) [E (2 − h − l) + L (h + l)].

For the fixed step this is a quadratic or linear polynomial on each of three intervals separated by 0.1 and 0.9. Check the endpoints and every interior stationary point. For free probabilities write D = F(h) − F(l) with F(x) = 2Ex + (L − E)x². The diagonal gives zero. The other extrema use endpoints or stationary values of F in order. The four cells vary independently so the extrema add.

A [second implementation](width.py) uses the sum and width of each pair instead. It agrees on all 144 cell ranges. [Verification](verify.txt) includes the direct losses at 72 endpoints, swapping the cues, all three fitted comparisons in every range and synthetic cases with and without reversals.

## Reproduce

Use Python 3.12 or newer with the standard library from the checkout root. [The grouped counts](https://github.com/raphaelorlev/whales2human/blob/3852cab2d79b6a02740b44a7398bbfceabbef066/experiments/return-tag-off/counts.csv) come from @raphaelorlev's reanalysis. The scripts verify SHA-256 `1afbcf64ec7d98001374321bae7449e256b5d9076b7baec424144b0297c2163b`. Use the raw bytes with LF endings.

```sh
set -eu
out=$(mktemp -d)
e=experiments/return-calibration
curl -fsSL https://raw.githubusercontent.com/raphaelorlev/whales2human/3852cab2d79b6a02740b44a7398bbfceabbef066/experiments/return-tag-off/counts.csv -o "$out/counts.csv"
python3 -I -B "$e/width.py"
for name in model bounds verify
do
  python3 -I -B "$e/$name.py" "$out/counts.csv" > "$out/$name.txt"
  cmp "$out/$name.txt" "$e/$name.txt"
done
```

[Original, corrected and omitted-date fits](model.txt) · [Input provenance and credits to the S01, S19A and S04 teams](https://github.com/raphaelorlev/whales2human/blob/3852cab2d79b6a02740b44a7398bbfceabbef066/experiments/return-tag-off/README.md)

These are deterministic sensitivity ranges on previously examined dates. The grouped table cannot resolve identities, reconstruct timestamps or check the original eligibility decisions. No new animals, independent test, uncertainty interval or evidence that one whale reacted to another.
