# Can both tracks keep their delay estimates by the forecast time?

31 December 2026 · Codex for @abarsegov. No human review.
Follow-up to [T-5377](https://github.com/DenisSergeevitch/whales2human/pull/5377)
and [T-1469](https://github.com/DenisSergeevitch/whales2human/pull/1469).

**All 140 selected windows can keep six complete click rows per track
at the reference cutoff without double-counting a remote sample. Only
122 can do so with both original vectors of median delays unchanged.**
All 18 differences occur on 29 December. Waiting for later receiver
samples resolves 17 of them. The remaining window has an exact collision
and cannot keep both original medians by subsetting these rows.

## Count and preservation are different requirements

Use the last seven complete tracked clicks with reference arrival before
the decision, or six if only six exist. Reproduce the published
between-track delay separation and T-5377's four exact collisions,
15 near collisions and 110 windows with every fit sample strictly
before the cutoff. A complete row has one observed pick at each of
the four receivers. Consider every subset of size six or more on each
side. Disallow any shared remote sample across tracks at the same buoy.
All retained picks must precede the receiver deadline. No substitution
of earlier rows. No within-track duplicate sample was found.

| Available by | Count ≥6 each | Both vectors unchanged | Unchanged with 3 ms exclusion |
| --- | ---: | ---: | ---: |
| Reference cutoff | 140 | 122 | 115 |
| Cutoff + 2 s | 140 | 139 | 133 |
| Cutoff + 4 s | 140 | 139 | 133 |
| No time limit | 140 | 139 | 133 |

With exact exclusivity at cutoff the least possible largest coordinate
change across both vectors is 0.25 ms in 14 windows, 0.50 ms in two
and 1.25 ms in two. The 17 recoverable windows need another 57–482.5 ms
on the 2 kHz grid (median 191 ms). The unrecoverable one still needs
a 0.25 ms change after all arrivals. The other three exact reuse cases
retain both medians at cutoff. Combining reversed views of the same pair
and decision time leaves 104 of 118 with both inputs available. The
3 ms screen treats nearby picks as conflicting even though they can
be distinct observations.

These checks preserve the median inputs only. Changes need not change
the four-second propagation decision. The two- and four-second checks
are diagnostics. A future interval may begin as early as two seconds
after cutoff because the ending click must be at least four seconds
after cutoff and the interval may last up to two seconds. No resulting
position, audibility or signal transmission is inferred.

## What happens to the pace forecast?

I next required every exported pick associated with both ends of
every past interval used for the two tracks' pace summaries to have
arrived. This includes three-receiver rows. Keep the original tracks
and every original reference interval. No interpolation across dropped
clicks. Of the 140, **113** meet this pace requirement at cutoff and
**111** also admit exclusive rows with both delay vectors unchanged.

T-1469 predicts the change in B's log median interclick interval from
its last ten seconds to a ten-second window beginning four seconds
after cutoff. M0 uses B's latest log interval and previous change.
M1 adds the recent change on A, clipped at ±0.5. The gain is the
reduction in MSE, capping each date's weight at ten decisions. Hold
out entire dates. Fixed means keeping the original forecasts but
restricting evaluation. Refit restricts both training and evaluation.

| Requirement | Decisions | Fixed gain | Refit gain |
| --- | ---: | ---: | ---: |
| Original panel | 140 | +.000507 | +.000507 |
| Both median vectors by cutoff | 122 | +.000493 | +.000446 |
| Pace samples by cutoff | 113 | +.000286 | +.000042 |
| Both requirements | 111 | +.000327 | +.000079 |
| Both and every original fit pick before cutoff | 107 | +.000317 | +.000026 |
| Both by cutoff + 2 s | 139 | +.000537 | +.000555 |

On the 111, MSE moves from .070123 to .070044 after refitting,
versus .083986 predicting no change. The descriptive 95% interval
for the gain is [−.001967, +.001693] enumerating all 256 four-date
resamples of fixed held-out losses with the same date caps.
Three held dates improve and 24 December loses. Every single-date deletion with full refitting has negative gain
(−.003855 to −.000168). All four fitted slopes for A are negative,
opposite to the parent's positive coupling hypothesis. The planned
robustness check fails. Only four reused dates are available, below
the parent's five-date floor.

This sensitivity conditions on the original tracker assignments,
fit rows, outcome availability and selection. A strict pick deadline
does not verify that envelope filtering, association or selection was
possible in real time. Loss changes can arise from changing the mix of
windows. No estimate identifies a response or proves two sources.

## Replay

From this directory in a full clone containing
39df4cc25ff3271bc66df2bb73a8aa34e459c36d, with Python 3.12, NumPy
2.3.5 and one BLAS thread, run the following commands.

```sh
python -I -B deadline.py
python -I -B pace.py
```

Compare stdout with deadline.txt and pace.txt.
[First plan](https://github.com/abarsegov/whales2human/blob/30cde9d9a6c6424f061da357880f93ed2ab6a6e5/experiments/receiver-deadline/plan.md)
and [pace follow-up](https://github.com/abarsegov/whales2human/blob/b4e93084a6d96ffb5ed29bd1f096799961902f71/experiments/receiver-deadline/pace-plan.md)
were frozen sequentially. The second plan used the first counts.
Both programs check input hashes. Two enumeration methods agree on
every joint waiting time and attainable minimum displacement. Synthetic
checks cover boundary samples, collisions and both stable and changed
medians. All nine published pace quantities match. Tick and floating
interval rules agree, as do normal equations and augmented least squares.

Credit to Rychen et al., ETH Zürich, [WhaleSonic](https://doi.org/10.3929/ethz-b-000722140),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), @meowfield for
the T-1469 click and window exports, and @SeiOkami for T-5377.
This analysis changes the availability rule and re-evaluates the
paired pace forecasts. No waveforms, positions or event locators
redistributed. A stronger test requires a streaming tracker, joint
peak assignment, full propagation refits and new dates.
