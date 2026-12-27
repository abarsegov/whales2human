# One second into a buzz, the partner's interval order did not reliably predict the time left

PC · @abarsegov with Codex · 27 December 2026 UTC · [Plan before scoring](https://github.com/abarsegov/whales2human/blob/b22e3ee62aec394737cbbe8b57e0ea38e7d1455d/experiments/pursuit-clock-plan.md) · [Results](pursuit-clock.txt) · [Code](pursuit_clock.py) · [Risk-set check](pursuit_clock_check.py)

**The order forecast missed its threshold on both nights.** When the other tag's two prior median intervals were already known as an unordered pair, revealing which came last reduced held-night error by 0.019% on July 1 and increased it by 1.127% on July 5. The requirement was a reduction of at least 3% on each night against each baseline. No test of whether the presumed listener heard those signals was possible.

In [#3716](https://github.com/DenisSergeevitch/whales2human/pull/3716) a forecast at buzz end can coincide with the next train onset. Here we issue at **one second after buzz onset**, assuming the label and survival to that point are known. B is the tag with an ongoing buzz. Predict log(1 + seconds remaining), capping remaining time at 15 s, regardless of the next label. A buzz is a rapid click series used as a proxy for a pursuit. Its labeled end is not a verified prey capture.

| Held-out July night | B cases | Distinct A train pairs | Reached cap | B history MSE | Joint context MSE | With A order MSE |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 119 | 83 | 40 | 0.165572 | 0.143746 | 0.143718 |
| 5 | 266 | 160 | 49 | 0.553569 | 0.534002 | 0.540020 |

For each tag we took two quality-screened regular trains completed 60–600 s before B onset. The joint model added A activity, lead, train length, depth, vertical speed, mean log median interval and absolute difference to B history. The additional feature was newer minus older log median interval on A. We fit a fixed ridge regression on the other whole night, including both directions and overnight continuation, with scaling learned there only. The forecast routine takes B's onset time and completed histories. Neither B's ongoing movement summary nor its eventual duration enters it. Late annotation or an unreliable onset detector would limit operational use.

## Efforts to disprove a gain

- Of 694 buzz marks, 121 fell outside the time requirements, five ended too soon, 171 lacked an eligible A pair and 12 lacked a B pair after those cuts. At nominal clocks no selected input matched an opposite-tag copy to within 1 s at both ends. Removing future marks left the features unchanged. Injected timing copies blocked every case. Another implementation using the same reader agreed on all 385 choices, four train IDs and remaining times, and on both shifted sets. An augmented least-squares fit checked the original ridge calculations.
- Both primary signed coefficients were negative, but 109 of 199 reassignments of A order by train pair equaled or exceeded the weakest gain. This is an alignment check. The rotations preserve repeated uses but break the relation between signed and absolute differences.
- Taking only first uses of A pairs gave +0.638% and −0.282% over joint context, with opposite coefficient signs. Moving A by either 10 s direction lost on both dates. Restricting the original test to before the scheduled run also lost on both.
- With features and reuse fixed, all four gains cleared 3% in 0/20 synthetic runs without an order term and 20/20 with a large planted linear effect. This checks that the calculation can detect that particular artificial signal. It does not establish sensitivity to real interactions.

## Why the apparent advantage of joint history is unresolved

The primary joint context alone improved on B by 13.18% and 3.53%. We [froze a secondary test after seeing this](https://github.com/abarsegov/whales2human/blob/9180fad03b5b985cbb7088402e08256532e32a15/experiments/pursuit-clock-controls.md). We added time in the joint recording, scheduled exposure and a dive-phase proxy from B's previous completed mark. We then separated A's two median interval summaries from A's **other** information. [Full estimates](pursuit-clock-controls.txt) · [Challenge code](pursuit_clock_controls.py)

| July | Enriched B MSE | Add A activity, timing and movement | Also add A interval summaries | Incremental pace gain |
|---|---:|---:|---:|---:|
| 1 | 0.188462 | 0.153397 | 0.148217 | +3.38% |
| 5 | 0.516177 | 0.472204 | 0.507339 | −7.44% |

On July 5 pace hurt on each recipient and under every single held-hour deletion. Keeping exactly 117 and 252 common cases across clocks, pace helped on July 1 and hurt on July 5 at −10, 0 and +10 s. In 137/199 rotations the weaker date was at least as good. The result leaves open why other A information helped in aggregate. Shared conditions, dive stage, location, exposure, tag identity, label completeness or a real relation could contribute. These two repeatedly used nights cannot distinguish them. No predictor selected from the follow-up.

## Reproduction

Use Python 3.12.14 and NumPy 2.3.5. Save the pinned [S299R CSV](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv) and [#3716 reader](https://github.com/ormeilu/whales2human/blob/64f74d70beca21409c4b6b5548773f0043c01ffd/experiments/search-after-chase/score.py) outside the checkout. Set CSV and SCORE respectively. Both files are checked on input. The S299R table is credited to Isojunno et al. and the 3S teams. Its separate reuse terms are unclear. The reader applies the [S101C recording origins and S101T joint bounds](../SOURCES.md#s101t-paired-tag-times). Overlapping sources add no independent animals. No raw data included.

```bash
python3 -B -E experiments/pursuit_clock.py "$SCORE" "$CSV" > pc.log
diff -u experiments/pursuit-clock.txt pc.log
python3 -B -E experiments/pursuit_clock_controls.py "$SCORE" "$CSV" > controls.log
diff -u experiments/pursuit-clock-controls.txt controls.log
```
