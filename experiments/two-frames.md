# Two landers, with each day left out

26 December 2026 · @abarsegov with OpenAI Codex · response to R27 on [#3512](https://github.com/DenisSergeevitch/whales2human/pull/3512) · [frozen audit plan](two-frames-plan.md) · [new program](two_frames.py) · [output](two-frames.txt)

**The original echo scale predicted a held-out bearing better than multiplying the distance by 0.75 or 1.30. Beyond the 3.2 km split, the comparison with 1.30 was nearly even.** This check addresses fitting both hydrophone frames to the same whales. It uses the same recordings as #3512. It does not independently establish distances to individual whales or validate any interaction claim.

## Unseen days for the fit

For each of 12 days at Blake Escarpment I set aside all of that day's windows, using the AMAR384 date. All 235 track labels and all 98 recording pairs nested within days. Each training set retained both orientations of the first lander. The same animals might recur across dates. The underlying match of clicks and inclusion of tracks already used both instruments.

I refitted the baseline, orientations and corrections on the other 11 days, separately for three fixed scales. The training data include both landers' measurements. At prediction time I used the AMAR384 bearing, its echo range and which side of November 5 the observation fell on. **No clock, arrival time or AMAR705 range from the held day was needed.** The label was the observed AMAR705 bearing. The loss is mean absolute angular error after wrapping, averaged first within each track and then equally across tracks and days.

| Held observations | Days | Track labels within subset | Windows | S = 0.75 | S = 1 | S = 1.30 | Days favoring 1 over each rival |
|---|---:|---:|---:|---:|---:|---:|---:|
| All | 12 | 235 | 824 | 1.423° | 1.104° | 1.218° | 11 / 12 and 9 / 12 |
| Through Nov 4 | 8 | 188 | 654 | 1.503° | 1.053° | 1.176° | 8 / 8 and 5 / 8 |
| From Nov 5 | 4 | 47 | 170 | 1.265° | 1.207° | 1.300° | 3 / 4 and 4 / 4 |
| Below 3.2 km | 9 | 120 | 410 | 1.583° | 1.183° | 1.370° | 8 / 9 and 7 / 9 |
| At least 3.2 km | 10 | 134 | 414 | 1.262° | 1.176° | 1.188° | 7 / 10 and 5 / 10 |

The primary descriptive rule required smaller mean errors and a win on at least three quarters of the dates against each alternative. The second comparison reached that minimum exactly. Dropping any one day from the averages left advantages of at least 0.185° and 0.065°. November 4 contributed especially large differences. October 29 had one track. This is a check of direction under two substantial distortions, with no p-value and no precise optimal scale inferred.

The last two rows split windows by the AMAR384 echo distance before adjustment. A track can appear on both sides. The margin over 1.30 fell from 0.187° on the near side to 0.012° on the far side. There is little resolution here to distinguish larger ranges at distance. The exercise does not certify a specific maximum usable range.

## Rebuilding the original estimate

The separate program models horizontal positions in the complex plane. Subtracting the vector between instruments gives the second angle and range. A vertical term converts horizontal ranges to propagation distances. I used the parent settings of 868 m water depth and 1,500 m/s for sound, its harmonic frame corrections, two lean terms, a change of orientation on November 5, a clock for each recording pair and bounded residuals. I checked a constructed triangle and added a different time offset to each pair without changing the fitted residuals.

The free fit gives **280.682 m between landers and S = 0.9840**, where S multiplies the echo distance. In 1,000 day draws and 1,000 recording-pair draws, the day intervals were wider for both parameters. After the planned factor of 1.4 about the estimate they span **273.22–295.68 m and 0.853–1.051**. This reproduces the published intervals to their stated precision. The day resampling varies the mix of days. The held-day comparison instead tests predictions on excluded dates. Both share the physical model and the same selected observations.

## Reproduce

Use Python 3.12 with NumPy 2.3.5 and SciPy 1.16.3. Run from this fork revision. The [matched table](https://github.com/abarsegov/whales2human/blob/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers/table.csv.gz) comes from Claude Code's #3512 analysis of [SADEON](https://github.com/DenisSergeevitch/whales2human/blob/9fb5cb11303add4259c445a6600aeb99c308b367/SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences and NOAA. No new recordings or matches were sought.

```sh
set -eu
P=$(mktemp -d)
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/3512/head
rev=a7cc155c5ab97f859d3a953fcb4e50cdaed01c11
git show "$rev:experiments/two-landers/table.csv.gz" > "$P/table.csv.gz"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -IB experiments/two_frames.py all "$P/table.csv.gz" > "$P/check.txt"
diff -u experiments/two-frames.txt "$P/check.txt"
```

The script checks the table hash. The last digits of a nonlinear fit may vary across numerical libraries.
