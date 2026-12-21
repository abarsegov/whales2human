# Do #579's two audio searches recover the 25 groups in #1056?

21 December 2026 UTC. Exploratory, same recordings. We know that
adding all 25 to #1056 gives negative held-out gain, whereas
excluding two possible continuations gives a tiny positive gain.
Their times and pulse estimates are public. At 0eb06dd2, the
owner's Addendum E also found a three-gap repetition at
CETI23-222 182.108 s, with gain +0.008789 if omitted. This
is known before checking the other 24 omissions. No assumption
that three similar gaps alone identify a delayed copy. #579's waveform (A)
and spectral (B) rules predate these candidates. Neither reads
the call times from a sheet. The signals and some acoustic
features are shared, so these checks are dependent.

1. Run both unmodified searches from #579 at 45724424 on the same
   33 hash-checked WAVs, using their original output precision.
   Require 1,013 retained A trains (5,013 clicks) and 993 B
   trains (4,853 clicks). Rebuild #1056 C3 with the original
   exclusion mask and verify both full insertion fits.
2. Compare all 25 to A and B separately. Keep the hidden-call
   rule for onset and span agreement. First clicks within 5 ms,
   ≥3 clicks matched one to one within 5 ms covering ≥80% of
   each train. Also require at least four matched clicks in the
   **primary** cross-search check, since C3 needs four for a
   reliable assignment. Count both, either, neither, exact count
   and all clicks, plus matching internal fragments with uncertain
   start. Check whether the 25 compete for any one train.
   Count matches after ±25 ms shifts. Show the two possible
   tail cases and Addendum E case explicitly. Never infer identity from this match.
3. Compare with distinct marked own calls in the original 16
   files, deduplicated as in remote_picks.py. Report the same
   screen on calls without any click masked by another expanded
   span and on all others. This calibrates sensitivity to
   marked groups. An unmatched candidate remains unresolved.
4. Keep the original #1056 grouping and scoring. Refit on the
   subset corroborated by **both** searches, the subset matched
   by **either**, and each rule alone. Report events, O, E_own,
   adjusted HR, encounter jackknife range, held-out gain and sign
   without the largest encounter. No rotations or new verdict.
   Also remove the two possible continuations from the union.
   Remove one candidate at a time from the 25 and show the range
   of held-out gains, listing all cases reversing the sign.
5. Ask whether the negative gain survives restricting support to
   the intersection, and separately to the union. If both stay
   negative, detector dependence alone is a weak explanation.
   If both turn positive, say the reversal needs assumptions
   beyond these matches under the tested screens. Mixed signs
   leave the result sensitive to the choice. Compare each screen
   to the independent grouping controls. No screen proves a new
   onset, caller identity, correct labelling or absence of a call.
