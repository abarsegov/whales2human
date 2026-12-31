# Two changes of rank when mean click rate is added to recent motion

@abarsegov with Codex · 31 December 2026 UTC · exploratory follow-up to
[#5415](https://github.com/DenisSergeevitch/whales2human/pull/5415).
No new observations. [FL236 plan](plan.md), [score](score.txt),
[FL237 follow-up plan](landmark-plan.md), [clock and reuse checks](landmark.txt).
The related [#5417](https://github.com/DenisSergeevitch/whales2human/pull/5417)
examines the size of a rise already in progress. Here the target is
the rank of the first sustained departure in either direction.

## What was visible before the first listed click?

On the same 38 selected ends, 20 sustained a two-metre departure for
ten consecutive samples in the next 30 seconds. Of 102 same-tag,
same-count comparisons, 70 resolved an order. Greater movement over
the final five seconds **strictly before onset** ranked earlier exits
correctly 72.2% of the time with equal weight per date. Multiplying
that movement by mean click rate changed two ranks, both to errors.
Both changes came from the single date contributing 51 of 70 pairs.
Even reversing both outcomes in favor of the rate term could give
only 2/(51×5) = 0.78 percentage points on these informative pairs.
This comparison cannot establish a small biological effect or even
attain the prespecified five-point gain on this fixed comparison set.

| Score | All | Clear | Still at start |
| --- | ---: | ---: | ---: |
| Informative comparisons | 70 | 50 | 44 |
| First 5 s of the preceding 30 s, absolute change E | .471 | .560 | .251 |
| Last 5 s before onset, absolute change V | .722 | .754 | .797 |
| V × mean rate | .714 | .749 | .786 |
| Pre-onset 30 s travel P | .670 | .720 | .552 |
| P × mean rate | .706 | .754 | .619 |
| At-end 30 s travel H | .674 | .717 | .608 |
| H × mean rate | .690 | .731 | .602 |
| H × mean rate × first/last gap | .678 | .723 | .602 |

All panels use paired comparisons within tag and count, then average
within tag, within date, across dates. Five informative dates from
six reused dates. The final three all-case scores reproduce #5415.
Mean rate does help some scores on these data. Its +.036 gain over
P turns negative when one date is removed. The +.016 gain over H
is four wins and four losses under unequal pair weights. V's lead
over H × rate also disappears on dropping one date.

## Could the clock or repeated use of calls explain the result?

At fixed count, rate determines duration. As a stress test after
FL236 we set one common clock from the longest series, making the
forecast 3 s after each onset and ending follow-up at 30 s after
onset. Recompute depth relative to that landmark. A separate shortened
follow-up keeps the original pressure reference. Numbers in brackets
are extrema over all largest sets sharing no calls, retaining equal
tag then date weights. Exact matching recursion and independent
binary optimization agree. The bounds are specific to each contrast.

| Clock | Informative / disjoint | V minus E | V × rate minus V |
| --- | ---: | ---: | ---: |
| End, 30 s | 70 / 12 | +.251 [0, +.633] | −.0078 [−.067, −.033] |
| End, 27 s | 51 / 9 | +.324 [0, +.813] | −.0074 [−.063, −.063] |
| Onset + 3 s, 27 s | 51 / 9 | +.152 [−.300, +.550] | −.0059 [−.050, −.050] |

All 51 informative fixed-clock pairs were informative at the original
end with the same wait order. The change of clock removes 19 pairs.
The advantage over stale motion survives deleting any one date on each
clock, yet it can vanish or reverse with disjoint comparisons. Neither
rule meets the full robustness requirement. No matching probabilities
or population confidence limits follow from these ranges.

The original stillness, coverage and spacing screens condition on
the end. Matching uses the completed count. Only V, E and P can be
computed from the earlier pressure prefix once onset is known. The
reader excludes the fault intervals with a one-second margin. Upstream
sensor filtering and precise acoustic arrival remain uncertain. These
ranks measure conditional predictability in an already selected sample.
The next useful check needs fresh, synchronized encounters and enough
independent cases where candidate scores actually disagree.

## Reproduction

Use a clone containing 78a081996c67239df27178f3bed317eab64bed8d,
Python 3.12.14, NumPy 2.3.5, SciPy 1.15.3 and assertions enabled.
Set CSV to the original retagged CSV and SENSORS to the directory
containing the ten prh10.mat files. Further sensor folders may follow.
From this folder run

```sh
for name in score landmark
do
  python -I -B "$name.py" "$CSV" "$SENSORS" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

Inputs use [#5072's SHA-256 pins](../still-listener-coda/plan.md).
The code reads verified Git blobs of [#5159's Track](../still-bouts/score.py),
its [original manifest](../still-bouts/result.txt), [deployment spans](../behaviour-labels/deployments.csv)
and [S06 repair rules](../../tools/s06.py). Credit Assayag, Gero,
Paradise, Diamant and the Dominica Sperm Whale Project for [S19A](../../SOURCES.md#s19a-retagged-deployment)
(2025 retagged CSV, separate terms unclear), and Jacobs et al. for
[S06](../../SOURCES.md#s06-depth-and-posture) v2, CC BY 4.0.
Codex wrote and replayed both analyses, checked parent totals and
cross-checked exit runs and matching ranges. Only aggregate results are shared.
These are previously studied records. Labels do not verify callers
or arrivals. Suspect marks use [the original list](../s19a-rows/rows.csv).
