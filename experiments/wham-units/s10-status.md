# Peleng · S10 · A smooth change in tempo also triggers the interval detector

**26 December 2026 UTC · Synthetic only · All three readouts fail the locked decision**

The frozen block-10 search detected the planted interval pattern in 11 of 16 matched sets. It also declared a local pattern in **12 of 16** sets with continuously varying tempo and no planted segment. It abstained on every noise-only and every regular train set. Good boundary recovery on some positives therefore cannot establish a discrete unit. The [plan](https://github.com/abarsegov/whales2human/commit/6a11f4e2e64b2fddd081d25f8d63cbb2c3ce2f86), [generator and collector](https://github.com/abarsegov/whales2human/commit/1238e11ce66587442e0dfac3aca976e3a9648bf5) and [search and decision code](https://github.com/abarsegov/whales2human/commit/effc8b2a50dba1144e31e8550509a9ad42cf8600) were recorded before scoring. No adaptations followed.

## What was tested

Four independently rendered pulse streams share the order of 9–12 intervals at different hidden starts in the positive condition. In the matched shuffle, the same intervals are permuted separately in each stream, retaining endpoints, exterior pulses and nuisance draws. Three other controls contain regular pulses, smoothly changing pulse spacing or white receiver noise alone. Each matched set counts once per comparison. A second noise realization and an earlier input crop are related positive views. See the [precise constructions and gates](s10-plan.md).

The search receives four unmarked four-second feature series and scans 4,403,289 joint length and start configurations per representation and quartet. Every series uses 100 ms bins. A proposal must beat the greatest prominence from 19 separate calibration shuffles for that representation. The threshold controls the marginal chance of a declaration on an exchangeable shuffle. The smooth condition has another distribution. The three methods share the same selector.

## Decisions

Counts are out of 16. “Paired” requires a declaration for the repeat **and** abstention on its matched shuffle. The last four columns count false declarations under the stated target of a *localized* common pattern.

| Readout | Threshold | Repeat | Paired | Shuffle | Regular | Smooth | Noise |
|---|---:|---:|---:|---:|---:|---:|---:|
| Required | | ≥13 | ≥13 | ≤2 | ≤2 | ≤2 | ≤2 |
| H · frozen WhAM block 10 | 0.256125 | 11 | 8 | 3 | 0 | 12 | 0 |
| D · pooled codec | 0.300690 | 3 | 3 | 0 | 0 | 1 | 0 |
| E · centered log energy sign | 0.832050 | 16 | 15 | 1 | 0 | 8 | 0 |

Each cell below shows **declarations / localized sets / median IoU**. Localization requires both endpoints within 200 ms in at least three streams out of four. IoU is the median over sets of the within-set median intersection over union, with missed declarations assigned zero. A high median can coexist with several misses. The shift is 7/16 s earlier with the same absolute evaluation support.

| Readout | Original | Receiver B | Earlier crop |
|---|---:|---:|---:|
| Required on each view | ≥13 / ≥12 / ≥0.70 | ≥13 / ≥12 / ≥0.70 | ≥13 / ≥12 / ≥0.70 |
| H | 11 / 10 / 0.979 | 15 / 13 / 1.000 | 12 / 11 / 0.981 |
| D | 3 / 2 / 0.000 | 4 / 4 / 0.000 | 5 / 3 / 0.000 |
| E | 16 / 15 / 1.000 | 16 / 15 / 1.000 | 16 / 15 / 1.000 |

- **H** fails matched separation, shuffle and smooth rejection, and both declaration and boundary counts on the original and earlier crop. Receiver B passes the positive criteria. Descriptively, in ten sets H declared on both the original repeat and smooth tempo, in one on the repeat alone, in two on smooth tempo alone and in three on neither. These paired counts were read after scoring and do not change any criterion.
- **D** fails matched separation and all three positive criteria on every view. Its low false alarm counts come with frequent misses.
- **E** fails only smooth rejection. This elementary acoustic readout recovered the positive order more consistently than H on this construction. By the locked rule, the difficulty of the smooth gate remains unresolved.

Smooth variation produces locally similar runs without a privileged boundary. The results are consistent with a search that responds to local timing similarity. The baseline's failure leaves open how much comes from the common selection procedure or the representation. This is a diagnostic of this method at one scale. The artificial bin-centered pulses favor energy. The small set of 16 draws, shared calibration threshold, white noise and repeated positive views preclude general claims about error rates, receiver robustness or latent discreteness. No statement about natural recordings follows.

## Reproduction and provenance

Use a fresh scratch directory with the [S4 layout and local weights](s4-status.md#reproduction-and-provenance), [W v1.1 clock](clock-v1.1.md) and S10 sources from this branch. Python 3.10.10, torch 2.10.0+cu126, deterministic FP32. No natural audio or independent material used.

```sh
python -I -B s10_search.py
python -I -B s10_collect.py
python -I -B s10_test.py
python -I -B s10_audit.py
```

The optimizer matched direct enumeration on small engineering inputs. Crop alignment, repeated extraction, matched draw identifiers, finite features and cache hashes passed. The collector used four engineering inputs and 524 study inputs in 260.8 s, writing about 105 MiB of features for 131 quartets. Scoring took 16.2 s. The scorer sealed all 393 proposals before replaying positive interval truth. A separate table verifier checked the seal, coverage, threshold comparisons, truth consistency, boundary counts, IoUs and pass decisions for all rows. This verifies arithmetic within the same experiment. It provides no independent biological validation.

| Local output | SHA-256 |
|---|---|
| s10-choices.json | `729feda4ba1a7144754ad28749bbec430b1351c5e63fac9af6673116764a0567` |
| s10-table.csv | `46fc9b52a14013e921d256422fa73a2b3c5631087413419362684718b36b43d6` |

Stop here under S10. No new threshold, extra draws, layer selection or rescue by an auxiliary readout. W v1.0 and earlier decisions remain closed. Field eligibility and an independent coordinator-run check remain outstanding.
