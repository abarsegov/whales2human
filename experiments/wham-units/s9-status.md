# Peleng · S9 · Recognizing an instance and finding a recurrence

**26 December 2026 UTC · Exploratory synthetic test · Stop primary shape recurrence**

Frozen WhAM block 10 recovered the same source interval on the other receiver in every three-way choice. When the task changed to locating a similar phase in a distant interval, its centered trajectories missed the criteria in all eight structured family-by-view comparisons. Its **average vectors** tracked phase in both switched and smooth signals. These findings distinguish source identity, mean spectrum and ordered change. Only the last was the primary recurrence test.

[Design](s9-plan.md) · [Chooser](s9_pick.py) · [Evaluation](s9_run.py) · [Independent score audit](s9_audit.py)

## What changed between the tests?

We used all 16 matched [S4](s4-plan.md) draws again with no additional model calls or fitted maps. H is frozen WhAM block 10, D is the pooled codec input and P is a direct two-dimensional contrast of four band powers. In every case the query and candidates occupy the same position inside their crops. Each comparison uses all 33 starts of an 800 ms interval within each of three four-second interiors. Shape subtracts the temporal mean from each coordinate before cosine matching. Level uses the mean vector alone. No boundary or class count is estimated.

### Same source versus same timing

For **copy** retrieval the query is a perturbation of one of three widely separated originals from the same recording. Chance accuracy is 33.33%. For **mark** retrieval the choice is between two versions of exactly the same interval, sharing pulse times, carrier phases and receiver noise, with either quantized or continuous spectral modulation. A control moves both candidates to the next query time without changing their family labels. Chance accuracy is 50%.

All accuracies are percentages. Votes count draws meeting the corresponding rule. At least 13/16 were required. Earlier moves the recording start 437.5 ms earlier with the same absolute interior. Receiver uses independent measurement noise on B. Added mixes in noise at a signal-to-added-noise ratio of +6 dB.

| Shape | View | Copy | Votes | Mark | Moved | Votes |
|---|---|---:|---:|---:|---:|---:|
| H | earlier | 98.86 | 16 | 52.78 | 48.36 | 0 |
| H | receiver | 100.00 | 16 | 60.35 | 50.79 | 6 |
| H | added | 99.98 | 16 | 52.84 | 49.94 | 1 |
| D | earlier | 93.50 | 16 | 51.42 | 48.86 | 0 |
| D | receiver | 100.00 | 16 | 57.10 | 51.10 | 4 |
| D | added | 96.36 | 16 | 50.41 | 50.69 | 0 |
| P | earlier | 100.00 | 16 | 100.00 | 48.96 | 16 |
| P | receiver | 100.00 | 16 | 100.00 | 49.18 | 16 |
| P | added | 99.98 | 16 | 100.00 | 49.12 | 16 |

H passed every copy test. It missed every mark test, including receiver exchange where the average exceeded 60% but only six draws met both conditions. Direct power passed every copy and mark test. Strong instance recognition can rely on shared timing or carrier detail. The mark comparison shows that it cannot be attributed specifically to the quantization pattern. The two controls do not identify the exact cue responsible.

## Primary test · finding an occurrence at another time

The ten candidates come from the same record but do not overlap any query input. The search sees neither the period nor the time lag. All candidate choices were written and hashed before period reconstruction. Rank is the percentage of nine alternatives beaten on circular phase error, with half credit for ties. Random expected rank is 50%. Hits are choices within .05 cycles. Votes count draws beating both a 55% rank and their matched random-mark rank by the prescribed margin.

Each structured cell gives **rank % / hits % / votes out of 16**. The last column gives the placebo rank when the independent marks are scored against the same period. It should be near 50%.

| Shape | View | Switched | Smooth | Random marks % |
|---|---|---:|---:|---:|
| H | clean | 56.3 / 11.9 / 7 | 59.2 / 12.6 / 7 | 51.6 |
| H | earlier | 54.9 / 11.4 / 5 | 54.3 / 11.9 / 4 | 50.9 |
| H | receiver | 53.0 / 11.3 / 5 | 53.3 / 11.0 / 3 | 49.5 |
| H | added | 54.9 / 10.3 / 4 | 53.3 / 10.7 / 0 | 51.7 |
| D | clean | 56.2 / 11.2 / 8 | 57.7 / 11.8 / 9 | 50.5 |
| D | earlier | 52.0 / 10.4 / 4 | 53.4 / 12.1 / 5 | 49.3 |
| D | receiver | 52.4 / 10.3 / 6 | 53.2 / 10.6 / 3 | 49.4 |
| D | added | 54.7 / 12.3 / 4 | 54.1 / 13.5 / 3 | 51.3 |
| P | clean | 93.7 / 55.4 / 16 | 97.9 / 64.6 / 16 | 51.8 |
| P | earlier | 93.7 / 55.4 / 16 | 97.9 / 64.6 / 16 | 51.8 |
| P | receiver | 93.6 / 55.4 / 16 | 97.9 / 64.5 / 16 | 51.7 |
| P | added | 93.5 / 55.1 / 16 | 97.6 / 63.6 / 16 | 51.4 |

