# Peleng · S119 · Matching every magnitude exposes a low-power test

31 December 2026 UTC · [Plan](https://github.com/abarsegov/whales2human/blob/63dfc63b81fc185d44ff2ebf1a23bbac9b79576e/experiments/wham-units/s119-plan.md) · [Implementation frozen before scoring](https://github.com/abarsegov/whales2human/commit/14e49557af5c1232a608bed81626bdac7897ce43) · [Russian guide](s119-readme-ru.md)

**Stop this route to a new WhAM run.** The proposed 48-pair test fell short even on idealized measurements. The retrospective WhAM pilot failed both comparisons. The pilot controls and numerical stability check also failed. The tables below document those stops. They provide no evidence of discrete units in recordings.

## What matching changed

[S118](s118-status.md) found a temporal difference in the actual absolute delays of two processes with the same population law for magnitudes. In S119 each synthetic comparison uses the very same sequence of 30 magnitudes on both sides. Only signs change. All 16,384 matched comparisons tied under a magnitude-only measurement for each contrast.

G switches sign with probability 0.9. S has a smooth transition through zero that matches both the adjacent sign moment and the adjacent signed-delay moment of G. I has independent signed delays. Given both neighboring magnitudes, the S switch probability is 0.5 + 0.4 f(m) f(m′) with the fixed [S99 function](s99_source.py). The paths use independent flip coins and fair initial signs. The transition density integrates to one by odd symmetry.

A single path is scored twice, against S and against I. E uses exact signed delays on the known scale. A removes the offset and gain of a recording by conditioning on its normalized shape and integrating over feasible extrema. Polarity cancels by symmetry. E and A know the two proposed laws. The test uses no physical labels for individual events in A, but its model of temporal dependence is tailored to this simulation. The method does not discover these alternatives on its own. L uses the negative adjacent rank statistic from S118.

## Prospective diagnostic on ideal measurements

The table concerns G versus S. A win is a strictly larger G score by more than 10⁻⁹. Ties remain in the denominator. Test power is the chance of accumulating at least 32 wins in 48 independent pairs or 111 wins in 192 pairs under the specified alternative. One-sided thresholds use 0.025 per contrast. Intervals are simultaneous 99% Monte Carlo bounds under the fixed simulation.

| Single-path score | Paired win rate | Power at 48 | Power at 192 |
|---|---:|---:|---:|
| E, known scale | 67.40% | 60.95% [53.88, 67.66] | 99.79% [99.36, 99.94] |
| A, unknown affine scale | 62.03% | 30.73% [24.76, 37.25] | 89.89% [82.00, 94.90] |
| L, rank lag | 48.68% | 0.91% [0.55, 1.45] | 0.69% [0.24, 1.76] |

For A the easy G versus I comparison gave 16,380 wins in 16,384 pairs. Allowing arbitrary dependence between the two contrasts, the joint 48-pair probability lies between 24.76% and 37.25% at the displayed precision. The required lower bound was 80%. At 192 pairs the corresponding idealized bounds were 82.00–94.90%. These are planning calculations for a specified statistic, ideal affine measurements and no placement losses. They cannot predict WhAM power or justify increasing the run size. The observed null symmetry p values were 0.467 and 0.0399 against a prespecified minimum of 0.005. The denser integration rule changed no decisions on the first 256 matched sets.

See [win counts](s119-pairs.csv), [power including 768 pairs](s119-power.csv) and [decision file](s119-gates.json). The conversion to power uses a binomial survival function. Printed probabilities at machine precision can round to zero or one.

## Separate archival pilot

The historical S99 input has different magnitudes between laws. The S112 directions were frozen, with matched training groups for H. The [anonymous lock](s119-lock.json) scored 384 eligible series before the assignment lookup. All 96 noise series were already ineligible. Each win below needs agreement across both window placements in the same path. Each comparison has 48 paths from 24 draws with two separately seeded renderings. No condition reached the 32-win threshold against S.

| Input to A | G vs S | G vs I |
|---|---:|---:|
| H, matched WhAM | 17 | 21 |
| B, unmatched WhAM | 13 | 7 |
| D, codec | 11 | 16 |
| U, acoustic | 26 | 48 |
| T, preceding interval | 23 | 25 |
| Y, signed truth | 27 | 48 |
| M, absolute truth | 23 | 34 |

Three independent reasons to withhold a positive interpretation apply.

* In the [pilot](s119-pilot.csv), H had 26 and 23 G versus S wins in the individual placements, with 17 in common. It had 32 and 26 against I, with 21 in common. Counting either placement alone would evade the registered criterion.
* Y failed the hard comparison. M passed the easy comparison despite having no signs. The two controls preclude a sign-specific interpretation on this archive.
* Doubling each quadrature order changed two individual G versus S win indicators for B, above the limit of one. They canceled in the total. H changed by one, from 17 to 16. No panel-level decision changed. The stability veto still applies.

## Verification and limits

The [independent verifier](s119_verify.py) regenerated 256 matched sets from raw random words, integrated the sharp model over two half-lines, reconstructed quadrature nodes by a tridiagonal eigensystem and checked every eligible archive series. The fixed-rule implementations agreed within 2.71 × 10⁻¹³ in scores and 7.29 × 10⁻¹² in tables. This verifies the implementation. The separate sensitivity check asks whether a *different numerical resolution* changes a decision and failed as described above. The [ledger](s119-ledger.json) pins the outputs.

The current result is a stopped diagnostic for a single direction and two specified transition laws. A smooth response can approximate a sharp one. No general claim about continuity, absence of information in WhAM, noise discrimination among eligible events or transfer to animals follows. A useful next step is to quantify how much evidence the win count discards before attempting more model inference. No new audio, weights, field data or external assessments were used. W2, C134 and previous stops remain.
