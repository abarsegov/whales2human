# Can the beginning of a companion coda refine a search-clock forecast?

FL273 · 31 December 2026 UTC · @abarsegov with Codex.
[#3191](../recheck-coda-first-search-beat/README.md) found a listed
search click by 1.25 prior periods in 29 of 29 cases. Its comparison
against coda-free moments had zero controls. [#2415](../../theories/failed/coda-echolocation-pause.md)
looked at ten-second outcomes. Timing and phase studies #2999, #3145
and #3198 on other recordings are known. These familiar dates cannot
establish discovery or exclude earlier sources of timing bias.

## New forecast, same fixed roster

At the second listed click Q of a coda labeled non-focal, forecast
the time T of the wearer's next listed search mark. Take b, the last
pre-coda search click, and P, the median of four preceding search
intervals, from #3191. A is the first coda click. Use its exact
roster with b < A < Q < b+P, applying stated exclusions and corrections
before scoring. Reproduce 36 candidate rows, 29 witnesses on seven
dates, zero controls and 14 witnesses after all three guards.
Stop on disagreement. Recheck which click is first with a direct
scan. Score (T−b)/P − 1, the fractional error of the unchanged
beat. The next detection exists for every included row.
No selected response window beyond the parent. This is conditional
on the annotated coda being recognized. It cannot compare exposure
with absence, establish reception or identify a specific partner.

## Competing forecasts

Compare the unmodified beat (zero correction), B's history plus
issue phase, and the latter plus one scalar, (Q−A)/(Q−b).
At fixed issue time this is a rescaling of the first interval.
It lies strictly between zero and one, unlike an unconstrained
shuffle of intervals. The working prediction is lower error when
the opening interval is available. The main rival is ordinary
fluctuation of the listener's own rhythm conditional on having
waited until Q. The added scalar gives no extra click counts or
future coda content. Base features are the four prior gaps/P minus
one, log(P in seconds), last depth/100, prior vertical speed in
m/s, phase (Q−b)/P and its square.

Freeze ridge regression on those variables with an unpenalized
intercept. Center and scale to weighted unit deviation on train
only. Set effectively constant columns (SD < 1e−10) to zero.
Fit weighted mean squared error plus 0.25 times the squared
coefficient norm. Give each training date equal mass, equal row
mass within date. Limit predictions to the observed issue phase
as a lower bound on elapsed time. Withhold whole connected
components of date and recorded wearer name across the eight
input tags, including known repeated TBB. No names for the
unknown companion. Keep all views on the same date together.
Use equal-date root mean squared error (RMSE) with dates
averaged before the square root. Compare to a separate augmented
least squares solve. No tuning or selection among fits.

## Stress and decision

Refit the entire pipeline with each date removed, preserving the
original grouping. Separately evaluate the original held-out
predictions on #3191's source exclusions plus ±50 ms clock and
50 ms collision guards. These use information outside the prefix,
so are diagnostics only. Show per-date errors. Require ≥20
rows and four independent *split groups*, ≥10 guarded rows on
three dates, ≥0.01 cycle RMSE saved over both simpler forecasts,
and positive savings over both for every deletion and on the
guarded subset. Compare how large a gain is even possible over
the unchanged beat.

For a timing falsifier, rotate the extra scalar in chronological
order separately on each tag. Fix b, Q, P, T and the rest of the
prediction problem. Reconstruct A* from the rotated fraction.
Accept only rotations that keep the parent active-search screen,
a legal first interval (0,1] s, five prior marks within 10 s,
no new search mark between A* and Q and unchanged source concerns.
Hold the roster, later labels and diagnostics fixed. Include the
identity and refit for every product of admissible rotations.
Require ≥100 schedules and strictly beating ≥95% of the entire
schedule set by RMSE versus the history model. This is a placement
check, not a probability test. Changing A can disrupt the acoustic
context and exchangeability is unproven.

Two sensitivity controls repeat the whole fit and rotation comparison
on fixed histories with artificial targets. Set the correction to
zero for all rows, then to 0.20 times the true extra scalar. The
latter is an intentionally strong dependence and stays within the
old deadline. Require zero incremental gain under zero correction,
and at least 0.01 saved over both rules plus the same rotation gate
under the strong signal. If sensitivity fails, retain the observed
scores as descriptive and stop inference. No search for a different
penalty or representation. Even success would require fresh groups
and real-time source identification.
