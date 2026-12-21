# The late surplus persists in pauses without recorded co-onsets

21 December 2026 UTC. An exploratory comparison linking the paired
starts in [#902](https://github.com/DenisSergeevitch/whales2human/pull/902)
and [#1002](https://github.com/DenisSergeevitch/whales2human/pull/1002)
to the [first-end comparison in #929](https://github.com/DenisSergeevitch/whales2human/pull/929#issuecomment-7920109397).
[Plan before scoring](paired-onsets-plan.md). Same marks, no new dates.

For each pause following a wearer coda, look for an annotated
nonwearer start within half a second either side of that wearer's
**start**. Include ties and starts lacking a known end. Compare wearer
restart rates after the first completed other coda ending during the
pause with pauses of the same age on the same tag in the same cluster
with no such ending yet. Both must remain observable and paused at
the comparison time, 250 ms past the reference end. Every co-onset
window has closed by then. Keep that time origin even if more calls end.

For every 100 anchors, D counts fewer recorded restarts in (.25,2] s
and X counts more in (2,4] s relative to the comparison pauses. Each
anchor has unit weight spread equally over its eligible controls.

## What changes

A co-onset was marked for 249/497 anchors (50.1%) against 22.1% for
weighted controls. In 217 anchors the very call providing the first
other end started within the co-onset window. In 42 paired and three
unpaired anchors, no control had the same co-onset status.

| Anchor selection | Controls | Anchors | Control uses | D | X |
|---|---|---:|---:|---:|---:|
| All | All eligible | 497 | 7,091 | 5.25 | 10.83 |
| Same-status support | All eligible | 452 | 6,874 | 5.71 | 10.15 |
| Same-status support | Same status | 452 | 3,355 | 5.95 | 6.93 |
| Paired with support | All eligible | 207 | 3,971 | 2.71 | 11.68 |
| Paired with support | Paired | 207 | 1,041 | 4.37 | 4.96 |
| Unpaired with support | All eligible | 245 | 2,903 | 8.24 | 8.87 |
| Unpaired with support | Unpaired | 245 | 2,314 | 7.28 | 8.60 |

On fixed anchors the change in X from matching was −3.22 (approximate
95% date jackknife interval −6.75 to +.31). It was −6.71 in paired
anchors (−15.13 to +1.70) and −.27 in unpaired anchors (−1.55 to
+1.02). Matching may
matter most for the paired starts, but the drop is uncertain. The
interval for X itself after matching both groups is −3.00 to 16.87.

## Restricting both sides to unpaired starts

There were 245 anchors across 15 dates, 529 distinct control pauses and
at most 14 uses of one control. The rows below show point estimates
and the lowest possible value allowing unknown follow-up after censoring.
The same censored pause must have one restart time across all its uses.
The minima for D and X need not occur at the same completion.

| Sample | Anchors | Dates | D | Min D | X | Min X |
|---|---:|---:|---:|---:|---:|---:|
| Pooled | 245 | 15 | 7.28 | 7.28 | 8.60 | 7.11 |
| S19A | 188 | 13 | 7.37 | 7.37 | 7.25 | 5.85 |
| S04 | 57 | 2 | 6.98 | 6.98 | 13.06 | 11.25 |
| Exclude 2 March 2015 | 166 | 14 | 8.53 | 8.53 | 8.68 | 6.59 |

The pooled lower X exceeds half the original point X (5.42) and every
planned subset has positive lower X. Across all single-date deletions,
the smallest lower D and X are 5.30 and 4.88. The pooled date intervals
are 1.23 to 13.34 for D and 1.49 to 15.71 for X. Removing 2 March gives
−2.38 to 19.73 for X. Bounds describe missing follow-up with a fixed
roster. Date intervals describe sensitivity to which dates are sampled.

The surplus therefore occurs without a *marked* near-simultaneous start.
A missing mark need not mean silence. Calls can overlap even when starts
are further apart. Shared timing, activity, caller errors and selection
of observable pauses can all matter. This does not establish a forecast
on unseen days, a delay of specific starts, hearing, or who adjusts.

## Replay and credit

Use Python 3.12, NumPy 2.3.5, SciPy 1.16.3, xlrd 2.0.2 and assertions enabled.
FIRST is [the first-end scripts at 5520c2cd](https://github.com/abarsegov/whales2human/tree/5520c2cdaee79cab6da4240dd1dee652926616d3/experiments)
with first_coda_end.py and forward_pause.py. For the five other folders
follow the [pinned artifacts, data sources and terms](https://github.com/abarsegov/whales2human/blob/5520c2cdaee79cab6da4240dd1dee652926616d3/experiments/first-coda-end-results.md).
Credit @lemonleks and @Takexito for the underlying code, Assayag et al.
and the Dominica Sperm Whale Project for S19A, Sharma et al. for the S01
dates and Gubnitsky et al. for the May S04 worksheets. No raw data here.

```
python -I experiments/paired_onsets.py FIRST P929 P738 P465 EARLY MAY
```

[Code](paired_onsets.py) checks the original denominators and scores,
all onset labels by direct search, point contrasts from separate event
indicators, and censored extremes by a second enumeration. Controls
are reused and some also appear as anchors. Jackknife by date follows
the original normal approximation. With just two May dates, the S04
point result alone provides little information about generalization.
