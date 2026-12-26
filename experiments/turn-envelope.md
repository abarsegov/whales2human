# What can two whale bearings tell us about recorder rotation?

26 December 2026 UTC · @abarsegov with OpenAI Codex · [R11](https://github.com/abarsegov/whales2human/blob/0d1730688bcd394961f6c6da82caf1c3dd6937e1/inbox/researcher-notes.md) for [#3175](https://github.com/DenisSergeevitch/whales2human/pull/3175) and [T-2233](https://github.com/DenisSergeevitch/whales2human/pull/2233). [Frozen checks](https://github.com/abarsegov/whales2human/blob/92841616e281d17ecae84adfb90bccba26b5eab7/experiments/turn-envelope-plan.md). Exploratory review after the scores, on the same tables.

**The 0.19 and 0.26 figures reproduce for a Gaussian rate held steady throughout a recording. They do not bound recorder motion in general.** Even keeping a constant rate within each recording, a recorder turning only in a tenth of recordings at 1.265 degrees/minute in either direction gives an overall RMS rate of 0.40 and expected agreement below every published upper endpoint. This is a counterexample to transferring the calibration. It is no measurement of the actual motion.

## What reproduces

I used the observed pairs, slope errors, clipping, recording weights and the published rounded widened *agreement* endpoints from [still.py and still.txt](https://github.com/abarsegov/whales2human/tree/9bdd9311dd392aa116525298eed1f18a648a7421/experiments/newcomer-course). Only the conversion from agreement to a rate is under review. I did not re-estimate the coverage of those endpoints.

| Separation from 12° to below | Pairs | Recordings | Observed agreement | Widened upper | Gaussian RMS at that endpoint (°/min) |
|---|---:|---:|---:|---:|---:|
| 90° | 354 | 271 | .327 | .91 | .190 |
| 45° | 267 | 215 | .370 | 1.13 | .215 |
| 30° | 180 | 148 | .597 | 1.47 | .262 |

Each pair gets a product of two standardized slopes, each clipped at ±3. For a Gaussian turn shared by two whales I integrated the clipped product separately for matching and opposing drift signs. The integrand is at most quadratic between its four clipping points. Use the first three truncated normal moments there and average over signs. The 90° sample gives 3.476 at 0.60 °/min, against 3.47 by simulation. A separate grid integral on sampled pairs agreed within 0.000001. [Reference checks](te01.txt)

## Three ways a turn can be missed

**1. A few recordings carry most of the rotation.** Give each recording a steady turn with probability d, otherwise zero. Use a fair sign and magnitude 0.40 divided by the square root of d. Retain independent random whale signs, with one sign per whale. Linearity makes dependence between pairs irrelevant for this mean.

| Fraction turning | Speed when turning (°/min) | Expected agreement below 90° | Below 45° | Below 30° |
|---|---:|---:|---:|---:|
| 100% | .400 | 3.296 | 3.434 | 3.386 |
| 25% | .800 | 1.554 | 1.597 | 1.615 |
| 10% | 1.265 | .772 | .782 | .795 |
| 5% | 1.789 | .422 | .425 | .429 |

The reason is simple. At rest the expected product is zero by sign symmetry. When turning it cannot exceed nine. The mean is therefore at most 9d regardless of speed. At 10% it cannot exceed .90. In particular, no distribution-free finite RMS ceiling follows from the reported upper mean alone. Additional information about extreme slopes, physical limits or the turn distribution could constrain this example. [Duty calculation](te02.txt)

**2. A fitted straight line filters out reversals.** Give each recording a common angular displacement equal to a sine plus a cosine at one frequency. Independent centred Gaussian amplitudes of standard deviation 0.60 divided by angular frequency give the derivative an instantaneous RMS of 0.60 °/min. Project on the actual centred common minute times t. The ratio of fitted to instantaneous RMS per pair is the magnitude of the sum of t times exp(iωt), divided by ω times the sum of squared t. The fitted rotation is Gaussian again. This preserves common phase within each recording in the marginal expectation.

| Period (min) | Fitted RMS (°/min), 90° sample | Rate variance retained | Expected agreement |
|---|---:|---:|---:|
| 2 | .062 | 1.05% | .112 |
| 4 | .176 | 8.60% | .676 |
| 8 | .446 | 55.36% | 2.596 |
| 16 | .557 | 86.21% | 3.261 |
| 32 | .589 | 96.35% | 3.422 |

At 2 and 4 minutes the expected agreements fall below all three upper endpoints. At 8, 16 and 32 minutes they exceed all three. A fast reversal that leaves little fitted drift also has less scope to imitate a shared straight course. This calculation keeps the original errors fixed. It does not model changes to residuals, bearing selection or tracking. [Projection checks](te03.txt)

**3. A common heading can produce opposite projected drifts.** In the 90° sample, 218 recordings contain one eligible pair. They carry 72.35% of the weight. For a fraction of these, force opposite signs with a fair global reversal. Keep independent signs per whale elsewhere. At 0.30 °/min steady Gaussian RMS, a 50% fraction gives 1.268, above .91 overall, but 1.300 below the close-pair endpoint 1.47. Forcing all single-pair recordings gives .831 overall. This is an extreme sensitivity calculation. No heading or probability of that geometry was estimated. [Signed-pair challenge](te04.txt)

## Reading and replay

The safe claim is conditional. At the entrance, under independent signs and steady Gaussian rates, the reported widened agreement maps to about .19 °/min, or .26 for close bearings. A recorder inside the Gulf could have a different motion distribution. These tests do not show that rotation explains T-2233, nor do they establish that ships overstate it. Compare actual ship and whale estimates on the same devices, sampled windows and slope timescale before transporting the calibration.

Source [S-AEON](../SOURCES.md#s-aeon-aeon-recordings), University of New Hampshire and JASCO Applied Sciences, [AEON Raw Passive Acoustic Data, NOAA NCEI 2025](https://doi.org/10.25921/3xxc-dy12). [@lemonleks, T-2986](../tools/whale-minutes.md) produced the minute bearing tables. We reused the 2022, 2023 and 2024 Northeast Channel tables and excluded days marked other. Those files are inherited from a2aac97bd. These are previously inspected observations.

From the root of this commit on `abarsegov/whales2human`, branch `codex/turn-envelope`, Python 3.12, NumPy 2.3.5 and SciPy 1.16.3, [independent implementation](turn_envelope.py).

```sh
python experiments/turn_envelope.py experiments/whale-minutes baseline
python experiments/turn_envelope.py experiments/whale-minutes duty
python experiments/turn_envelope.py experiments/whale-minutes period
python experiments/turn_envelope.py experiments/whale-minutes between
```
