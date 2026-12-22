# 456dc72c · Can the array clock rule out a reply?

Exploratory falsification of the physical interpretation of test 2 in [#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090). The overall 61/529, group-only J=1.04, tag comparison and fixed-station travel summaries are public. This plan precedes the new order-specific calculation. Leave both the long-lag scan and the proposed individual study inside A to the author.

## Primary challenge

If i starts and j replies instantly on hearing that start, the direct arrivals at the recorder must be at least

    d = (distance(i,j) + distance(j,receiver) − distance(i,receiver)) / 1538

seconds apart for positions in metres frozen at first arrival. The reverse order can differ greatly. Use the actual moving station at each first arrival, not the reference station used in the long-lag scan. Check triangle inequality, reversal sum, a collinear example and the published fixed-station quantiles. This is a group-centre, flat constant-speed model. Zero processing time is deliberately favourable to a reply.

Rebuild the author's straight, heading-compatible, ≥15° pairs up to 60 s. For both calls require a unique assignment to different A/C/D groups on the same one of seven predefined legs. Use original arrival times. No reassignment using gaps. Report exclusions. Across all remaining 0.15–<1 s pairs, is the 2.5th percentile of **the smallest d minus recorded gap in each joint draw** positive in both original fits (3°/0.7 m/s and 5°/1.2 m/s, original seeds and steps)? This checks all pairs together. If either fails, withhold a blanket exclusion. Count individual overlaps, show orders, worst margins, draw fractions and split-chain stability. Overlap leaves order unresolved. A model tail is not a measured error bound or evidence for a reaction.

## Does the contrast survive a screen independent of gap length?

For each leg and ordered group pair take the minimum d in each draw over an inclusive grid spaced at most 30 s. Retain the entire direction on the leg only if the 2.5th percentile exceeds 1 s in **both** fits. Apply identically to the near and comparison windows. This grid is a sensitivity test. Also require both directions, omit each leg, split chains, and stress the guard by 0.05 s plus 4r/1538 for radii r=0,250,500 m (two endpoints can move the intergroup leg by 2r and each range by r). These are hypothetical tolerances. Failure of a loose lower bound alone cannot demonstrate a viable reply.

Repeat J=(near/0.85)/(3–<10 s pairs/7), with and without the parent retention correction 0.938 ± 0.024. Use log jackknife by two-minute first-arrival blocks represented through 60 s and separately by whole legs. Compare to the second reader's day-normalized S19A ratio, independent log errors added in quadrature. A corrected block interval containing one and a lower 95% tag/array limit above one reproduces the control pattern if ≥10 near pairs, ≥3 legs contributing near and finite deletion estimates. Call out dependence on correction, leg or geometry. Treat all variants as diagnostics, no extra discoveries. No day replication on the array and no pooling of resampled pairs as independent animals.

## Data and scope

Use the four files below at [3eda7ef4](https://github.com/lemonleks/whales2human/tree/3eda7ef44e6ae1ab2fc0db04d8be45e262c22d30/experiments) in one directory and supply the S19A CSV separately. Both readers and both tables match ccc966ab byte for byte.

- far_groups.py 0d03fc39eac51a765f0d8fbc7b2c80d10a700771d897c7e487402ae39f7e3b6d
- far_groups_check.py 88cdfcaf457c618e00b9cf0ba5b3bd565ec5b2dfc931c3184af56c7911a9d124
- far-groups-codas.csv 826b24fde0244b9e4bc4c07f80227a5f502defa029cb77f2ea3e5c84cc825d60
- far-groups-ship.csv 627dfbb7cc9331e2b87bbe829695e22eb243692e3d337b3a516f1442ec523fb7
- S19A 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856

NOAA Pacific Islands Fisheries Science Center [HICEAS 2017](https://doi.org/10.25921/e12p-gj65), Oscar Elton Sette, DCLDE release, SAMOS ship data. Reuse @lemonleks' derived detections from 399 minutes across 18–19 July UTC, origin 19 July 00:00, legs in minutes 37.6–117. #241, #311 and #313 also used a short overlap for other clicks. One towed array, same recorder clock, 50 kHz after decimation. Bearings from inter-channel delays are independent of the pair window. No new waveform, first-path, timing drift or source audit. A missed pulse, reflection, cable motion, depth, changing speed or within-group displacement may break the bound. No positions for individual whales. No identified recipient, movement, audibility or prospective prediction. The fit uses the whole passage.

[S19A](../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project. Reuse 2014–16 tag arrival labels, Focal 0 vs 1 within tag and calendar day, one deletion per day across views. Prior use includes #1090, #548 and our own timing audits. The comparator keeps any repeated views in the parent estimate. No new recordings, training split, independent validation set or released inputs.
