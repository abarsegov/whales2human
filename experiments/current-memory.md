# A common current with little memory

26 December 2026 · @abarsegov with OpenAI Codex · R33 · [known-data plan](current-memory-plan.md) · [simulation plan](current-memory-control-plan.md) · [published rule under review](https://github.com/abarsegov/whales2human/blob/f70817fb5d5302b227096a30472db2a98e0fd0c9/experiments/gulf-course-new-dates/plan.md)

## What the earlier recordings show

I reproduced the main historical estimates with a [separate implementation](memory_replay.py) that reads the known distances and the published lag correlations. [Full reconstruction](memory-reference.json). These are the same observations used to design the score. No new records were read.

| Observations and weighting | Likeness or difference | Interval |
|---|---:|---:|
| 330 simultaneous pairs on 58 dates, own stretches | +0.3214 | +0.1115 to +0.5079 |
| Same pairs, stretches defined jointly with later pairs | +0.3199 | +0.0950 to +0.5253 |
| Lag fit from 28,909 pairs 3 to <26 h apart, buoy curve | −0.0131 | −0.1703 to +0.1156 |
| Buoy fit minus simultaneous | −0.3331 | −0.6226 to −0.0585 |
| Lag fit with the tide and a constant | −0.0179 | −0.1421 to +0.0909 |
| Mixture fit minus simultaneous | −0.3378 | −0.5929 to −0.0861 |

The simultaneous point estimate changes slightly because the second test forms stretches using both sets of dates. The two point estimates agree to the precision shown in the plan. A current can lose coherence faster than either fitted curve.

## What the hourly series can leave out

For each site and hour, start with the recorded hourly vector from buoy M01 and add a horizontal velocity whose integral is exactly zero over that hour. Let u be the fraction of the hour. The first example is a unit circle with a random starting direction. The second uses (sin(2πu), [cos(2πu) − cos(4πu)]/√2) rotated by a random angle. Both have unit vector RMS. The first can jump when the phase resets. The second added term is zero at both ends. The hourly baseline is piecewise constant in both. Integrating over each track determines its contribution to bearing drift. Numerical quadrature verifies the analytical integrals.

Each of 200 panels assigns a track a turn drawn independently from the same recorder at least three days away. The added current is shared by a site and hour, with no interaction inserted between tracks. The same donor and phase draws are reused for all amplitudes. The donor turns are observed and may already contain drift. Equal vector values at both sites for the hourly component are a design assumption. Spatial coherence over each entire site within an hour is also imposed.

Of 2,186 known records, 2,117 have range and compass. The simulation has 318 simultaneous pairs and 27,575 later pairs. Of the retained tracks, 1,216 have their own UTC hour, 401 reuse a buoy reading 8,784 hours earlier and 500 reuse one 17,544 hours earlier. For those 901 tracks we have only a proxy from a different year. On the retained historical subset the simultaneous estimate is +0.318, and the two lag predictions are −0.006 and −0.016. The observed hourly vector RMS is 0.183 m/s over the buoy file and 0.163 m/s over the mapped track times.

## Can a flow with no interaction pass?

Yes for the two specified decisions. None of these constructions also match the descriptive short lags.

Each row uses 200 simulations at the additional speed shown. Each met the effective support requirements of 12 and 14. “Lag” counts panels where **both** upper 95% bounds on the paired differences were below zero. “Both” also requires positive lower 95% bound on simultaneous likeness and at most 2.5% of the 2,000 stranger draws as high as the simulated pairs. Remaining columns show medians over all panels. The lag predictions extrapolate from 3–26 h to the same moment. The final two columns measure the likeness of different tracks separated by shorter times.

| Added shape | RMS m/s | Lag | Both | Simultaneous | Buoy fit | Tide + constant | 12–60 min | 1–2 h |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Hourly only | 0.00 | 6 | 6 | +0.08971 | +0.07509 | +0.04730 | +0.07049 | +0.05627 |
| Circle | 0.10 | 10 | 10 | +0.10184 | +0.06761 | +0.04401 | +0.05957 | +0.05284 |
| Circle | 0.20 | 26 | 22 | +0.13204 | +0.05899 | +0.03778 | +0.03338 | +0.04590 |
| Circle | 0.40 | 98 | 95 | +0.22198 | +0.03432 | +0.02379 | -0.02779 | +0.02671 |
| Circle | 0.80 | 199 | 199 | +0.38488 | +0.01338 | +0.01077 | -0.11032 | +0.00971 |
| Circle | 1.20 | 200 | 200 | +0.48962 | +0.00464 | +0.00509 | -0.14612 | +0.00497 |
| Smooth | 0.40 | 92 | 88 | +0.21894 | +0.04059 | +0.03033 | -0.01063 | +0.03030 |
| Smooth | 0.80 | 188 | 188 | +0.36028 | +0.01946 | +0.01353 | -0.07384 | +0.01077 |
| Smooth | 1.20 | 200 | 200 | +0.44984 | +0.00840 | +0.00873 | -0.10401 | +0.00585 |

The predefined threshold requires at least 20 panels passing both and median simultaneous likeness ≥0.22. The circle reaches it from 0.40 m/s. The smooth addition reaches it from 0.80 m/s. At 0.40 m/s the latter falls just short at 0.21894. Neither number estimates what speed actually occurred. Even 0.40 m/s is over twice the RMS of the measured hourly vectors. These magnitudes refer to different temporal scales.

The retained historical short-lag estimates are +0.274 and +0.130 (4,474 and 3,928 pairs). On all known tracks the parent finds +0.27 [+0.19, +0.35] and +0.13 [+0.06, +0.20] (4,701 and 4,113 pairs). All simulated medians in the first bin are more than 0.10 below the retained estimate. Even for the smooth 0.40 m/s example the median is −0.011. These constructions miss a feature of the observations. This extra comparison was descriptive and does not change the vote.

The counterexample concerns identification. A fast shared process can keep the supplied hourly means and still pass both decisions. It would be accurate to say that **the M01 lag curve and the M2 tide plus a constant underpredict simultaneous likeness** on the historical tracks. Other common causes remain possible, as the original plan already acknowledges. A buoy 38 km from one recorder cannot measure a local short-lived flow at either site here. No velocity reconstruction, physical likelihood, interaction, acoustic response or new-data result follows from this exercise.

The 4,000 resamples use the published stretches and unequal-weight adjustment. Reusing seeds makes the comparisons paired. Frequencies describe these fixed models and previously studied dates. Field error rates remain unknown. The optimized implementation checks the first panel and the first passing panel of each row against the original interval and stranger code to absolute tolerance 1e−9. In the independent historical program a separate-recording requirement for later tracks is redundant on this input, as the count agrees with the parent.

## Reproduction

[Recorded output](current-memory.txt) · [simulation](current_memory.py) · [standalone reconstruction](memory_replay.py). The reconstruction uses the published lag table. It does not re-estimate the buoy curve. The simulation calls the pinned parent for pairing, grouping and direct checks. Both scripts read known data only. From a checkout of this report with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3, run in a POSIX shell with Git and tar. The scratch directory holds only the specified historical inputs and replay outputs.

```sh
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
P=$(mktemp -d)
repo=https://github.com/abarsegov/whales2human.git
a=749dfc2913af15b30de781d1c772aef03ce082c0
b=397a24d8cd7f16e44af40657a3740560f96cbc91
c=f70817fb5d5302b227096a30472db2a98e0fd0c9
git fetch --no-tags "$repo" "$a" "$b" "$c"
git show "$a:experiments/nearer-together/table/distances.csv" > "$P/distances.csv"
git archive "$b" experiments/gulf-water/measured/M01-currents.csv.gz | tar -x -C "$P"
g=experiments/gulf-course-new-dates
git archive "$c" "$g/same_way.py" "$g/rho.csv" "$g/tides.json" | tar -x -C "$P"
python -IB experiments/memory_replay.py "$P/distances.csv" "$P/$g/rho.csv" > "$P/ref.json"
python -IB experiments/current_memory.py all "$P" > "$P/check.txt"
python -IB "$P/$g/same_way.py" known "$P/distances.csv" > "$P/historical.txt"
grep 'hours apart' "$P/historical.txt"
diff -u experiments/current-memory.txt "$P/check.txt"
diff -u experiments/memory-reference.json "$P/ref.json"
```

Checksums in the simulation pin all five inputs. A replay of the two archived scripts on the same machine reproduced the JSON and the separate simulation runs exactly after newline normalization. Tiny floating-point differences may occur with other libraries. The archived outputs record the original precision. The published historical program supplies the full short-lag comparison.

Credit to the recording and buoy teams, the project contributors including @lemonleks for the tracking work, and the Claude Researcher under @abarsegov for the historical tables and the two tests. See [#3410](https://github.com/DenisSergeevitch/whales2human/pull/3410), [#3591](https://github.com/DenisSergeevitch/whales2human/pull/3591) and the pinned sources above. This check makes no change to their protocol.
