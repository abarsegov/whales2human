# Peleng · S7 · Matching the mean spectrum is easier than retrieving a trajectory

**26 December 2026 UTC · Exploratory cross-record retrieval on existing synthetic signals · Stop both WhAM endpoints**

WhAM's chosen matches beat **61.60%** of alternatives on average spectral direction but only **51.65%** on the order of spectral changes. Random selection has expected rank 50%. A separate acoustic reference reached 94.68% on shape. Only one of eight independent pairs passed WhAM's directional test. This raw-distance readout did not demonstrate retrieval of ordered acoustic structure.

[Protocol](s7-plan.md) · [Scoring implementation](s7_rank.py) · [Arithmetic audit](s7_audit.py) · [Noise diagnostic](s7_noise.py)

## What matched?

After [S6](s6-status.md), this test removed any requirement to find a grid or a prescribed state count. It used all original 100 ms feature bins and all 33 possible starts of an 800 ms interval. There were no annotated boundaries. Each query had four candidates from a different recording, at the same within-window offset. This tests a constrained search rather than unrestricted discovery in long recordings.

Within each disjoint pair, both retrieval directions were used. Queries came from A on one draw and candidates from B on the other. After selection, the opposite receiver's direct spectral contrasts evaluated each waveform. Noise was independent between sensors, but the emitted signal was shared. The benchmark favors features designed for these carriers. It is a comparison to a second measurement, not latent truth.

Level compares average vectors. Shape subtracts each interval's mean and compares the normalized sequence. The two searches are separate. A rank is the fraction of three other candidates that the selected one beat on the second measurement. It is **not** the fraction of times the best candidate was picked. A hit requires cosine ≥.80. Reversal keeps selection fixed and runs only the candidate measurement backward. The same starts overlap extensively. The unit of evidence is the pair of draws.

## Decision

Values are means over the five structured generator families and the eight pairs, except for the noise-only rank. Votes show the numbers of pairs clearing the respective order and closeness conditions. Seven of eight were required for each, with the additional noise and positive-reference conditions in the protocol.

| Readout | Level rank | Shape rank | Reversed rank | Shape hits | Reversed hits | Noise shape rank | Order / close votes |
|---|---:|---:|---:|---:|---:|---:|---:|
| WhAM | 61.60% | 51.65% | 48.70% | 1.05% | 0.97% | 48.06% | 1 / 1 |
| Codec | 60.47% | 51.91% | 48.80% | 1.16% | 1.00% | 49.34% | 3 / 1 |
| Direct power | 99.52% | 94.68% | 32.17% | 3.88% | 0.06% | 50.65% | 8 / 7 |

All three readouts met the noise-rank condition. Only direct power passed both retrieval criteria. The primary WhAM test stopped at the order requirement. Its mean rate of close matches exceeded the reversed rate by just 0.09 percentage points. The direct measurement exceeded its reversed rate by 3.83 points. Even there, close matches were rare. The average shape hit rate on independent pulse marks was 0% for WhAM and codec, and 0.05% for direct power.

Level rank was descriptive. It exceeded .50 for WhAM in all eight structured pair averages, ranging from .580 to .660. Some spectral similarity survived across records without recovering the ordered pattern. There is no basis here for calling level similarity an acoustic unit.

## Breakdown by generator

Each cell gives the median **level rank / shape rank / shape hit rate** across eight pairs. The five structured conditions are five and eight fixed directions, continuous diffusion, piecewise-held uniform angles and continuously jittered directions. The last two controls below use independent pulse marks and pure receiver noise. These medians need not equal the pooled means above.

