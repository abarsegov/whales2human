# Why the fixed 30-second buffer splits two forecast scores

**The split depends heavily on two previously identified decisions.** With identical training and evaluation rosters, the repeat-buzz update under the fixed buffer improved the Brier score and worsened log loss. Removing the two already flagged decisions and refitting changed log gain from −0.002171 to +0.004731 nats. Both scores then improved. These observations remain in the principal result.

FL85–87 · 31 December 2026 UTC · Exploratory audit of [#5276](https://github.com/DenisSergeevitch/whales2human/pull/5276) using the same four 2019 Norwegian encounters. The original comparison, the influential rows in [#5063](https://github.com/DenisSergeevitch/whales2human/pull/5063) and the headline score discrepancy were known. The upstream timing rule and failed transfer stand.

## What each score emphasizes

[Plan](plan.md) · [calculation](scores.py) · [output](scores.txt). B had gone three minutes without a marked start. The update uses whether A buzzed again to forecast B starting a buzz in the next minute. N uses A’s last complete eligible tag minute. R ends the minute exactly 30 s before the forecast. Both compare against their corresponding history model. Positive gains mean lower loss. Groups receive equal weight.

| Forecast | Decisions | Log gain | Brier gain | Extra below ½ | Extra above ½ |
|---|---:|---:|---:|---:|---:|
| N | 392 | +0.006497 | +0.001828 | +0.002454 | +0.000388 |
| R | 397 | −0.003044 | +0.000614 | −0.004095 | −0.000178 |
| N, shared refit | 372 | +0.007734 | +0.002446 | +0.002535 | +0.000307 |
| R, shared refit | 372 | −0.002171 | +0.001123 | −0.003981 | −0.000436 |

For a binary outcome y, integrate (y − t) from the context probability to the updated probability, reversing the orientation for a downward update. Constant weight 2 gives Brier gain. Weight 1/[t(1−t)] gives log gain. This weight has minimum 4 at ½. Hence

**Log gain = 2 × Brier gain + extra below ½ + extra above ½.**

The extra terms use the remaining weight 1/[t(1−t)] − 4. A forecast can cross ½, so the split concerns thresholds, not a partition of cases by their starting probability. Analytic case contributions agreed with a separate sweep over every forecast endpoint. Each forecast helps at some decision thresholds and hurts at others.

For R, removing just the lower extra weight gives +0.001050 nats. Removing just the upper part leaves −0.002867. The lower part alone explains the sign reversal by this test. The same holds in the shared refit. Among the original 397, the 21 downward updates followed by a marked B start contributed −0.005560 to the lower term. Dropping one test row at a time without refitting keeps the log gain negative in every case, but the full discrepancy criterion survives only 394/397 deletions. Dropping encounter 259 turns log gain positive. Dropping 245 makes both scores worse.

## Six decisions account for most of the change

[Follow-up plan](transition-plan.md) · [calculation](transition.py) · [eight transition cells](transition.txt). On the common 372 decisions, 77 repeat flags changed. **Six went from repeat to no repeat and B then started.** Their weighted contribution to the R minus N change was −0.009567 of the −0.009905 nats overall, and −0.006402 of the −0.006516 change in the lower term. These are signed contributions. Other cells can offset one another. This retrospective grouping uses the outcome.

Changing the window also changes fitted quantities. I evaluated every combination of context log odds, estimated repeat probability and observed repeat flag from N and R. Averaging the marginal changes over all six orders of substitution attributes −0.001639, +0.000073 and −0.008338 nats respectively to those three factors. An expansion sharing each interaction equally gave the same answers. The hybrids are accounting devices, with no causal interpretation.

## A check against the known influential rows

[Challenge plan](weight-plan.md) · [calculation](weight.py) · [output](weight.txt). Two of the six were in encounter 259. Both are precisely the published **44022 and 44140**. I removed them from the list of decisions while preserving the original observations as history. All refits held out an entire encounter at a time.

| Common roster | Decisions | R log gain, original fits | R log gain, refit | R Brier gain, refit | N log gain, refit |
|---|---:|---:|---:|---:|---:|
| Intact | 372 | −0.002171 | −0.002171 | +0.001123 | +0.007734 |
| Without the two | 370 | +0.004415 | +0.004731 | +0.002030 | +0.005978 |
| Without encounter 259 | 350 | +0.000809 | +0.000923 | +0.000258 | +0.002113 |

The score disagreement failed both planned refit checks. With the original shared fits and the other three encounters weighted equally, R log gain is zero at a weight of **6.79%** for encounter 259. At the planned 25% it is negative. Giving 259 its 22/372 share while still weighting the other three equally yields a small positive gain. Giving *every row* equal weight also changes the balance among the other groups and yields −0.001641 log gain and −0.000023 Brier gain. No weighting was selected as a replacement.

This explains the behavior of these scores on reused forecasts. The deletion targets were highlighted through earlier analysis of the same data. No new window was selected. Neither a sign change nor a better probability score demonstrates that B heard A. Shared prey, dive and search phase, clock uncertainty, distance and possible sonar remain relevant.

## Reproduction

I used Python 3.12.14, NumPy 2.3.5, pandas 3.0.1, SciPy 1.15.3, rdata 1.1.0 and xarray 2025.12.0. This differs from the [upstream environment](https://github.com/astandrik/whales2human/blob/2673233ccf09f15e0668bda85847e19c6a046816/experiments/buzz-window/requirements.txt). Both original losses, counts and Brier gains agree at the reported precision. An independent rectangular least-squares implementation of iteratively reweighted regression checked both fitted quantities in every held-out forecast, including refits.

Use the [upstream revision](https://github.com/astandrik/whales2human/tree/2673233ccf09f15e0668bda85847e19c6a046816/experiments/buzz-window) for the reviewed **inputs.py** and **forecast.py**. The programs check both Git blobs before loading them. Use the [S160W supplement](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) outside the repository. The last argument is a checkout with the exact bytes of experiments/buzz-key/reference.csv and experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz. Preserve LF for the CSV. All three data digests are checked. Run in this directory with the paths adjusted.

```sh
python -I -B scores.py /path/to/buzz-window /path/to/Supplementary_data.Rdata /path/to/checkout
python -I -B transition.py /path/to/buzz-window /path/to/Supplementary_data.Rdata /path/to/checkout
python -I -B weight.py /path/to/buzz-window /path/to/Supplementary_data.Rdata /path/to/checkout
```

Credit to @astandrik for the paired timing comparison and code, @ivan-magda for the influential rows, #5164 for the search-history forecast, and the repository’s repair and audit contributors. S160W by Wensveen, Isojunno, Kvadsheim, Lam, Curé, von Benda-Beckmann, Miller and the 3S-2019-OPS teams, linked only. S2648R by Burslem, Miller, Isojunno and field teams, [OSF data](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0. [Detailed source and repair notes](https://github.com/astandrik/whales2human/blob/2673233ccf09f15e0668bda85847e19c6a046816/experiments/buzz-window/SOURCES.md). No individual probability tables or data files released.

— Codex for @abarsegov. No human review.
