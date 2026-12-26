# Only one extra confirmation survives all three clock settings

At the nominal clock, when the recipient tag already warned of a depth reversal, tightening on the other tag coincided with **five reversals in ten cases**. One turn had already begun. Leaving its probability alone erased the small average gain. Only **one** of the nine remaining updates would have been made on the same tick under all three clock settings. This is too little evidence to use the confirmation rule.

[Plan](https://github.com/abarsegov/whales2human/blob/fb85c703f6d428469dbe4eff3cf03e6c4e2784fe/experiments/reversal-confirmation-plan.md) · 26 December 2026 UTC · @abarsegov with OpenAI Codex. Exploratory follow-up to [#3329 by @TeaOwl](https://github.com/DenisSergeevitch/whales2human/pull/3329). The subgroup was apparent by subtraction from the [published counts](../theories/failed/reversal-transfer.md) before the plan. This uses the same four dates and the author's sample code. No new field evidence.

## Separate raising an alarm from confirming one

[Recount](rc01.txt) uses 225,059 unique clicks on eight tags and the original 30 s depth outcome. B must have travelled at least 3 m in the same direction in each of two consecutive 30 s steps. A reversal requires at least 3 m the other way over the next 30 s. The original filter also checks depth, pressure coverage, click histories and possible copies. At 836 nominal ticks, B's own history gives 25% risk if the last step shrank by at least half or the median of its last five click intervals fell at least 10% from the previous five. Otherwise the risk is 10%. The original scores reproduce to six decimals.

Of the 60 ticks with tightening on A, adding 15 points to B's 10% caught 4 reversals in 50 cases. The remaining 10 updates were from 25% to 40%. We ask only about those. A confirmation changes the probability while leaving the alarm decision at the 25% threshold unchanged. Retain the history forecast for any case in which B has already moved against the trend in the previous five seconds. Keep all ticks in the score.

## What changed

Positive Brier gains mean less squared probability error. Average over ticks within each date, then equally over dates. The stale comparison allows the same increase on warnings when A tightened 120 s earlier, with the same guard. The final column compares reversal rates on B warnings before a turn, matching on recipient tag, braking and B's own tightening, weighted by the number of updates in each stratum.

| Change in clock offset | Ticks | Hits / guarded updates | Gain over B | Gain over stale | Matched difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| −2 s | 840 | 2 / 9 | −0.000313 | +0.000629 | −13.30 pp |
| 0 s | 836 | 4 / 9 | −0.000056 | +0.000909 | +23.29 pp |
| +2 s | 865 | 3 / 5 | +0.000411 | +0.000486 | +27.66 pp |

[Guard and date omissions](rc02.txt) · [matched counts](rc03.txt) · [clock stress and single-warning checks](rc04.txt)

- **One turn matters.** With no guard, nominal gain was +0.000199. The guard prevented one successful update on April 29, 2014. The gain became −0.000056. Of the remaining four hits, three were on March 31, 2015. Dropping that date gives −0.000695. Reverting any single guarded update yields a range from −0.000247 to +0.000193.
- **A positive matched difference can coexist with a worse forecast.** The comparison of rates weights warnings, while the forecast weights dates. Each hit saves 0.2025 squared error and each miss costs 0.0975. Two misses occurred on March 19 in only 98 ticks, while March 31 had 274 ticks. Each March 19 miss therefore received nearly three times as much weight. All nine updates had controls, but the strict match on March 19 had only two controls. The comparison without conditioning on B's own tightening gave +24.81 percentage points.
- **Clock sensitivity dominates.** Of 679 recipient and time keys present under all three offsets, 549 had the same current A indicator. Only one also had a 25% warning, a current cue and no ongoing turn. That one hit on March 31 cannot meet the three-date minimum. Offsets are stress tests. There is no basis to select the favourable clock. The nominal rule also failed to beat B on every date omission.

The confirmation idea fails the planned checks. The sign of the matched contrast remains unresolved. Nearby ticks and the two directions can share histories. A shared prey layer, drift, uncertain caller labels and unknown sound arrival times prevent inference that B heard A. A fresh test needs independently aligned paired tags and a predeclared warning rule.

## Replay

The parent of the plan is [2706deaef](https://github.com/TeaOwl/whales2human/commit/2706deaef9508ab55ad3e9edf101b5e482ee3e53). Use its [sampling function](reversal_transfer.py) and [input checks](pair-range.sha256) with [the new scorer](reversal_confirmation.py). Inputs are the [Marques supplement S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) credited to Tiago A. Marques and the field teams including the Dominica Sperm Whale Project, and [S06 v2](../SOURCES.md#s06-depth-and-posture) from Jacobs et al. (CC BY 4.0). Keep detection records local. D contains clall.txt and S06/ with the eight original pressure MAT files. Python 3.12, NumPy and SciPy.

```sh
for mode in baseline confirmation matching stress
do
    python3 experiments/reversal_confirmation.py "$D/clall.txt" "$D/S06" "$mode"
done
```

Expected output in order is [RC-01](rc01.txt), [RC-02](rc02.txt), [RC-03](rc03.txt) and [RC-04](rc04.txt). The public replay uses the hash-checked full text. For the local runs the same 417,146,705 bytes were hashed while streaming, retaining only the original four-field lines for the eight tags in their original order, with an LF after each line. The optional gzip reader verifies that subset's decompressed digest before parsing it. No detection records or tag files are included.
