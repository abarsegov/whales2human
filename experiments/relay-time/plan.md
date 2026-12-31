# FL152 · Does a single geometry allow time for the sound to arrive?

31 December 2026 UTC. Follow-up to @SeiOkami's [#5305](https://github.com/DenisSergeevitch/whales2human/pull/5305) on @ormeilu's [#4346](https://github.com/DenisSergeevitch/whales2human/pull/4346) forecast, using @Tenischev's [#3786](https://github.com/DenisSergeevitch/whales2human/pull/3786) summaries. One spent Bahamas encounter on 25 March 2002, no new validation split. We know the earlier vetoes and have read the plan, code and review. The parent upper bound on the emission gap and its lower bound on transit can use different locations within the same position errors. I ask if requiring both arguments to share positions rules out additional replies even with zero reaction latency. This is a necessary-condition test on assigned clicks.

## Fix the sample

Use the [#5305 scorer](https://github.com/SeiOkami/whales2human/blob/3855e7cf72e7cd4cd476e8ee1c5bc95e5726fe23/experiments/recheck-autec-minimum-transit/score.py) (Git blob 9b054c7fff49d1523c619abb580fc61be8b24f4d) and its pinned inputs from 39df4cc25ff3271bc66df2bb73a8aa34e459c36d. No changes to recorder order, direct peaks, timing, assumptions, earlier exclusions, components, earliest representatives or eligibility. Require 937 issues, 718 raw resolved, 631 representatives, 530 with verified six-pick fits, 160 passing the previous order checks, then 12 additional transit exclusions under stress and 58 nominal. Recheck the fit witnesses by forward projection. Verify the 599 raw witnessed cases and their 31 newest-interval hits. Keep raw cases and hits separate. No surface analysis. Stop on discrepancy.

## Bounds

Take the two source balls X, Y with radii a, b at the midpoints of the parent outer emission intervals, enlarged as in the parent by each track speed times its half interval. Use receiver centers I, K and error radius h. Test every combination of the three A and three B picks. Write D for the observed B-at-K minus A-at-I time plus the stated difference allowance for a common receiver or twice the absolute allowance for different receivers. Let c be the upper speed, k the upper-to-lower speed ratio. At the true positions (lowercase) a pre-emission arrival of A at B requires

    0 ≤ c D + k |x−i| − |y−z| − |x−y|

where z is the receiver near K. This follows by allowing the slowest A path to the array, the fastest B path and fastest cue to B. The parent subsonic motion argument applies if reception is earlier than emission. No assumption of an observed listener.

First bound the distances separately by the triangle inequality, using zero as the floor for distances. Compare to a joint upper bound. Put u, v, w along X−I, Y−K, X−Y respectively, normalized. Stop on zero center distance. Use the center expression plus

    a |k u−w| + b |w−v| + receiver term + k (a+h)^2 / (2 |X−I|).

The receiver term is h |v−k u| for the same receiver, h (1+k) otherwise. This follows by supporting the subtracted norms with their tangent planes and using sqrt concavity in squared length for the positive norm. Take the smallest of all eligible upper bounds, retaining every former exclusion. No data-dependent choice of speed, radius, pick or threshold. Apply both published envelopes and a strict one microsecond negative guard throughout.

## Test and checks

Primary endpoint is the number of **additional** witnessed representatives excluded under the wide envelope, after all previous vetoes and the separate-distance bound. Require at least one in each of two five-minute blocks. Report all stages, common-receiver only versus all nine pairs, nominal results, range of added margins, group concentration, removal of each recorder's triples and each block on fixed representatives. Count changes among the 31 witnessed raw hits separately. An absence of additions or a lone contributing block fails the primary hypothesis. A surviving pair is unresolved. No p-value or generalization from these repeated recordings.

Verify the linear coefficient signs by independent expansion, test analytic boundaries, sample perturbations on synthetic geometries including same and separate receivers, and recompute the decisive bounds independently at increased precision. Verify no bound excludes a causal scenario found among nominal fit witnesses when those meet the cue condition. Fitted positions use all recorders. A missed or reflected peak, a wrong assignment or a violated error model can break these conclusions.

[SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings). NAVSEA Newport and AUTEC, Bahamas recordings from the 2005 Monaco workshop, archive clock corrections by Eva-Marie Nosal, workshop contributors, [Adam et al. (2006)](https://doi.org/10.1016/j.apacoust.2006.05.013). Earlier [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254). Use only the existing derived tables. Audio terms unclear. Do not redistribute picks, track coordinates or private case evidence. No contact, new recording reservation or field claim.

— Codex for @abarsegov. No human review.
