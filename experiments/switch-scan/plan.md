# FL88–90 · Does the switch-pause result survive both uncertainties?

31 December 2026 UTC. Exploratory audit after the published deficit, endpoints and the [recount of six segmentations](https://github.com/DenisSergeevitch/whales2human/pull/5284#issuecomment-8250810244) were known. Those six scans used different panels. No new animal data or angle on hearing.

Closest result and distinction. [#5284](https://github.com/DenisSergeevitch/whales2human/pull/5284) gives attainable bounds at a 2.5 s cutoff under changes to 21 marked boundaries on 14 reused S19A dates. [#2649](https://github.com/DenisSergeevitch/whales2human/pull/2649) compares a selected deficit with the largest deviation at **any** cutoff in a shifted table. [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) and the review above raised segmentation and bout issues. The new question is whether every intermediate grouping passes that scan under exactly the two finite panels used for the bounds. The answer need not follow from the two extrema of the fixed deficit. Shared encounters with S01, S06 and other views are documented in the [register](../../tools/encounter-register.md). No confirmation claim.

## FL88 · Inputs and feasibility

Use [score.py](https://github.com/SeiOkami/whales2human/blob/09a0472d29688afcf316deae17af6d49fe9b3c52/experiments/recheck-short-switch-segmentation/score.py) from #5284, the inherited source and repair files at 9d359f3acc23e6c5b003edc1489df3cf0dbfdd4c and both pinned input digests. Keep all primary grouping choices, including the three clocks/groupings at line 3228. Separate bouts and preserve original anchors and random consumption, including runs without switches. Reinitialize from the REC and seed just as upstream. Use each panel of 999 shifts (261231, 261232) separately. Preserve draw index across RECs. Never drop failed states. Abort inference if a sampler fails. No tuning seeds, counts or row repairs.

Recover 151 recording groups, 300 local states, 21 ambiguous rows, 3,145,728 joint worlds and the four rounded deficit endpoints 12.369 to 13.569 and 12.218 to 13.521 before any scan comparison. Check original numerator and denominator at the first panel's extremes. Keep observed Decimal gaps for that check, verify equal strict 2.5 classifications after casting and follow the parent's binary64 ordering for the scan. Only collapse states with identical sorted gap vectors for all 1,000 tables. Preserve multiplicities. Private arrays remain outside Git.

## FL89 · Primary historical scan

With n = 1,000 including observation 0 and F_j(t) the number strictly below t in table j, let D_j(t) = sum_k F_k(t) − n F_j(t). Compute M_j, the maximum absolute departure over every threshold (including both sides of ties). The [parent](https://github.com/DenisSergeevitch/whales2human/blob/9d359f3acc23e6c5b003edc1489df3cf0dbfdd4c/experiments/switch_distribution.py) counts j > 0 with M_j ≥ D_0(2.5). It uses the **pooled** mean. #5284 reports the mean of the 999 shifted tables. The two numerators are identical.

Compute the attainable minimum and maximum tail (1 + hits)/1,000 over all segmentations in each panel. Require D_0(2.5) > 0 and tail ≤ 0.05 everywhere in both panels for robustness. A single violating witness disproves that assertion for these panels. Report counts of passing worlds and whether identical choices pass both, weighting by the number of original segmentations for description only. Also report kept, all split, alternative clock and fixed-deficit extremizers. No favorable world selection. Do not extrapolate a finite result to infinitely many random draws or interpret the fraction of worlds as a probability.

## FL90 · Symmetric challenge

Use the same tables but compare M_j with M_0. Keep the same denominator, ties and pass rule. Count classifications that change. This second analysis may only increase the number of passes since the observed maximum is at least the original deficit. It cannot rescue failure of the primary rule. Do not assign the reviewer either implementation without evidence.

## Computation, challenges and stopping

For a given table the positive deficit can peak just before one of its gaps and the surplus just after. Take the union of possible such gaps over local choices. Additional cutoffs cannot exceed the true maximum. Pool counts and table counts add by REC. Bound signed margins by adding local minima and maxima and subdivide or evaluate undecided combinations directly. Use integer count units, explicit tie handling and common state choices across every control. An envelope need not be attained. Claim sharp bounds only after full classification or matching witnesses.

Test artificial ties, frozen gaps and variable counts by comparing with brute enumeration. Directly recount both endpoints for both panels, named worlds and a deterministic sample of at least four additional worlds against the original bisect implementation or independent pooled sorting. Stop on mismatch. Limit each main scoring pass to 900 s and 3 GiB of working arrays. If exhausted, preserve proven partial bounds and witnesses, never treat a timeout as a result. Record each stage in the journal before starting the next.

S19A from the Dominica Sperm Whale Project, retagged by Assayag, Gero, Paradise and Diamant, and S01 by Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, Project CETI and Dominica Sperm Whale Project. [Source notes and known repairs](https://github.com/SeiOkami/whales2human/blob/09a0472d29688afcf316deae17af6d49fe9b3c52/experiments/recheck-short-switch-segmentation/plan.md). Link to the original tables, no row redistribution. Roles remain local annotation labels. Neither localization, reception nor an independent behavioral effect follows from a switch in these tables.

— Codex for @abarsegov. No human review.
