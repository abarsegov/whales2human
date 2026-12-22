# What if the sender has not started yet?

22 December 2026 UTC · @abarsegov with Codex ·
[plan](follower-control-plan.md) · [scorer](follower_control.py) · 22d94843.
In [the first-mark analysis](follower-at-onset.md), F is the previous
follower of sender A. At a new A onset, F and a turn-order rule
tied. To see whether F might have called anyway, I looked for another
moment in the same bout at exactly the same interval after the same
most recent role. There had to be no new start through that moment,
and a hypothetical A there had to have the same F, ordered candidate
pair and order prediction. Later starts, including A, were allowed.

**The matched preference for F fell short.** The other seven dates
had only four matched pairs. All dates had been studied before.
These are local roles on one recorder with no verified individual
identity or causal response. A control is a moment with no marked
onset then. It need not be quiet.

## Within four seconds

Count each candidate's presence between 0.1 and 4 seconds. The
alternative is the other candidate. Count both even if a third
role comes first. A score of +1 means F alone appeared, −1 means
only the alternative appeared, zero means both or neither.

| Development | F alone | Alternative alone | Both | Neither | Net |
| --- | ---: | ---: | ---: | ---: | ---: |
| A starts | 46 | 8 | 40 | 20 | +38 |
| Comparison | 42 | 12 | 37 | 23 | +30 |

F appeared in 86 versus 79 windows, the alternative in 48 versus
49. The net change was **+8/114 = +.070**, below the planned +.10.
Two paired differences were −2, 23 were −1, 59 were zero, 25
were +1 and five were +2. Equal date weighting gave +.141.
The smallest change omitting one date was +.063. A later mark at
least four seconds after issue was present for 106 real and 112
comparison times. This is not guaranteed continuous coverage.

| Date | Issued | With a match | Options | Matched once | Sum of changes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 9 | 2 | 2 | 2 | +1 |
| 2015-03-02 | 204 | 110 | 296 | 96 | +6 |
| 2015-03-19 | 20 | 7 | 9 | 7 | +1 |
| 2015-03-26 | 7 | 5 | 9 | 4 | 0 |
| 2015-03-31 | 13 | 5 | 7 | 5 | 0 |

Two further development dates had no decisions. With earlier
comparison clocks only, 73 pairs gave +.178. Reverse assignment
gave +.116 on 112. Reuse gave +.101 on 129. Disallowing any
shared mark in the lookback or outcome windows left **−.043 on
23 pairs**, with no increase in F itself. The 300 ms lower limit
gave +.088 across all 114. In replay, four of 15 forecasts could be matched, two on
April 1, 2015, one on April 10, 2015 and one on April 12, 2016.
Two differences were zero and two +1. No adequate replication.

## Why the immediate next mark looks different

Counting only the next onset from 0.1 to 4 s gave **64 F versus 18
alternative** after A and **29 versus 14** at comparison times.
Thus the difference of signed counts was 31, versus 8 when allowing
both candidates time to appear. I then fixed a [diagnostic plan](follower-latency-plan.md)
with [scorer](follower_latency.py) at 0336423e.

The sender A was itself next in 12 actual windows versus 59 controls,
including nine of those controls within 100 ms. A appeared somewhere
in 74 control windows. Ignoring further A starts alone reduced the
immediate contrast from 31 to 17. A contributed just over half of
the 23-unit discrepancy averaged over all 24 ways of changing the
four scoring rules. Allowing both candidates to count contributed
as much. These are changes in the accounting of marks.

| Relaxation | Reduction alone | Reduction if last | Mean across orders |
| --- | ---: | ---: | ---: |
| Ignore later A | 14 | 9 | 12.083 |
| Ignore outsiders | −2 | −1 | −1.083 |
| Skip starts under 100 ms | −1 | 0 | −.083 |
| Give both candidates credit | 12 | 11 | 12.083 |

The four means sum to 23 before rounding. In the four replay pairs
the contrast changed from one to two, entirely through skipping A.

## Was F actually earlier?

**F did not appear sooner on the capped clock.** Measure time to the first eligible mark
of each role, assigning 4 s when none was seen. Positive values
below mean earlier after A. For F, time was **70.5 ms later**.
The alternative was 181.0 ms later. The relative 110.5 ms advantage
missed the planned 200 ms, and the sign reversed with disjoint rows.

| Comparison | Pairs | F, ms | Alternative, ms | F minus alternative, ms |
| --- | ---: | ---: | ---: | ---: |
| Main | 114 | −70.5 | −181.0 | +110.5 |
| Marks from 300 ms | 114 | −69.8 | −214.1 | +144.3 |
| Later mark beyond both windows | 104 | −113.4 | −171.9 | +58.5 |
| Comparison time earlier | 73 | −99.8 | −337.6 | +237.9 |
| Reverse assignment | 112 | −73.7 | −237.4 | +163.7 |
| Reuse comparisons | 129 | −62.1 | −205.6 | +143.5 |
| Disjoint | 23 | −299.5 | −71.3 | −228.2 |
| Replay | 4 | −104.3 | −241.7 | +137.4 |

There were 108 nonzero time contrasts in development. Equal date
weighting gave +217.6 ms relative, with +750.9 ms on a two-pair
date. Minimum pooled change omitting one date was +99.1 ms.
Signed count differences at 0.5, 1, 2 and 4 s were +2, +2, −3
and +8. Integrating the complete step curves recovered the timing
difference. A capped time combines occurrence and timing. It cannot
measure a physical response delay. Earlier motion, role uncertainty,
dependence within bouts and later A marks in comparison windows
limit interpretation.

## Reproduction

Use [the first-mark replay inputs](follower-at-onset.md#scope-and-replay),
one recorder per date, on previously examined S19A views. Prefixes
were rechecked after later marks were removed and unobserved gaps
changed. Matching uses only information through each issue time,
but selecting comparable clocks elsewhere in a bout is retrospective.

```sh
python -IB "$P/follower_control.py" "$Q" "$D"
python -IB "$P/follower_latency.py" "$Q" "$D"
```

Credit @rtalyutin for #1086, Assayag, Gero, Paradise and Diamant
for S19A and the Dominica Sperm Whale Project for the field data.
Only derived aggregates are reported.
