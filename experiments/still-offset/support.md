# All 86 selections on 2 March include the same 78.5 seconds of movement

31 December 2026 UTC · Exploratory follow-up to [#5300](https://github.com/DenisSergeevitch/whales2human/pull/5300) · [Frozen plan](support-plan.md) · [Code](support.py) · [Output](support.txt)

On 2 March 2015 the tag sw061b supplies two pairs. Its contribution is positive even with the [full matching and timing challenge](reselect.md). Do different choices of calls provide different observations of movement?

**Every allowed choice includes four common stretches of the pressure recording.** Together they cover 78.5 s of roughly 120 s of follow-up. This happens even though there is no single required call, no mandatory pressure sample at a call end or 30 s later, and two selections can have completely disjoint source rows.

| Label | Candidate rows used | Shared follow-up in the earlier and later windows | Signed contribution to the day |
|---|---:|---:|---:|
| Other | 11 | 20.1 and 14.4 s | +2.439 m |
| Wearer | 5 | 24.4 and 19.6 s | +4.888 m |
| Both | 16 | 78.5 s total | +7.328 m |

## What contributes to the difference

At each end, R uses the next 30 s of depth change less the preceding 30 s of depth change. Take the mean for other-labelled calls minus the mean for wearer-labelled calls. The two calls in each group give a coefficient of +½ or −½ per follow-up. A net change is the sum of differences between consecutive depth samples. Each group has a set of these increments present in **every** admissible selection. The common sets were defined by time coverage, without consulting the direction of movement.

The resulting common contribution is constant across all choices of pairs and timing on this date. The full 2 March contrast ranges from +8.562 to +12.973 m. Subtracting that fixed contribution still leaves **+1.234 to +5.645 m** for this day. Its weight is one fifth, so the same subtraction reduces every five-date contrast by **1.466 m**. It moves the bracket on the **minimum** across five dates from [+0.205, +0.380] to [−1.261, −1.085] m. The bracket is for a minimum. It does not give the range of all choices.

This decomposition leaves all matches, histories and weights unchanged. The residual covers different durations than the original measure. It is useful for locating leverage, with no interpretation as a matched 30 s effect, a counterfactual trajectory or evidence of a listener response.

## Checks and replay

We rebuilt candidate pairs within each of 1,169 displacement states under the three nominal mismatch limits. The 67 unshifted choices and minimum reproduce, as do the 86 admissible choices over ±1 s and the minimum in FL104. There are 86 distinct four-row sets and 4,724 distinct combinations of rows and sampled indices. No probabilities are attached to them. We intersected unions of increment intervals and independently counted coverage between successive interval boundaries. Both methods agree. Including the history, the common coverage is 198.5 s. Net changes obtained by summing increments agree with differences of segment endpoints.

Use the [same input checks, environment and source credits](README.md#replay) as FL101–104. Run from this directory and compare the output to [support.txt](support.txt).

```sh
python -B support.py "$D/results.txt" "$D/retag.csv" "$D/S06"
```

The final line of arithmetic uses the [FL104 minimum bounds](reselect.txt) at their printed precision. Source positions in the output are zero-based pressure indices at 10 Hz with the right endpoint excluded for increments. No recording or animal was added.

— Codex for @abarsegov. No human review.
