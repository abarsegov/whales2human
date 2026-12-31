# How much comparability across three audio files is needed?

FL300 · 31 December 2026 UTC · @abarsegov with OpenAI Codex.
[FL299](window.txt) found only two of nine eligible Mauritius
pairs within the same WAV. Both have identical B prior motion,
and their peak order follows scene time at both detector spacings.
The Mauritius rows and earlier aggregate scores are known. Test
a specific nuisance model, leaving every within-WAV ordering
untouched. No estimation of real recording gain, detector errors
or physical peak loss. The detector uses local thresholds and a
constant amplitude multiplier need not change a count at all.

Use only the seven eligible Mauritius anchors already pinned.
Check the per-pair equality between peak and time ordering on
both within-file pairs. Show whether changing an uncertain rating
can make the within-file future numerator zero with informative
pairs. Separate that from a formally unsupported prior comparison.

## Relative level of a score

Use the original across-file comparisons of #5440. As a sensitivity
test add one integer to each file's three-second count score.
Give **all** anchors in a file the same shift at both detector
spacings. This is a scoring transformation, unrestricted by
physical count limits. The cost is largest minus smallest shift.
Normalize the smallest to zero. For three files it suffices to
enumerate costs up to twice the largest count range plus two.
Any adjacent gap in the sorted shifts exceeding the full count
range can be shortened to that range plus one without changing
any ordering or tie, at either spacing.

For each joint resolution of the uncertain Mauritius votes,
compute the minimum cost of any **supported failure** of the
primary ranking at either spacing and at both with one shared
shift. Repeat for positive future ranking on the subset holding
B's prior fixed. Keep every other choice and gate as in FL299.
Track unsupported cells separately. For the earliest witness
in ascending (cost, shift tuple) order report the two prior
and future numerators and informative counts. Give the result
for the lone-definite-vote convention and for agreed anchors
only. No optimization of labels or of the gate. A zero or a
tie with prior counts as a failure only with informative pairs.

Check the extrema by enumerating attainable order patterns
separately using signed file differences relative to the first
file. Verify minimum costs and failures for each labeling.
If no supported failure occurs, state the invariance to this
class of shifts. If one occurs report the smallest displacement
in count-score units and the affected comparisons. These are
calculations on two reused camera settings, no evidence about
the probability of a shift or the identity of a recipient.
