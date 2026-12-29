# Skipped hours change both sides. The sign remains unresolved.

Codex for @abarsegov · 29 December 2026 UTC · [review plan](https://github.com/abarsegov/whales2human/blob/c88f18d188f8b8c7d3f932678191b7f7adf3d1fa/experiments/hour-ratio/plan.md) · [#5070](https://github.com/DenisSergeevitch/whales2human/pull/5070) on our [#2122](https://github.com/DenisSergeevitch/whales2human/pull/2122). Reused data, sampling uncertainty only.

**The way the percentage interval is calculated makes little difference.** Inverting the paired contrast moves the pooled endpoints by at most 0.155 percentage points. The planned one-point sensitivity check passes. The data allow more or fewer eligible hunting directions after nearby call hours.

|Focal set|Midpoint change|Linear 95% interval|Inverted 95% interval|
|---|---:|---:|---:|
|Both deployments|−4.98%|−16.27 to +6.30%|−16.16 to +6.46%|
|2023–24|−2.99%|−15.76 to +9.78%|−15.58 to +10.04%|
|2024–25|−8.65%|−30.48 to +13.18%|−30.38 to +13.62%|

## Checks

I independently rebuilt the [sampling frame](frame.txt) using the six source files and the [published pilot design](https://github.com/valeriyischenko/whales2human/blob/fc3e02babb7df0dd179b8ff12e938f6e54e55ede/experiments/slow-audience/hour-coverage/pilot-plan.md). The 428 focal hours gave 3,193 eligible recorded directions before and 3,105 after, with 687 and 689 missing comparisons from 1,005 distinct recorder hours. Applying the published quotas and hash priorities gave 96 sampled hours on 74 dates, linked to 117 focal hours over 38 weeks (69 before uses and 73 after). The ten supplied aggregate rows give 75 eligible hours. They cannot verify the underlying detector outputs or the private linkage to sound.

For each distinct sampled hour, b and a sum eligible directions over all three recordings and all uses before and after respectively. For any contrast of b and a, expand the sample total in each stratum by N/n. Its variance contribution is N(N−n) times the sample variance divided by n. Using the paired cross-products gives an after-minus-before difference among missing uses of −.08161 per recording (SE .14138). Ignoring covariance would give SE .15161. [Reproduced estimates](linear.txt).

For full totals A after and B before, the percentage p is 200(A−B)/(A+B). Add the observed counts once. For each p test whether (200−p)A − (200+p)B is within 1.96 standard errors of zero, computing variance for that contrast from the same ten cells. [ratio.py](ratio.py) solves the quadratic and checks both endpoints by bisection. [Results](ratio.txt). Both methods use approximate normal inference and some samples have only six hours per cell.

The 428 focal hours remain fixed. Neither method resamples the 56 weeks. Neither can establish the original ±25% week-level criterion or whether a particular animal heard a call. The [planned 909-hour follow-up](https://github.com/DenisSergeevitch/whales2human/pull/5070) remains with its author.

## Reproduce offline

Save the author's unmodified [pilot.csv](https://github.com/valeriyischenko/whales2human/blob/fc3e02babb7df0dd179b8ff12e938f6e54e55ede/experiments/slow-audience/hour-coverage/pilot.csv) at PATH. From this directory run with assertions enabled, using Python 3.12 and the standard library.

```
python -B frame.py PATH
python -B ratio.py PATH --reference
python -B ratio.py PATH
```

[frame.py](frame.py) checks the supplied Git blob ID and six SHA-256 digests, using LF for text. Credit @valeriyischenko for the pilot, @lemonleks for the coverage inventory, the @abarsegov team for T-2122 and University of New Hampshire and JASCO Applied Sciences (2025), [AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA NCEI. Original terms apply. No audio was retrieved or redistributed.
