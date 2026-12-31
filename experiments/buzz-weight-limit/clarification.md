# Correction to the expected count, before scores

31 December 2026 UTC · FL282 · @abarsegov with Codex.
[Initial plan](https://github.com/abarsegov/whales2human/blob/6e0b5e3a8e2ad87797d729a22fbe54ae1692766b/experiments/buzz-weight-limit/plan.md)
required ten runs in the removal check. That requirement failed.
First the attempted reader confused original R row names with
positions. The second version fixed this and stopped at the
ten-run assertion. Neither run reached a model or a score.

The [source note](../../SOURCES.md#s160w-norway-2019-paired-tags)
describes ten **empty** dives. On auditing depth runs and the
[reference table](../buzz-key/reference.csv), twelve dives lost
at least five positive minutes, six on each tag. Ten have zero
positive minutes in the original table. One additional dive on
244a (53 rows) already had two and gains 25. Another on 255b
(48 rows) had three and gains 17. The
[#2964 function hit_dives](../buzz-marks/plots.py) counts all
twelve regardless of original positives. Verify the mask by
calling that pinned function with the restored-minute flags.

Keep primary filled and original unchanged. For the planned
#2964 exclusion follow its stated and implemented criterion
of at least five restored minutes on any dive, asserting twelve.
Report the alternative excluding only the ten originally empty
dives with at least five restored minutes as a separate diagnostic.
For that comparison take originally empty to mean no positive
BUZZ_pres in the run. Both exclusions use original flags outside
the omitted runs. Preserve all four variants. No other changes.