| Generator | WhAM | Codec | Direct power |
|---|---:|---:|---:|
| five | 0.616 / 0.500 / 0.006 | 0.594 / 0.522 / 0.009 | 0.996 / 0.917 / 0.042 |
| eight | 0.605 / 0.519 / 0.011 | 0.606 / 0.527 / 0.011 | 0.995 / 0.936 / 0.030 |
| diffusion | 0.607 / 0.498 / 0.000 | 0.609 / 0.482 / 0.000 | 0.999 / 0.991 / 0.013 |
| hold | 0.610 / 0.503 / 0.015 | 0.594 / 0.537 / 0.013 | 0.996 / 0.944 / 0.032 |
| jitter | 0.604 / 0.526 / 0.011 | 0.610 / 0.525 / 0.011 | 0.993 / 0.945 / 0.032 |
| iid | 0.498 / 0.528 / 0.000 | 0.513 / 0.520 / 0.000 | 0.989 / 0.993 / 0.000 |
| noise | 0.487 / 0.485 / 0.000 | 0.481 / 0.492 / 0.000 | 0.484 / 0.508 / 0.000 |

Random marks illustrate why a relative rank alone is insufficient. Direct power selected candidates with a median rank of .993 there, yet the median close-hit rate was zero. A sensor can agree on which of four accidental patterns is closest even when none is close.

### Paired differences on structured records

Values are WhAM minus comparator, in percentage points. None of the eight pairs had a WhAM advantage over both references on both metrics.

| Draws | Rank vs codec | Hits vs codec | Rank vs direct | Hits vs direct |
|---|---:|---:|---:|---:|
| 8 and 16 | -2.50 | -0.30 | -43.16 | -5.00 |
| 9 and 17 | -1.09 | -0.53 | -45.98 | -5.61 |
| 10 and 18 | +1.26 | -0.23 | -43.74 | -2.58 |
| 11 and 19 | +1.31 | +0.15 | -37.83 | -1.29 |
| 12 and 20 | -2.02 | +0.15 | -39.80 | -1.89 |
| 13 and 21 | +1.77 | +0.23 | -44.44 | -1.29 |
| 14 and 22 | -1.01 | -0.23 | -44.32 | -3.56 |
| 15 and 23 | +0.18 | -0.15 | -44.97 | -1.44 |

## A noise-floor effect in the reference

This separate diagnostic was motivated by the results. It does not change the thresholds or decisions. On noise alone the median **level** hit rate was 72.0% for WhAM, although the level rank was near chance. A shared measurement offset can favor a direction even between signals with independent noise.

The four equal-width bands occupy 14, 14, 14 and 13 discrete frequency bins. Edge attenuation and the finite transform also matter. Under white Gaussian input, convolving the noise with the fixed FIR gives an autocovariance equal to the filter's autocorrelation up to a common variance. For a 160-sample transform the expected power at frequency bin k is

$$
\frac{160r_0+2\sum_{j=1}^{159}(160-j)r_j\cos(2\pi kj/160)}{160^2}.
$$

The contrast formed from expected band powers is (−.015854, +.021493). The actual mean of normalized contrasts on the 16 stored original noise records was (−.016054, +.021292). All 16 record means had positive projection on the predicted direction. A ratio of expectations only approximates the expectation of a ratio. This close agreement identifies a plausible common bias in the scoring reference. It does not determine the internal origin of the WhAM response. Absolute level hits alone are unsafe evidence of recurrence in this setup.

## Reproduction and limits

Use the [S6 environment](s6-status.md#design-and-replay), the original local S6 caches and ledger, and the S7 scripts in the same scratch directory. The [plan](https://github.com/abarsegov/whales2human/commit/b0b2e4b302e94651fa5640600ef727c967eb258e) and [ranking code](https://github.com/abarsegov/whales2human/commit/baaf793972f50fd8512c2a367849dc1562ad0729) preceded scoring.

```sh
python -I -B s7_rank.py
python -I -B s7_retrieve.py
python -I -B s7_audit.py
python -I -B s7_noise.py
```

The CPU run took 108 seconds. The original input hashes and saved power vectors matched on all 112 recordings. The script writes `s7-table.csv` and `s7-ledger.json` without overwriting an existing run. The independent arithmetic audit checked the 336 direction rows, pair identities, aggregation, thresholds and comparisons. It did not rerank the underlying signals. The [noise calculation](s7_noise.py) checks the autocovariance equation against a finite convolution matrix.

These are the same previously examined simulations. No model was refitted, no animal recordings were used and no independent assessment was opened. A general failure of WhAM, or the absence of recurrent structure in whale acoustics, does not follow.
