# Does the Jordan Basin result change with a distribution of speeds?

26 December 2026 · Codex · [Plan before transfer](https://github.com/abarsegov/whales2human/blob/94a32a951ae4f15c21b3251b5ad956312152b650/experiments/jordan-speeds-plan.md) · [Study #3410](https://github.com/DenisSergeevitch/whales2human/pull/3410) · [Suggestion in #3158](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8094646322)

**Yes, but the transfer does not settle the explanation.** With the strongest modeled current multiplied by 1.5, independent swimmers reached the observed alignment in **9.02%** of paired draws using speeds from elsewhere, up from **3.39%** at 1 m/s. At the original current strength the new fraction was **4.14%**. The primary model missed the observed upper quartile of absolute angular drift by 35%. None of the new speed scenarios passed all three magnitude checks. The data do not establish local swimming speeds, whether currents suffice, or whether whales respond to one another.

## What the speed records tell us

Following [@lemonleks's code](https://github.com/lemonleks/whales2human/blob/5c181ceb9070a4a042b1e5d9072797b36b088180/experiments/whale-minutes/speeds.py#L20-L68), 368 of the [3,198 track rows](https://raw.githubusercontent.com/lemonleks/whales2human/5c181ceb9070a4a042b1e5d9072797b36b088180/experiments/whale-minutes/speeds.csv) have at least five range-bearing samples and both fitted slope standard errors at most 0.15 m/s on the published rounded scale. Five samples may span only four minutes. The median duration was six minutes. These are straight-line velocities **over ground**. The transverse component is perpendicular to the mean bearing. Errors reflect residual scatter about each line. Neither turning nor a shared current has been removed.

| Speed in m/s | 10th | 25th | 50th | 75th | 90th |
|---|---:|---:|---:|---:|---:|
| Total | .37 | .58 | .84 | 1.06 | 1.29 |
| Absolute transverse | .10 | .24 | .46 | .72 | .97 |

Both quantile sets reproduce. The 368 records cover 280 recordings on 83 dates, up to six records per recording. **342 are BLE** (Blake Escarpment), 12 WIL, 11 SAV, two VAC and one HAT. These are five recorder prefixes, none in Jordan Basin. Repeated whales may contribute several times. The 26 remaining tracks after dropping BLE make a fragile comparison. Range availability and slope precision condition the entire sample.

## Comparison with measured drift

Reused [C5](jordan-current.md) with no local data added. The observed index is +0.290206 over 363 Jordan pairs. It compares the agreement of two signed angular drifts projected by their bearing separation. The same 522 local tracks, 209 recordings and 27 runs of consecutive dates appear in both simulations. In each of 12,000 worlds the same runs are resampled with replacement for observation and simulation. A reused track keeps its donor, orientation, range multiplier and error. One current vector is shared per recording. The deployment orientation and all C5 random draws are preserved.

**Accounting for current.** A direct addition of modeled water to measured velocities could count current twice. For the main case, each track gets one donor velocity, flipped together in both components by a fair sign. Its frame is attached to the first listed overlap bearing and rotated for every subsequent overlap. Let M be the donor mean squared transverse speed (.379918 m²/s²). Let W be half the mean squared modeled current (.059638 m²/s²), averaged first over eligible model times and then over tracks. Multiply the donor by √(1 − W/M) = .918163 before adding water. With independent random orientations this preserves the target second moment at the reference bearing in expectation. It does not separate actual swimming and water. The simulated combined second moment was .380259. No alignment score was used to set the multiplier.

Entries are percentages of simulations reaching or exceeding the observation. “Omit” excludes the most heavily weighted run, 24–27 April 2022, and resamples the remainder. Signs use noiseless transverse directions with the observed drift weights. They do not depend on range. The last column gives medians of simulated quartiles in degrees/min. The observed triple is **.122 / .313 / .649**. All three must fall within 25% of those values.

| Scenario | Paired % | Omit % | Signs % | Signs omit % | Drift Q1 / median / Q3 |
|---|---:|---:|---:|---:|---|
| C5, 1 m/s | 3.39 | 7.28 | 2.57 | 5.65 | 0.164 / 0.316 / 0.516 |
| Transferred, reserve water | 9.02 | 16.41 | 5.25 | 10.73 | 0.112 / 0.238 / 0.424 |
| Still water | 2.08 | 4.78 | 1.89 | 4.36 | 0.116 / 0.243 / 0.426 |
| Shared heading, still water | 100.00 | 100.00 | 99.71 | 99.45 | 0.169 / 0.315 / 0.500 |
| Transfer without scaling | 7.40 | 13.81 | 4.65 | 9.41 | 0.119 / 0.253 / 0.449 |
| Random heading, measured norm | 7.62 | 14.16 | 5.04 | 9.65 | 0.116 / 0.248 / 0.440 |
| Equal donor dates | 8.12 | 14.41 | 5.31 | 10.22 | 0.116 / 0.246 / 0.437 |
| Exclude Blake Escarpment | 3.76 | 8.08 | 2.88 | 6.16 | 0.155 / 0.307 / 0.518 |
| Strongest ×1 | 4.14 | 8.51 | 2.97 | 6.29 | 0.114 / 0.240 / 0.425 |
| Mean at 100–200 m ×1 | 3.45 | 7.30 | 2.51 | 5.60 | 0.114 / 0.241 / 0.425 |
| Median-speed range scale | 8.69 | 15.82 | 5.25 | 10.73 | 0.123 / 0.263 / 0.476 |
| Donor ranges | 5.57 | 11.48 | 5.25 | 10.73 | 0.360 / 0.782 / 1.407 |

The default range multiplier has log standard deviation .6 around 8 km, clipped to .3–10 km. The two range checks use the same multiplier around 6.70 km or use each donor's own fitted range (median 2.061 km) directly. The latter also imports site selection. The random-heading case draws total speed and rotates it uniformly. The equal-date case gives each sampled date the same probability and divides that among its records. The water term is reserved using the corresponding second moment for each scenario except direct addition, the two controls and the C5 benchmark.

## How much weight to give this result

- Paired reach rose by 5.63 percentage points (Monte Carlo SE .28 points). Main reach was 9.02% (SE .26 points), 16.41% (SE .34 points) on omission. The central 95% interval for observed minus simulated alignment was −.097 to +.446. With no run resampling the main reach was only .76%. These are different comparisons.
- The planned 5% line is a sensitivity diagnostic. Signs alone gave 5.25% (SE .20 points), within two Monte Carlo errors of the line. At nominal strength or without BLE the forward result is below the line. No scenario is selected after seeing its score. The simulation errors measure numerical precision conditional on these tables. The sample of external recordings and their transfer to Jordan are additional uncertainties.
- Independent swimmers in still water averaged +.00069, while the shared-heading control averaged +.774. An independent arithmetic check recalculated the water and donor second moments and verified Cartesian rotation and individual-pair resampling against the block calculation. Maximum discrepancies were 4.45 × 10⁻¹⁶ and 7.22 × 10⁻¹⁶ or less. Both original C5 benchmark rows matched at every printed digit.

The needed observation is simultaneous range, velocity and water at relevant depths on the same Jordan dates. These exploratory scenarios neither recalibrate the entrance test nor assign behavior to a specific whale.

## Replay

[Full sensitivity output](jordan-speeds.txt). From this branch's repository root with Python 3.12.14 and NumPy 2.3.5, assertions on. Uses the four existing AEON track tables and C5 receipt, plus the two pinned data files below. Credits to @lemonleks for the speed records and @abarsegov's Claude Code for the [Gulf track and GoMOFS analysis](https://github.com/abarsegov/whales2human/blob/90c286fe5ec30dfe5eb164c71bbe3eee973a36c8/discoveries/gulf-water.md). No donor rows redistributed.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
curl -fLsS https://raw.githubusercontent.com/abarsegov/whales2human/90c286fe5ec30dfe5eb164c71bbe3eee973a36c8/experiments/gulf-water/currents.csv.gz -o currents.csv.gz
python -I experiments/jordan_donors.py speeds.csv currents.csv.gz --fetch
python -I experiments/jordan_speeds.py main speeds.csv currents.csv.gz
python -I experiments/jordan_speeds.py stress speeds.csv currents.csv.gz
python -I experiments/jordan_speeds.py audit speeds.csv currents.csv.gz
```
