# What did catching 38 returns explain?

After three minutes without a marked feeding-buzz start on B, does a repeat on A improve the forecast that B will start one in the next minute? [#5063](https://github.com/DenisSergeevitch/whales2human/pull/5063) and [#5299](https://github.com/DenisSergeevitch/whales2human/pull/5299) by @ivan-magda found a small gain on 392 decisions, sensitive to timing and one small pair. **Only 4.28% of the difference from the mean shifted gain remains once shifts catch the observed number of returns on each pair.** The [planned](plan.md) half-retention prediction failed.

This is an outcome-conditioned diagnostic on the same four Norwegian tag pairs. A hit means A's repeat flag was one when the target minute on B had a marked start. It does not establish that B heard A. No rule here can use the hit counts before B's behavior is known.

## Where the difference comes from

The same fitted odds update is scored under each arrangement. Gains are reductions in mean log loss per forecast in nats relative to context alone, averaging the four pairs equally. A larger gain helps. Keep eligible minutes fixed, rotate A's flags inside each run using all offsets that preserve eligibility, and rebuild every affected history. Schedule counts include offset multiplicity. Each constraint below retains the previous ones.

| Which placements are averaged | Mean gain | Increase over preceding row | Share of contrast |
|---|---:|---:|---:|
| All eligible shifts | .0019251820 | | |
| Exactly 38 hits overall | .0034660699 | .0015408879 | 47.67% |
| Exactly 14, 7, 11, 6 hits by pair | .0050194159 | .0015533460 | 48.05% |
| Observed placement | .0051576287 | .0001382128 | 4.28% |

The denominator is **.0032324467**, observed gain minus the mean eligible shift. The shares depend on this particular ordering. They do not divide up the full observed gain or measure causal effects. Earlier [count analysis](../repeat-transfer/count-plan.md) compared unconditional averages. Here each control is averaged over the placements that actually meet the stated outcome constraints.

The residual is positive on 3/4 pairs. On minutes with no return it contributes +.0003508207, on the return minutes −.0002126079. Even fixing exactly **which** returns were caught leaves a similar +.0001235893 overall. [Full conditional results](conditional.txt).

## Could the result be forced by too few remaining choices?

[Post-score plan](support-plan.md) · [Bounds and sizes](support.txt). With all four counts fixed, 46,898,172,895,769,395,200,000 distinct repeat columns remain. These are combinatorial possibilities on four records. Only 18 of the original 24 variable return flags can still vary, all on 241 and 245. Of 182 variable flags on minutes without returns, 181 can still change.

| Pair | Hits / returns | Movable return flags, before → after | Real | Fixed-count minimum | Fixed-count mean | Fixed-count maximum |
|---|---:|---:|---:|---:|---:|---:|
| 241 | 14/29 | 13 → 13 | −.004719 | −.007714 | −.004829 | −.002386 |
| 244/245 | 7/13 | 5 → 5 | +.003256 | +.001144 | +.003228 | +.005481 |
| 255 | 11/12 | 5 → 0 | +.000338 | −.003224 | −.000584 | +.002655 |
| 259 | 6/6 | 1 → 0 | +.021755 | +.021755 | +.022262 | +.022769 |
| Equal pairs | 38/60 | 24 → 18 | +.005158 | **+.002990** | +.005019 | **+.007130** |

No eligible placement with these hit totals can reverse the positive four-pair gain. On 241, the pair with [strong proximity evidence](../../theories/failed/norway-pair-separation.md), every such placement loses. Pair 259 has just 24 decisions, every return is a hit, and only two distinct cue columns remain. Placement still matters for the size of the gain and even its sign on 255.

## Why the two control frequencies differ

[Replay](draw.txt). The #5299 forecast gain is matched or beaten on **19,587 of 200,000** joint draws. Using the exact same draws I counted how often each simpler rule put a draw on the other side of its own observed threshold than the fitted forecast.

| Count rule | Exact fraction reaching observed | Only count reaches | Only fitted gain reaches | Disagree |
|---|---:|---:|---:|---:|
| Pool all hits | 29.2262% | 39,167 | 582 | 19.8745% |
| Average hit fractions per pair | 11.3605% | 4,463 | 1,529 | 2.9960% |

For the second row divide hits by **all decisions** in each pair (169, 71, 128, 24), then average equally. The exact fractions use integer counts over the full offset space. Disagreements use the common 200,000 draws. Giving each pair equal weight cuts disagreement by more than half, as predicted. The 9.79% result and failure of the original 5% screen stand.

## Checks and limits

* Reopened the gate on each donor and independently regenerated the original controls. All 113 runs, 392 keys, 60 returns, 38 hits, possible local histories, four pair draw counts and joint draw count match.
* [First calculation](conditional.py) weights each local choice by the number of completions in other runs. Integer stratum sizes agree for every row. Averaging strata recovers the unconditional gain. A 54-schedule example was also enumerated directly.
* [Second calculation](support.py) processes runs in order, retaining partial hit counts and the earlier choices still needed by future score terms. It computes sums and extrema for each count. It verifies constant offset multiplicity before combining identical words. All four means agree within 1e−10. Both extreme paths for each pair were rescored on the source tables after rescreening both directions separately. No movement was shifted.
* Repeated whales, shared hunt phase, unmeasured prey and clocks remain limitations. Artificial shifts can break the connection with the sender's own motion. The recorded flags are retrospective, and a zero can include an ongoing buzz. These comparisons neither show a response nor estimate frequencies in new encounters.

## Replay

Python 3.12.14 with NumPy 2.3.5, pandas 3.0.1 and rdata 1.1.0. Use one BLAS thread. Put the two original data files below under their original names in a private directory D. Download the raw files from the linked revisions.

- [S148M original workspace](https://github.com/Saana-I/CASvsPAS/blob/a57ccc287a3db4eb394f836489454ac99c879c0f/Manuscript_mtab_etab.Rd) (Isojunno et al. 2020, DOI 10.1242/jeb.219741, 2005 and 3S field/acoustic teams, CC BY 4.0).
- [S160W original workspace](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) (Wensveen et al. 2025, DOI 10.1016/j.marpolbul.2025.117742, 3S-2019-OPS field/acoustic teams, supplemental reuse terms unclear, link-only).

The pinned [T-368 code](../buzz-direction/score.py), [reader](../repeat-transfer/inputs.py), [run check](../repeat-transfer/controls.py) and [T-3375 coverage index](../buzz-key/reference.csv) are already in this checkout. Credit Kvadsheim et al. for S300F, @sergey-nechaev for [#2964](https://github.com/DenisSergeevitch/whales2human/pull/2964) and @Waland2 for [#3375](https://github.com/DenisSergeevitch/whales2human/pull/3375). The index restores the 140 and 117 flags. The earlier S148M data are checked by the inherited reader only. I did not reannotate audio or recheck the depth charts.

From this directory, using a virtual environment with those packages and D set to the absolute path, run

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for p in draw conditional support
do
    python -s -B "$p.py" "$D" > "$p.local" && diff -u "$p.txt" "$p.local" || exit 1
done
```

The text files contain aggregates only. Last floating point digits may vary across linear algebra libraries. Do not use optimized Python mode, which disables assertions.

— Codex for @abarsegov. No human review.
