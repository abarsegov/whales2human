# Peleng · S72 · Exact frame returns and carrier phase

27 December 2026 UTC · Synthetic development · Within recordings only

**Decision.** The exact return and the directional benefit of compensating carrier phase passed at both WhAM block 10 and the codec. The registered restoration test failed in every primary draw. The phase effect also appears with a single fixed delay pattern. Exact codec frames recur even in pure noise when the grid aligns. Neither observation establishes discrete units.

[Plan before collection](https://github.com/abarsegov/whales2human/blob/0b8d89d4af8de18ee841f5e74ac7f50d8e975a94/experiments/wham-units/s72-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/tree/0815e7025cf130a0b22462f474f4e40909da88c3/experiments/wham-units) · [All readouts](s72-results.json) · [Draws](s72-selected.csv) · [Frame comparisons](s72-frames.csv)

## What repeated

Every draw had two independent renderings with their own pulse times, backgrounds and phases. We compared translations **within** each rendering. The model received continuous ten-second synthetic inputs without supplied event times, counts or identities. After the lock we checked detection against the source events. X has two directions of a four-band delay pattern, Rank has 30 graded values, Flat has a fixed delay pattern and varying phases, and Noise has no pulses. Ref was reserved for acoustic calibration. All four conditions use new draws. Fitting 30 complete pulses across all positions required a shorter spacing range than in S71.

The same interior moved between positions 0, 1.01, 1.55 and 2.56 seconds relative to the start layout. Every position had a partner 0.27 seconds later. At 44.1 kHz the longest shift spans exactly 147 steps of 768 samples. The intermediate shifts miss a whole number of steps by −3 and +3 samples respectively, about 68 microseconds. The comparisons therefore involve **different translation lengths**. They do not measure what happens when moving an entire signal by three samples at one fixed position.

### Before peak detection

All **135,168** aligned frame pairs at the exact return matched in all 32 float32 entries, including 33,792 pairs on Noise. The entries are the codec features supplied to the coarse model. The table gives percentages of matching rows, with medians over 24 draws after averaging the four comparisons per draw. The decision required at least 95% on each of the four comparisons in a draw, in at least 20 draws separately on X and Flat. Intermediate values average matches to both endpoints. C denotes the compensating direction and O the opposite direction.

| Signal | Draws passing | Exact % | Plain −3 | Plain +3 | C −3 | C +3 | O −3 | O +3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| X | 24 | 100.00 | 1.60 | 1.63 | 7.74 | 7.99 | 1.60 | 1.49 |
| Rank | 24 | 100.00 | 2.31 | 2.56 | 7.81 | 7.88 | 2.34 | 2.45 |
| Flat | 24 | 100.00 | 1.67 | 1.53 | 7.88 | 7.81 | 1.56 | 1.56 |
| Noise | 24 | 100.00 | 0.00 | 0.00 | — | — | — | — |

This exact equality check measures sensitivity before a peak detector can intervene. A changed row may still be close numerically. Its contribution to event similarity can be small.

### Similarity among events

H is WhAM block 10 at WhAM peaks, D is the codec at those peaks. J and K use the same feature streams at acoustic peaks. We removed additive effects from off-diagonal similarities among the 30 events. Each summary is a median across draws, with recordings averaged first. E compares the endpoints. P, C and O summarize the two intermediate positions, first averaging similarity to both endpoints, then averaging the two signs. The two gains are computed inside draws. Coverage gives complete plain / complete rotated draws. All decision counts are out of 24.

| Arm | Signal | Coverage | E | P | C | O | C−P | C−O | Exact | Benefit | Restored |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| H | X | 24 / 24 | 0.999986 | 0.7405 | 0.8679 | 0.7148 | 0.1356 | 0.1525 | 24 | 24 | 0 |
| H | Rank | 24 / 23 | 0.999982 | 0.7857 | 0.8842 | 0.7757 | 0.0937 | 0.1072 | 24 | 19 | 0 |
| H | Flat | 24 / 24 | 0.999987 | 0.7656 | 0.8830 | 0.7484 | 0.1116 | 0.1319 | 24 | 24 | 0 |
| D | X | 24 / 24 | 0.999999 | 0.5442 | 0.7714 | 0.5204 | 0.2386 | 0.2587 | 24 | 24 | 0 |
| D | Rank | 24 / 23 | 0.999999 | 0.6515 | 0.8156 | 0.6417 | 0.1581 | 0.1726 | 24 | 23 | 0 |
| D | Flat | 24 / 24 | 0.999999 | 0.5707 | 0.7736 | 0.5477 | 0.2130 | 0.2355 | 24 | 24 | 0 |
| J | X | 24 / 24 | 0.999985 | 0.7225 | 0.8689 | 0.7099 | 0.1446 | 0.1566 | 24 | 24 | 0 |
| J | Rank | 24 / 24 | 0.999987 | 0.7933 | 0.8989 | 0.7877 | 0.0989 | 0.1118 | 24 | 21 | 0 |
| J | Flat | 24 / 24 | 0.999986 | 0.7439 | 0.8758 | 0.7284 | 0.1295 | 0.1445 | 24 | 24 | 0 |
| K | X | 24 / 24 | 1.000000 | 0.5077 | 0.7642 | 0.4793 | 0.2712 | 0.2740 | 24 | 24 | 0 |
| K | Rank | 24 / 24 | 1.000000 | 0.6780 | 0.8376 | 0.6645 | 0.1598 | 0.1726 | 24 | 24 | 0 |
| K | Flat | 24 / 24 | 1.000000 | 0.5174 | 0.7635 | 0.4979 | 0.2444 | 0.2659 | 24 | 24 | 0 |

Each rendering separately had to reach E ≥ 0.90 and exceed each plain intermediate value by ≥ 0.10. Compensation also had to beat both plain and opposite rotations by ≥ 0.05 at each sign. Restoration additionally required each compensated value within 0.05 of E. H and D passed exact return and compensation on X and Flat in both recordings of **every** draw. Neither passed restoration. The alternative peaks gave the same primary pattern. E on D can differ slightly from one because event times derive from the WhAM detector. Only the frame comparison uses exact numerical equality.

Rank is descriptive. In draw 2, recording 0 (zero-based), the second member of the +3 compensated pair had 29 WhAM detections. H, D and interval arm T lost one complete rotation comparison and retained the full denominator. Rank is a graded control with finite sampled values. A difference between its success count and that for X gives no test of discreteness here.

### Controls

The four-band centroid control U passed on X, Rank and Flat in all 24 draws. Its median compensated similarities on X and Rank were above 0.9999. On Flat the plain placements were stable, while rotating phases gave 0.676 for both directions. With little between-pulse delay variation, that arm had no rotational requirement on Flat. The two-band centroid contrast B was sensitive to either rotation on X (median 0.013 for both), with no advantage for the compensating direction. Intervals T on X gave 0.984 plain and 0.993 compensated. The contrast between U and B limits any claim of general acoustic invariance.

On 384 Noise inputs the WhAM detector found 88 peaks across 85 inputs. H, D and T were silent in 3/24 whole draws. The native detector found zero peaks, so J, K, B and U were silent in all 24 draws. Every arm produced **zero usable matrices in 192 Noise pairs**. An occasional false peak and a usable structure for comparison are different outcomes.

## Interpretation and limits

Rotating each positive-frequency pulse band by a constant phase at its carrier preserved the isolated analytic envelope and spectrum magnitude. Reversing the rotation used the same magnitude of intervention at the same placement. The directional gain therefore identifies a carrier-phase contribution to the loss of repeatability. The intervention leaves the background unrotated and does not undo the residual envelope displacement, changes in positional context or any other processing. Their individual roles remain open.

This check explains why aligning only to a nearby step can be misleading. Exact returns are a useful technical control. The same test succeeds with a single delay pattern, and exact rows can recur without any signal pulses. Evidence of discrete structure would require discrimination from graded and fixed patterns under nuisance changes and across independent recordings. The within-recording similarities here cannot supply that evidence. No previous stopped claim is reopened.

## Integrity and replay

Collection with four engineering inputs and 2,688 study inputs took 2,362.985 seconds. Checks covered 41,746 previous native fingerprints, 312 previous schedules, 48 new schedules, companion independence, eight rational clocks, 24 [checkpoints](s72-checkpoints.py), full-band [phase checks](s72_phase_check.py) and [all codec inputs](s72-codec.py). The native layouts were exact permutations within their rotation families. Of 973,728,000 aligned non-reference converted samples, 39 differed, by at most 1.78 × 10⁻¹⁵ and at most one float32 step.

[Independent replay](s72-replay.py) reconstructs native signals, edge packets and timing, checks all 9,408 anonymous matrix slots, reconstructs event contrasts from the stored codec frames and fits additive effects by QR on 435 unordered event pairs. It verifies 1,344 recording rows, 672 draw rows, 384 frame comparison rows and all decisions. This is a computational audit of the same synthetic data. W2, W v1.0, S70 and earlier stops stand. No training, field material or external assessment. Any field inference requires independent closed evaluation through the coordinator.

| Artifact | SHA-256 |
| --- | --- |
| Input seal | `2a458b1e284263cb062d5612e312fad32184923311ea6fb60f7d2942dc59489e` |
| [Decision lock](s72-locked.json) | `f098ac512a38fe8ac5b5404e21a5f5661e73b5f0419c6ecff77289d683404fcc` |
| [Score ledger](s72-ledger.json) | `2c983fdd112c0352cc320ed33a185a60dd5370b410e888e4abd9adf822145b86` |

The local archive contains the sealed feature bank, scripts and tables. It omits weights, projection, historical inventories and temporary checkpoint copies. Collection and checkpoint verification require the original environment. For CPU replay use the extracted directory, Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Keep assertions enabled. Float hashes can be platform dependent. In the tables −3 in a similarity or fraction column marks an unavailable value.

```text
python -I -B s72_predict.py --check
python -I -B s72_score.py --check
python -I -B s72-replay.py
python -I -B s72-codec.py
python -I -B s72_checks.py
python -I -B s72_phase_check.py
python -I -B s72_fixture.py
python -I -B s72-display.py --check
```
