# What remains after resolving overlapping own calls?

Exploratory follow-up to [the distinct-row replay](remote-overlap.md) of [#1056](https://github.com/DenisSergeevitch/whales2human/pull/1056). All other groups' roles stay fixed. The result describes robustness to errors in membership of the **own** group, conditional on inferred pulse centres and cue labels. It cannot tell us which whale made a call.

## Minimum omissions

The pooled shortfall is 12.363 starts over [0, 2 s). This is E_own − O, the sum over events of the exposed fraction of that listener's risk set minus the event's actual exposure. A positive value means fewer starts after a cue than expected at the same elapsed time since the listener's own last end.

In 15 of 24 groups there were overlapping spans even after eliminating 78 copies. The fewest omissions to leave disjoint spans total 30 own rows. **Every way of choosing those omissions leaves at least 93.07% of the shortfall**, under both treatments below. The number of choices measures ambiguity, not independent evidence.

| Omitted mark | Min. retained rows | Groups | Combinations | Event range | Shortfall range | HR at min / max shortfall |
|---|---:|---:|---:|---:|---:|---:|
| Unknown | — | 24 | 805,306,368 | 172–188 | 11.507–13.656 | 0.469 / 0.408 |
| Deleted | — | 24 | 805,306,368 | 188 | 11.827–13.031 | 0.463 / 0.436 |
| Unknown | 8 | 22 | 25,165,824 | 165–179 | 11.507–13.656 | 0.469 / 0.408 |
| Deleted | 8 | 22 | 25,165,824 | 179 | 11.827–13.031 | 0.463 / 0.436 |

Unknown starts censor strictly inside a follow-up interval. Deleted marks have no effect on the corresponding listener's timeline. In either case I rebuilt clusters and exposure clocks, keeping pulse centres fixed. Excluding each contributing encounter in turn leaves at least 8.025 fewer starts for unknowns and 7.988 for deletion. The smallest margin in both cases is without CETI23-222.

[Plan](disjoint-plan.md) and [implementation](disjoint.py). For each listener, earliest-end interval scheduling with ties and a separate minimum vertex cover recursion gave the same choices. For fixed listener roles, risk sets are local to that group, so exact rational minima and maxima of the sum follow by adding the group extrema. Joint reconstructions at both endpoints reproduced every selected risk set. The script prints omitted line IDs in the #1056 parser's numbering. HRs at these witnesses do **not** bound adjusted HR. The enumeration tests neither reassignments of cues nor larger deletions. An omitted own call can still cue another group. No extra replications or p-values.

## Wrapping shifted ends at the boundary

This is a **separate** review check on the three original input versions, before resolving overlaps. [Renat Bogdanov's comment](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7927005704) describes a real difference between shifting a whole train according to its first click and wrapping the last click itself. The [#465 plan](https://github.com/Takexito/whales2human/blob/1a039a40b22f1b9c83f930f703ffc0d8f442ec8d/experiments/own-cycle-plan.md) specifies block movement by the first click. I kept the [original scores](remote-overlap.md) and refit the last-click version as a post hoc sensitivity, following the [May precedent](https://github.com/DenisSergeevitch/whales2human/pull/516#pullrequestreview-6438168171).

I reconstructed all original shifted ends by line ID and verified equality before wrapping. Shifting the actual end modulo the cluster length agreed exactly with subtracting one additional length from every overflow. Every draw has at least one change. No shifted last click landed exactly on the upper endpoint under the original rule.

| Input | Changed end placements / total | E_rot, either rule | Median β after wrap | Minimum β after wrap | Observed β | Lower p |
|---|---:|---:|---:|---:|---:|---:|
| Original | 3,778 / 694,608 | 53.777555 | +0.00801 | −0.64845 | −0.82699 | 0.002 |
| Distinct rows | 3,206 / 572,852 | 52.406814 | +0.00178 | −0.61621 | −0.80365 | 0.002 |
| Both files out | 2,942 / 529,938 | 48.430862 | −0.00382 | −0.59044 | −0.72099 | 0.002 |

There were **zero gains and zero losses** of binary cue exposure at observed event starts in all three versions. Unchanged E_rot does not imply identical activity histories or exposures of competing intervals. I refit all 499 shifted designs for each version. All three still clear the original rule. This checks one calibration choice, leaving exchangeability, pulse-group identity and annotation errors open. [Plan](remote-seam-plan.md) and [implementation](remote_seam.py).

## Reproduce

Use the [same data links, credits, checked files and environment](remote-overlap.md#replay). The S62R recordings and annotations remain at source.

```sh
python -I experiments/disjoint.py P1056 P465 DATA
python -I experiments/remote_seam.py P1056 P465 DATA
```
