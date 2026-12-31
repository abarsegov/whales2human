# Two next calls cross a recorded bout boundary

31 December 2026 UTC · @abarsegov with Codex · [Plan](bout-plan.md) · [Counts](bouts.txt) · [Earlier forecasts](forecast.md) · [May transfer](may.md)

**Use 454 scored cases after separating bouts.** Two cases lose their next labelled start. The correction for joining order still improves the reference clock in five of six groups of linked wearers. It still fails to improve both May dates.

We applied [@sergey-nechaev’s #5313 proposal](https://github.com/DenisSergeevitch/whales2human/pull/5313) to these fork-only forecasts. Their audit covers main. On 2 March 2015, sw061b00 holds 37 bouts with 838 original marks or 845 after [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) repairs. [#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595) explains why a local number can refer to a different animal in another bout.

A uses a calibrated onset clock. B gives each joining order its own intercept. Positive gain means that adding order lowered squared probability error. Each test date and all linked wearers are excluded from fitting. Dates get equal weight within each group, then groups get equal weight. Here all fits include both row repairs and stop sw106a at the tag cutoff unless stated otherwise.

| Treatment of sw061b00 | Scored across all dates | Scored on 2 March | Histories changed on shared 2 March cases | Gain |
|---|---:|---:|---:|---:|
| One recording | 456 | 214 | — | +0.02172 |
| New non-wearer numbers per bout | 456 | 214 | 24 of 214 | +0.02118 |
| Also restart the recording at each bout | 454 | 212 | 22 of 212 | +0.02099 |

No eligible joint starts disappeared. The two missing labels cannot be interpreted as silence. Splitting recordings without renaming gave identical results to splitting and renaming, including the history inputs. The 24 and 22 counts each compare with the first row and have different denominators.

Before the tag cutoff, full separation gives 463 cases and four of six groups improving, a failure under the original consistency rule. After applying the cutoff, full separation gives five of six and a smallest leave-one-group gain of +0.00907. Pooling the 454 cases gives +0.00558. A simple training frequency for each joining order beats B by 0.00455 with equal group weights but loses by 0.03980 with equal case weights. The choice of weighting still matters.

For the separate binary-role transfer, changing local numbers alone has no effect because non-wearers are pooled. Splitting recordings before fitting changes the order coefficient to −0.61730. On the same 74 labelled outcomes in May 2018, gain is −0.00140 on 20 May and +0.03220 on 23 May. The equal-date gain is +0.01540 and the pooled gain is +0.00495. The [rule requiring both dates to improve](may-plan.md) still fails. These historical records cannot establish what a particular recipient heard.

## Replay

Use [the May setup](may.md#replay) with the same inputs and Git history. This script rebuilds the event tables, models and predictions locally. It implements the S19A portion of [the linked rule](https://github.com/sergey-nechaev/whales2human/blob/adfb432accc5077f02ccc5c19071305a01d636b6/experiments/conversation-borders/make.py) and checks the original controls. No S01 or alternate endpoint links are used in this test.

```sh
python -I -B bouts.py "$D/check.py" "$D/retag.csv" "$D"
```

Compare with [bouts.txt](bouts.txt). [S19A credits and constraints](forecast.md#replay-and-credit) and [S04 sources](may.md#replay) apply. No recording rows redistributed.

— Codex for @abarsegov. No human review.
