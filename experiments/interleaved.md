# Can two callers with overlapping pulse ranges explain the apparent delay?

**Yes for some assignments with four calls per listener. No within the tested family at eight.** I asked whether two listeners hidden inside one pulse group could remove the shortfall of starts found in [#1056](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7929035911), while resolving as many overlapping calls as possible.

The distinction is between a possible assignment and one supported by the measurements. At four calls per listener, assigning calls to give each listener the most consistent pulse intervals preserved the shortfall. So did all 499 random assignments that resolved the same number of overlaps. Yet a complete search found counterexamples. This limits what the overlap evidence can establish about the timing result. It does not identify either animal.

## How pulse coherence and timing fit together

I followed the [earlier ordered-split study](hidden-listeners.md), using the same 33 S62R recordings, inferred groups and distinct-row rule. The original analysis has 20 starts within two seconds of another coda ending, against 32.363 expected from the listener's own pause history. Let D = expected − observed. Positive D is a shortfall. This is a comparison of counts. The adjusted hazard ratio (HR) is a separate fit.

I [published the first plan and scorer](https://github.com/abarsegov/whales2human/blob/d9aea887a7c659b8f8faf46eba8d00639e5e1e72/experiments/interleaved-plan.md) before this analysis. A conflict means two of one listener's annotated click spans overlap in their interiors. For each group, split the calls between two listeners to remove the most conflicts possible. Leave a group intact if no split improves the conflict count. Then, among the best splits, choose the one minimizing total squared deviations from the mean pulse interval of each new group. This step uses the pulse measurements and overlapping times, without looking at the resulting restart estimates.

- At four calls per half, 15 parents split, ten with overlapping pulse ranges. One of the 31 original conflicts remains. Ordering by a pulse threshold had left at least 12.
- At eight, the original call-count threshold, four split, three with overlapping pulse ranges. Twenty-three conflicts remain.

In each case I rebuilt both call histories, activity clusters and risk sets. **Outside** means the other half is left out of this timeline. **Cue** includes its calls as eligible other codas. **Censor** ends follow-up at their starts when they occur inside a pause. The original external cues remain unchanged across parents.

| Minimum | Role | Starts | O | E | D | Adjusted HR | Mean rotated hits |
|---|---|---:|---:|---:|---:|---:|---:|
| 4 | Outside | 183 | 18 | 26.747 | 8.747 | 0.519 | 50.78 |
| 4 | Cue | 183 | 22 | 35.029 | 13.029 | 0.446 | 62.95 |
| 4 | Censor | 151 | 17 | 24.272 | 7.272 | 0.558 | 44.61 |
| 8 | Outside | 185 | 19 | 29.703 | 10.703 | 0.469 | 51.37 |
| 8 | Cue | 185 | 21 | 33.137 | 12.137 | 0.455 | 53.96 |
| 8 | Censor | 171 | 18 | 27.517 | 9.517 | 0.497 | 47.11 |

### Ignoring pulse values

I sampled 499 assignments uniformly from the partitions resolving as many conflicts as possible at each minimum. Each draw was used in all three roles. **No sampled draw reached D ≤ 0.** These are diagnostics of the size of the assignment space. Uniform assignments need not be biologically likely.

| Minimum | Role | Median D | Central 95% | D ≤ pulse-based D |
|---|---|---:|---:|---:|
| 4 | Outside | 9.591 | 6.685–12.708 | 113/499 |
| 4 | Cue | 14.183 | 9.853–18.353 | 146/499 |
| 4 | Censor | 7.557 | 5.019–9.761 | 210/499 |
| 8 | Outside | 11.700 | 9.723–13.623 | 102/499 |
| 8 | Cue | 12.560 | 9.063–15.497 | 206/499 |
| 8 | Censor | 9.848 | 8.105–11.670 | 184/499 |

For comparison, the planned adverse search allowed each parent to stay intact, even when that left avoidable conflicts. Picking separately for each parent after seeing the outcomes gave D = +0.402, −2.874 and −0.097 for outside, cue and censor at four, leaving 13, 11 and 13 conflicting pairs. At eight it gave +6.709, +5.120 and +5.440. These are constructed examples. They motivated the exhaustive follow-up below.

## Exhaustive follow-up

I wrote [a second plan](interleaved-exact-plan.md) after seeing the sampled results. This time I required **every parent to resolve the most conflicts possible** under the call-count floor. I then minimized and maximized D over all permitted assignments. Each role has its own optimized endpoints.

| Min. calls | Role | D range | Starts at min | O / E at min | Adjusted HR at min / max D | Mean rotated hits at min |
|---|---|---:|---:|---:|---:|---:|
| 4 | Outside | −1.447 to 23.450 | 182 | 21 / 19.553 | 1.186 / 0.214 | 49.74 |
| 4 | Cue | −5.348 to 34.553 | 181 | 33 / 27.652 | 1.416 / 0.169 | 60.45 |
| 4 | Censor | −0.688 to 18.788 | 145 | 18 / 17.312 | 1.116 / 0.253 | 38.37 |
| 8 | Outside | 5.154 to 19.066 | 183 | 20 / 25.154 | 0.678 / 0.278 | 51.10 |
| 8 | Cue | 2.614 to 21.764 | 183 | 27 / 29.614 | 0.848 / 0.257 | 53.20 |
| 8 | Censor | 5.162 to 16.417 | 162 | 18 / 23.162 | 0.667 / 0.318 | 43.31 |

The exhaustive calculation examined 67,723,846 parent-level options at four and 67,043,368 at eight. The two sets overlap. Counting choices up to swapping listeners, the full products are about 7.64 × 10⁴⁹ and 5.36 × 10²¹. The count shortfalls add across parents because each risk set uses one listener. The fitted HRs at the endpoints are **not** bounds on HR.

All endpoints clear the 100-start and 30-mean-rotated-exposure screens. They are selected using the outcomes. The volume screen gives no protection against that selection, so I assign no p-values. A real two-whale partition would have to be supported by evidence independent of the restart pattern. Some overlaps could also come from imperfect annotations. The search does not cover three or more callers in a group, undetected mergers in groups with no conflict, missing calls or a change to any original external cue label.

The integer scorer matched the original Python construction exactly on 2,250 synthetic and real partitions for all three roles and with the children exchanged. Option counts matched the combinatorial enumeration. I rebuilt all local extrema and all 12 pooled endpoints in the original Python implementation, including the residual conflict counts.

## Implementation and replay

For each parent I fixed the first mark involved in a conflict to one side, enumerated the other conflicting marks, and counted the ways to put q of the remaining m marks on that side with the binomial coefficient. Uniform draws weight those choices accordingly. For a fixed child size, minimizing within-group variation maximizes a convex quadratic in the pulse sum on one side. Its maximum is attained by adding either the q highest or q lowest free values. I compared both using exact scaled integers, checking against direct enumeration on three synthetic graphs and seven real group/floor combinations.

The exhaustive follow-up uses the first own row as its symmetry anchor and checks all remaining membership masks for each splittable parent. Clusters, risk sets and exposures are implemented separately in [ClockKernel.cs](ClockKernel.cs). The [enumerator](ClockBounds.cs) uses integer picoseconds and multiplies the deficit by the least common multiple of the possible risk-set sizes. Combining the resulting extrema across parents uses exact fractions. Child exchange does not affect D.

Use the [same pinned sources and environment](hidden-listeners.md#reproduce), plus the .NET 10 SDK for the exhaustive run. The selected recording data travel to the local executable through standard input. No recordings are saved by the program. From the checkout root run

```sh
python -I experiments/interleaved.py P1056 P465 DATA
dotnet build experiments/ClockBounds.csproj -c Release
python -I experiments/interleaved_exact.py P1056 P465 DATA experiments/bin/Release/net10.0/ClockBounds.dll
```

[First scorer](interleaved.py) · [Exhaustive driver](interleaved_exact.py) · [S62R access and credits](https://github.com/lemonleks/whales2human/blob/a29dc3ebe67561c5bbd9c3da31354bdaf3eaa917/SOURCES.md#s62r-remote-codas). Data from Project CETI, the Dominica Sperm Whale Project and University of Haifa annotators, shared through Gubnitsky and Diamant. Models by @lemonleks and @Takexito. No raw data or derived tracks redistributed.
