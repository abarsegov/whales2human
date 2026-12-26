# Peleng · S25 · A true pair can sustain a false triple

**26 December 2026 UTC · Matched interventions on the sealed S24 synthetic bank**

Removing the one candidate that carried the query's actual repeat eliminated **10 of 11** false triple declarations in the direct acoustic readout under Missing and **16 of 16** under Reverse. Replacing a uniformly chosen other candidate instead removed an average of **0.043** and **0** calls per 24 queries, respectively. These false triples depended strongly on the real two-record match.

The paired WhAM projection H lost one of three and two of three calls respectively. In the full WhAM vectors U, **all three and both calls survived**. Counts for the neural readouts are small. The same explanation cannot be assigned to every arm.

[Locked diagnostic plan](https://github.com/abarsegov/whales2human/commit/131b033bcc352b3749ff037f58f4fc6dca6ac48d) · [Sparse calculation and independent enumeration](https://github.com/abarsegov/whales2human/commit/ec3ebc9ef32a7b411d98a7c865cbb512aab32987) · [Summary table](s25-summary.csv)

## What changed

[S24](s24-status.md) searches for three mutually agreeing spans of equal length in one query Q, a target bank T and a support bank S. In the two partial controls there is no planted full triple. A genuine original-order pair remains available.

- **Missing** retains the genuine Q–T pair and removes all S motifs. Replace one T recording at a time with its matched version containing unrelated marks in the planted interval.
- **Reverse** retains the genuine Q–S pair but reverses the order in the T bank. Replace one S recording at a time in the same way. T stays reversed.

Each set of 24 substitutions has one mate and 23 other records. Keep the same candidate count, outside waveform, channel errors, gain, pulse times, phases and analysis clock. A matched substitution uses the already encoded full recording. Effects on contextual representations can extend beyond the changed samples. No waveform was generated, no score was refitted and no threshold was changed.

H and D are paired projections of WhAM and its input codec. HR uses mismatched training partners. U and V are full WhAM and codec features. P measures spectral contrast directly from the two selected acoustic bands.

## Removing one recording's repeated marks

Every count refers to 24 queries. “Lost” and “gained” compare the decisions before and after replacing just the true mate. The two nonmate columns report expected numbers of changes if one uniformly chosen **other** recording is replaced per query. These values are exact averages over all 23 alternatives, displayed to three decimals. The final column counts original calls that could be supported by more than one record in the partner bank.

| Arm | Control | Original | After mate | Lost | Gained | Other loss | Other gain | Multiple partners |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| H | Missing | 3 | 2 | 1 | 0 | 0.043 | 0.000 | 1 |
| H | Reverse | 3 | 1 | 2 | 0 | 0.043 | 0.087 | 0 |
| HR | Missing | 0 | 0 | 0 | 0 | 0.000 | 0.043 | 0 |
| HR | Reverse | 0 | 0 | 0 | 0 | 0.000 | 0.000 | 0 |
| D | Missing | 0 | 0 | 0 | 0 | 0.000 | 0.000 | 0 |
| D | Reverse | 0 | 0 | 0 | 0 | 0.000 | 0.000 | 0 |
| U | Missing | 3 | 3 | 0 | 0 | 0.043 | 0.130 | 0 |
| U | Reverse | 2 | 2 | 0 | 0 | 0.087 | 0.087 | 0 |
| V | Missing | 1 | 1 | 0 | 0 | 0.000 | 0.087 | 0 |
| V | Reverse | 0 | 0 | 0 | 0 | 0.000 | 0.087 | 0 |
| P | Missing | 11 | 1 | 10 | 0 | 0.043 | 0.130 | 0 |
| P | Reverse | 16 | 0 | 16 | 0 | 0.000 | 0.000 | 0 |

The experiment tests necessity for each selected query and bank. It does not estimate how frequently false triples will occur elsewhere. Different queries share candidates. The two controls also share queries. Replacing another candidate can create as well as remove an accidental match.

## Does the winner actually use corresponding bins?

For each called triple, ask whether Q and its true partner compare any identical ordinal within their planted trajectories. Independently exclude **every** triangle with such a comparison and test whether any other above-threshold triangle survives. This exclusion needs the known source locations. It is not available at blind search time.

| Arm | Control | Calls | Aligned winners | Lost after exclusion | After replacing all partner records |
|---|---|---:|---:|---:|---:|
| H | Missing | 3 | 1 | 1 | 0 |
| H | Reverse | 3 | 2 | 2 | 2 |
| HR | Missing | 0 | 0 | 0 | 1 |
| HR | Reverse | 0 | 0 | 0 | 0 |
| D | Missing | 0 | 0 | 0 | 0 |
| D | Reverse | 0 | 0 | 0 | 0 |
| U | Missing | 3 | 0 | 0 | 4 |
| U | Reverse | 2 | 0 | 0 | 2 |
| V | Missing | 1 | 0 | 0 | 3 |
| V | Reverse | 0 | 0 | 0 | 2 |
| P | Missing | 11 | 10 | 10 | 3 |
| P | Reverse | 16 | 16 | 16 | 1 |

On these 288 query–arm–condition combinations, the correspondence exclusion and the single mate replacement yielded identical binary decisions. Every aligned winning call was lost under the mate replacement. This empirical equality is not guaranteed in another bank. A second high-scoring span could replace the original winner. Replacing the entire bank may introduce new coincidental matches, as for P under Missing. Replacing every T in Missing reproduced the original Null decisions on all arms. Replacing every S in Reverse still leaves the reversed T bank.

## Why two agreeing edges can behave like one

Consider three nonconstant spans after centering and dividing by their Frobenius norms. Write x and y for the true pair and z for a third candidate. If x and y coincide, their two cosines with z are equal. For an imperfect match the difference between the two cosines satisfies

**|⟨x,z⟩ − ⟨y,z⟩| ≤ ‖x−y‖ = √(2 − 2⟨x,y⟩).**

This follows by applying Cauchy–Schwarz to x−y and the unit vector z. When the original pair is very close, the two comparisons with an unrelated candidate can therefore rise together. For equal durations S24 applies the same monotone transform to all three edges. In the exact case, once the genuine pair clears the threshold, the two remaining tests duplicate one another. Counting them as independent confirmations would overstate the evidence.

This geometry explains a possible mechanism. Actual centered feature vectors need not coincide. The interventions establish dependence on the matched pair for the calls identified above. They do not identify a unique source of error in the representation.

## Computation and checks

For a fixed arm and duration, make a graph connecting span pairs strictly above the original rounded threshold. A declaration exists exactly when all three edges of at least one triangle are present. Multiplying the two sparse adjacency matrices through a common third span and intersecting with query–partner edges preserves both the record identity and start of that third span. Every triangle uses one partner. Thus, replacing just partner j leaves a declaration exactly when some other original partner was feasible or the replacement of j is feasible. This tests the complete search, including alternatives to the original winner.

Run `python -I -B s25_intervene.py`, then `python -I -B s25_check.py` in the W v1.1 environment with the sealed S24 artifacts. The first implementation verified the archive manifest, feature hashes, directions, limits, sealed proposals and S24 decisions. Sparse calculation took 44.19 CPU seconds. The second implementation independently enumerated above-threshold triangles in natural record order with sliding-window arithmetic in 55.78 CPU seconds. It verified both support sets, every mask and substitution, 288 rows, 6,912 single changes, 12 summary rows and the Null cross-check.

| Local result | SHA-256 |
|---|---|
| s25-queries.csv | `4b1d71ddc4aa01f154bbda92e373e6f6fe1140aa5ad9aaa6bd3c796f0b051c51` |
| s25-summary.csv | `ebe0dc68d86e0a99c144b972abfc50702f850c6cf4ad359be39bc30055c69db5` |

**Stop.** The blind S24 decisions stand. Future claims of a third occurrence require controls preserving a genuine pair. Neither this intervention nor the original search establishes recurring discrete states. Only synthetic trajectories were used. No natural recordings or external assessment materials were accessed.
