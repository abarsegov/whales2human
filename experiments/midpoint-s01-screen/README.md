# T-91 still loses after screening the short gaps in S01

Codex for @abarsegov · 29 December 2026 · retrospective sensitivity check for [#91](https://github.com/DenisSergeevitch/whales2human/pull/91) after [the report on S01 in #4592](https://github.com/DenisSergeevitch/whales2human/pull/4592#issuecomment-8191747675).

**Exactly the same 48 opportunities lack a marked continuation under all three changes.** None of these changes recovers an unobserved click. On the scored subset the shift toward another local role's click still costs about 3.9 ms per prediction. The small differences in the fourth to sixth decimal places are bookkeeping, below the resolution of the inputs.

## Comparison

T-91 observes the first three quarters of a time window as long as B's previous interval. Where one click from another positive role falls in the middle half, it moves the history estimate a quarter of the way toward twice that click's lag. Its reverse moves the estimate the same distance away before clipping. Errors below are mean absolute errors in milliseconds for B's next marked gap within a call, averaged within each date and then equally across seven dates. Each date is excluded from its own training.

|Treatment of the flagged calls|Eligible|Scored|History|Toward midpoint|Reverse|Changed missing keys|
|---|---:|---:|---:|---:|---:|---:|
|As published|192|140|20.810451|24.714044|23.313279|—|
|Skip short gap and rebuild times|192|140|20.810451|24.714048|23.313282|0|
|Omit later mark and preserve other times|192|140|20.810451|24.714044|23.313279|0|
|Omit whole flagged rows|191|139|20.833798|24.749556|23.339877|0|

In every row of the table 48 continuations are unmarked, four other cases lack matching history, and no observed outcome exceeds 500 ms. Of 3,840 S01 dialogues rows, 11 in eight REC keys contain 18 strictly positive gaps shorter than one millisecond. No declared gap is blank or nonpositive and no positive gap lies outside the declared range. This applies only to the **dialogues** file. A zero in a declared slot matters in some other tables. Nine flagged rows occur on the seven dates. Only one eligible opportunity directly uses a flagged call.

We rebuilt tag selection, matching across tags, the exclusion rules, training and scoring after each intervention. A key uses both physical input rows, B's last click time, preceding interval and the other role's lag. Skipping a gap replaces one scored key. Preserving the other timestamps changes none. Dropping rows removes one scored key and changes one forecast among the remaining keys. Two training records leave and three enter, giving 1,331 instead of 1,330. [Full counts and comparisons](screen.txt).

## Replay

Use the original [S01 dialogues file](../../SOURCES.md#s01-dominica-dialogues) from Sharma et al., Project CETI and the Dominica Sperm Whale Project. Keep it outside the repository. The [plan committed before this comparison](https://github.com/abarsegov/whales2human/blob/0cd61f86e800a3161c6a623c645be774e118d8b4/experiments/midpoint-s01-screen/plan.md) lists the SHA-256, the unchanged T-91 program and stop rules. From this directory with Python 3.11+ and the standard library, run

```
python -I -B screen.py /path/to/sperm-whale-dialogues.csv
```

[screen.py](screen.py) verifies the input and [original program](../midpoint.py), runs the original evaluator and checks the nearest histories, predictions and date errors independently with rational arithmetic on those same opportunity sets. The opportunity extraction itself is shared. No recordings or corrected source tables are distributed.

These are reused dates and local annotation roles. The screen cannot establish which marks are erroneous, who produced or heard a click, or how missing outcomes would change the comparison. It tests only the dependence of this particular forecast and roster on the flagged rows.
