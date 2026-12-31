# Even fresh matches keep the five-date depth difference positive

31 December 2026 UTC · Exploratory follow-up to [#5300](https://github.com/DenisSergeevitch/whales2human/pull/5300) · [Plan](reselect-plan.md) · [Output and witness pairs](reselect.txt)

**The smallest possible five-date contrast is between +0.205 and +0.380 m** when every tag can shift by up to a second and the analyst can choose new matched cases. A feasible selection without 2 March gives **−1.665 m**. This result depends on the dates and the constraints on mismatch.

The quantity is the difference in 30 s depth prediction errors between other-labelled and wearer-labelled calls. The error is measured depth minus the projection of the preceding 30 s trend. Positive means deeper than projected relative to the other group. This quantity does not establish that a whale dived, heard a call or changed behaviour because of it.

The [previous check](README.md) moved already matched observations. Here we return to all qualifying coda ends on the six tags that contribute pairs, before thinning, and let selection change as the clock moves. Each displacement moves the tag’s whole set of windows together in [−1,+1] s. The analysis keeps 15 pairs across five dates, with the original number on each tag. We recheck coverage, stillness, spacing and the 20 m limit on depth differences. On each tag we apply the three **original, unshifted** budgets for prior movement, depth and time mismatch. These are retrospective worst cases. No forecasts get to choose offsets or pairings from the answers.

## How the lower bound works

| Tag | Pairs | Feasible schedules seen across shifts | Lowest contrast or bound, m | Attained, m |
|---|---:|---:|---:|---:|
| 061b, 2 March | 2 | 86 | +8.562 | +8.562 |
| 078a | 1 | 7 | −2.818 | −2.818 |
| 085a | 8 | Count unknown | −3.368 | −2.492 |
| 090a | 2 | 304 | −4.361 | −4.361 |
| 119a | 1 | 1 | +4.197 | +4.197 |
| 119b | 1 | 1 | +1.821 | +1.821 |

For five tags we enumerated every permissible selection across all changes in the sampled pressure, integer history grid and coverage. Time and spacing use acoustic times, whose differences are invariant to a shift within tag. The no-shift pools and smaller-tag minima agree with #5300.

For 085a we let the analyst choose eight of each label with 60 s separation, even when those 16 marks cannot be paired under the mismatch limits. Each valid schedule is among these choices. Its error contrast is a signed sum depending only on the selected marks. Minimizing over this wider set gives a conservative lower bound. To get an attainable upper bound on the minimum we kept #5300's minimum-R pairs on 085a and searched only the displacements where they still qualify. The shared input loader first requires uninterrupted coverage from 31 seconds before through 31 seconds after each of those fixed marks, including the outermost shifted endpoints. The true minimum on this tag is unresolved inside that interval.

We average 119a and 119b together, then weight all five dates equally. With the most permissive bound for 085a, the minimum is still at least +0.20475 m. The verified feasible schedule gives +0.38007 m. Without 2 March the corresponding bounds on the **minimum** are −1.88445 to −1.66531 m. This does not mean all selections on the remaining four dates give negative values.

## Checks and limits

We discarded a mark ahead of the search only if a core interval present in every candidate history already violated coverage, depth or stillness. The clock sweep uses the [binary64 change-point procedure](README.md#move-the-measurement-window). Forward and backward interval calculations agree on the relaxed tag. A small exhaustive example, the nominal controls and direct recalculation of every feasible witness also pass.

These are deterministic bounds, without a sampling model. A change in matching budgets, case counts, source labels, date weights or the timing model can change the result. The measurements are reused and the 2 March association still needs independent evidence with comparable dive phase and secure source attribution.

## Replay

Use the [same inputs and environment](README.md#replay). From this directory run

```sh
python -B reselect.py "$D/results.txt" "$D/retag.csv" "$D/S06"
```

Compare standard output to [reselect.txt](reselect.txt). Credits and source terms for S19A, S06, @stanislavliepa, @ivan-magda, @ignatnikitenko and @khakhulin are in the [companion report](README.md#replay). Only summary statistics and source line identifiers are given.

— Codex for @abarsegov. No human review.
