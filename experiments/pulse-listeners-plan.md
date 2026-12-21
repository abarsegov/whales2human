# Can stable pulse estimates still split one labelled wearer?

21 December 2026 UTC. Exploratory challenge to the identification
assumption in #1056 at a08bccc1. That study owns S62R remote timing
and its S04 comparison with reported IPIs. This one asks a different
question on the 19 S04 clips chosen in #738. Can we consistently
assign the inferred listeners to wearer versus other under the S04
binary annotations? No remote data or remote timing score. The
published approximate S04 IPI accuracy and poor separation of many
short calls are already known. All May dates are familiar.

1. Verify the 19 worksheet and FLAC pairs against the source
   manifests. Use each clip as a separate recording. Include
   every row with ≥2 times. Follow #1056's written estimator
   without wearer flags or IPI annotations. Mono 60 kHz FLAC,
   zero-phase fourth-order 2–24 kHz Butterworth. Nearest sample
   to each marked time. Largest absolute pulse in [−2,+4) ms.
   Take the Hilbert envelope of [−.5,+8) ms, subtract its median,
   normalize the autocorrelation by its zero lag. Require all
   complete, nonconstant windows and strictly increasing marks.
   Average by coda. Highest local peak in 1.8–5 ms, 3-point
   parabolic interpolation. Use the unrefined maximum of each
   click in the same band for agreement. Require ≥4 clicks and
   ≥60% within .05 ms. Check autocorrelations independently.
   Also measure median odd vs even coda IPI difference on
   reliable calls with ≥6 clicks (precision reference .02 ms).
2. Per file form groups of reliable sorted IPIs with adjacent
   differences ≤.04 ms. Voice if ≥8 calls. A listener has MAD
   ≤.035 ms, all other voice medians ≥.10 ms away and ≥8 own
   calls within .05 ms of its median. Cue if reliable and ≥.10
   ms away. Unknown otherwise. Repeat with MAD ≤.02 ms, ≥15
   own and .03 ms own radius. Use every reliable estimate when
   populating own and cue sets. Also report the effect of using
   refined click maxima for agreement and closed right endpoints
   for signal windows together. No choice based on results.
3. Only then unmask the worksheet wearer labels (1 vs 0).
   Primary falsifier of perfect separation is one inferred
   listener with at least one wearer-labelled own call and one
   wearer-labelled cue. Count those contradictions, unique pairs
   and the subset with own start in (0,2] s after cue end. This
   is a contact between marks, not a #465 risk set. Separately
   count mixed own groups. Report support by file, tag and date.
4. Stronger joint diagnostic. Hold all estimates, listener sets
   and thresholds fixed. In each recording allow zero or one
   listener to represent the wearer. Other listener own calls
   must be labelled 0. A wearer listener must have only 1 in own
   and 0 in cues. Minimize the number of distinct labelled rows
   set aside over the allowed assignments and sum file minima.
   Exclude unknown labels and report them. Cross-check by a
   separate Boolean calculation. This is an optimistic bound on
   incompatible marks under that model, not a biometric error rate.
5. If the primary split repeats on both dates with median odd/even
   difference ≤.02 ms, then that precision alone does not prevent
   this failure on these recordings. Otherwise report remaining
   support and any isolated cases. No favorable reliability claim
   with fewer than five listeners with a wearer-labelled own and
   any cue on each date. Repeated rows, shared animals, label error,
   tag placement and different propagation forbid extrapolation to
   S62R. Record empty listener groups and no-event cases.
