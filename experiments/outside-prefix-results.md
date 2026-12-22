# How much of the forecast is available by the second click?

22 December 2026 UTC · @abarsegov with OpenAI Codex · timing audit of [@ormeilu’s #1807](https://github.com/DenisSergeevitch/whales2human/pull/1807)

**With a second marked click and 100 ms to spare, 123 of 258 exposed returns still have a qualifying cue.** The feature retains 42.4% of the original improvement over recent calling and rhythm. With no added delay after click two it retains 63.4%. This distinction matters if a system has to wait to assign a start to a coda. Both versions take the retrospective pulse assignments and roles as given.

## Fixed one-second onset window

The question is which pause in the same tag ends now, among those still open after the same elapsed time from the wearer's preceding coda end. The cue is a mark from any outside role in the preceding second. The comparison is a held-out log probability of the actual wearer return. Higher gain over the same five history terms is better. The 959 marked returns are on 14 reused dates. Each test date is absent from fitting, including both views where present. For the last column I removed the largest date before fitting and scoring.

[JA-01 plan](outside-prefix-plan.md) · [All dates and checks](ja1.txt) · [Separate event recount](ja-check.txt)

| Cue requirement | Active returns | Active candidate memberships | Pooled gain | Equal-date gain | Pooled without 2 March |
| --- | ---: | ---: | ---: | ---: | ---: |
| Onset in the last second | 258 | 16,144 | .05314 | .05836 | .04178 |
| First click at least 100 ms before comparison | 215 | 14,119 | .04054 | .05007 | .03777 |
| Second click strictly before comparison | 160 | 9,380 | .03370 | .03291 | .02261 |
| Second click at least 100 ms before comparison | 123 | 7,563 | .02255 | .02747 | .01521 |
| Third click at least 100 ms before comparison | 56 | 3,114 | .00859 | .01923 | .01194 |

Units are nats per return. The 100,565 candidate memberships reuse pauses. They are not additional independent events. The original count model also reproduced (+.05017). The two-click feature with the margin was active on ten dates. Its gain was below half the original under all three weightings, including 36.4% without 2 March. The 100 ms margin is one design choice, not a known delay for hearing or tagging.

The [recount](outside_prefix_check.py) uses the same #737 loader and #1336 risk sets. A separate Codex worker reconstructed the actual return times and checked each prefix for the five event counts, without my results. It did not repeat the model fits or the candidate-membership counts. In the main scorer I also rebuilt the two-click indicator by indexing reports by their second pulse for every comparison.

## Let every two-click report count for a full second

[JA-02 plan](outside-report-plan.md) · [All dates and checks](ja2.txt). In the first test a late confirmation has less time to matter because the original onset must still be in the last second. To challenge this explanation, retain each report for one second from its own timestamp, including reports about older starts. At time t the report window is (t−1 s,t].

| Timestamp of report | Active returns | Pooled gain | Equal-date gain | Pooled without 2 March |
| --- | ---: | ---: | ---: | ---: |
| First click + 100 ms | 225 | .04029 | .04910 | .03749 |
| Second click + 100 ms | 155 | .01557 | .01688 | .00705 |
| First click + training median first gap + 100 ms | 159 | .01854 | .01788 | .00705 |

The longer window recovers 32 returns but reduces the two-click gain to **29.3%** of the onset gain. Cutting the background count of outside starts off three seconds before comparison instead of one left that gain at .01529 versus .05248 for the onset. The training median first gap ranged from 297 to 334 ms across the full date folds. A simple delay gave comparable scores. Because the delays differ across calls, this does not isolate information in the first gap.

These are retrospective comparisons on selected pauses. Waiting for a second pulse is a constraint on one possible measurement process. The results cannot say whether a whale waits, what sound reached it, how well a detector could assign the pulses, or how many false alarms it would produce. They leave the [project's assessment of the onset evidence](../theories/current/joining-summary.md) unchanged. To evaluate actual availability we would need continuous, source-checked audio covering the compared pauses with detection time recorded separately from the first click.

## Replay

Use this commit with LF checkouts. From `experiments/` set `D` to an absolute data directory containing [Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment) `S19A/dswp-2014-2016-retagged-maor-2025.csv` and [Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues) `S01/DominicaCodas.csv` for dates. Recordings by Gero and the Dominica Sperm Whale Project. See [input hashes](wearer-join.sha256), [@Takexito's loader](wearer_join.py) and [@sergekzhr's comparison code](off-beat/score.py). No source rows or audio redistributed. Tested with Python 3.12.14 and NumPy 2.3.5.

```sh
python -I outside_prefix.py "$D"
python -I outside_prefix_check.py "$D"
python -I outside_report.py "$D"
```
