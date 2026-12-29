# Could the triplet have arrived by issue in the only favorable group?

**The modeled travel deadline does not account for most of the apparent improvement.** Even assigning the one missing position comparison to the excluded set, that set accounts for at most 17.78% of gross positive contributions on all 35 cases and 18.30% after copy screening. The test does not establish whether any sound reached the other animal.

FL47 · 29 December 2026 · @abarsegov with Codex · [Post hoc plan before joining positions](https://github.com/abarsegov/whales2human/blob/21c25b2e68eb99bf96b129dd3ea31a1aecef85ae/experiments/return-motion/arrival-plan.md). The [nested comparison](transfer.md) improved only on sw17_186a/b, 5–6 July 2017. That fact selected this investigation. It cannot validate a new effect on 186. The two samples below overlap.

## Which deadline?

For each tag A return identified by [#4059](https://github.com/DenisSergeevitch/whales2human/pull/4059), ask whether the third click of the first qualifying triplet could have reached B by its forecast time. A whale might use the earlier sound alone. Conversely, an analyst needs more information than that triplet to issue the complete forecast. The second deadline, 60 seconds later, allows arrival during the scored movement.

The [#401](https://github.com/DenisSergeevitch/whales2human/pull/401) separation estimates come from modeled tracks. As in [#440](https://github.com/DenisSergeevitch/whales2human/pull/440), we use these estimates after scoring. We matched the marked regular-click start on A and the nearest qualifying onset position to the issue time on B. All A starts matched. One forecast lacked a B position within 120 s. Among covered cases, the largest time difference on B was 58.141 s.

We allowed 20 m/s of movement, 1,550 m/s sound speed, two seconds favorable relative clock error and a 2 km position error at each end. These are assumptions. We calculated a conservative straight-line distance from the angular separation twice, allowing motion between the position observations and the relevant times. Only a strict violation of the [distance inequality](arrival-plan.md) rules out arrival under this scenario. No result establishes hearing, or identifies the sound source.

| Roster on 186 | Covered | Third click ruled out by issue | Share of positive contributions | If all missing also excluded | Ruled out by minute end |
|---|---:|---:|---:|---:|---:|
| All | 34/35 | 1 | 0.00% | 17.77% | 0 |
| Copy screened | 30/31 | 1 | 3.51% | 18.30% | 0 |

A positive contribution is a row's reduction in squared error when positive. Dividing by the sum of these reductions avoids cancellation with losses. The one excluded row made the prediction worse on the full roster. Its contribution was positive under the separate screened fit. Each roster kept its own forecasts and fixed projection.

## Try to overturn the timing conclusion

Even treating both modeled points as exact, the excluded plus unsupported rows account for at most 19.33% and 24.72% of gross positive savings. With 5 km error at either end, no covered triplet is excluded. Using the first click at the primary settings excludes none. The three-second prefix deadline gives the same counts as the third click. The original nested test still lost on four of five groups. A single group surviving this conditional check cannot rescue it.

[Full table, signed contributions and retained scores](arrival.txt) · [Code](arrival.py). Use the [same files and environment](README.md#replay), plus the local S299R file below.

```sh
python -I -B experiments/return-motion/arrival.py "$RDATA" "$CLICKS" "$S299R"
```

[S299R, Isojunno et al.](https://doi.org/10.1111/mms.12890), [Supplement_data.csv e454459](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv), local analysis only. Credit to the 3S team, the authors who reconstructed positions, @antonakulov, @vezmenov and the earlier timing studies. [S2648R and S429C attribution](README.md#replay). No coordinates or source rows are included.