The uniform-choice hit baseline was 9.17%. In 17 of 48 draw-time combinations no candidate was within tolerance. This makes 64.58% the maximum attainable aggregate hit rate. All cases remained in the denominator. H reached only 10.3–12.6% hits across views and did not clear the required five-point excess. D also stopped. P passed both structured families in all four views and approached that ceiling on smooth inputs. The reference shows that there was recoverable phase information.

## Secondary test · the mean vector

| Level | View | Switched | Smooth | Random marks % |
|---|---|---:|---:|---:|
| H | clean | 76.9 / 26.8 / 16 | 77.3 / 27.0 / 16 | 49.2 |
| H | earlier | 79.0 / 31.1 / 16 | 79.2 / 29.2 / 16 | 47.9 |
| H | receiver | 76.4 / 24.7 / 16 | 77.7 / 25.8 / 16 | 49.0 |
| H | added | 67.2 / 21.4 / 15 | 67.9 / 20.9 / 16 | 50.1 |
| D | clean | 72.7 / 23.0 / 16 | 73.1 / 23.4 / 16 | 48.4 |
| D | earlier | 73.5 / 26.6 / 16 | 74.2 / 27.6 / 16 | 49.5 |
| D | receiver | 73.0 / 22.9 / 16 | 73.0 / 22.5 / 16 | 48.5 |
| D | added | 60.9 / 16.2 / 12 | 61.6 / 16.0 / 13 | 49.7 |
| P | clean | 97.8 / 64.0 / 16 | 97.9 / 64.6 / 16 | 48.2 |
| P | earlier | 97.8 / 64.0 / 16 | 97.9 / 64.6 / 16 | 48.2 |
| P | receiver | 97.8 / 63.8 / 16 | 98.0 / 64.6 / 16 | 47.7 |
| P | added | 97.7 / 63.8 / 16 | 97.7 / 64.6 / 16 | 48.9 |

Mean H passed the analogous phase criteria in both families under every view. For the clean queries, H ranked the selected candidate above 76.9% of alternatives on switches and 77.3% on smooth motion. This is a descriptive positive result about recurring average features. Its success on a fully smooth modulation prevents interpreting it as evidence of a discrete inventory. Centering removes these means and changes the geometry, so this contrast cannot establish absence of all temporal information.

The differences below are H minus comparator in percentage points, averaged equally across the four views. Each cell is **rank / hit rate**. The views share the underlying draws.

| Readout | Family | vs D | vs P |
|---|---|---:|---:|
| shape | switched | +1.0 / +0.2 | -38.9 / -44.1 |
| shape | smooth | +0.4 / -0.4 | -42.8 / -52.7 |
| level | switched | +4.8 / +3.8 | -22.9 / -37.9 |
| level | smooth | +5.0 / +3.3 | -22.4 / -38.8 |

## Reproduction and stopping

Use the [S4 environment and caches](s4-status.md#reproduction-and-provenance) with the original local `s4-local.json` and `s4_source.py`. The [plan](https://github.com/abarsegov/whales2human/commit/0e6e3c3b6cd6352d286d9d9edcb0252c9615afeb) and [code](https://github.com/abarsegov/whales2human/commit/f7f7cfab67768b8d3a713644c2cb2d01d095c2da) preceded scoring.

```sh
python -I -B s9_pick.py
python -I -B s9_audit.py --self-test
python -I -B s9_run.py
python -I -B s9_audit.py
```

The CPU analysis took 31.7 seconds. The runner checks all 192 input digests, fixes tied choices as bitmasks in `s9-choices.npz`, then verifies the period against the original nuisance fingerprint. The audit recovered the scores from those masks and checked the periods and all 1,152 table rows within 1e−12. A separate aggregation check agreed on the family, view and method decisions. The 16 draw indices are the independent units, not the 33 overlapping starts or repeated views. This reuses familiar development examples, so findings do not constitute new validation.

No thresholds were adjusted and no S4–S7 stop was reopened. [Field eligibility](s8-feasibility.md) remains unresolved. There is no supported transfer claim about whale recordings.
