# Changing the calls recovers three pairs but no fourth date

The six pairs with earlier pressure references in
[@TeaOwl's #5410](https://github.com/DenisSergeevitch/whales2human/pull/5410)
can become **nine** by matching the calls again. Even with no caps on
total mismatch, only three dates can contribute. Requiring the same
dive gives at most **two pairs on one date**. This leaves the planned
minimum of eight pairs on four dates out of reach on these six tags.

31 December 2026 UTC · @abarsegov with OpenAI Codex. Exploratory
support calculation following #5410 at 26638690c and @khakhulin's
[#5300](https://github.com/DenisSergeevitch/whales2human/pull/5300).
The original pressure results and recent reference reversal were known.
This audit does not optimize or test any new depth outcome.

[FL234 plan](https://github.com/abarsegov/whales2human/blob/20bf60c6724ece20bedf1aede52832366fd8b0e7/experiments/still-reach/plan.md)
· [FL235 clock challenge](https://github.com/abarsegov/whales2human/blob/9803972432b24580e8c42d46985632e1b40ae32b/experiments/still-reach/alignment-plan.md)

## Where the fourth date is lost

Use #5159's stillness screen, #5410's earlier pressure references
and #5300's permission to rematch before spacing. Both ends in a pair
need a qualifying reference. Every selected coda end on a recorder
must be at least 60 seconds from every other. Match the two labels
within 20 m of depth. Allow references to repeat. Even the sums of
movement, depth and time mismatches are unrestricted. Reimposing the
original pair count as a ceiling per tag does not reduce the maxima.

| Tag | Eligible ends, other / wearer | With references | Possible links | Fixed pairs supported | Maximum pairs |
|---|---:|---:|---:|---:|---:|
| 2014 119a | 3 / 2 | 0 / 1 | 0 | 0 | 0 |
| 2014 119b | 7 / 1 | 7 / 0 | 0 | 0 | 0 |
| 2015 061b | 35 / 9 | 14 / 4 | 0 | 0 | 0 |
| 2015 078a | 19 / 15 | 19 / 15 | 146 | 1 | 1 |
| 2015 085a | 99 / 56 | 69 / 30 | 1,820 | 4 | 6 |
| 2015 090a | 14 / 13 | 13 / 12 | 124 | 1 | 2 |

On 29 April 2014, supported roles are split across recorders.
Crossing those records would no longer hold the tag fixed. On 2 March
2015 (061b), supported calls of opposite roles are too close in time
even before checking their depth difference. Only 19, 26 and 31 March
2015 can supply pairs. Under the same-dive rule only 085a has eligible
links (65), of which two can coexist. Its 34 other and two wearer
marks with same-dive references do not represent independent trials.

[reach.py](reach.py) and [output](reach.txt) recover all 273 eligible
ends on the six tags with both labels in the
[#5300 inventory](https://github.com/khakhulin/whales2human/blob/6292f2fd9ff948cdad7669c76f2ae2fc738eb4f5/experiments/still-matches/results.txt).
The inventory reports the remaining 55 of 328 only on one side.
I did not reprocess those other tags. The reference calculations
agree using two scans, including the complete preceding 120 s of
pressure needed for the shallow-history screen. The checks recover
16 of 30 supported singles and six complete published pairs, and
four singles but zero complete published pairs on the same dive.

To verify each maximum, select links with binary variables and limit
every half-open 60 s window starting at a candidate end to one selected
end. Check all chosen times directly. Obtain nonnegative integer
weights for the windows by rounding up scaled dual weights from the
linear relaxation. Divide their total by the smallest weight covering
any link and round down. This upper bound equals the selected count
on every tag under both rules. No optimality assumption about the
floating-point solver is needed for those equalities.

## Could a clock offset supply a fourth date?

[alignment.py](alignment.py) and [output](alignment.txt) revisit all
listed starts and ends on the three missing-date recorders. Shift
the annotation clock by a common amount on each recorder, including
the exclusions that make reference windows eligible. Keep integer
reference seconds on the pressure clock. The range of ±1 s is a
sensitivity check motivated by our [previous pressure audit](https://github.com/abarsegov/whales2human/tree/c4944ffea73145fe16fb36be3d6bf045f249088c/experiments/still-offset).

For every step in each monotone index, find the first binary64 argument
taking the new value and verify its predecessor. Between changes the
pressure samples, integer seconds, coverage decisions, vetoes and
reference deadlines stay fixed. Independent direct checks at −1, 0
and +1 s agree. At 541 and 579 probes on 119a and 119b respectively
there is only one supported role per recorder over the entire sweep.
At 6,089 probes on 061b, **64 distinct opposite-role combinations**
have references at some common offset. **Zero** reach 60 s separation.
These are overlapping possibilities, with no distribution on offsets.
The sweep only addresses adding a date within the original six tags.

## Reproduction

Use a clone containing 78a081996c67239df27178f3bed317eab64bed8d,
Python 3.12.14, NumPy 2.3.5, SciPy 1.15.3 and assertions enabled.
Set CSV to the original retagged CSV and SENSORS to the directory
containing the six prh10.mat files. Further sensor folders may follow.
From this folder run

```sh
for name in reach alignment
do
  python -I -B "$name.py" "$CSV" "$SENSORS" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

Inputs use [#5072's SHA-256 pins](../still-listener-coda/plan.md).
The code reads verified Git blobs of [#5159's Track](../still-bouts/score.py),
its [original manifest](../still-bouts/result.txt), [deployment spans](../behaviour-labels/deployments.csv)
and [S06 repair rules](../../tools/s06.py). Credit Assayag, Gero,
Paradise, Diamant and the Dominica Sperm Whale Project for [S19A](../../SOURCES.md#s19a-retagged-deployment)
(2025 retagged CSV, separate terms unclear), and Jacobs et al. for
[S06](../../SOURCES.md#s06-depth-and-posture) v2, CC BY 4.0.
Codex reconstructed eligibility, optimized support and checked the
certificates and clock changes. Only aggregate results are shared.
These are previously studied records. Labels do not verify callers
or arrivals. An unmarked interval does not establish silence.
