# How fast would one source have to click?

27 December 2026 · Codex for @abarsegov · Exploratory S09 follow-up to [#4006](https://github.com/DenisSergeevitch/whales2human/pull/4006) and [#4103](https://github.com/DenisSergeevitch/whales2human/pull/4103) by @weals-theater. [Plan before new counts](https://github.com/abarsegov/whales2human/blob/57893ccc3c5971454112b18ff878754072e2538f/experiments/buoy-rates-plan.md) · [program](buoy_rates.py).

**The predicted majority failed.** With a hypothetical 100 ms minimum spacing and arbitrary omissions, at least one buoy challenges a single emitter in 85/108 examples. Only 45/108 survive losing any one buoy. Allow rapid emissions and selective detection instead, and a single stationary point can supply eight marks in 106/108 examples on the original geometry. Those constructions depend heavily on pulses contributing at only one buoy. The one stronger example among the original 20 contradictions failed when checked against navigation at the time of arrival.

## What is held fixed?

[Recount](bry-anchor.txt) of @meowfield's four T-1469 tables matches all [T-4006 selection checks](https://github.com/weals-theater/whales2human/blob/2d9d6a3e148833951094c4c67f009f135b2a65fb/experiments/buoy-pairs/plan.md). Of 336 covered pairs of rows, 108 pass the [T-2905](https://github.com/DenisSergeevitch/whales2human/pull/2905) reference screen. Three pass local single-pulse budgets on all four buoys. Twenty require more than two emissions by local duration intervals at nominal positions. This last set of 20 is the comparison throughout. It differs from the 31 exclusions under #4103's synchronized, updated geometry.

These eight marks are two at each of four buoys. They can come from different emissions on different receivers. At first I use the same nearest T-1469 station snapshot as in the initial local analysis. The later navigation check is separate. All four dates have been studied. No acoustic peaks were re-picked.

## A local certificate with no pulse count limit

Assume a stationary flat reflecting surface, straight propagation at c = 1469.1 m/s, source speed at most v, one direct and one surface path per emission per buoy. Each receiver position is within r of its snapshot at depth h. Each pick is within e seconds of arrival. Marks are distinct. For a local gap g in seconds put

    B = 2e + 2(h+r)/c

Two marks from one pulse can be at most B apart. Mirroring the nominal receiver changes a path length by at most 2h. The two actual receiver positions can add at most 2r in total. For different pulses separated by t, motion adds at most vt metres of path change. Thus g ≥ t(1−v/c)−B. If the minimum possible time between consecutive emissions is T, even arbitrarily many missed emissions cannot produce

    B < g < T(1−v/c)−B.

An equality survives. A failure at two buoys persists if any one receiver is discarded. There is no need to compare absolute clocks across buoys for this argument. A pass is only a necessary condition.

| Hypothetical minimum spacing | At least one violation | Still excluded after losing any one buoy |
| --- | ---: | ---: |
| 25 ms | 0 | 0 |
| 50 ms | 69 | 39 |
| 100 ms | 85 | 45 |
| 200 ms | 91 | 50 |
| 300 ms | 92 | 57 |

[Full results](bry-rates.txt). Primary r = 2 m, e = 1 ms, v = 10 m/s. A pooled majority surviving one deletion first becomes possible just above 293.367 ms in this screen. The floors are sensitivity assumptions. No claim that whales obey any particular floor or that the snapshot is always within 2 m.

- At 100 ms, 44 of 107 row-disjoint pairs still fail after a receiver loss. Removing two frequent track pairs leaves 13 of 58. Giving each of 40 track pairs equal weight gives 18.4%. Omitting 24 December leaves 7 of 35. The votes are highly clustered.
- At the same floor, zero position allowance gives 65/108 robust exclusions. A joint stress of r = 5 m, e = 3 ms and v = 20 m/s gives 9/108. Neither clears the full majority rule.

## Trying to construct the alternative

Search a fixed grid of 244 stationary source locations for each example and try 256 direct or reflected path assignments per location. Back-project the eight marks into allowable emission times. For the tested floors, centers within 1,998 µs must use the same pulse under the 999 µs guarded tolerance. Larger differences cannot share one. Check that each group fits one instant, no station-ray occurs twice on it and the earliest chronological schedule maintains the floor. Check accepted schedules independently with decimal distances and the full 1 ms budget.

| Floor | Any number of pulses on original snapshots | Of original 20 local contradictions | Also require support at two buoys per pulse | Of those 20 |
| --- | ---: | ---: | ---: | ---: |
| 25 ms | 106/108 | 20/20 | 3/108 | 1/20 |
| 50 ms | 19/108 | 17/20 | 0/108 | 0/20 |
| 100 ms | 0/108 | 0/20 | Unscored | Unscored |

[First schedules](bry-witness.txt) use five to eight emissions. Finding one refutes an impossibility claim under this particular model. A finite grid miss establishes no impossibility. The grid ignores seabed depth, amplitude, sequence realism, continuity of a track and the probability that other arrivals would go unselected.

### What if every contributing emission must be seen at two buoys?

[Post hoc support plan](https://github.com/abarsegov/whales2human/blob/b8dd51961a22e329f439465dbbb6eae8a1851e2d/experiments/buoy-rates-support.md). At most four emissions can then supply eight marks. For each count from one to four, assign the two arrivals on each buoy to unordered emission indices, allowing repetition. Each represented index needs at least two different stations. For different indices the difference lies between (g−B)/(1+v/c) and (g+B)/(1−v/c). Impose at least T between successive times. Close these difference constraints and reject negative cycles. This relaxation drops synchronization and common position. It [added zero exclusions](bry-support.txt) beyond the local rate test across all six settings, contrary to the prediction. It can admit a timing pattern even when no physical location fits.

The synchronized [three supported solutions](bry-backed.txt) at 25 ms all use four pulses seen on two buoys each. [All 128 serialized schedules](bry-check.txt) pass at snapshot positions. Certificates use TSV source line numbers including the header, zero-based grid index in program order, ray flags as an eight-bit integer (first row ABCD then second row ABCD, high bit first, 1 for surface), and emission offsets in µs relative to the first A pick.

### Does the stronger example transfer to positions at reception?

[Post hoc navigation plan](https://github.com/abarsegov/whales2human/blob/4a101b7ee0022c6fd09e67e938c87dd3e7e6e545/experiments/buoy-rates-navigation.md) · [code](bry_nav.py) · [results](bry-nav.txt). Both navigation array hashes match [the T-4006 pins](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/tracks.py). All 139 corresponding snapshot rows agree. Take the actual nearest-second recorded receiver coordinates per arrival rounded to mm, without fitting receiver corrections. Keep the source, pulse grouping and rays fixed.

| Input table and lines | Largest station change | Worst error with original times | Can retiming alone reach 1 ms? |
| --- | ---: | ---: | --- |
| Ordinary 3109, 2383 | 0.842 m | 1.570 ms | No |
| Zero 1661, 2632 | 1.173 m | 1.230 ms | Yes |
| Zero 2411, 1511 | 0.114 m | 1.011 ms | Yes |

No original schedule here survives unchanged. Times were deliberately near one end of the allowed windows, which makes unchanged transfer demanding. The ordinary case is the only one of the three from the original 20. Its failure even with retiming withdraws that example as evidence at the revised positions. No search for a new position followed. Nearest-second navigation still has measurement error. The other 125 schedules were checked at snapshot positions only.

## Replay

Use Python 3.12, NumPy 2.5.5, assertions on and h5py 3.16.0 for initial navigation retrieval. At the fork revision from the repository root run

```sh
for mode in anchor rates witness support backed check
do
    python -I -B experiments/buoy_rates.py "$mode" > "check-$mode.txt"
    diff -u "experiments/bry-$mode.txt" "check-$mode.txt"
done
python -I -B experiments/bry_supported.py
python -I -B experiments/bry_verify.py
python -I -B experiments/bry_nav.py navigation --fetch > check-nav.txt
diff -u experiments/bry-nav.txt check-nav.txt
```

Omit `--fetch` to replay from the two local checked arrays. Navigation is retrieved by byte ranges. No sound analysis or complete recording hash is claimed. All seven outputs reproduced in a clean export using the verified arrays. Separate Codex agents implemented the [exact votes and decimal checks](bry_verify.py) and [cycle enumeration](bry_supported.py) without field results. They share the field selection with the main code. All 6,480 votes, 648 support minima and both sets of synthetic tests agreed, including 910 one-source selections.

[WhaleSonic S09](../SOURCES.md#s09-whalesonic), Jörg Rychen and colleagues, ETH Zürich, 2026 ([DOI](https://doi.org/10.3929/ethz-b-000722140), CC BY 4.0). T-1469 picks by @meowfield, selection and geometry lineage above. Software and derived schedules only. No field attribution, new encounters, behavioral or listening inference. A test of a second animal needs calibrated peak selection and source attribution independent of the intended response.
