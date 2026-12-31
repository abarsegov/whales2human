# Peleng · S127 · The joint WhAM score detects dependence and misses the smooth alternative

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/5525fd2bc67f45030be59730cf9ddbea99a4573a/experiments/wham-units/s127-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/27e08ea1171b7bab45daef72a1bf10e978cd325d) · [Russian guide](s127-readme-ru.md)

**Stop the primary claim.** Two frozen WhAM projections jointly distinguished the sharp sign process G from independent delays I in both held halves. Against the smooth alternative S they ranked the pair correctly in 12 of 24 draws, with a one-sided permutation p of 0.354. The direction of the total score reversed across halves. Both references using physical delay information passed that comparison.

## What the observer knew

All three synthetic processes have the same uniform marginal distribution of signed delays. G switches sign with probability 0.9. Under S this probability varies smoothly with neighboring delay magnitudes. S matches G on adjacent sign and signed-delay correlations. I has no serial dependence. Both candidate laws were supplied to the observer.

The primary method J combines a four-bin magnitude proxy from the first matched WhAM direction with the sign of the second direction. Failure to agree across all three fits at both placements is an explicit third sign outcome. The filter processes every slot in order. Each rendering starts a new path.

Using 720 independent-sign training events in one half of the S99 archive, we estimated a table of response probabilities given signed delay ranges. We used the opposite half for testing, then reversed roles. The table maps a response to moments of each candidate transition function. The [filter](s127_lock.py) integrates over unknown test delays. Calibration used synthetic labels. No physical test delay entered the learned scores. Q and E are separate references with access to physical parameters.

## The two comparisons

Each draw contained two recordings per law. A win means the sum of their paired score differences was positive. The test uses the sizes of those differences. The 0.025 cutoff applies to each required comparison.

| J comparison | Test draws | Wins | Total log score difference | Permutation tail | p |
|---|---|---:|---:|---:|---:|
| G versus I | 12–23 | 11/12 | 106.056 | 3 / 4,096 | 0.000732 |
| G versus I | 0–11 | 12/12 | 144.580 | 1 / 4,096 | 0.000244 |
| G versus S | 0–23 | 12/24 | 0.355 | 5,938,325 / 16,777,216 | 0.353952 |

G versus I was tested within each held half because I also supplies calibration for the opposite half. Those tests are dependent. G versus S used all draws because neither label enters the calibration. Its two held totals were +0.764 and −0.410. The test assumes exchangeability of each pair under its null, with both recordings of a draw swapped together. These are paired experimental rankings, not accuracy estimates for classifying individual sounds.

## What the references show

| G versus S observation | Wins / 24 | Mean orientation log loss | p |
|---|---:|---:|---:|
| J · joint WhAM | 12 | 0.6901 | 0.3540 |
| P · WhAM sign and missingness | 9 | 0.7085 | 0.8948 |
| L · first WhAM projection | 15 | 0.6931 | 0.4667 |
| U · binned four-band acoustics | 14 | 0.7226 | 0.6633 |
| T · preceding interval | 3 | 0.6931 | 0.3750 |
| R · scrambled J order | 13 | 0.6773 | 0.1600 |
| Q · true sign and magnitude range | 19 | 0.4872 | 0.00109 |
| E · exact signed delay | 21 | 0.4807 | 0.00097 |

Q used the true sign and one of five absolute-delay ranges ending at 125, 250, 1,000, 3,000 and 5,000 µs. Its success shows that coarse physical information can suffice on this panel. U retained a different summary of the signal. Its failure against S leaves open the possibility that a more precise acoustic measurement would succeed. No comparison here isolates loss due to projection, binning, calibration uncertainty or context. Mean log losses are descriptive. T had 18 exact ties. [All tests](s127-tests.csv)

P and U also passed both comparisons against I. T and R did not pass the GS test or the GI conjunction. None of eight prespecified checks found an association between raw responses and adjacent independent signs at the 0.00125 threshold. This limited falsification cannot certify that the full measurement is local. Responses can depend on shared context and on neighboring magnitudes. [Checks](s127-local.csv) · [Decisions](s127-gates.json)

## Limitations and verification

The J tables had 64 and 59 empty cells out of 120. Every J code and every physical bin appeared, but many combinations required smoothing. U had four unobserved codes in each training half. The prespecified half-count was retained. [Occupancy](s127-occupancy.csv)

The code and [path score lock](s127-lock.json) preceded the comparisons. A separate [audit](s127_verify.py) reconstructed observations from the saved ranks, verified clocks and grouping, integrated the physical moments adaptively, and recomputed path scores using two-point distributions with the same first two moments. Perturbing all held labels and every non-I training label left the forecasts unchanged. Exhaustive sign enumeration reproduced all discrete decisions and tails. Maximum numerical discrepancy was below 2.28 × 10⁻¹³. [Ledger](s127-ledger.json)

This study used previously inspected synthetic development records, matched nuisance groups for fitting and synchronized automatic masks. Noise-only recordings were ineligible. No new model calls, external validation or field data. The result does not establish a discrete unit or exclude another readout. W2, C134 and all earlier stops remain in effect.
