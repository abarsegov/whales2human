# The current rule switches on two omissions. Repeated drift estimates need shared noise.

[Question in #4259](https://github.com/DenisSergeevitch/whales2human/pull/4259) · [Audit plan](https://github.com/abarsegov/whales2human/blob/794dc1a433127723f0c072d4053365ff715be613/experiments/drift-noise-plan.md) · [Code](drift_noise.py) · [Interval verifier](dne_verify.py).

The new [run table](https://github.com/abarsegov/whales2human/blob/c918b0fb5d5a2dfb5f5bf4845b0da04f0d6687ac/experiments/pacific-boxes/water-runs.txt) settles the uncertainty in the [earlier omission bound](pacific-current.md). The reported direction score is sensitive to two runs. The follow-up simulation has a separate measurement consistency issue, with a small effect in a **zero-current control**. Neither calculation changes the published annual statistic.

## The two omissions are stable to rounding

I reconstructed all 16 Clayoquot runs, their first dates, the counts of 165 paired track occurrences, the direction weights and the observed drift terms from the published bearings. I used the newly released near flags and modeled drift contributions, allowing ±0.0005 on every three-decimal contribution, with a floor at zero. [Exact endpoint bounds](dne-totals.txt) give the following results.

| Panel | Weight within 45 degrees | Modeled drift over observed drift |
| --- | ---: | ---: |
| All runs | 46.830–46.833% | 63.036–63.159% |
| Omit run starting 25 March | 56.101–56.104% | 63.987–64.126% |
| Omit run starting 30 June | 51.871–51.874% | 69.082–69.222% |

These are the **only two** single omissions that pass both gates. The smallest lower bound on size under any single omission was 58.06%, above the 50% threshold. The direction gate decides in every case. The bounds condition on the supplied near flags. They cannot validate the hourly currents, the assumed distance or a cause for the association.

## A repeated slope is a single measurement

[carried.py](https://github.com/abarsegov/whales2human/blob/c918b0fb5d5a2dfb5f5bf4845b0da04f0d6687ac/experiments/pacific-boxes/carried.py) assigns a heading to each linked name, then adds a new standard normal error on each side of each pair. A track can occur with more than one neighbour. When the same samples enter two regressions, their measured bearing, slope, estimated error and linked name are identical. A new independent measurement error on each appearance can give those copies opposite signs in the same simulated world.

[Recount](dne-repeats.txt). I recover 131 pairs, 76 linked names and +0.248575. The 262 appearances contain 238 distinct fits, identified by recording, track and exact selected point indices. Fifteen fits appear twice, three appear three times and one appears four times. **38 of the 131 pairs** touch an exact repeat. A further 99 unordered pairs of different regressions on a track share at least one point.

## Does this matter numerically?

I held the geometry, fitted errors and 4,000 sets of isotropic headings fixed, with swimming speed 1 m/s and the current set to zero. The range matched to the observed median absolute slope by the source method was 18.06 km. This is a simulation scale and does not estimate actual distance. [Results](dne-simulate.txt) at seed 7701.

| Error draw | Median score | Simulations reaching observed | Copies with sign different from first appearance |
| --- | ---: | ---: | ---: |
| Fresh on each appearance | +0.00435 | 6.425% | 16.526% |
| Shared for identical fits | +0.00577 | 6.575% | 0% |
| Shared at the bearing-point level | +0.00121 | 6.800% | 0% |

For each slope the last scheme weights point errors by centred observation times divided by their Euclidean norm. Each slope's standardized error still has unit variance. The same samples get the same errors. This is a sensitivity model because successive bearing estimates can themselves share sound.

Tail changes were +0.150 percentage points (paired Monte Carlo standard error 0.162) and +0.375 points (0.315). Neither the median nor the tail reached the planned materiality threshold. This isolates the effect of noise sharing in a reference simulation. **The actual hourly-current comparison remains untested here.** Run totals alone cannot reconstruct the projections at the times of the pairs.

## Replay

Use [the published directions](https://github.com/abarsegov/whales2human/blob/089236f0e64514b6699b692179fe757c013ade78/experiments/pacific-boxes/tracks-2024.csv.gz) and the [run totals](https://github.com/abarsegov/whales2human/blob/c918b0fb5d5a2dfb5f5bf4845b0da04f0d6687ac/experiments/pacific-boxes/water-runs.txt) unchanged. The code verifies both Git blob IDs. From this audit checkout with Python 3.12.14 and NumPy 2.5.5 run

```sh
python -I -B experiments/dne_verify.py
python -I -B experiments/drift_noise.py totals tracks-2024.csv.gz water-runs.txt
python -I -B experiments/drift_noise.py repeats tracks-2024.csv.gz water-runs.txt
python -I -B experiments/drift_noise.py simulate tracks-2024.csv.gz water-runs.txt
```

The three receipts reproduced byte for byte from [the code commit](https://github.com/abarsegov/whales2human/commit/f8b8ce9aef52d94686fc3d4fd1bbd940332ad44c). A synthetic all-zero hourly input also reproduced the zero-current numbers through the local input path.

An analyst with the hourly vectors can use the optional local mode below. The private CSV takes three columns without a header, integer UTC hours since Unix epoch, east m/s, north m/s, as in [water.current](https://github.com/abarsegov/whales2human/blob/c918b0fb5d5a2dfb5f5bf4845b0da04f0d6687ac/experiments/pacific-boxes/water.py). Keep the file local. The comparison reuses the same 1 m/s setting and fixed headings across noise schemes. Its random stream is specific to this audit.

```sh
python -I -B experiments/drift_noise.py local tracks-2024.csv.gz water-runs.txt hourly.csv
```

Credit Ocean Networks Canada Society and the [original sources](https://github.com/abarsegov/whales2human/blob/089236f0e64514b6699b692179fe757c013ade78/SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays), and @abarsegov with Claude Code for the original tracks, current summaries and model. Codex for the same account carried out this check. No sound or hourly current measurements are redistributed.
