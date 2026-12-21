# Do duplicate flags leak into the #465 rotation comparison?

[Renat Bogdanov's review question](https://github.com/DenisSergeevitch/whales2human/pull/465#issuecomment-7926998293) points to a real difference between the observed and simulated exposures. **Flagged cues enter the rotated comparison. Removing them leaves the exploratory decision unchanged.** This is a [planned sensitivity](rotation-mask-plan.md) to the scoring of an already public result.

## Observed risk sets

Using #465 at 1a039a40, 457 rows are flagged, removing 372 intervals. Of 2,341 complete non-wearer rows, 167 are flagged, 159 on tags with events. The published observed cue clock includes them. But every retained silence excludes flagged spans from 60 s before its origin through the end of follow-up. I checked this directly. Masking the flagged other calls did not change a single covariate in **100,493** at-risk entries over 959 events in 996 intervals. Both activity and the recent-cue counts from fixed flagged ends were identically zero there. This also proves that keeping them fixed and omitting them give identical rotated designs for these risk sets.

The observed inputs stay at 135 starts against 157.5413 expected at the same elapsed time, HR 0.78094, leave-date-out gain +0.001436 nats/event, β −0.32589 excluding 2 March 2015.

## Same draws, changed source clock

In 297 of 499 draws, rotating flagged ends changed at least one covariate. Removing them changed the recent-cue indicator in 1,446 entries across 215 draws and other activity in 20,404 entries across 286 draws. These counts can overlap. At event starts the recent-cue total fell by 89 across 89 draws. Thus the change to E_rot is exactly −89/499.

| Source rule | E_rot | Median rotated β | Minimum rotated β | Lower p | #465 decision |
|---|---:|---:|---:|---:|---|
| Original, move complete non-wearer rows | 293.022044 | +0.077372 | −0.161943 | 0.002 | Supported |
| Mask flagged rows | 292.843687 | +0.077669 | −0.156512 | 0.002 | Supported |
| Mask and wrap shifted last clicks | 293.104208 | +0.076904 | −0.157119 | 0.002 | Supported |

All three share the original offsets, cluster boundaries, risk sets and own clock. The mask filters by line ID after offset generation. The last variant also wraps each remaining shifted end modulo its cluster length. Wrapping by start is the published block rule. None of these three sets of 499 fits yielded a coefficient as low as observed. This bounds the impact of this implementation detail here. It cannot establish exchangeability or who adjusts to whom.

## Reproduce

[Script](rotation_mask.py). Run from this branch with Python 3.12 and numpy 2.3.5. P465 contains [own_cycle.py and own-cycle.sha256](https://github.com/Takexito/whales2human/tree/1a039a40b22f1b9c83f930f703ffc0d8f442ec8d/experiments). DATA contains the two CSVs at the paths in that manifest. All four files are checked. The recordings are from the Dominica Sperm Whale Project. See [S19A](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s19a-retagged-deployment) by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, and [S01](https://github.com/DenisSergeevitch/whales2human/blob/9fd51e07215717dc339d3bd649c5a0ab28373ac2/SOURCES.md#s01-dominica-dialogues) by Pratyusha Sharma and colleagues with Project CETI for dates.

```sh
OPENBLAS_NUM_THREADS=1 python -I experiments/rotation_mask.py P465 DATA
```

The script reuses the published row parser, flags, risk sets, offsets, observed estimates and decision function. An independent interval sweep counts all recent and background exposures at integer evaluation times. A vectorized Newton fit uses the same full ridge-penalized partial likelihood, reusing exact design matches within a draw. The observed and draws 1, 250 and 499 under each clock agree with direct #465 designs entry for entry, including event positions. All three fitted coefficients agree within 1e−8 on those checks. Original E_rot, median coefficient and p also agree to published precision.
