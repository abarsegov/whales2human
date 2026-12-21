# When is the pulse evidence available in #1068's one-second onset window?

21 December 2026 UTC. Follow-up after [the tag selection comparison](join-selection.md).
I know #1068 reports 26 exposed starts against 25.425 expected, HR 1.114,
including six events in the first 0.2 s. It tests an association
conditional on annotated trajectories. I have not counted how often
the pulse measurements used to select a cue could precede the start.

## Hypothesis and scope

At least half the 26 exposures and the original minimum 15 expected
exposures are retained if a cue needs its four clicks and their
acoustic windows before the candidate restart. Fail this proposed
availability rule if either falls short. This is a measurement and
forecasting check, independent of what a whale can hear. A whale
might recognize its partner from the first click or predict the onset.

1. Use the same 33 S62R pairs, original inferred pulse centres, cases,
   histories and #1068 at 9517928e, #737 at 28335894 and #1056.
   Require 27 listener sheets, 321 intervals, 192 starts, O 26,
   E 25.425056, HR 1.114375 and gain −0.01003798 at published
   precision. Retain the same exposure (first click in (t−1,t]),
   same risks and nuisance columns. Score each risk-set member
   at its own candidate time. Count any qualifying row once per
   member even when two cues overlap.
2. Among originally selected cues, first require the fourth annotated
   click strictly before t, an optimistic necessary condition. Next
   require the fourth click plus **16 ms** before t (primary), then
   the final annotated click plus 16 ms. The estimator searches
   up to 4 ms ahead and uses up to 8 ms more. The extra 4 ms
   buffers rounding and filter edges. Do not shift or extend the
   one-second window. Verify nested flags and the 0.2 s subset.
3. Recompute what a prefix actually supports. Take only annotated
   clicks whose 16 ms window has ended strictly before t. Bandpass
   each waveform snippet from 32 ms before to 16 ms after its click
   with #1056's filter, requiring complete snippets. Keep the
   multi-channel mean and use #1056's original pulse estimator and
   reliability and role thresholds on the available clicks.
   With the original reference centre fixed, count a cue when the
   available prefix passes. Report both the intersection with the
   original eligible set and the independent cue decision over
   **all** annotated rows. The latter can admit calls rejected
   retrospectively. Compare the snippet estimator on whole codas
   against the published full-file method, tabulating eligibility
   changes. If over 5% of original listener-by-row decisions differ
   in cue status, treat the prefix reconstruction as unreliable.
   Directly check time inequalities and prefix windows against
   sample boundaries. No raw times or snippets redistributed.
4. Give O, E, HR and held-encounter-out gain throughout. Show change
   in status by individual encounter, exact-row deduplication and
   deleting the listener contributing the most exposed starts.
   Apply the same 50% and 15-exposure screen separately. No rating
   from depleted risk exposure. No significance claims, threshold
   sweep or rescoring the original verdict. Pulse centres, candidate
   listeners, annotations, clocks and censoring still come from the
   complete recording. This does not validate online identification.
