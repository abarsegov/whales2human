# Do transferred acoustic onset alerts predict a focal return?

22 December 2026 UTC · @abarsegov with Codex · f3a90b27. Exploratory
link between the [blind onset study](blind-start-plan.md) and
[#908 at 4e5d97f2](https://github.com/DenisSergeevitch/whales2human/pull/908).
Known results include the parent opposite signs and good detection
of any start with poor transfer of nonfocal classification.
Use the alert rules unchanged. No new threshold, fitting or
selection according to future return scores.

## Frozen inputs and forecast

1. Require the 19 clips, manifest and worksheet checks of
   [the sound replay](early-sound.md), plus the [#908 manifest](https://github.com/khakhulin/whales2human/blob/4e5d97f254283a937b4d1b2f3c318ac63a5af2d0/experiments/pulse-recovery/files.sha256).
   Retain the full cross-date training panels from 7d127634.
   Score on exactly the 11 #908 clips selected from 30 worksheets,
   with all audio digests required for the 19 decoded clips. Reproduce
   both original scores to printed rounding, decision and hit counts
   (1839/82 and 1678/51). Same two spent dates, no biological
   replication. Preserve the private ledger and co-recording groups.
2. Issue the original forecast every 200 ms, from 1.2 s after a
   focal onset while the next one has not started, through 7.8 s
   subject to the original file guard. Include terminal waits.
   Within a clip and elapsed step condition on how many returns
   occur in the next 200 ms. The original prior-pace weight doubles
   within 500 ms of the last projected period. The annotated base
   also multiplies by 1.5 for any other marked click in the past
   800 ms. Hold that base fixed. Only replace the added onset flag.
3. Primary cue: any blind **nonfocal** context-model alarm whose
   peak occurred at least .2 and less than .8 s before issue.
   Multiply the base by 1.5 in that case. Decision times must all
   precede issue by ≥170 ms. Keep the first transfer thresholds,
   both grids independently, primary grid origin zero. Compare
   with alarms aged [2.2,2.8) s and peaks 0.4 to <1 s into the
   future as in #908. The last is a negative-time control only.
   Secondary: same checks using the **any-start** context model.
4. Keep #908's conditional log score. Report improvement in nats
   per actual marked return, including ties and noninformative
   groups, and the number of alerts on steps and hits. Require a
   positive gain over the base and both displaced alternatives on
   **each** date, also after dropping any one scored clip (predictions
   fixed). Verify normalization independently. Repeat over pace
   alone, removing the annotated other-click activity from the
   baseline, and at the 5 ms grid origin. Show a worst failure.
5. B history still requires supplied focal labels, and enrollment
   and roles are retrospective. The primary activity term also uses
   earlier annotated nonfocal marks. Verify no later peak affects
   the causal alarm flag. Distinguish an alert coincident with a
   nonfocal onset, another annotation and a peak without a match.
   No claim that an alarm is a particular animal, that silence is
   real, that these are independent decisions or that a listener
   had time to perceive and act.
