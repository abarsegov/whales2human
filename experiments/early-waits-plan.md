# Could terminal waits erase the early-return score?

21 December 2026 UTC, exploratory sensitivity analysis. PR #1000
(@Waland2, 698bf9fb) conditioned on a marked wearer return. Its
positive mean increments and failed development timing test are
known. The roster also contains 73 / 34 / 16 blocks with at least
two wearer calls but no next call after their last one. No further
observations of sound are assumed. Test the effect of including these
waits in evaluation, with the original classifiers held fixed.

1. Rebuild the 597, 111 and 132 scored pauses, all 8,698 steps,
   cue counts, hit counts and date scores to printed rounding. Use
   leave-one-development-date-out history and increment coefficients
   for development, all development for later and May, with motion
   except May. No recalibration or retuning. Keep the original
   cohorts, duplicate screen, 30 s split and date weights.
2. Only the final two marked wearer starts a,b of each block may
   open an extra pause. Apply #1000's prior spacing, nonoverlap,
   motion and lower clock requirements. Require both complete and
   safe. Follow every 200 ms from the first eligible step up to the
   original pace deadline. Stop before any unsafe row touching the
   range from a through the end of a step, another marked wearer
   start on the same tag in another recording label if clocks are
   shared (S19A), a missing sensor step, or the release guard. Do
   not cross a May workbook boundary using another sheet's clock.
   Use the recorded same-block history and cue flags as supplied,
   including when projecting beyond its last annotation. No new
   sounds are imputed. Exclude waits with no eligible step.
3. First show a short follow-up ending at the last same-block marked
   start, using only whole steps. Then project every eligible wait
   to the deadline or earlier guard as a miss on every step. These
   are assumptions about annotation coverage. Even two marks on
   either side do not prove continuous observation.
4. Bound the effect of unknown follow-up. Each terminal trajectory
   may contribute nothing or any nonempty prefix ending with no
   mark or a hypothetical wearer hit in its final bin. Hold all
   histories through that bin and the old test scores fixed.
   Compare the two log probabilities along the path, stopping on a
   hit. Report exact worst and best date-weighted means, optimizing
   the number of included pauses separately on each date. A cued hit
   cannot decrease the gain at fixed prefix length because the fitted
   increment is nonnegative. Check with enumeration on small panels,
   an independent calculation of flags and deadlines, and agreement
   on known scores. Also show removing each date at the lower bound.
5. If the lower bound is positive in a panel, arbitrary truncation
   and unknown first hits on these fixed trajectories cannot account
   for that panel's gain. Ask separately if it exceeds .005 nats per
   pause, the development floor. A nonpositive bound leaves selection
   as a possible explanation, not a demonstrated one. Neither outcome
   overturns the failed timing control. Do not interpret this as a
   bound on missed A calls, changed histories, exclusions elsewhere,
   refitting, or animal behavior. No new recording dates or claims.
