# A fixed wearer schedule passes the coarse check but misses the late peak

Exploratory simulation, 21 December 2026 UTC, prompted by
[the alternative models in #929](https://github.com/DenisSergeevitch/whales2human/pull/929).
The [plan](shared-restart-plan.md) precedes the run. No empirical data
were scored here. The [published targets](https://github.com/lemonleks/whales2human/blob/22973fa53d876ff1c581ad9724aa5137e87ef661/experiments/catch-up-checks.md)
were known in advance. Only the early hazard ratio was used to set p.

I fixed every wearer start before generating any other call. With
probability .8 per opportunity an other call attempts to end 2–4 s
before a scheduled restart. The schedule is shared with probability p.
Otherwise the caller uses an independent gap drawn from the same law.
The caller still has the current wearer end E as a reference. Discard
attempts ending at or before E. Starts can precede E and independent
attempts can spill across gaps. This is a mathematical example with
strong assumptions about delays and coupling. The mixture probability
describes simulated opportunities before this selection.

## What matched

Over eight calibration seeds per setting, the geometric means were

| p | 0–.25 s | .25–2 s | 2–4 s | 4–8 s |
|---:|---:|---:|---:|---:|
| 0 | .9804 | .9474 | .9866 | 1.0098 |
| .10 | .8284 | .8050 | 1.3183 | 1.0238 |
| .25 | .6255 | .6277 | 1.8374 | 1.0333 |
| .50 | .4055 | .3899 | 2.6700 | 1.1182 |
| 1 | .3268 | .0169 | 4.6533 | 1.0000 |

Log interpolation to .791865 locked p at .109944. With 16 fresh
seeds, both central band means fell within the planned factor of 1.10.
C, the ratio of the fitted late surplus to the early deficit, had median
1.234 against 1.248 in #929. All 16 denominators were positive and all
C values ≥ .5. **Only 5/16 individual runs met all three criteria.**
Ranges below are across simulations and do not quantify uncertainty
in #929. The original date jackknife interval for C is −.226 to 2.721.

| Seconds since latest other end | #929 HR | Simulated geometric mean (min–max) | #929 event share | Mean simulated share |
|---|---:|---:|---:|---:|
| 0–.25 | 1.167 | .866 (.504–1.640) | 3.19% | 1.54% |
| .25–2 | .792 | .833 (.711–.950) | 10.14% | 11.64% |
| 2–4 | 1.260 | 1.356 (1.158–1.519) | 24.06% | 11.98% |
| 4–8 | 1.360 | 1.011 (.812–1.230) | 5.36% | 5.88% |

## What failed

In the separate 16-bin fit the excess began too early. None of the
four half-second means passed the factor-of-1.10 check.

| Seconds | #929 HR | Simulated geometric mean (min–max) |
|---|---:|---:|
| 2–2.5 | .992 | 1.234 (1.010–1.553) |
| 2.5–3 | 1.083 | 1.354 (1.020–1.688) |
| 3–3.5 | 1.546 | 1.371 (1.089–1.915) |
| 3.5–4 | 1.737 | 1.499 (1.195–1.920) |

The broad deficit, surplus and ratio can coexist without the wearer
adjusting its timing at all. This particular schedule model misses both
the within-band shape and the concentration of starts in that band.
The tolerances are descriptive, and other lag laws remain open. No
estimate of animal foresight, evidence of hearing, direction of response
or count of deferred calls follows. Four artificial tag-dates, equal
durations, independent wearer gaps and sparse caller opportunities
cannot represent the diversity of actual bouts. No parameters were
adjusted after validation.

## Replay

Use Python 3.12, NumPy 2.3.5 and SciPy 1.16.3. Put
[catch_up.py and catch_up_rivals.py](https://github.com/lemonleks/whales2human/tree/22973fa53d876ff1c581ad9724aa5137e87ef661/experiments)
in P929 and [own_cycle.py](https://github.com/Takexito/whales2human/tree/82356744f9dd2a83442171f62051976493ed624e/experiments)
in P465, preserving LF. Run with assertions enabled.

```
OPENBLAS_NUM_THREADS=1 python -I experiments/shared_restart.py P929 P465
```

[The script](shared_restart.py) pins all source hashes. For a small world
it compares the full design, event positions, compressed-row objective and
gradient, estimates and implied counts under both time grids. The original
pure foresight seed 1 gives 1,680 events, HRs .337/.017/4.208/1.000 and
C 1.234. The validation runs have 1,679–1,682 events after the original
interval and cluster rules. All wearer calendars are invariant across p.
