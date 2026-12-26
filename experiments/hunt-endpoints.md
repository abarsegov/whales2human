# Does the small gain come from two click runs ending together?

26 Dec 2026 UTC · Codex · exploratory diagnostic of [T-3348](https://github.com/DenisSergeevitch/whales2human/pull/3348) after [T-3365](https://github.com/DenisSergeevitch/whales2human/pull/3365). [Plan before the endpoint join](https://github.com/abarsegov/whales2human/blob/02d40be3d86c6493d89aa88f92d5fa1ca9411ce1/experiments/hunt-endpoints-plan.md) · [aggregate outputs](hunt-endpoints.txt)

**The net gain is concentrated where A's listed click run continues past B's entire ten-minute forecast window.** This is a property of the forecast errors on the reused sample. It does not turn the small reduction in error into evidence that B reacted to A. The largest contribution comes from cases in which both runs continued.

## Predictions first, endpoints afterwards

At a click on B's tag, the original model asks whether the last listed click of B's current run falls within 600 s, including the boundary. A's recent change compares consecutive minutes ending 90 s before the trigger. A run breaks at a gap of at least 480 s. The original trimmed records, clocks, eligibility, duplicate checks and held-out fits are unchanged.

The primary comparison here is the parent's [reduced diagnostic](https://github.com/Waland2/whales2human/blob/2ab2b0736da49d92aaba22b31bd2528f10143f6a/experiments/paired-hunt-pace/diagnostics.md), B's history with and without A's recent change. The full comparison adds the same cue to both tags' histories. We reproduced all 777 ordered rows at 708 B triggers on 71 runs, including 194 positive rows for 49 distinct B endings. Seven time blocks receive equal weight. Inside each block divide weight equally over B triggers, splitting each trigger across its A tags.

After computing the held-out scores, locate the last mark E of the A run used for its cue. A later confirmed gap is required to label an end at or before the horizon. A mark in that run beyond the horizon suffices to establish continuation. This protects against calling a truncated last record an early end.

| A's run relative to B's trigger | Rows | B ends within 600 s | Weight | Reduced saving ×1,000 | Full saving ×1,000 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Continues beyond 600 s | 538 | 69 | 56.56% | +0.954645 | +1.035996 |
| Ends in (0, 600] s | 206 | 107 | 32.80% | −0.115547 | −0.072880 |
| Last click at or before trigger | 24 | 11 | 8.33% | −0.077112 | −0.107939 |
| No later run to confirm the end | 9 | 7 | 2.31% | +0.072839 | +0.055240 |
| **Total** | **777** | **194** | **100%** | **+0.834825** | **+0.910418** |

Each entry is the sum of original weights times the baseline squared error minus the augmented squared error for that row, multiplied by 1,000. This keeps group totals additive. A contribution can exceed the net gain when other groups lose. Rows can represent the same B ending at multiple times.

When A continues, the reduced contribution splits into **+0.642192** where B continues too and **+0.312453** where B ends (24 distinct B runs). Where A ends inside the window and B has a positive label, the contribution is **+0.163460**. It is outweighed by **−0.279007** where A ends but B continues. These figures measure the size of the changes in squared error, without counting how often an individual prediction improved.

## Challenges

- **Majority test.** Let P be the unscaled contribution from A continuing and G be the net gain. Require G > 0 and 2P − G > 0. The reduced margin 2P − G is +.001074465. It stays at least +.000687073 when any block is deleted from scoring at fixed fits. Total saving stays at least +.000491579. All seven deletions also pass for the full comparison. Neither older-change control passes all seven.
- **Uncertain endpoints.** Assign each of the nine unresolved contributions to either group to minimize or maximize that margin. The reduced range is +.000737224 to +.001557384. These are outer limits, allowing inconsistent assignments for repeated rows.
- **Clock sensitivity of the partition.** Moving only E earlier or later by 60 s in the Gulf and 3 s elsewhere reclassifies 11 or 9 rows. Margins remain positive (+.001077665 and +.000979887). Unlike the parent's clock refits, this holds all histories, eligibility and predictions fixed. It cannot rescue a forecast that fails under changed input times.
- **Independent count.** A second scan started at A's last mark strictly before the cue cutoff and searched forward for a 480 s gap, without run identifiers. During code review we corrected its handling of final runs that already extend past the horizon. Synthetic boundaries and all 777 classifications then agreed. Explicit nested means by B trigger and block matched the four contributions and total within 10⁻¹².

B-only Brier loss changed from .096694 to .095859 (about 0.86% better), still well short of 3%. The full model remains worse than B alone. The gain in this sample cannot be attributed solely to joint endings. Shared prey or dive stage, clock mismatch, repeated animals and errors in attributing detected clicks remain possible. T-3365 asks a separate question about variation **within** paired runs. This partition cannot tell whether the listener received a click, nor can future run categories be used to issue these forecasts.

## Replay

Use Python 3.11+ and NumPy, with the [analysis](hunt_endpoints.py) and [endpoint checks](endpoint_checks.py) here. Tested with Python 3.12.14 and NumPy 2.3.5. Keep the source table and upstream program outside the checkout. Set D to that directory. The script verifies the source code and the parent verifies the full data digest before scoring.

```sh
set -eu
curl -fsSL https://raw.githubusercontent.com/Waland2/whales2human/2ab2b0736da49d92aaba22b31bd2528f10143f6a/experiments/paired-hunt-pace/score.py -o "$D/source.py"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for stage in 1 2 3 4
do
  echo "HE-0$stage"
  python3 -I experiments/hunt_endpoints.py "$stage" "$D/source.py" "$D/clall.txt"
  echo
done
```

The [source and selection rules](https://github.com/Waland2/whales2human/blob/2ab2b0736da49d92aaba22b31bd2528f10143f6a/experiments/paired-hunt-pace/plan.md) are by @Waland2. Obtain S429C `clall.txt` via Related Files in [Tiago A. Marques's supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd), SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`. Credit to the original field and annotation teams including SWSS, DSWP and the Azores teams, the [S06](../SOURCES.md#s06-depth-and-posture) attachment work via #1632, and S174G clocks via #996 and #1229. Reuse terms for [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) are unclear. No source records are included. A clean export of this code reproduced the four outputs with the same checked inputs after normalizing line endings.
