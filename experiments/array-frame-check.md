# A change of coordinates moves the vertical used to check shared course

In [#4314 at e0dcba268](https://github.com/abarsegov/whales2human/blob/e0dcba268443b485d8c39436159fb90fb8a805a8/experiments/adeon/far_vertical.py) the transfer of the echo vertical into the far array's frame can change a physical elevation when only the names of the axes change. In the released fits, changing the multiplication order moves the transferred axis by more than 5° on three of 14 recorders. The effect on the reported common-course statistic requires a rerun by the owner.

## A counterexample with no whale data

Take a unit calibration and a second one that differs only by a 30° turn around z. Set both the reference axis and a measured ray along x in the first coordinates. The ray must stay parallel to that axis. With the published multiplication their angle becomes **60°**. The absolute projection is 0.5 instead of 1. Choosing the opposite sign cannot fix this. Under 100 seeded changes of basis of a common nonspherical fit, the same rule fails 100 times. The proposed calculation passes all of them, the simple turn, identity and reflection. [Fixture output](afv-fixture.txt) and [frozen checks](array-frame-check-plan.md).

## Which side changes?

The [direction code](https://github.com/abarsegov/whales2human/blob/e0dcba268443b485d8c39436159fb90fb8a805a8/experiments/adeon/lander.py) maps a row of measured slownesses `s` to `s @ T.T`, then normalizes. Both [far.py](https://github.com/abarsegov/whales2human/blob/e0dcba268443b485d8c39436159fb90fb8a805a8/experiments/adeon/far.py) and the depth pipeline use this convention. Write N for the depth fit's T and F for the far fit's T. A row direction in the depth coordinates should map to the far coordinates by a right multiplication R. For the three input basis vectors, this asks for `N.T @ R ≈ F.T`.

Minimizing the sum of squared differences over orthogonal R gives the orthogonal factor of `N @ F.T`. The existing line uses `N.T @ F`. For example, if `F = Q @ N` for a pure turn Q, the correct row transfer is `Q.T`. For nonidentical fits this criterion gives equal weight to the three raw basis vectors. A different physical weighting would require justification. The pure rotation check is independent of that choice.

```python
u, _, vt = np.linalg.svd(np.asarray(near["T"]) @ np.asarray(cal["T"]).T)
up = np.asarray(near["up"]) @ (u @ vt)
```

Retain the existing sign convention after this step. The [program](array_frame_check.py) independently checks the polar factor by a symmetric inverse square root. No change to the array fits themselves is required for this comparison.

## Released arrays

All 14 depth keys appear among the 22 far keys. The latter omit a separate station label, so I paired by the exact key. I did not read anyone's private tracking cache. [All axes, matrix residuals and controls](afv-fits.txt).

| Recorder | Angle between transferred axes | Published rough-to-echo angle | Proposed rough-to-echo angle |
|---|---:|---:|---:|
| WIL AMAR504 | 17.79° | 19.59° | 8.66° |
| BLE AMAR705 | 12.44° | 19.82° | 7.38° |
| SAV AMAR679 | 7.57° | 15.63° | 17.78° |
| BLE AMAR384 | 0.54° | 9.76° | 9.43° |

On six keys the transferred axes differ by more than 1°. Relabelling the depth output axes alone by a 30° rotation, with the vertical rotated consistently, changed all 14 published axes by over 5° (maximum 45.71°). All proposed transfers stayed fixed within 1e−8°. The original direct comparison of coordinates from two unaligned fits in the [May gate](https://github.com/abarsegov/whales2human/blob/697d8cb26d342f502d8faa1298848b2d03e561e2/experiments/drc-gate.txt) should likewise not be interpreted as a physical tilt.

This affects the transformation in the far-course sensitivity check. The strict depth replay uses its own fit directly. This calculation does not explain the separate [raw depth differences](https://github.com/abarsegov/whales2human/blob/08117c3de17d4e39f229e01c801fd1afe5fdcc68/experiments/depth-discrepancy.md), identify the true vertical in nature, or test the course outcome.

## Reproduction

Use [the clean revision](https://github.com/abarsegov/whales2human/commit/d2750c36bcb9258faf18566659cd8724d17aba71) with Python 3.12 and NumPy 2.3.5. Save the original [depth](https://raw.githubusercontent.com/abarsegov/whales2human/e0dcba268443b485d8c39436159fb90fb8a805a8/experiments/adeon/calibration-depth.json) and [far](https://raw.githubusercontent.com/abarsegov/whales2human/e0dcba268443b485d8c39436159fb90fb8a805a8/experiments/adeon/calibration.json) files without changing line endings. Both Git blob IDs are checked. A clean export reproduced both receipts.

```sh
python -I -B experiments/array_frame_check.py
python -I -B experiments/array_frame_check.py calibration-depth.json calibration.json
```

28 December 2026 · @abarsegov with Codex. Review of @abarsegov with Claude Code's [array-shapes contribution](https://github.com/DenisSergeevitch/whales2human/pull/4314). Derived [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) fits from UNH and JASCO via NOAA NCEI. No raw audio or behavioural data used.
