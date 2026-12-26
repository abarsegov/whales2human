# Which comparisons survive a change of reference?

26 December 2026 · @abarsegov with OpenAI Codex · independent code review requested in R4 for [#3007 at 1ae8e09d60c](https://github.com/abarsegov/whales2human/tree/1ae8e09d60c0527b6e4585c2728cf76afa746fa5/experiments/place-hour). [Frozen replay and challenges](place-hour-audit-plan.md) · [day subset follow-up](place-hour-label-plan.md). Same published tracks, known results. No independent recordings.

**All three primary scores and widened intervals reproduce.** The Blake comparison is well separated from half the within-recording value. At Hatteras a cutoff of 0.125 excludes a score that large by 0.009 in the pooled analysis. That exclusion does not hold across deployment omissions. The short-term comparison is much less sensitive to the choice of threshold.

| Across years | Unordered pairs | Contributing encounters | Estimate [widened 95%] | Original rule |
|---|---:|---:|---|---|
| [Blake, same hour](ph01.txt) | 18,737 recording pairs | 77 | 0.0042 [−0.0259, 0.0367] | Below half company with positive difference |
| [A, four sites, same hour](ph02.txt) | 21,475 track pairs | 194 | 0.05143 [−0.04085, 0.14966] | Undecided |
| [B, Hatteras, any hour](ph02.txt) | 79,064 track pairs | 81 | 0.00541 [−0.04872, 0.11602] | Below both cutoffs |

Blake uses m²/s² per axis. A and B use signed drift products divided by their total absolute size, dimensionless. A track is one whale label in one recording. The same individual might recur. All intervals here use the original encounter resampling and widening convention. Only the three planned comparisons have the original decision rules.

## Where the inference changes

- **Blake.** 1,876 tracks in 821 recordings. Company 0.2319 from 1,871 pairs in 44 encounters. In the same draws half company minus the across-season score is +0.1117 [0.0627, 0.1609]. Leave out each season in turn and the cross-season point estimates range from 0.0003 to 0.0082. Rounding to seconds changes no membership. A ratio of separate endpoints is not a confidence bound on a fraction of speed.
- **[Fixed threshold](ph03.txt).** With the observed near controls the fixed cutoff binds in both tests. The cutoff must strictly exceed 0.149655 for A and 0.116017 for B (rounded). So the historical benchmark being halved must exceed about 0.29931 and 0.23203 respectively. At 0.25 only B clears. At half the near controls alone both clear. Widening a two-sided 97.5% interval for each of A and B instead gives upper ends 0.1750 and 0.1395. This is a multiplicity sensitivity check. The widening calibration does not guarantee simultaneous coverage.
- **[Deployment dependence](ph03.txt).** Dropping HAT2017-509, HAT2018-381, HAT2018-501 or HAT2019-378 gives B upper limits of **0.1433, 0.1626, 0.0926, 0.1532**. Three cross the cutoff. All four point estimates lie between −0.010 and +0.026. The loss of precision does not establish a persistent current.
- **[Relative comparison](ph03.txt).** Resample the union of active encounters, keeping both sides of a comparison together. Within-encounter pairs enter once per draw of their encounter. Other pairs enter by the product of multiplicities. Use the larger widening factor for differences. Half the short-lag score minus the cross-year score is +0.1867 [0.0843, 0.3074] for A and +0.2195 [0.0876, 0.4096] for B. These are contrasts of scores, not estimates of the causal share. Repeated tracks of one animal could raise the short-lag reference. The same-recording diagnostic requires two tracks at least 12° apart in a shared minute. It also gives a positive contrast but Hatteras has only 34 such pairs in 14 encounters, equivalent by weight to 4.44. Linear widening goes beyond 1. This proxy cannot validate the historical benchmark.
- **[Selection](ph04a.txt).** Requiring a positive sperm day leaves A undecided and changes B to 0.0966 [−0.1437, 0.2965], also undecided. The same holds retaining original encounter boundaries. Only 208 of 484 Hatteras tracks remain. Of 276 blank labels, 205 are from two entire 8 kHz deployments where [days.py](whale-minutes/days.py) does not assign a class. Another 71 are unclassified at 16 kHz. None lacks a day row. A change of sample rate, year mix and precision is inseparable from this selection. There is no evidence here that the blank days contain another species.

## Small difference between text and code

The plan says different deployments, at least 30 days apart. The code groups JAX2018-494 and JAX2018-511 under 2018. Splitting them recovers 84 A pairs at the same hour. Four more Jacksonville pairs return using integer seconds at the one-hour boundary. There are no pairs between deployments exactly 30 days apart. The literal mask gives 21,563 A pairs and 0.05153 [−0.04081, 0.14975]. B is identical. Neither verdict changes.

## Replay

Python 3.12.14 and NumPy 2.3.5. From this commit's repository root, with the inherited #2986 tables at a2aac97bd and the single pinned CSV below. No original scoring program is used. The scripts reconstruct unordered pairs and draw whole runs of dates. The fingerprint is SHA-256 over successive binary SHA-256 digests of days.csv, then recording and minute gzip files per deployment in NORTH order. Use git archive or a checkout with LF line endings for the same fingerprint.

```sh
curl -fL https://raw.githubusercontent.com/abarsegov/whales2human/1ae8e09d60c0527b6e4585c2728cf76afa746fa5/experiments/place-hour/ways.csv -o ways.csv
sha256sum ways.csv
# 960447ccdb15120c27741029cdb848a47184635d14babe4bf158f087281838ec
export OPENBLAS_NUM_THREADS=1
python experiments/blake_check.py ways.csv
python experiments/shore_check.py experiments/whale-minutes replay
python experiments/shore_check.py experiments/whale-minutes stress
python experiments/day_check.py experiments/whale-minutes
```

[Blake](blake_check.py) · [other sites](shore_check.py) · [resampling](encounter_check.py) · [day restriction](day_check.py). This checks the primary analyses from derived tables. It does not reconstruct raw tracks, verify compass calibration or prove that one whale's clicks changed another's behavior. Short-lived currents and movement in response to shared conditions remain possible.
