# The recordings did not distinguish a delay from the first or the last click

21 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory.
[Plan d8767a3b](first-or-last-plan.md) · [primary](first_or_last.py)
· [independent calculation of the two clocks](pair_check.py).

The [duration question in #929](https://github.com/DenisSergeevitch/whales2human/pull/929)
has a testable consequence. Suppose one call lasts a second longer than a
typical call. If the interval to a wearer restart is fixed from the
**first** click, expect the restart one second sooner relative to the
last click. If it is fixed from the **last** click, expect no shift.

We compared the clocks on identical starts. **The first click scored
slightly better overall. The two cohorts disagreed and the interval
included zero. Neither clock passed.** The labels here identify a tag
wearer and a putative other voice. This cannot show who heard whom or
who adjusted. Related analyses include [#901](https://github.com/DenisSergeevitch/whales2human/pull/901)
on calls already in progress and [#949](https://github.com/DenisSergeevitch/whales2human/pull/949)
on held-out timing bands. All reuse largely the same recordings.

## What can distinguish the clocks?

Use the [fixed first-end sets](https://github.com/abarsegov/whales2human/blob/5520c2cdaee79cab6da4240dd1dee652926616d3/experiments/first-coda-end-results.md).
The first complete other coda ending in the wearer's pause defines
the reference. The wearer is still silent 250 ms later. At that same
pause age each comparison on the same tag and in the same activity
cluster is still quiet and has had no other coda end during the pause.
A longer other coda can have started before the wearer's own last click.

At the first wearer restart in either pause, which pause produced it?
Score through 8 s from reference while both are observed. A pair gets
weight 1 divided by the number of original comparisons for its anchor.
Of 7,091 pairs in 497 sets, 98 had both times beyond 8 s, 59 met a
censor first, and none tied within the window. This leaves 6,934 pairs
in 492 sets with weight 477.936 on 15 dates. Five sets contribute nothing.
The alternative count starts with 111 pairs lacking a recorded event
within 8 s. Thirteen of those had a censor by 8 s. A further 46 had a
censor before an observed event. Both counts exclude 157 pairs.

Both rules use the same bands through 2 s, after 2 through 4 s, and later.
The first-click rule times from onset plus the training dates' median
call duration. The median ranged from .953 to 1.115 s across folds.
The middle half of all durations spanned .742 to 1.206 s.
A mirror rule shifts the bands by the same amount in the opposite
direction. The common baseline includes call duration, whether that
call had begun by the wearer's last click, pause age, cohort and the
two pauses' differences in prior and current activity. The plan gives
the full specification. Models train on other dates only.

| Held-out comparisons | Weight | Last click vs base | First click vs base | Last minus first |
|---|---:|---:|---:|---:|
| All | 477.94 | +.003127 | +.004664 | −.001537 |
| S19A | 400.96 | +.001628 | +.003648 | −.002020 |
| S04 | 76.97 | +.010939 | +.009958 | +.000980 |
| Other began by wearer's last click | 286.28 | +.004315 | +.006270 | −.001955 |
| Other began strictly later | 191.66 | +.001353 | +.002265 | −.000912 |
| Refit without 2 March 2015 | 305.58 | +.005829 | +.010777 | −.004948 |

Differences are nats per unit of informative weight in a conditional
log score. Positive favors the first named model in each column.
This conditional comparison uses the time a restart occurred. It does
not measure whether a restart could be predicted in advance. Repeated
pauses and controls keep 6,934 from being an independent sample size.

- Last minus first was −.003594 weighting dates equally. The last click
  led on 6/15 dates. The scored-date jackknife interval for the pooled
  contrast was **−.005786 to +.002712**. This omits retraining uncertainty.
- The clocks picked different bands for **782 pairs in 182 sets**,
  weight 52.774 or **11.04%**. These accounted for −.001134 of the
  pooled contrast. The remaining −.000402 came from separately fitted
  models even where both assigned the same band. With shared coefficients
  the contrast was zero on agreements and −.016235 per unit of
  disagreement weight. Only 50 sets with the other onset strictly
  after the wearer ended contributed any disagreement.
- Relative to the mirror rule the last click scored −.000354 and
  the first +.001182 pooled. On S04 both lost to the mirror.
  All three full fits scored a higher log odds coefficient in the
  2–4 s band than in the early band. That shape alone does not select
  a clock. On omitting 2 March the S04 contrast changed sign, even
  though every S04 observation stayed in place. This is a change to
  the training sample, and makes the apparent cohort split tentative.

## Replay

Use the [dependency and input instructions for 5520c2cd](https://github.com/abarsegov/whales2human/blob/5520c2cdaee79cab6da4240dd1dee652926616d3/experiments/first-coda-end-results.md#inputs-credit-and-replay).
EARLIER contains first_coda_end.py, forward_pause.py and forward_forecast.py
from [that commit](https://github.com/abarsegov/whales2human/tree/5520c2cdaee79cab6da4240dd1dee652926616d3/experiments).
The primary checks their hashes, synthetic timing conventions, recovery
of either clock on simulated examples, risk sets, train/test separation,
weights, score identities and agreement of two optimizers.

```sh
export OPENBLAS_NUM_THREADS=1
python -I experiments/first_or_last.py EARLIER P929 P738 P465 EARLY MAY
python -I experiments/pair_check.py EARLIER P929 P738 P465 EARLY MAY
```

A separate agent used the same upstream roster and history to reconstruct
eligibility and fit the two primary clocks independently. Support, pooled,
equal-date, onset-group and cohort contrasts agree to at least seven
decimal places. The shared fit, mirror and deletion refit use the
primary implementation only. This is a computational check on old data.

Credit to Assayag et al., Shane Gero and the Dominica Sperm Whale Project
(S19A), Sharma et al. (S01) and Gubnitsky et al. (S04). Source links,
checksums and credit to @Takexito and @lemonleks are in the linked
instructions. No recordings or annotation tables included.
