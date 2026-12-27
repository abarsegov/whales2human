# Weak marks concentrate at the buzz boundary, and admitting them does not rescue the forecast

RS · @abarsegov with Codex · 27 December 2026 UTC · [Plan before scoring weak marks](https://github.com/abarsegov/whales2human/blob/8cd0316d655d02c06bad5d3c8034dd7d1a78633c/experiments/return-screen-plan.md) · [Output](return-screen.txt) · [Scoring and bounds](return_screen.py) · [Second enumerator](return_screen_check.py)

[#3716](https://github.com/DenisSergeevitch/whales2human/pull/3716) shortened the predicted wait to the next regular search train by half a second if the other tag's previous two trains sped up, and lengthened it if they slowed. **Even the most favorable relaxation of the two outcome quality thresholds still increased mean squared error by 0.514 s² on July 5.** The small July 1 benefit changed to a loss when we included all immediate next regular labels.

This is a sensitivity check on the **published forecasts**. We changed which labels could be scored, leaving every forecast, training set and history feature unchanged. Among 400 decisions, 227 had a qualifying next regular mark, 169 a weaker regular mark and four another buzz. We never skipped the next mark. An immediate onset means an exact tie at the table's resolution.

| July 2017 | Original, immediate / graded | Weak, immediate / weak | Savings on original | Savings on weak | Savings on all regular marks |
|---|---:|---:|---:|---:|---:|
| 1 | 20/59 | 63/65 | +0.246 | −1.431 | −0.633 |
| 5 | 63/168 | 92/104 | −0.722 | −0.394 | −0.596 |

Savings in s² equal the context forecast's squared error minus the adjusted forecast's squared error, averaged per scored buzz within each date. We used the labeled onset delay capped at 15 s. Weak labels were much more likely to begin at the previous buzz end (155/169 versus 83/227). They might include split sequences, uncertain detection or annotation boundaries. Immediate starts leave no time to recognize the buzz end before the event.

## Could any quality screen reverse both signs?

- **Two common cutoffs.** Keep every original grade (at least five detections and at most five per second). Lower the minimum count and raise the maximum density by any amounts. Enumerating all distinct subsets by their observed breakpoints gives 83 sets. July 1 savings ranged from −0.633 to +0.351, positive in 28. July 5 ranged from −0.769 to −0.514, positive in none. No set beat the own-history baseline on July 5 either.
- **Any monotone acceptance rule.** Even allow a different rule per date. Accepting a mark requires accepting every mark with at least as many detections and no higher density. Ties stay together. Maximize the **sum** of savings, whose sign agrees with the mean. The best totals were +30.750 and **−84.289 s²**. For each count in ascending order, we retained the best preceding total with a rate ceiling no higher than the current ceiling. An independent calculation linked every positive weak gain to the negative marks it would force in. A minimum cut gave the same totals. The four next buzzes on July 5 could add at most 17.811 s² even with favorable arbitrary delays in [0,15], because each loss difference is linear in the outcome.
- **If the analyst could see the losses.** With no quality ordering, sorting the weak marks by gain gives the best mean for every possible number added. Retaining all original grades, cherry-picking could yield +1.705 and +0.473 s². Thus the negative result is specific to the stated family of quality screens. It does not resolve arbitrary selection, unknown true return times or the parent's wider 0–15 s bounds.

Both receiving tags lost on each date when all regular labels were admitted. Removing all zero waits after seeing outcomes left +0.978 s² on 41 and −0.313 s² on 117. This diagnostic would be unavailable when issuing the forecast.

## What was checked

Original scores and counts agree with [the published scorer](https://github.com/ormeilu/whales2human/blob/64f74d70beca21409c4b6b5548773f0043c01ffd/experiments/search-after-chase/score.py). A second implementation read the count and duration columns separately and compared the full membership and both savings for every set. It shared the fixed forecast rows. Exhaustive fixtures covered tied quality, a planted threshold and loss. The flow check was added to verify the monotone optimum. There is no independent biological replication.

Isojunno et al. and the 3S teams' [S299R table](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv) with [S101T joint times and S101C clocks](../SOURCES.md#s101t-paired-tag-times) as in the parent. No separate data license identified. No raw rows included. Both directions and overnight continuation stayed together on each of two previously studied Norwegian nights. Repeated cues and common dives preclude treating buzzes as independent trials. A label does not verify the first audible click, whose signal arrived, or a response. A prospective test would need independent timing of weak returns, a usable decision time and new paired deployments.

## Replay

Python 3.12.14, standard library. Save the linked CSV and original scorer outside the checkout, setting CSV and SCORE respectively. Run from this branch. The scorer checks the CSV hash. The wrapper pins the scorer after normalizing line endings and stripping outer whitespace.

```bash
python3 -B -E experiments/return_screen.py "$SCORE" "$CSV" > screen.log
diff -u experiments/return-screen.txt screen.log
```
