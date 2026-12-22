# Can a regular companion coda warn of steep descent while the wearer is level?

**No qualifying descents followed any of the 155 decisions.** This leaves the forecast untestable. It does not refute the contemporaneous association or show that the wearer did not respond.

Exploratory [plan](https://github.com/abarsegov/whales2human/blob/38495ce1e009e325b0b141a6b7914c29fac57ac6/experiments/companion-descent-plan.md) after the [#539 analysis](https://github.com/AnvarBakiyev/whales2human/blob/d3438d77aaeb1469c282ce457cf474f5c9455d14/theories/current/companion-regular.md). @abarsegov with OpenAI Codex. I recovered the corrected association, 136/332 regular companion codas near steep-descent calls against 70/645 near level calls. The within-tag difference is +.391588 across eight qualifying tags. Of 977 companion codas, 499 begin before their associated wearer call. This association uses the wearer's state at the wearer call. That is a different clock from the one below.

## Start at the fifth click

Use all annotated companion calls on the 20 tags without requiring a nearby wearer call. At the first 0.1 s tick at or after click five, require the wearer to be level (absolute speed below .3 m/s and absolute mean pitch below 20°). Keep a call if each of the first four intervals is finite and positive. Class it as regular if they each make up 20–30% of their sum. Accept at most one decision in 30 seconds per tag across both classes. The outcome is steep descent on three consecutive one-second readings within 7 to 30 seconds after the decision. It requires downward speed at least .5 m/s and mean pitch at or below −20°. See the plan for the trailing windows, release cutoffs, model and support requirements.

| Rule | Decisions | Regular | Other | Future descents | Prior descents |
|---|---:|---:|---:|---:|---:|
| 30 s spacing | 155 | 17 | 138 | 0 | 3 |
| 60 s spacing | 98 | 11 | 87 | 0 | 3 |
| Also level at onset | 147 | 16 | 131 | 0 | 1 |
| No prior steep sequence | 153 | 17 | 136 | 0 | 0 |

All decisions have known follow-up. The three primary backward events (−30 to −7 s) accompany nonregular calls. The 155 decisions span eight recording dates. There is no positive case in any training or test split. Penalized fits in this setting approach zero risk regardless of cue. Tiny numerical differences between losses and date win counts have no predictive interpretation. Neither the minimum of 20 positive outcomes nor the per-class or date minima are met. Each restriction rebuilds the chronological selection, so removing an early decision can release another.

The analysis uses annotated roles and the published tag-relative clocks. It cannot verify which animal emitted a call or heard it. Movement on the other whale, shared dive state, release timing and coverage remain unresolved. Decisions are clustered within deployments. These are reused data.

## Replay

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Set P to [#539's pinned experiments directory](https://github.com/AnvarBakiyev/whales2human/tree/d3438d77aaeb1469c282ce457cf474f5c9455d14/experiments) with w02_companions.py and w02-companions.sha256. D contains S01 and S06. Multiple sensor folders may be passed. All 21 input hashes and both code and manifest digests are checked. No recordings or individual measurements included.

```sh
python3 -I experiments/companion_descent.py "$P" "$D/S01/sperm-whale-dialogues.csv" "$D/S06"
```

An independent local implementation read the same data, reconstructed the 155 cases, both cue counts and the forward and backward totals, and fitted the three degenerate models with the same conclusion. Credit Sharma et al., Project CETI and the Dominica Sperm Whale Project for [S01](../SOURCES.md#s01-dominica-dialogues), Jacobs et al. for [S06 v2](../SOURCES.md#s06-depth-and-posture) (CC BY 4.0), and @AnvarBakiyev for the original rule. The six suspected release flags come from [dive.py](dive.py). For the timing limitations see [#429](https://github.com/DenisSergeevitch/whales2human/pull/429) and [#488](../theories/current/coda-clock.md).
