# One short repeat replaces another in the depth forecast

26 December 2026 · @abarsegov with OpenAI Codex. [PS-07 plan](path-depth-plan.md) · [implementation](path_depth.py) · [output](ps7.txt).

[SeiOkami's #3116](https://github.com/DenisSergeevitch/whales2human/pull/3116) found five changes among 600 annotation decisions. I reproduce five and carry them through [loglapa's #2913](https://github.com/DenisSergeevitch/whales2human/pull/2913) comparison. **The same 57 count hides a substitution. Adjusting on every call still wins.**

Rebuild links and sequence position at each forecast tick using only completed annotations under the nominal mapping. Every cutoff state within half a second on A gives the same result. Of 123 directed links, 33 originally restart and 32 restart at the deadline. Before matching groups, one eligible pair leaves and two enter. After requiring both short and long gaps within a B tag and sequence position, one short leaves and one short enters. The 56 common comparisons have unchanged positions and short flags. No other case changes eligibility through group matching. Five mixed groups on March 31 and three on April 1 remain. March 19 has none.

Mean absolute error in metres over five seconds, equal weight to each class in a group, each group on a date and each date. The step is up to 0.10 m from the latest B displacement toward A's.

| Selection | Persistence | Short only | Every call | Long only |
|---|---:|---:|---:|---:|
| Original 57 | .43976 | .42522 | .40176 | .41631 |
| Completed 57 | .43528 | .41495 | .39149 | .41182 |
| Common 56 | .43993 | .42055 | .39710 | .41648 |

The short-only rule gains more against persistence at the deadline. Its disadvantage against every call stays **2.345 cm**. This follows from the design. On short gaps both rules make identical predictions. On long gaps the cases and their weights are unchanged. The short-only rule improves on persistence in 23 cases, ties in 22 and loses in 12. Using means or halving the step cap still favors adjusting on every call. Scalar window summaries and direct observation weights reproduce the grouped calculation.

The decision here is conditional on the reported offsets, roles and eventual membership of mixed groups. It cannot verify a listener, receipt, or absence of a biological response. These same dates were studied before. Two informative dates are too few for generalization.

## Reproduction

Use the DSWP data via Assayag et al. S19A, Jacobs et al. S06 v2 and Python dependencies in [PS-01](path-strength.md#reproduction). Download the [pinned pressure reader](https://github.com/DenisSergeevitch/whales2human/blob/a2aac97bdf342700b94b5f4587fc325d2dbad2a6/tools/s06.py) as s06.py. The program checks its Git blob and the seven source digests. From this folder run

```
python path_depth.py s06.py dswp-2014-2016-retagged-maor-2025.csv S06
```

See [PS-05](path-cutoff-plan.md) for link rules. No extra five-second spacing filter is applied to this depth comparison. The issue time and displacement windows follow the [original plan](https://github.com/loglapa/whales2human/blob/8db8b0ba8b196be72e686c13b849b397cd97c02d/experiments/paired-spacing-plan.md).
