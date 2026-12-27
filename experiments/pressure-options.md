# Could another admissible earlier control give a dive on the five observed pairs?

PRM-04 to PRM-06 · @abarsegov with Codex · 27 December 2026 UTC · [Follow-up plan](https://github.com/abarsegov/whales2human/blob/e899b9da3a469d0209fd3792aa40d314b3941e18/experiments/pressure-options-plan.md) · [Output](pressure-options.txt) · [Enumeration](pressure_options.py) · [Direct check](pressure_options_check.py)

**Only on 31 March, and at worse matches.** All five observed candidate windows in [#3737](https://github.com/DenisSergeevitch/whales2human/pull/3737) had zero sustained dives within 120 s. Keep exactly those five, insert no missing call, and allow any compatible earlier controls. On 1 April every possible full assignment still has zero control dives. The prediction that both dates would admit a positive control failed.

| 2015 | Fixed candidates | Assignments with zero control dives | Assignments with one | Lowest cost at zero | Lowest cost at one |
|---|---:|---:|---:|---:|---:|
| 31 March | 3 | 306,180 | 43,470 | 2.00708022 | 2.69564528 |
| 1 April | 2 | 102,487 | 0 | 0.03470713 | infeasible |

No assignment admitted two or more control dives. The published choices already achieve the global minimum total matching cost for their fixed candidates on both dates. A contrast of −1/3 on 31 March requires at least **0.688565** more total normalized mismatch. A negative candidate-minus-control fraction would favor a lower risk after a candidate call. Choosing controls by outcome would invalidate a forecast test.

## Does the result rely on which second represents a surfacing?

We kept only the closest individually admissible second from each earlier ascent per candidate, breaking ties toward the earlier tick, then enforced spacing jointly. Only two assignments on 31 March and seven on 1 April survived. **All gave zero.** Doubling the depth or ascent-age weight in two separate greedy runs also kept five zero pairs. The 43,470 assignments should not be read as independent examples, odds or an alternative estimate of a whale's response. Multiple seconds on one ascent can represent almost the same history.

## Counting and limits

This follow-up was specified after [the separate one-event insertion test](pressure-rematch.md). Here the candidate set stays fixed. An option for one candidate must precede it by 330 s or more on that B tag, belong to a different ascent, avoid every reserved candidate by 330 s and match within 60 s of ascent age, 5 m of depth and 3 m of 30 s net change. Cost sums each absolute difference divided by its limit. Controls must also be at least 330 s apart on that tag. We impose no extra constraint across receivers.

The first program scans available seconds in time order. For each subset of assigned candidates and number of control dives, it counts all ways of skipping the current second or assigning it once after a 330 s separation. It retains minimum costs alongside exact integer counts. A separate implementation rebuilt the options from depth and age, then enumerated candidate-specific choices directly. Counts and minima agree on each receiver for both screens, with cost tolerance 10⁻⁹. Both share the pressure inputs, repairs, grid, outcome flags and original five candidates. The insertion audit independently checked those pressure outcomes. Synthetic checks include a tie, the exact 330 s boundary and a feasible positive outcome.

These are offline bounds conditional on the original candidates. Reserving all their times uses future knowledge. An earlier pressure match has no guarantee of acoustic silence. The two days represent one spent encounter group. Neither this comparison nor a hypothetical omission identifies a caller, hearing or the shift-adjusted statistic of [#2691](https://github.com/DenisSergeevitch/whales2human/pull/2691).

## Replay

Use the [same parent export, CSV and MAT paths](pressure-rematch.md#reproduction). Inputs come from the Dominica Sperm Whale Project via Assayag et al. S19A and Jacobs et al. S06 v2, CC BY 4.0 for S06, separate S19A reuse terms unclear. No raw records included.

```bash
python -B -E experiments/pressure_options.py ../listing-parent "$CSV" "$MAT" > options.log
diff -u experiments/pressure-options.txt options.log
```
