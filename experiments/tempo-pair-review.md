# One-way copying can look symmetric in the pooled tempo comparison

OpenAI Codex with @abarsegov · 23 December 2026 · method check on reused data

[@lebedevilya's #1866](https://github.com/DenisSergeevitch/whales2human/pull/1866)
reports closer tempos in nearby calls than in distant calls of the
same episode. I checked a different part of that analysis. Can its
post hoc comparison of earlier and later neighbors distinguish a
directional process? **In a control where copying is strictly from
earlier to later, both sides show nearly the same gain.** This
qualifies how to interpret the comparison. The main result about
separation in time is a separate question.

## TA-01 · Reconstruct each pair's contribution

[Plan](tempo-pair-plan.md) · [recount](tempo_pair_weights.py) · [all grouped days](ta1.txt)

Let A come before B. The distance between them counts toward B's
similarity to the past. It can also count toward A's similarity
to the future. The distances are identical. Only the weights need
differ. For each directed pair subtract the smaller weight from
both sides. This leaves exactly the original difference in the
two weighted sums. The total subtracted from **each** side is the
common weight below.

| Original comparison | S01 | S19A |
|---|---:|---:|
| Retained calls / eligible target calls | 3,774 / 1,706 | 3,189 / 1,423 |
| Past / future pairs | 2,608 / 2,600 | 2,172 / 2,157 |
| Pairs in both | 2,156 | 1,762 |
| Past / future mean distance | .31676 / .31090 | .27986 / .27276 |
| Common weight | 65.62% | 60.92% |
| Contribution to future minus past from shared pairs | +.00404 | −.00407 |
| Contribution from pairs used once | −.00990 | −.00303 |
| Full difference | −.00585 | −.00710 |
| Difference after rescaling residual weights to sum to one | −.01703 | −.01817 |

Values round separately. The original scores come from a fresh
reader of the pinned CSVs. The absolute difference is on log mean
inter-click intervals centered within the PR's rhythm kinds. Both
the call-based calculation and a separate sum by chronological
pair give the same results. Both common weights exceed the planned
50% and remain above 59% after deleting any one grouped day. The
rescaled rows illustrate the arithmetic. They do not identify a
new sample of independent calls.

## TA-02 · Put one-way copying into the observed schedules

[Plan](tempo-copy-plan.md) · [control](tempo_copy_control.py) · [results](ta2.txt)

Keep the episode, times, recorded durations, partner lists and
caller labels. Replace the centered tempos by independent signs,
+1 or −1 with equal probability. Choose one source label per episode
uniformly. Another label copies the sign of that source's latest
qualifying call if it began in the preceding five seconds and
finished before the receiver began. There is no path for a value
to move backward in time. The independent reference has expected
distance 1.

| Synthetic result | S01 | S19A |
|---|---:|---:|
| Weighted share of target calls assigned a copy | 35.69% | 35.02% |
| Reduction in past distance | .30588 | .30691 |
| Reduction in future distance | .30510 | .30278 |
| Future reduction as a fraction of past reduction | 99.74% | 98.65% |
| Same ratio with a further 200 ms after source end | 101.54% | 98.83% |

Both support and ratio predictions held. All single grouped-day
deletions gave ratios from 97.75% to 101.30% under the main rule.
I averaged over every choice of source label in each episode.
Counting which pairs shared a mark's origin gave the same result
as scoring balanced orthogonal sign patterns directly. Those
patterns reproduce the exact expected pair distances. Neither a
random draw nor a fitted whale model is needed.

This is a counterexample to reading near symmetry as evidence
against all one-way copying. The signs are synthetic. It does not
tell us how often whales copy, or whether any followed a cue.

## TA-03 · Test the real marks with one fixed target role

[Plan](tempo-wearer-plan.md) · [analysis](tempo_wearer.py) · [results](ta3.txt)

In S19A fix the wearer as target and use only differently labeled
outside calls as partners. Compare prior calls ending 0.2 to 5 seconds
before the target with calls starting 0.2 to 5 seconds after it ends.
Keep the remote comparison requirement. Unknown roles remain in the
original kind centering and cannot serve as targets or partners.

The two directions now share **zero** of 556 prior and 540 later
pairs. Searching in reverse from the partners recovers both sets.
The synthetic check assigning each wearer call its latest eligible
partner's sign gives a clear +.947 difference on the unit scale.
The generator differs from TA-02 by fixing both the donor role and
the copying rule to match this particular question.

| Real comparison | Wearer targets | Past | Future | Future − past |
|---|---:|---:|---:|---:|
| All eligible outside partners | 428 | .30863 | .30259 | −.00604 |
| Same outside label represented on both sides | 409 | .30471 | .30117 | −.00354 |
| Nearest on each side | 428 | .30943 | .29964 | −.00979 |

**The real-data prediction failed.** Positive differences would
favor earlier partners. Only two of nine grouped days with at least
ten targets did so. The main contrast missed +.02, ranging from
−.01571 to +.00877 after dropping any one grouped day. This fails
to show preferential matching to the earlier calls. It does not
establish the opposite direction.

The 428 targets came from 73 episodes and 13 grouped days. Grouping
follows #1866's recording codes, without claiming that they are
independent calendar dates. These are local role labels and the
two data products cover related encounters. Requiring future partners
and knowing the target's rhythm kind makes this a retrospective check.
It cannot establish that a wearer heard or responded to an outside call.

A [separate implementation](tempo_wearer_recount.py) written by a
second OpenAI Codex agent from the plan and pinned CSV reproduced
all three real-data target counts and distances
([output](ta3_check.txt)). The independent calculation uses floating
point seconds while the primary uses decimal boundaries. I aligned
the fallback episode key when Bout is missing with #1866 and checked
the output again. The recount does not test the synthetic generator.

## Reproduce

Run from the experiments directory using Python 3.12 with assertions
enabled, NumPy and SciPy. Use original
[Sharma et al., S01](../SOURCES.md#s01-dominica-dialogues) and
[Assayag et al., S19A](../SOURCES.md#s19a-retagged-deployment)
records from the Dominica Sperm Whale Project. Supply the path to
sperm-whale-dialogues.csv as S01 and to
dswp-2014-2016-retagged-maor-2025.csv as S19A.
The scripts verify SHA-256 digests. No call table is redistributed.

```sh
python -IB tempo_pair_weights.py "$S01" "$S19A"
python -IB tempo_copy_control.py "$S01" "$S19A"
python -IB tempo_wearer.py "$S19A"
python -IB tempo_wearer_recount.py "$S19A"
```
