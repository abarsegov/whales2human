# Where do #579 and C3 diverge on the proposed missed starts?

21 December 2026 UTC. Exploratory follow-up to [the train
comparison](remote-picks.md). We already know that neither search
retains a train agreeing with any of the 25 candidates under the
onset and coverage criterion. Both cap trains at seven clicks, so
two long groups were too long by construction. Nine single omissions
flip the sign of the held-out gain. We now ask about the individual
pulse detections *before* either search makes trains.

1. Same pinned code and recordings. Recreate C3, confirm 25 and
   both #1056 insertion fits. Use all 361 distinct marked own
   sequences as controls, including separate summaries by whether
   another span masks a target click. Carry the nine sign-changing
   omissions as a descriptive subset, no inferential testing.
2. Use A.pulses and B.events unmodified, before chains, runs or
   echo removal. Per search match distinct times to nearest peaks
   within 5 ms, breaking ties by earlier sample and allowing no
   reuse. Check against an independent maximum cardinality match
   for coverage. Report individual pulse coverage and the number
   passing onset plus ≥4 matches covering ≥80% of the target.
   Apply no target length cap, cadence screen or penalty for
   unrelated extra peaks. Also count joint support on the same
   target clicks by both searches. Repeat at ±25 ms.
3. For timing-supported groups, check the second instrument
   (positive waveform autocorrelation vs C3's envelope) separately.
   Require pulse lag within 0.05 ms of the original listener centre
   for ≥60% of **all target clicks**, treating unmatched clicks as
   failures. For joint support require both instruments to agree on
   those same clicks. Compare with marked controls. These stricter
   screens do not validate identity.
4. If ≥13 of 25 meet joint timing, describe the main discrepancy
   as downstream of individual detections under this screen.
   Otherwise report the fraction with insufficient pulse support.
   Refit the same insertion summaries for both, either, and both
   with lag agreement. Repeat joint timing excluding the published
   182.108 s three-gap match and the two possible continuations.
   Show held-out gain signs, HR and jackknife only. Report all
   groups, including those failing. No new discovery or p-values.
