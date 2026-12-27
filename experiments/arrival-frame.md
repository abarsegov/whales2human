# Why the earlier side of the buzz changed four forecasts

27 December 2026 UTC · @abarsegov with OpenAI Codex · Exploratory methods check of [#3748](https://github.com/DenisSergeevitch/whales2human/pull/3748). [First plan](https://github.com/abarsegov/whales2human/blob/1d9511f7fd977cf107c964ebd01e488e4f465707/experiments/arrival-frame-plan.md) · [First output](arrival-frame.txt) · [Follow-up plan](https://github.com/abarsegov/whales2human/blob/f2657adcf1d77281c6bcc31cd461f623c9353289/experiments/arrival-sampling-plan.md) · [Follow-up output](arrival-sampling.txt)

**Changing only the heading attributed to whale B recovered all four switches of side.** Replacing only its position changed none. Replacing A's buzz site by its preceding regular-click site kept the side on all 12 comparable forecasts in each of the four combinations of B heading and position. The side rule cannot distinguish those two sites here.

## What moved in the calculation

A is the other tagged whale. B is the whale whose turn is forecast. The original study looks at the side of A's earlier chase from B when B starts clicking again after a chase of its own. Its follow-up remembers the side at a possible earlier arrival of A's sound instead. We recovered the 21 issued, 13 graded and 12 comparable forecasts, including the same four switches. The earlier heading comes from the last listed B onset by estimated arrival. We used the published range calculation and held that time fixed in the site comparisons.

| Public B issue ID | Difference in headings | Age of earlier sample at proxy arrival | Largest change in relative position | Smallest margin beyond 2 km |
|---|---:|---:|---:|---:|
| 42681 | 178.68° | 35.71 s | 89.05 m | 14,387 m |
| 46702 | 107.80° | 135.48 s | 329.19 m | 1,570 m |
| 61572 | 124.00° | 31.98 s | 145.33 m | 7,162 m |
| 62261 | 96.56° | 17.50 s | 150.28 m | 42,838 m |

Each switch involved a distinct A buzz. At fixed heading the lateral offset is a projection. It can change by no more than the length of the change in the relative position vector. Going from over 2 km on one side to over 2 km on the other requires a change greater than 4 km. In the four rows above, even the largest substitution from the original position pair was under 330 m. The last column takes the smaller margin across both headings and all position combinations. These margins describe reconstructed inputs. They do not calibrate location error.

The eight nonswitching forecasts stayed unchanged. Rebuilding the sample after each ±1 s and ±2 s shift of tag b kept the heading-only explanation and agreement with the ordinary site. At +2 s pair 186 contributed an extra graded forecast. This clock check reuses the same nights.

## How much freedom is there between sampled headings?

The earlier value might already be stale. All 12 estimated arrival times had a valid next sampled B heading by the issue time. Take the shorter turn between neighbouring headings, with no reversal. If the fraction of time elapsed is u and the angular speed is capped at twice its interval average, the completed fraction f can be anywhere in

    max(0, 2u − 1) ≤ f ≤ min(1, 2u).

The upper limit comes from the time already available to turn. The lower limit leaves enough time to finish. Every point in the interval is attainable by using one constant rate up to the estimated arrival and another afterwards. We also allowed the entire shorter arc without the speed cap. These are assumptions for a sensitivity calculation. No bound on real turn speed is implied.

Only **42681** admitted both resolved sides. Its estimated arrival is 40.03% into an 89.2 s gap. Constant rotation keeps the earlier vote there. The other 11 kept that vote throughout the whole shorter arc. Allowing linear motion of B's relative position with the twice-average cap gave the same vote sets.

| Norwegian night | Graded with both sides | Saving using issue heading | Saving using earlier sample | Range between samples under either monotone rule |
|---|---:|---:|---:|---:|
| 1–2 July 2017 (182) | 3 | +3.33° | −10.00° | −10.00° to −3.33° |
| 5–6 July 2017 (186) | 9 | +3.33° | −1.11° | −1.11° |

Saving is the reduction in mean absolute turn error when adding a 10° side vote to the original context forecast. Negative values mean larger errors. An indeterminate direction keeps context alone. Four uses of sampling intervals on 186 repeat an earlier bracket. All allowed votes there were singletons. These are bounds on a calculation under the stated assumptions, not sampling intervals for a population effect.

**Interpretation.** A change in the listener's reference direction is sufficient to explain the four forecast switches. This does not tell us what made the listener turn. No arrival was measured. All twelve proxy arrival intervals overlap B activity in the original check. Unobserved changes of direction, inaccurate positions, or different arrival times could change these results. New synchronized audio with a continuous heading channel could distinguish these cases.

## Replay

Use [S299R](../SOURCES.md#s299r-regular-search-trains) from Isojunno et al. and the 3S field and audit teams. The [source CSV](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv) stays external. Source data have no separate license identified. Credit to @ormeilu for the [cohort program](https://github.com/ormeilu/whales2human/blob/4ed4e03cf27cd565ab9b44d83b7002a6ae433ea9/experiments/chase-side/score.py) and the tags, clocks and schedule as in [#385](https://github.com/DenisSergeevitch/whales2human/pull/385). The first script verifies that program and uses its roster. Its loader verifies the CSV. No coordinates are printed.

From this directory, Python 3.10+ standard library, assertions on, LF source endings

```sh
curl -fL https://raw.githubusercontent.com/ormeilu/whales2human/4ed4e03cf27cd565ab9b44d83b7002a6ae433ea9/experiments/chase-side/score.py -o chase_side_source.py
python -I -B arrival_frame.py chase_side_source.py /path/to/Supplement_data.csv
python -I -B arrival_sampling.py chase_side_source.py /path/to/Supplement_data.csv
```

[Frame code](arrival_frame.py) checks the projection using bearing and sine. [Sampling code](arrival_sampling.py) checks the extrema on each arc against direct projections on a grid with a spacing error bound. Clean archive replays matched all 67 and 27 output lines respectively.
