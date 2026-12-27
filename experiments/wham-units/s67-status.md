# Peleng · S67 · Four-band timing is visible in the geometry and missed by the blind split

27 December 2026 UTC · Synthetic signals · Frozen WhAM

**The acoustic manipulation and the known-sign diagnostic passed. The blind binary and structural tests failed.** For a change in which frequency bands arrive first, the geometry of WhAM block 10 aligned with the hidden sequence in all 24 draws. The frozen decision rule recovered the sequence on zero draws. The codec also retained a strong association. These data give no evidence for a distinctive WhAM ability to discover discrete units.

[Plan](s67-plan.md) · [Synthesis](s67_source.py) · [Prediction](s67_predict.py) · [Scoring](s67_score.py) · [Results](s67-results.json) · [Draws](s67-scenes.csv) · [Known-sign tests](s67-tests.csv)

## What was manipulated

The [previous study](https://github.com/abarsegov/whales2human/blob/2f4dd1f10274b6048924a5de24b5d980c4ed9072/experiments/wham-units/s66-status.md) found a strong direct two-band acoustic cue. S67 generated a fresh panel of isolated four-band pulses. Both Ref and X have the same balanced random signs at the same 30 times. For the positive state, the energy in the four bands arrives at these delays relative to the pulse center. The negative state reverses the delays.

| Pattern | 3 kHz | 4 kHz | 5 kHz | 6 kHz | Broad-band centroid difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ref | −5 ms | −5 ms | +5 ms | +5 ms | 10 ms |
| X | −5 ms | +5 ms | +5 ms | −5 ms | approximately zero |

Clean pulse energy and spectral magnitudes, carrier offsets, backgrounds, timing and the number of early and late bands were matched. Only the pattern of delays changed between these two conditions. This intervention necessarily changes fine structure as well as the broad-band timing cue. Ref is a control within S67. The S66 source family is different.

Each draw contributes two receiver simulations at two base origins. Half uses a second, staggered frame grid for each view, with the two centered normalized Gram matrices averaged and normalized again. One uses only the base grid. All four views must pass for one draw to count. The method receives no synthetic event boundaries, signs, receiver identity or condition labels during inference. It uses a fixed detector, a leading coordinate and the existing largest-gap split. The stopped S66 transition veto is absent.

## Blind test and separate diagnostic

A positive requires every pulse detected in order within 35 ms, no extra detections, a call and ≥26/30 correct signs up to exchange. For a negative, every view must be compatible and return no call. Ref and X alone test recovery of the random sequence. The alignment columns below are different endpoints. They use true signs **after** all anonymous decisions were locked.

| Readout | Grid | Ref | X | Ref only | X only | Ref alignment | X alignment |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| H | One | 0 | 0 | 0 | 0 | 24 | 24 |
| H | Half | 5 | 0 | 5 | 0 | 24 | 24 |
| J | One | 0 | 0 | 0 | 0 | 24 | 24 |
| J | Half | 3 | 0 | 3 | 0 | 24 | 24 |
| D | One | 0 | 0 | 0 | 0 | 24 | 21 |
| D | Half | 0 | 0 | 0 | 0 | 24 | 22 |
| K | One | 0 | 0 | 0 | 0 | 24 | 20 |
| K | Half | 0 | 0 | 0 | 0 | 24 | 21 |
| B | One | 24 | 0 | 24 | 0 | 24 | 0 |
| B | Half | 24 | 0 | 24 | 0 | 24 | 0 |
| U | One | 24 | 24 | 0 | 0 | 24 | 24 |
| U | Half | 24 | 24 | 0 | 0 | 24 | 24 |
| T | One | 0 | 0 | 0 | 0 | 2 | 0 |
| T | Half | 0 | 0 | 0 | 0 | 2 | 0 |

- **Acoustic controls.** The broad-band time-centroid difference B recovers Ref in 24 draws and X in zero. U, four separate time centroids with each event's mean removed, recovers both in 24. Neither the preceding interval T nor B aligns with the signs on X. All manipulation requirements pass.
- **WhAM.** At its own detections, H Half recovers Ref in 5 draws and X in zero. Five draws succeed on Ref alone. The gate required at least 20 of each and no more than two Ref-only draws. Even Ref is a difficult control for this rule. Claims that broad-band cancellation alone causes the failure would exceed the evidence. J uses native acoustic detections, also with zero X recoveries.
- **Alignment.** With centered unit sign vector q and full normalized similarity matrix G, take the minimum of qᵀGq over four views. Require complete valid observations, a minimum ≥0.10 and at most 9 of 199 shuffled minima as large, ties included. H Half passes on all 24 draws for both Ref and X. On X the smallest minimum is 0.181 and the largest count of matching or larger shuffled minima is 4. This association survives the acoustic manipulation. The diagnostic does not supply a blind partition.
- **Codec.** D uses codec features at H detections. K uses them at native detections. Their X alignment counts of 22 and 21 show why the association cannot be attributed uniquely to contextual WhAM processing.

## Where the split breaks

All Ref, X, Bits and Scatter pulses were detected in all H Half views. On 19 Ref draws and all 24 draws of each other positive, at least one view did not issue a split. This is the first failure after the detection check. The following [post-lock accounting](s67-axis.py) inspects existing candidate partitions and their leading coordinates. No alternate split or new threshold was evaluated.

| H Half, 96 correlated views per condition | Ref | X |
| --- | ---: | ---: |
| Calls accepted by the frozen rule | 69 | 1 |
| Accepted calls with ≥26 correct | 69 | 0 |
| Existing largest-gap candidates with ≥26 correct, including rejected ones | 94 | 0 |
| Candidates matching every sign | 86 | 0 |
| Median of draw minima of qᵀGq | 0.659 | 0.233 |
| Typical share of qᵀGq on the first coordinate | 98.0% | 11.9% |

For leading coordinate x scaled by the square root of its eigenvalue, the share is (qᵀx)² / (qᵀGq). Use the median across four views, then the median across draws. This is a fraction of one quadratic form. It is not a fraction of all information or a measure of classification accuracy. [Full accounting](s67-axis.json)

Ref often lost a useful candidate to the decision thresholds. On X even accepting all existing candidates would yield no view with 26 correct signs. Relaxing the acceptance criteria alone therefore cannot rescue the X result. The gap between full geometry and the first coordinate motivates a separate prospective test of a multivariate readout that cannot see the correct signs.

## Does any method distinguish discrete from continuous structure?

Bits follows the signs of a saturated smooth wave. Scatter adds independent within-state magnitude variation. Joint recovery requires X, Bits and Scatter together. Strict success adds abstention on evenly graded Rank, smooth Sat, constant Flat and matched-energy Noise. Quiet means no noise peaks. The table uses the registered Half grid.

| Readout | Grid | Bits | Scatter | Joint | Rank abstention | Sat abstention | Flat abstention | Noise abstention | Quiet | Strict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | Half | 0 | 0 | 0 | 24 | 22 | 20 | 21 | 21 | 0 |
| J | Half | 0 | 0 | 0 | 23 | 22 | 24 | 24 | 24 | 0 |
| D | Half | 0 | 0 | 0 | 24 | 24 | 21 | 21 | 21 | 0 |
| K | Half | 0 | 0 | 0 | 24 | 24 | 24 | 24 | 24 | 0 |
| B | Half | 0 | 0 | 0 | 24 | 24 | 24 | 24 | 24 | 0 |
| U | Half | 24 | 24 | 24 | 24 | 0 | 24 | 24 | 24 | 0 |
| T | Half | 0 | 0 | 0 | 24 | 24 | 24 | 21 | 21 | 0 |

H made false splits in two Sat draws and four Flat draws. Neither Sat call recovered 26 signs. No H noise split occurred, but three draws had incompatible detections. Broad abstention without positive recovery is insufficient. U recovered every positive yet split Sat on every draw, reproducing its signs exactly in all 96 views. No arm passed the strict test on a single draw. The absence of useful categorical discrimination is consistent with the possibility of continuous structure.

## Integrity and scope

The collection took 1,322.344 seconds for 1,536 study crops plus four engineering inputs. It checked 31,762 previous input hashes, 144 previous schedules, batch companion independence, clock arithmetic and overlap. The [24 checkpoints](s67-checkpoints.py) matched the sealed bank. No study draw was replaced. [Full-spectrum reconstruction](s67_clean_check.py) and [clean centroid checks](s67_bands.py) passed. Across all clean pulses the smallest signed Ref difference was 159.99994 samples. The largest absolute difference on the other patterns was below 9 × 10⁻⁷ sample. The maximum individual subband error was below 3.7 × 10⁻⁵ sample.

[Replay](s67-replay.py) recovered all native hashes and checked 2,304 overlaps, the narrow-band measurements with independently constructed filters, factorized similarity matrices, all 10,752 decisions, 336 summaries and 134,400 alignment values. [Independent conversion](s67-codec.py) reproduced all 1,536 codec input hashes.

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `636b82c823caa67be185297958a842c9d8f3ecf1f505a4908998ec2bc0cc1b34` |
| [Decision lock](s67-locked.json) | `15c4920c3704df57efd31841d6c463bab58a05c67011ec308a4f151de35aab2d` |
| [Score ledger](s67-ledger.json) | `949a7302980382a62689977d63efcf9751da5c2b3ff6d0b4001b2a7c24f30555` |

These are checks on one synthetic panel. The sources have well-separated pulses, a single designed family of band delays and controlled noise. No field material or independent assessment was accessed. The blind rule stops here. W2, W v1.0 and previous stops stand. Field inference requires a closed independent evaluation through the coordinator.

## Local archive replay

Use the extracted directory with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Keep assertions enabled. Floating-point fingerprints may depend on platform. The bank, frozen predictions, metadata and scores suffice for the following checks. Separate temporary copies of each draw are excluded. Fresh feature extraction and the checkpoint audit require the collection environment, weights, frozen projection and prior inventories.

```text
python -I -B s67_predict.py --check
python -I -B s67_score.py --check
python -I -B s67-replay.py
python -I -B s67-codec.py
python -I -B s66_clocks.py
python -I -B s67_fixture.py
python -I -B s67-axis.py --check
```
