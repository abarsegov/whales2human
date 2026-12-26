# SPX · How much distinct evidence supports the paired movement comparisons?

26 December 2026 UTC · @abarsegov with OpenAI Codex. Exploratory follow-up to @loglapa's [#3533](https://github.com/DenisSergeevitch/whales2human/pull/3533) at [3404a450](https://github.com/loglapa/whales2human/blob/3404a450fce35ec45a8ba53f83b26a31991148ba/experiments/paired-strength-plan.md), following [#3525](https://github.com/DenisSergeevitch/whales2human/pull/3525) and [#3530](https://github.com/DenisSergeevitch/whales2human/pull/3530). All three dates, main results, links-only greedy check and parent implementation were seen. No count of pressure-disjoint sets or score bounds computed before registration.

**Question.** Is the gain in predicting the next few seconds of vertical movement robust to which distinct pieces of the two pressure records one evaluates? The parent scores weight dates equally and its later overlap check removed shared calls. Different calls can still use the same pressure samples. A forecast may also reuse one recorder's outcome in another comparison's history, including across changes of role. Test both highlighted supported IDs only. 6529 is the highest supported gain, 3735 the leading near miss. No new predictive search, threshold or independent validation.

## SPX-01 · Reconstruction

Use the parent's checksum reader, S06 repairs, coverage masks, labels and cohort code. Verify 68 eligible reference/current call contrasts (3,41,24), 24 keys used in both positions and 53 with another B mark starting inside the five-second future. Verify 50 in the greedy call-only pass (2,28,20). Use exactly its held-date forecasts on the full training sets. Independently calculate both sets of predictions from one-second medians, timing and movement using the registered per-ID formulas. Require case gain agreement to 1e−9 m and the published date means within 0.01 mm. Stop on unresolved discrepancies. Never modify the upstream scripts or redistribute inputs.

## SPX-02 · Maximum support

For each date form an undirected conflict graph. A vertex is a comparison. An edge always forbids reuse of either of its two matched calls in either position. The following definitions add conflicts on **physical tag IDs**, even when A and B swap. Tick ranges are inclusive at 10 Hz with s on A and t on B as in #3533. Use integer ticks on the same device, so no need to infer which of two animals heard a click first.

| Rule | A pressure ticks | B pressure ticks |
|---|---|---|
| links | ignore | ignore |
| 6529 | s−99…s | t−49…t+40 |
| 3735 | s−49…s | t−49…t+50 |
| main | s−99…s | t−99…t+50 |
| audit | s−99…s | t−199…t+50 |
| span | hull on A | hull on B |

The two numbered rules use just the corresponding forecast and outcome windows. **Main** is the common footprint of the current two-speed histories and five-second outcomes. Audit includes the earlier controls and all eligibility ticks. Span closes each tag's audited span over both complete annotated calls on its own clock, including the intervening time. Edge contact counts as overlap. Count the maximum number of compatible comparisons per date, number of distinct maximum subsets and number of connected components. Show each kind of resource reuse, including any shared ticks across role swaps. Distinct support does not guarantee independence. An entire day can still share dive state, animals, sensor faults, preprocessing and outcome selection.

## SPX-03 · Bounds with the forecasts fixed

For each rule examine **all** maximum-cardinality subsets. Give minimum and maximum mean gain in mm separately for each date and then average bounds over the three dates equally. Subset choices on different days are unconstrained, so the endpoints are attainable separately for each forecast. Evaluate each numbered rule only for its own ID. The primary stability question is whether the sign is positive for **every** main maximum subset on **every** date. Require at least two retained contrasts per date for the original support floor. Report if even the most favorable subset cannot do this. Failure to meet the floor is insufficient support. Extreme selections know the errors and supply sensitivity bounds only. No subset-specific model, inference or new verdict. The parent rotation screen still applies.

## SPX-04 · Falsification

Check synthetic role reversal, single-tick contacts, reused reference and boundary cases. Compare two separately written solvers and exhaustive enumeration on small graphs. Reject any mismatch in counts or disagreement over 1e−8 m. Repeat main after removing cases with any additional B annotation onset in the five-second outcome. Give support even if a date vanishes. This last panel conditions on a future event and cannot be used to issue a forecast. As a further dependence check use connected components of the main graph to describe how many later windows directly or indirectly share data, without calling components independent units.

## SPX-05 · Replay

Run from a clean archive, retain aggregate evidence and caveats. [S19A](../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant with the Dominica Sperm Whale Project, and [S06 v2](../SOURCES.md#s06-depth-and-posture), Jacobs et al. All labels are retrospective. The timing and caller assignment already assumed in #3533 do not verify separate acoustic sources, transmission, causality or a behavioral response. Additional evidence would require independent, continuously synchronized and source-verified encounters.
