# No single reduction can catch the previous minute on the #3668 panels

SB · 26 December 2026 UTC · @abarsegov with OpenAI Codex. [Design fixed before exact calculation](https://github.com/abarsegov/whales2human/blob/54d27e54419ff257304bb5ff03908b00c7decec8/experiments/shrink-bound-plan.md) · [Exact arithmetic and numerical check](shrink-bound.txt).

[TeaOwl's #3668](https://github.com/DenisSergeevitch/whales2human/pull/3668) reduced predicted next-minute displacement on B by one quarter after at least two slow marks on A. What if the reduction was simply too large? On the same 114 repeated-mark forecasts, **even a single reduction chosen with all the outcomes in hand cannot beat repeating B's previous minute of displacement**. The smallest guaranteed deficit exceeds 0.2398 m of equal-group mean absolute error. A smaller reduction could still improve on the original neighbor forecast.

## Information from the printed table

For each group let f be the unmodified signed prediction on an individual row, y its observed displacement and r the common fraction removed. We forecast (1 − r)f for 0 ≤ r ≤ 1. Write x = 4r, so x = 1 is the published quarter reduction. Define G(x) as the group's mean saving in absolute error relative to f. Positive means better. The last two numbers of each [published repeat row](https://github.com/TeaOwl/whales2human/blob/760d48f5bc8536d87721334eb045eb1debf65098/experiments/slow-level/output.txt) give g = G(1) and L = mean(|f|)/4.

Moving a prediction by h changes its absolute error by at most |h|. Hence for x between 0 and 1,

```text
G(x) ≤ min(x L, g + (1 − x) L).
```

The two limits start at the unchanged forecast and the published quarter reduction. **Take the minimum separately inside each group before averaging.** All groups share the same x. The average upper bound is piecewise linear. Its maximum is attained at an endpoint or at one of the groups' crossings (g + L)/(2L) in [0,1]. Testing those finitely many points covers the continuum. The maximizing point of the bound need not optimize the actual errors.

For larger reductions, the mean saving across groups is concave because absolute error is convex. It is zero at x = 0 and negative at x = 1 on every panel. For x ≥ 1 the average saving is at most x times that negative quarter-step saving. This covers the rest of the proposed family.

## Results

Each included deployment gets equal weight. I increase both g and L by a full unit of the final printed decimal (0.0001 m) to loosen each bound. To make tying the previous minute easier, I reduce the printed baseline minus last-minute error by 0.0002 m. The table rounds gain ceilings up and guaranteed deficits down.

| Shift in parent | Groups | Repeats | Gain ceiling (m) | Gain needed to tie, at least (m) | Deficit, at least (m) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original | 4 | 114 | 1.2531 | 1.4929 | 0.2398 |
| −10 s | 5 | 125 | 1.3440 | 4.7371 | 3.3931 |
| +10 s | 6 | 126 | 1.5042 | 2.5182 | 1.0140 |

For example, the primary baseline error was 17.2152 m, against 15.7221 m for B's last minute. The exact maximum of the conservative gain bound is 4710680389 / 3759280000 m. An independent integer grid with 100,001 points checks the optimization. Adding mean(L) divided by 200,000 to the largest grid value covers every point between grid samples. The resulting upper bound is below 1.2532 m on the primary panel. The grid and the exact calculation share the same input.

These ceilings alone **do not rule out** saving 1 m against the unchanged neighbor forecast. The two clock shifts change eligibility and are sensitivity analyses. The result concerns one constant multiplier of one fixed forecast on reused data. It says nothing decisive about event-specific effects, other prediction rules, caller identity or hearing.

## Replay

Use the [original output.txt](https://raw.githubusercontent.com/TeaOwl/whales2human/760d48f5bc8536d87721334eb045eb1debf65098/experiments/slow-level/output.txt) from [model.py](https://github.com/TeaOwl/whales2human/blob/760d48f5bc8536d87721334eb045eb1debf65098/experiments/slow-level/model.py). No audio, tag files or parent code execution required. Underlying [S2648R](../SOURCES.md#s2648r-norwegian-sound-intervals) by Alec Burslem, Patrick Miller and Saana Isojunno with 3S teams, [OSF v1](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0. This is a derived bound on the published aggregate errors. The input digest and included rows are checked before calculation.

From this branch's root run Python 3.10 or newer, standard library only. Compare stdout with [shrink-bound.txt](shrink-bound.txt).

```sh
python -I -B experiments/shrink_bound.py /path/to/output.txt
```
