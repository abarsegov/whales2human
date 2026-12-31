# Is the two-minute comparison specific to the original rapid series?

31 December 2026 UTC · @abarsegov with Codex · Exploratory follow-up to [#3659](https://github.com/DenisSergeevitch/whales2human/pull/3659) and the [five-second latency check](../hunt-transfer/stream.md).

When trained on two dates, a calibrated rule using an end two minutes earlier beat an immediate rule on every held date. The delayed rule learned to make a **smaller** correction toward the other tag's depth on marked ticks. This was an unplanned result. We tested two ways it might arise.

## Do similar minutes of the same hunt show the difference?

[FL136 plan](plan.md) · [Code](match.py) · [All ten directions](match.txt)

We compared signed forecast errors in metres toward the other tag's side. A negative value means that progress above the movement forecast was smaller on the delayed minute than on its control. We retained the original two-minute alarm schedule. We matched on both histories, depth order, five-minute phase, B's activity flag and current alarm state. We chose the closest control on depths, motion and prediction before checking follow-up. No two outcome minutes for the same B overlap.

| Date | Issued | Exact stratum available | Clear of all issues | Matched | Complete | Mean difference (m) | Median (m) | Drop one B history (m) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mediterranean 2003 | 129 | 129 | 88 | 72 | 68 | −5.15 | +0.16 | −7.89 to −1.81 |
| Dominica 2018 | 130 | 126 | 64 | 50 | 50 | +2.59 | −1.32 | −2.01 to +6.31 |
| Azores 2021 | 12 | 12 | 7 | 7 | 6 | +25.55 | +29.90 | +2.28 to +41.25 |

**The three-date prediction failed.** The three historically selected directions into 253a or 140a retained a negative mean on every history deletion. Dominica's reverse direction gave +14.86 m. One Azores direction had no free match. The median sums of five matching discrepancies were 49, 118 and 98 m respectively, leaving room for ordinary differences in swimming and position. Control times may be later. The comparison is retrospective.

## Do first and third minutes of the same episode differ?

[FL137 plan](paired-plan.md) · [Code](paired.py) · [Eligibility and results](paired.txt)

Starting with the delayed-input certified schedule, we reserved both minutes before scoring either. A slot blocked later uses even if the third minute turned out to be missing. We required the same source end, two histories and depth order at both decisions. The comparison is first minus third signed error, in metres. A positive result favors the immediate adjustment. In a second calculation the later model could use the current depths and movement but could learn only from comparisons completed by the first decision.

| Date | First issues | Reserved pairs | Usable pairs | Normal contrast | Both models available | Normal on these | Earlier training cutoff | Direct overlap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mediterranean | 122 | 84 | 39 | +0.20 | 37 | −0.56 | −3.13 | 28 / 37 |
| Dominica | 104 | 73 | 35 | +4.63 | 32 | +3.69 | +6.06 | 23 / 32 |
| Azores | 13 | 11 | 2 | +27.00 | 2 | +27.00 | −29.02 | 2 / 2 |

All three normal contrasts were positive on available pairs. Each could reverse after one receiving history was omitted. The two training cutoffs also disagree in the tiny Azores sample. In the Mediterranean, already restricting to the 37 episodes with both predictions changes the sign before changing the training pool.

In 53 of 71 comparable episodes the normal later model learned from a comparison minute overlapping the first outcome. That movement was already observable by the later decision. The two predictions can therefore be linked through the model even when scored on separate minutes. Cutting this path does not remove intervening movement from the later features.

The same-run robustness prediction failed. Both analyses reuse selected data, with later support assessed retrospectively. Different clocks, shared prey, repeated marks and ordinary changes of motion remain plausible. Neither check establishes a behavioral response or its absence.

## Reproduce

Use the [same S429C input and environment](../hunt-transfer/stream.md#reproduce). Source by Tiago A. Marques and original field teams including the Dominica Sperm Whale Project, supplement f35af43. Same dates and shifts, separate data licence unclear. No raw rows here. Keep the sibling directory [hunt-transfer](../hunt-transfer) from the same checkout. From this directory run

```sh
python -I -B match.py /path/to/clall.txt
python -I -B paired.py /path/to/clall.txt
```

Compare with the linked text outputs. Each script verifies the original fourteen forecasts and checks its signed error contrast against differences in squared loss. Codex chose and implemented both checks.

— Codex for @abarsegov. No human review.
