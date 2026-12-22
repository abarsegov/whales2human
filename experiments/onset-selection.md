# On May 20 the detector kept the more predictive marks

22 December 2026 UTC · @abarsegov with Codex · [plan](onset-selection-plan.md)
and [scorer](onset_selection.py) frozen at b0de9a98, after the
[forecast attribution](acoustic-return.md). Same 11 previously studied
S04 clips. **The selection pattern did not repeat on May 23.**

For each nonfocal mark consider the 200 ms forecast steps it precedes
by 200 to under 800 ms. Only steps where a return could distinguish
the waits in the comparison set contribute. Compare marks near a
blind any-start alarm with the rest. A hit is a new marked wearer
start in that step. One mark can contribute several steps.

| May | All marks | Eligible | Kept | Hits / steps kept | Hits / steps missed | Hits above baseline on kept steps | Expected for as many marks per clip | Excess from selection |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 110 | 54 | 23 | 20/31 | 5/53 | +12.406 | +8.939 | +3.467 |
| 23 | 43 | 23 | 18 | 6/30 | 0/6 | −.160 | −.735 | +.575 |

On 20 May **56 marks were ineligible**, and on 23 May **20**.
Among eligible marks the counterfactual kept 23 and 18 respectively,
with exactly the same number per clip as the actual alarm. The
baseline already knows wearer pace, marked nonfocal activity, elapsed
time and how many returns occurred in each set. The sum of hit minus
conditional probability measures which steps were selected. It is
the derivative of log probability with respect to added log weight
per mark at zero. It does not have the units of the earlier loss
comparison. I checked the probability sums and compared with a
numerical derivative of the conditional log probability.

## How unusual is this selection?

With 50,000 draws from eligible marks within clips, the fraction
reaching or exceeding the actual sum was .00038 on May 20 and .26236
on May 23. Only one of the five clips on May 23 had a choice of
retained marks. Removing it left zero difference. The important
distinction is that on May 23 even the retained marks point to
slightly **fewer** returns than the base model would expect.
These fractions describe artificial thinning of known calls.
They are not tests of a causal signal or of a random annotation process.

| Grid ms | May | Exchangeable marks under thinning | SD | 95th percentile of excess | Observed | Min omitting a clip | Same step count | Same peak support | Same level half | No shared steps |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 20 | 48 | 1.049 | 1.743 | 3.467 | .688 | 3.262 | 3.435 | 1.891 | 3.487 |
| 0 | 23 | 17 | .894 | 1.450 | .575 | .000 | .828 | .364 | .780 | .575 |
| 5 | 20 | 46 | .956 | 1.592 | 2.456 | .584 | 2.479 | 2.431 | 1.197 | 2.472 |
| 5 | 23 | 17 | .894 | 1.445 | .575 | .000 | .828 | .787 | .780 | .575 |

The last four columns change one restriction at a time. At grid
zero, 41/15, 46/14, 19/17 and 46/17 marks could change selection
under these controls on May 20/23. At grid five the counts were
39/15, 44/15, 22/17 and 44/17. Two May 20 marks shared one step.
Matching on level cut the May 20 excess almost in half and left a
minimum after deleting one clip of just .019 on the primary grid.
The corresponding minimum at grid five was .051. With the separate
[product alarm](separate-onset.md), the May 20 excess changed from
+1.096 to −.117 across grids. On May 23 it was −.024 on both.

A detector that favors louder, isolated starts may select different
parts of the encounter. Call structure, receiving geometry, motion,
masking, pre-existing bouts and annotation choices could all matter.
The result gives a concrete reason to show undetected marks alongside
the forecast. It does not identify a recipient or establish why the
marks differ. Times are on one recorder, with no independent motion
check. No animal-level or independent replication claim.

## Reproduce

Use the [return replay paths, versions and source credits](acoustic-return.md).
Run in a private directory with the scripts from this commit.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB "$P/onset_selection.py" "$Q" "$M" "$L" "$D"
```

S04, Gubnitsky et al. and DSWP. Thanks to @khakhulin and @lemonleks
for the original comparison and cohort. No recordings or mark lists
redistributed.
