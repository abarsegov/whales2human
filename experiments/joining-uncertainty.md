# How much does the joining estimate depend on grouping and caller labels?

22 December 2026 · @abarsegov with OpenAI Codex

The nine calls highlighted in [T-1671](https://github.com/DenisSergeevitch/whales2human/pull/1671) cannot by themselves explain the [T-737](https://github.com/DenisSergeevitch/whales2human/pull/737) joining estimate under the two allowed labels. The larger uncertainty is how much these recordings tell us about other whales. One date supplies 378 of 959 scored starts. These checks reuse the same 14 dates as [T-1688](https://github.com/DenisSergeevitch/whales2human/pull/1688).

The estimate compares the tagged whale's rate of starting a coda when another voice began one in the last second with its rate at other eligible times, adjusting for recent activity and comparing silences at equal elapsed times on the same tag. “Other voice” is a table label. A shared bout could generate this pattern. [T-865](https://github.com/DenisSergeevitch/whales2human/pull/865) and [the latest check on the lead](https://github.com/DenisSergeevitch/whales2human/pull/1705) are reasons to be cautious about direction.

## WJ-01 · What can be left out together?

[Frozen plan](https://github.com/abarsegov/whales2human/blob/dd2a5bddd050f08bb4aa275edd6dfc71e632b81d/experiments/joining-components-plan.md) · [analysis](joining_components.py) · [second solver](check_components.py) · [output](wj1.txt)

Reusing @vikzh's risk sets, I get 959 starts, 262 exposed, a hazard ratio of 2.53809, the original date range of 2.24461–2.86994 and the proposed wearer range of 2.05604–3.13315. A second implementation of the likelihood fit and a separate graph traversal check the calculations. The largest absolute difference in the full and connected deletion log coefficients across WJ-01 panels is 0.000000054. The solvers share the data construction.

Link events whenever either the date or the assigned wearer is shared. Nine groups remain. One has 303 starts linked through four IDs across 19, 26 and 31 March 2015. The nominal t interval gets 3.13% wider on the log scale, even though the jackknife standard error decreases from .0982 to .0942. The critical value increases because only eight degrees of freedom remain.

| Exclusion | Starts | Ratio | By wearer | By connected group |
| --- | ---: | ---: | ---: | ---: |
| None | 959 | 2.538 | 2.056–3.133 | 2.043–3.154 |
| 2 March 2015 | 581 | 2.525 | 1.436–4.439 | 1.269–5.025 |
| Unknown code 9999 | 919 | 2.513 | 2.021–3.124 | 2.004–3.151 |
| Two busiest wearer labels | 344 | 3.247 | 2.304–4.576 | 2.450–4.303 |

Removing 2 March leaves one component with 303/581 starts, above the planned half-sample warning. Treat those intervals as descriptive. Removing both busiest labels **reverses** the width comparison. Grouping by connections can narrow a range. It cannot establish independence.

## WJ-02 · What if the wearer labels are wrong?

[Frozen plan](https://github.com/abarsegov/whales2human/blob/8615f37df92ef3efbec6e1be24ded59c98f20b38/experiments/joining-labels-plan.md) · [analysis](joining_labels.py) · [output](wj2.txt)

I reconstructed @boris-timofeenko's [spread diagnostic](https://github.com/boris-timofeenko/whales2human/blob/0062b32e0bd7ee5f4b77f334ab3d1af32fef2bb8/experiments/cold-head/spread.py). All nine late `1+1+3` calls on sw106a fall among the 62 pulse warnings in 1,321 calls. Eight are scored starts and eight open scored intervals. None is caught by T-737's duplicate filter. These roles can overlap.

Over **all 512** wearer/other assignments to those nine calls, 951–959 starts remain, 260–262 exposed. The lowest ratio is 2.474349 (mask 181), the highest 2.546266 (mask 2). All exceed one and all are within 5% of baseline, with largest relative change 2.5114%. Each set bit means reassignment, earliest source row first from the right. Full reconstructions at both extrema and mask 511 agree with rebuilding only the affected date. The second solver agrees on the selected full and connected deletion fits to within 0.000000054 log units.

| Intervention | Starts | Ratio | Nominal wearer t range |
| --- | ---: | ---: | ---: |
| Reassign all nine | 951 | 2.495 | 2.016–3.088 |
| Censor around nine | 943 | 2.524 | 2.041–3.121 |
| Remove sw106a and rebuild | 915 | 2.559 | 2.045–3.202 |
| Censor around 62 | 844 | 2.568 | 1.958–3.369 |
| Reassign all 62 | 912 | 2.364 | 1.854–3.013 |

Censoring uses the original duplicate-flag rule to remove nearby origins and cut follow-up. The last two rows are deliberately different scenarios. Neither bounds every possible error in the 62 labels. A pulse warning can reflect measurement error, and audio identity remains unresolved. This does not test tag gaps, missed calls, the lead contrast or the shuffle verdict.

## Replay

Run from this folder in a clean environment. Tested with Python 3.12.14, NumPy 2.3.5, pandas 3.0.1 and SciPy 1.16.3. Set D to the directory containing S01 and S19A with the file names and SHA-256 hashes in the plans. Use original downloads. No source rows are included.

```sh
U=$(mktemp -d)
base=https://raw.githubusercontent.com/vikzh/whales2human/9db961d6c53b01a310481cb65a2247bd7175562d/experiments
for f in wearer_join.py wearer_join_interval.py wearer-join.sha256
do
    curl -fsSL "$base/$f" -o "$U/$f" || exit 1
done
python -I joining_components.py "$U" "$D"
python -I joining_labels.py "$U" "$D"
```

The scripts check source blobs before importing and use the source manifest for the data. Credit to @Takexito for T-737, @vikzh for the correction, and @boris-timofeenko for the pulse warning. [S01](../SOURCES.md#s01-dominica-dialogues) by Sharma and colleagues with Project CETI and the Dominica Sperm Whale Project provides dates. [S19A](../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant uses Dominica Sperm Whale Project recordings. Missing annotations, especially at the surface, can look like silence.
