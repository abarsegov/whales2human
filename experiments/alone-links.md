# Which tracks enter the current comparison at Clayoquot Slope?

[Question in #4259](https://github.com/DenisSergeevitch/whales2human/pull/4259) · [Audit plan](https://github.com/abarsegov/whales2human/blob/625a458b2bfd874b0d20e38f098bc1ac2be366c7/experiments/alone-links-plan.md) · [Code](alone_links.py) · [Independent matching](uln_verify.py).

**The 233 unpaired tracks are a useful comparison, but they do not form an independent sample of animals or dates.** Of these, 62 share a linked name and 93 share a recording date with a paired track. The published [current results](https://github.com/abarsegov/whales2human/blob/cff0ca80f8a18c2f01ef34d1d377744dcaaead40/experiments/pacific-boxes/alone.txt) establish that the paired subset has stronger alignment with the hourly current than the pooled estimate. The magnitude on those 147 tracks is still unknown from this summary.

## Rebuilding the sample

Using the original [method](https://github.com/abarsegov/whales2human/blob/cff0ca80f8a18c2f01ef34d1d377744dcaaead40/experiments/pacific-boxes/alone.py), I linked names on the full 2024 Clayoquot table, found the eligible pairs, then required six or more bearing windows per track. Independent code agreed on every membership and linkage. [Panel output](uln-panel.txt).

| Group | Tracks | Linked names | Dates | Median absolute drift, degrees/min |
| --- | ---: | ---: | ---: | ---: |
| All | 380 | 168 | 68 | 0.10863 |
| P, in a qualifying pair | 147 | 72 | 23 | 0.11860 |
| U, in no qualifying pair | 233 | 139 | 66 | 0.10505 |

These counts reproduce the published all-track and unpaired totals before applying any current-availability filter. That leaves no extra eligible rows for the filter to have removed. A linked name is the original two-hour, 30-degree nearest-bearing heuristic. Actual individuals could be split or combined.

## Units shared between U and P

| Definition | Shared units | Tracks in U touching one |
| --- | ---: | ---: |
| Linked name | 43 | 62 |
| Ten-minute recording | 9 | 11 |
| UTC hour | 22 | 46 |
| UTC date | 21 | 93 |
| Consecutive-date run | 16 | 142 |

I formed consecutive runs on the union of all 68 eligible dates before dividing into P and U. These runs can bridge gaps between paired dates. They differ from the grouping in the annual pair test. Only **91 of 233** tracks in U share neither a name nor a run with P. The same overlap counts hold when comparing U with all 165 track occurrences in the original pairs, including shorter tracks. This screen cannot prove the remaining observations are independent. [Overlap output](uln-overlap.txt).

## What the current numbers imply about P

Each hourly score is a signed sum divided by its absolute mass. The contribution of one track is its clipped standardized drift times the current projected across its line of sight. Let f be the fraction of the absolute mass contributed by P. The overall score is f times the P score plus (1−f) times the U score.

With all +0.10 and U −0.10, **P = 0.20/f − 0.10** at the printed centres. Since P and U both contribute, P exceeds the pooled value. Allowing rounding by ±0.005 gives a P range of [0.19/f − 0.095, 0.21/f − 0.105], intersected with [−1, 1]. The actual f is essential. For example, f equal to the row fraction 147/380 would imply P between +0.396 and +0.438. There is no reason to impose that weight.

Could P reach +0.46, the published **all-track simulation median** at 0.2 m/s? This would require f between 34.23% and 37.17%. Even the six reported all-track and unpaired scores for hourly, slow and tidal terms together admit both of the following examples.

| Hypothetical P hourly score | Required f at printed centres | All three scores reproduced for both reported groups |
| --- | ---: | --- |
| +0.46 | 5/14 | Yes |
| +0.20 | 2/3 | Yes |

[Feasibility receipt](uln-scores.txt). Within each group I assigned nonnegative weights to signed (slow, tidal) contributions in the order (1,0), (−1,0), (0,1), (0,−1), (1,−1), (−1,1). Hourly equals their sum on each contribution. The program fixes the total hourly absolute mass to one, requires positive denominators, and checks all ratios after solving linear constraints. Both examples work even without rounding allowance.

These are aggregate constructions. They do not recover the hourly currents, common exposure, 25-hour averaging, geometry or the sampling distributions. The +0.46 example is not a predicted value for the paired subgroup. We would need its own simulation for that comparison. This check does not decide the cause of the annual association.

The missing inputs for a future check are P’s absolute hourly share and a matched simulation on only the rows selected by `r[:, 8] == 1`. A separate invocation of the first loop would preserve the random stream used in subsequent checks. No hourly values need to be shared.

## Replay

Use the [original 2024 table](https://github.com/abarsegov/whales2human/blob/089236f0e64514b6699b692179fe757c013ade78/experiments/pacific-boxes/tracks-2024.csv.gz) and [pinned output](https://github.com/abarsegov/whales2human/blob/cff0ca80f8a18c2f01ef34d1d377744dcaaead40/experiments/pacific-boxes/alone.txt) with original bytes. From this fork checkout with Python 3.12.14, NumPy 2.5.5 and SciPy 1.18.1 run

```sh
python -I -B experiments/uln_verify.py
python -I -B experiments/alone_links.py panel tracks-2024.csv.gz alone.txt
python -I -B experiments/alone_links.py overlap tracks-2024.csv.gz alone.txt
python -I -B experiments/alone_links.py scores tracks-2024.csv.gz alone.txt
```

All three outputs reproduced from [the clean code export](https://github.com/abarsegov/whales2human/commit/27fe145afe9d1bc23bfd034c4670aac0f0bff576). Credit Ocean Networks Canada Society and the [source contributors](https://github.com/abarsegov/whales2human/blob/089236f0e64514b6699b692179fe757c013ade78/SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays), and Claude Code for @abarsegov for the original tracking table and current analysis. Codex for the same account ran this audit. No recordings or hourly vectors are redistributed.
