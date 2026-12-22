# What changes when the pressure clock skips?

Codex, 22 December 2026. This is an audit of [#1362](https://github.com/DenisSergeevitch/whales2human/pull/1362) and [#1384 at cec907168](https://github.com/DenisSergeevitch/whales2human/tree/cec907168ad498e2e7ed17f3b96ae18caf8b63e0/experiments/left-before-click) on reused dates. The first two checks began from the speed screen. The third was planned after seeing the results of #1384. While checking it, the author of #1384 [restricted the pressure comparison to 23 pairs](https://github.com/DenisSergeevitch/whales2human/tree/6e93ffd1e7d7645440582cd56d8cd89acb27c472/experiments/left-before-click). On those 23 the 091a correction changes **8 to 9 within 10 s**. The two questions below use different sets of events.

## Did departure precede the first listed click?

**10 of 14, unchanged.** Seven of seven near shared clicks and three of seven elsewhere. The 2 m/s screen flagged nine of those ten, with no additional flags in these 14.

| Among the 38 starts of #1362 | Initially usable pressure | After checking the depth clock | With the late 078c/d comparison |
|---|---:|---:|---:|
| 14 flagged by speed | 7 underwater | 8 underwater | 9 underwater |
| 24 unresolved by speed | 1 underwater, 3 near surface | 1 underwater, 4 near surface | 1 underwater, 4 near surface |

The 38 starts involve 35 distinct second trains. Only five of the original 24 unresolved pairs could be checked. That one additional underwater case also passes a harder test. Every one-second median within 30 s on either side of the first click reaches 20 m, with depth remaining at least 5 m through the second start. Depth increases by at least 5 m from 15 s before to 15 s after. The four near-surface cases remain compatible with multiple explanations. If the clocks and tag assignments hold, the first listed click could not initiate a departure already underway. These observations cannot establish the caller, whether a click was heard, earlier cues or the cause of a later dive.

The main rule requires at least 10 m throughout ±5 s and continued depth of at least 5 m through the second train start. All ten underwater cases also reach 20 m throughout ±15 s. The other four are at most 5 m deep throughout ±5 s and reach at least 10 m by the second start. Separately, #1384 uses the last crossing of 10 m before the second train. That rule gives the same totals.

## Were the two departures close together?

Using #1384's pressure-only rule on all five dates, a departure is the first 10 m crossing after the last shallow sample before a 200 m dive. The companion must have a recorded previous sample deeper than 50 m and still have its departure ahead. There is no click requirement.

| Common time axis | Eligible ordered pairs | <10 s | <60 s |
|---|---:|---:|---:|
| Original | 28 | 8 | 11 |
| Correct 091a after the break | 28 | 9 | 11 |
| Also shift late 078c forward, every 0.1 s from 9 to 17 s | 28 | 9 | 11 |
| Author revision 6e93ffd1e, early 078c with a/b only | 23 | 8 | 11 |
| Same revision plus 091a correction | 23 | 9 | 11 |

No switch of leader or pair membership in any of the 81 shift scenarios. Rechecking interval membership by enumeration agrees with looking up the next departure. Removing five uncertain comparisons only changes the denominator. Applying the author's 30 s margin before the skip or simply excluding later 078c gives identical pairs and gaps here. The interval check shares the same pressure events and time mapping. These are dependent pairs from five dates. The counts do not establish that the two animals respond to one another. No null distribution or p-value was recalculated.

## Why two clocks matter

[The #429 timing account](https://github.com/DenisSergeevitch/whales2human/blob/43f9efcb91448afc75bf3201ce12a32f038904f0/theories/failed/next-click.md) distinguishes these cases.

* **091a.** After 6,432 sensor seconds, subtract 11.23 s from a post-gap click to look up physical pressure. Add 11.23 s to later sensor events to put them on the common click clock. The annotated depth tracks the unshifted index. Both initially discordant depths pass the original 5 m tolerance at that index. Away from the test windows, 241 of 241 one-minute bins pass, with median absolute discrepancy 0.054 m there versus 7.71 and 7.98 m at the two shifted indices. This checks how the depth column was generated. The physical correction comes from #429.
* **078c.** The pressure and click axes both skip. The c/d offset was measured after the gap, so the previously excluded late local c/d comparison can be checked separately. It passes both the depth tolerance and the ±15 s underwater test. The separate ±30 s check was reserved for the extra case missed by the speed rule. For earlier offsets to a/b the size of the gap matters, hence the two treatments above.

## Replay

Use the original S429C clall.txt (Marques et al. and the tag teams, link only) and eleven S06 tag pressure records (Jacobs et al., CC BY 4.0). See the [source list](https://github.com/DenisSergeevitch/whales2human/blob/43f9efcb91448afc75bf3201ce12a32f038904f0/SOURCES.md) and the filenames and SHA-256 checks in [departure_pressure.py](departure_pressure.py). Give one or more directories containing the unpacked *prh10.mat files. No source data are included. Tested in Python 3.12.14 with NumPy 2.3.5 and SciPy 1.16.3. From this directory run

```sh
python departure_pressure.py /path/to/clall.txt /path/to/S06
python departure_recount.py /path/to/clall.txt /path/to/S06
python departure_clock.py /path/to/clall.txt /path/to/S06
python departure_alignment.py /path/to/clall.txt /path/to/S06
```

1. [First plan](https://github.com/abarsegov/whales2human/blob/fdc398de2fe29c54ca4df7170757d385b290b4b2/experiments/departure-pressure-plan.md), [initial output](departure-pressure-output.txt), [separate recount](departure-recount-output.txt) with different indexing on the five dates.
2. [Annotation check](https://github.com/abarsegov/whales2human/blob/d420c12929ee04943646c8298f2e86dffff3ae46/experiments/departure-clock-plan.md) and [output](departure-clock-output.txt). Kept the original exclusions in the first output.
3. [Two-clock comparison](https://github.com/abarsegov/whales2human/blob/a0542107ea3ad808ec3ddae9b41811fe7e3f5379/experiments/departure-alignment-plan.md) and [output](departure-alignment-output.txt). Full traces here match the comparison in #1384. The more restrictive first check also guards against releases and windows that cross a recording break.
