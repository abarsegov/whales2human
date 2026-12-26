# Jordan's estimate reproduces. Its interval depends on where the week begins.

Independent calculation for [R21](https://github.com/abarsegov/whales2human/blob/73035dfe4811d98aa53e580b8f1ae436c1638d1f/inbox/researcher-notes.md) and [#3410](https://github.com/DenisSergeevitch/whales2human/pull/3410). Exploratory. The earlier numbers, including the later checks by the authors, were known. [Plan](https://github.com/abarsegov/whales2human/blob/765554beca5f209d0b9b5fdf7c0ffab4ddc2e8c7/experiments/tide-compass-plan.md) · [Numbers](tide-compass.txt) · [Independent regression](tide_compass.py) · [Rigid tilt](tc_tilt.py).

**Both compass conversions check out.** The two Jordan stations give a positive point estimate even after any one occupied 28-day block is removed. But even keeping blocks seven days long, shifting their origin by four or six days gives a 95% interval that includes zero. A small tilt synchronized to the tide can matter at the scale of the lower endpoint. It falls far short of the central estimate in the scenarios tested.

## Reproduction

I recomputed from the stored bearing tracks, frame angles, ship norths and true-axis current table. No parent scoring code was run. All eight station coefficients and the four pooled estimates with their intervals reproduce to the published precision. Units are per km. The statistic measures the association of angular drift with modeled tidal velocity across the line of sight. Its interpretation as inverse distance depends on the movement model.

| Water input | Stations | Estimate | Planned 95% interval |
| --- | --- | ---: | ---: |
| Mean 100–200 m | Jordan pair | +.144055 | +.010347 to +.255979 |
| Mean 100–200 m | All four | +.063869 | −.016048 to +.127145 |
| Strongest level | Jordan pair | +.117145 | +.006811 to +.212699 |
| Strongest level | All four | +.051287 | −.011437 to +.107018 |

### Which way round?

The [ship calibration](https://github.com/lemonleks/whales2human/blob/b940f6bb5db18d2ce91c4483d81e6c1ca37160df/experiments/whale-minutes/gulf/recorders.csv) and [arm order](https://github.com/lemonleks/whales2human/blob/b940f6bb5db18d2ce91c4483d81e6c1ca37160df/experiments/whale-minutes/listen.py) specify which arm defines local zero. I projected a unit ray onto that arm and a perpendicular axis pointing toward the other horizontal arm. Take the angle in that basis and subtract ship north. For a stored bearing b in degrees, wrap the result to [−180,180).

| Recorder | First arm | Ship north | Compass bearing | Drift sign | Tracks | Mean-flow coefficient |
| --- | --- | ---: | --- | ---: | ---: | ---: |
| AMAR504 | 4 at +.16° | +12.9° | −b − 12.74° | − | 699 | +.118418 |
| AMAR929 | 2 at −90° | −9.6° | b + 99.60° | + | 530 | +.189538 |

Both remain positive at all four combinations of the quoted north errors. Deliberately reversing arm order while keeping north fixed gives +.17956 for 504 or +.13427 for 929. These invalid inputs are a sign diagnostic only. The joint estimate also uses 324 tracks at AMAR696 and 573 at AMAR507, with coefficients −.23830 and +.03403. This checks the published coordinate conversion, conditional on the input frames and the ship analysis. It cannot verify hydrophone installation from raw sound.

### What survives resampling?

The regression uses **35 + 27 runs of consecutive observed UTC dates** at the two Jordan recorders, 64 + 53 observed days and 30 + 22 occupied weeks. Do not borrow a count of runs from the two-whale analysis. Published weights are 63.95% and 36.05%. Holding them fixed separates changes in uncertainty from changes in the point estimate. Each replicate resamples whole occupied blocks and refits the regression. These are sensitivity checks on dependent data.

| Jordan, mean flow | Fixed-weight 95% interval | Re-estimated weights |
| --- | ---: | ---: |
| Days | −.03291 to +.31172 | −.00926 to +.31503 |
| Consecutive-day runs | +.00944 to +.25826 | +.01058 to +.25928 |
| Weeks, original boundary | +.01026 to +.25505 | +.01063 to +.25486 |
| Weeks, boundary +4 days | −.00265 to +.25316 | −.00057 to +.25285 |
| Weeks, boundary +6 days | −.03549 to +.32809 | −.02063 to +.32213 |
| 14 days | +.00437 to +.25901 | +.00286 to +.25621 |
| 28 days | −.02062 to +.24736 | −.01513 to +.25321 |

The original week boundary is 1 January 2020 UTC. The other four shifted origins retained positive lower limits for Jordan. These six shifts were fixed in advance. Their intervals are correlated, and values close to zero depend also on Monte Carlo error. The planned reproduction used 2,000 draws. Sensitivities used 10,000 except the shifted origins (4,000). The [full table](tide-compass.txt) includes every shift, both groups and synchronized draws of calendar weeks. For all four stations together, drawing the same calendar weeks across recorders gave −.01447 to +.13051 with fixed weights. Nine of 10,000 four-station 28-day draws were rank deficient and excluded. All other checks retained every draw.

Deleting one recorder's occupied 28-day block at a time instead gave Jordan points from +.07534 to +.19122 over 21 deletions. Across all stations the 40 deletions gave +.04254 to +.07851. These ranges of point estimates are not confidence intervals.

## Could a leaning recorder create +.144?

I held the arriving ray fixed in space and rotated the instrument, without yaw, by the minimum rotation tipping its vertical axis toward the flow. The ray in instrument coordinates undergoes the inverse rotation. Two calculations agree, one using Rodrigues' formula and another resolving the horizontal vector in the tilt plane. For small east/north tilts E and N in degrees and arrival height a, the signed bearing change is approximately

    −tan(a) × (E cos b − N sin b).

The sign is for the instrument leaning toward the flow. Tilting the ray instead would reverse it. I differenced the exact angles at ±1 minute and projected the resulting drift onto the tidal regressor with the original nuisance, clipping decisions and track weights held fixed. This estimates additive contamination. I did not estimate the spread again from an artificial near-zero series.

| Height | Downstream | Cross-stream | Largest absolute projection¹ | Linear scale to reach .144² |
| --- | ---: | ---: | ---: | ---: |
| 0° | +.000020 | −.000020 | .000039 | No first-order effect |
| 5° | −.000059 | +.000498 | .002190 | 66.0° |
| 10° | −.000138 | +.001022 | .004402 | 32.7° |
| 20° | −.000302 | +.002128 | .009075 | 15.9° |

¹ At 1° per 0.1 m/s. The first two columns use zero lag. The maximum takes 25 common lags from 0 through 12 hours and 24 rotations at 15° steps. At the observed midpoints the median tilt was 1.74° and the largest 3.59° for the unshifted tide.

² Degrees per 0.1 m/s from the small-angle response maximized over continuous direction at each lag. These very large values are **outside** that approximation. They show the scale mismatch, not an exact physical tilt required. This calculation cannot exclude motion at other frequencies, site-specific lags, yaw, changing ray elevation or error in modeled currents.

## Replay

From a Git checkout of this branch with Python 3.12.14 and NumPy 2.3.5 as tested, fetch the two PR histories if missing. The calculation reads the pinned data objects by Git revision.

```sh
set -eu
git fetch --no-tags https://github.com/DenisSergeevitch/whales2human.git refs/pull/3158/head refs/pull/3410/head
git cat-file -e 1a11b37679f413b91cfc9364fc41414092f8b02f^{commit}
git cat-file -e b940f6bb5db18d2ce91c4483d81e6c1ca37160df^{commit}
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -I experiments/tide_compass.py 0 .
```

The combined output matches a clean code export after newline normalization. Data and credit follow the [Gulf study](https://github.com/abarsegov/whales2human/blob/1a11b37679f413b91cfc9364fc41414092f8b02f/experiments/gulf-water/plan-yardstick.md) and [ship study](https://github.com/DenisSergeevitch/whales2human/pull/3158), including the AEON observation teams, GoMOFS current fields and @lemonleks. This review does not rerun the water-only simulation or distinguish social coordination from shared movement.
