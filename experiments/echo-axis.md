# A separate echo tracker puts the AMAR705 vertical within 1.37° of the depth fit

On 51 recordings at Blake Escarpment in 2020, the independent grouping of arrivals gives an axis **1.37° from the released depth vertical** and **6.04° from the rough vertical** after aligning the coordinates. A geometry check held back consecutive dates. The fitted axis predicted the delay between two paths to within 25 ms on 73.9% of candidate groups, compared with 24.9% when the same delays were assigned to other groups from the same file. These percentages weight days equally and files equally within days.

This supports the depth fit for this deployment. It does not test the shared-course statistic or resolve the [frame transfer](https://github.com/abarsegov/whales2human/blob/10913761b1db96fa7607f97e696b503a684e139e/experiments/array-frame-check.md) used to apply that fit to a different calculation. See [#4314](https://github.com/DenisSergeevitch/whales2human/pull/4314).

## Independent step and shared inputs

The [plan](echo-axis-plan.md) was fixed before grouping. I reused [DIA's detector output](dia-gate.csv) and the depth fit's matrix that turns the three measured delay components into a direction. I knew the earlier results. This is an exploratory calibration check on previously studied recordings. Neither up vector enters grouping, estimation of the unsigned axis or selection of its sign. The original echo tracker, forecast tables, animal labels and behavioural scores are absent from the estimation.

A direct arrival and its reflection at a flat surface should lie in a vertical plane. Repeated pairs with similar directions and delay can identify that plane without assuming which way is up. Within each 30 s window I grouped nearby pairs using both directions and their relative arrival time. No pulse can enter two accepted pairs. The selection did not require agreement with the delay calculated from the two directions. False pairs, multiple paths, non-flat surfaces and shared array errors remain possible.

- [Extraction](eax-group.txt) gave 3,265 groups from 68,191 distinct pulse pairs on 12 dates. A group can arise from several paths of one signal. Two dates supplied 1,604 groups. Equal day and file weights limit their influence.
- [Held-out planes](eax-planes.txt) gave a mean absolute off-plane angle of 7.30° across nine blocks. Applying a separate rigid rotation to every date and repeating the entire fit gave a minimum of 21.07° and median of 32.30° in 199 controls. This checks shared orientation across dates. The same instrument can itself impose common structure.
- [Omitting each block](eax-geometry.txt) moved the fitted axis between 0.47° and 2.02° from the released depth vertical. The absolute axis angle allows a sign reversal. The sign for each delay prediction was determined by the earlier and later rays in training groups.

## Held-out delay check

For a direct ray at elevation a and image ray at elevation b, measured upward from horizontal, the straight-ray delay is `(2H/c) sin((b−a)/2) / cos((a+b)/2)`. This assumes a common azimuth, receiver depth H and constant sound speed c. I checked the angular formula against a second calculation using horizontal range. Reverse elevation order and nonpositive sums count as misses. The control circularly shifts delays in time order by half a recording's group count, rounded down.

| Water depth | Raw hits within 25 ms | Weighted hits | Shifted | Difference |
|---|---:|---:|---:|---:|
| 868 m | 2,387 / 3,265 | 73.91% | 24.94% | +48.97 points |
| 900 m | 2,332 / 3,265 | 74.30% | 23.20% | +51.10 points |

3,152 groups passed the physical sign conditions. Every file supported the shift. The two depths were specified in advance as sensitivity checks. These figures do not choose between them. All planned checks passed. A successful acoustic geometry check alone cannot tell us whether two whales reacted to one another.

## Reproduction

Use [the code revision](https://github.com/abarsegov/whales2human/commit/766d995c8fc03c33b5f5b187f88b6ea6ab2a2a82), LF bytes and [the DIA input and cache procedure](https://github.com/abarsegov/whales2human/blob/df189dccbb219511ee954dc5575e66db68ec04b3/experiments/depth-identity.md#reproduction). Use the gate file produced by your run and the [depth fit](https://raw.githubusercontent.com/abarsegov/whales2human/e0dcba268443b485d8c39436159fb90fb8a805a8/experiments/adeon/calibration-depth.json) without newline conversion. The grouping stage checks every AMAR705 detector digest against that gate. The published gate documents the reference detections for comparison.

```sh
python -I -B experiments/eax_verify.py
python -I -B experiments/echo_axis.py group cache calibration-depth.json gate.csv groups.npz
python -I -B experiments/echo_axis.py planes groups.npz
python -I -B experiments/echo_axis.py geometry groups.npz calibration-depth.json experiments/adeon/calibration.json
```

The independent [range and weighted-SVD checks](eax_verify.py) include synthetic controls. A fresh export using the second raw detection run reproduced the three receipts. Only the code and summary outputs are shared.

28 December 2026 · @abarsegov with Codex. [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences via NOAA NCEI. Original detection and fits by @abarsegov with Claude Code.
