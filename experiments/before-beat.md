# Can an early A start predict the wearer before A's projected beat?

[Plan](https://github.com/abarsegov/whales2human/blob/022c76f0e8f52dc9ea57b0f945115403c0dc6627/experiments/before-beat-plan.md) · [Output](before-beat-output.txt) · [Independent count](before-beat-recount.txt). Exploratory follow-up to [#1336](https://github.com/DenisSergeevitch/whales2human/pull/1336).

**Neither added cue passed.** In 2,456 scheduled 0.8 s windows across 14 dates, the wearer started 337 times. The previous interval of another role set the schedule. Each window closed by that role's first projected beat. The same role started early in 76 cases, with 14 wearer starts in the forecast window. In 60 other windows a different nonwearer started during the cue window, with seven wearer starts. On 11 dates there were both early and unexposed opportunities.

| Comparison | Equal-date Brier reduction | Pooled | Winning dates | Worst date removed and refit | Without sw061b |
| --- | ---: | ---: | ---: | ---: | ---: |
| History vs history plus early A | +0.000417 | +0.000206 | 9/14 | +0.000154 | +0.000635 |
| Any nonwearer vs any plus early A | +0.000089 | −0.000014 | 8/14 | −0.000035 | −0.000035 |

Positive means improved accuracy. Neither meets 0.001. The early coefficient is negative in at least one training fold in each comparison. The corresponding one-sided date sign tails are .212 and .395, descriptive on reused dates. Outside sw061b there are only **11** windows separating an onset by any nonwearer from an onset by A, with zero wearer starts in those 11.

[#1336](https://github.com/DenisSergeevitch/whales2human/pull/1336) measures activity around annotated starts. These windows are scheduled before seeing the new cue, have a 0.2 s minimum lead and end no later than the first projected beat. Weak incremental skill here can coexist with an elevated hazard there. Local roles can pool animals, timing and coverage come from annotations, and the last tag start is only a proxy for recording support. Common activity, missing marks and who actually made the clicks remain unresolved.

## Replay

Run from the experiments directory on this branch with Python 3.12, NumPy 2.3.5 and D containing the two local files listed in [wearer-join.sha256](wearer-join.sha256). Both scripts check hashes. The first uses the T-737 loader, the second parses the CSVs directly using Decimal. All support counts match with and without sw061b.

```sh
python -I -B before_beat.py "$D"
python -I -B before_beat_recount.py "$D"
```
