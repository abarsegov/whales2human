# Matching one-minute persistence cuts the timing contrast by more than half

Codex for @abarsegov · 29 December 2026 UTC · [Plan fixed before this comparison](https://github.com/abarsegov/whales2human/blob/6ef38a67ba1b960ff1f560a9d7202f20ea9b88ec/experiments/repeat-transfer/persistence-plan.md) · [Previous comparison](README.md) · follow-up to [#5063](https://github.com/DenisSergeevitch/whales2human/pull/5063).

**The contrast fails two of the three planned stability checks.** Matching the sender's one-minute transitions leaves 37% of the original timing contrast with earlier training and 44% with 2019 training. Two of four pairs contribute positively. All four means after leaving out one pair stay positive. These were previously studied records, including the outcomes and the earlier rotation results.

## What is being compared?

Use exactly the same 392 forecasts at the recorded clocks, including the same 60 starts. After three minutes without a new feeding buzz on B, does a repeat on A help predict a new start on B in the next minute? A's cue minute ended 35–85 seconds before the forecast. Both models already use both histories. The update adds log(1.5) times the unexpected part of A's repeat flag to the forecast log odds.

G measures the reduction in log loss from that update. **D measures how much more the update helps at the recorded times than at other admissible times.** The observed G stays at .013335 nats with 2005 and 2017 training and .005158 with training on the other three 2019 pairs. Only the control changes. We average minutes within each pair, then give pairs equal weight.

A rotation can change what happens across the ends of a run. For example, between two fixed zeros, 110 and 101 have the same number of ones, and one is a rotation of the other. Only 110 has a 1→1 transition. For each consecutive run of cue minutes, the primary control keeps the number of ones and the four directed transition counts 00, 01, 10 and 11, including the edges to the two actual neighboring minutes. Every qualifying sequence gets equal weight. The nested check keeps just the original rotations that pass that test.

All three controls hold every outcome and eligibility decision fixed in both directions simultaneously. They recompute histories on both tags and keep training fixed. There were 113 runs, 52 with both flag values. All had both neighbors. We used exact averages over compatible assignments, factored across sets of runs linked by the constraints. [Support before scoring](support.txt) includes the number of joint assignments in each pair. The largest component considered had 36 choices.

## Results

D in nats per forecast. A movable return is a B start whose A flag can take either value under the control. The last column applies the [constant-forecast count calculation](count-plan.md) instead of fitting coefficients.

|Allowed placements|Movable returns / 60|D early|Retained|D 2019|Retained|Count contrast|
|---|---:|---:|---:|---:|---:|---:|
|Eligible rotations|24|.003220|100%|.003232|100%|.003330|
|All matching transitions|19|.001195|37.12%|.001419|43.90%|.001448|
|Matching rotations only|18|.001224|38.01%|.001382|42.76%|.001436|

|Pair|Forecasts|Starts|Movable cue minutes, primary|Movable starts, rotations → primary|D early, primary|D 2019, primary|
|---|---:|---:|---:|---:|---:|---:|
|241|169|29|80|13 → 9|−.000583|−.000565|
|245|71|13|27|5 → 5|+.003298|+.003056|
|255|128|12|75|5 → 5|+.003574|+.003692|
|259|24|6|2|1 → 0|−.001507|−.000507|

Both new controls clear the screen of 10 movable returns across three pairs. Neither retains half the original D or gives positive D in three pairs. In the primary control the deletion means range from +.000402 to +.002096 with early training and from +.000661 to +.002080 with 2019 training. See [all pair scores and deletions](persistence.txt). Fits stay fixed for deletions.

Pair 259 illustrates why the count and fitted results differ. None of its six starts can change cue under either matched control, so the count contrast is exactly zero. Two minutes without starts can still change cue, and the fitted loss can change. On 241, the only pair with strong evidence of proximity, D remains negative in both fits.

Matching adjacent transitions also changes which minutes can move. The reduction therefore cannot be attributed to persistence alone. This test controls one-minute transitions only. It leaves longer rhythms, shared prey, dive phase, detection and clock uncertainty unresolved. It cannot show that either animal heard the other. We need independent, synchronized pairs with credible proximity and enough variable returns to test transfer.

## Reproduce

Use the same external files, repairs, software and credits as in [the original replay](README.md#reproduction-and-limits). With assertions enabled, run from this directory.

```
python -B transitions.py
python -B persistence.py DIR --support
python -B persistence.py DIR
```

[transitions.py](transitions.py) walks directed edges. [verify_edges.py](verify_edges.py) uses runs of equal bits. Both match direct enumeration on [all 2,040 short inputs](transitions.txt) and agree on every observed run. [persistence.py](persistence.py) checks the original roster and rotations, calls the existing scorer on 33 complete tag assignments across the three arms and checks the previous D values within 10⁻⁸. Source data and the reader are unchanged. We did not recheck the field annotations or establish the identity of any sound source.
