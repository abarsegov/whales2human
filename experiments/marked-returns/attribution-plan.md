# Explain the reversal on shared forecasts

FL298 · 31 December 2026 UTC · @abarsegov with OpenAI Codex.
[FL297](history.txt) found negative gains on every full roster
but a sign change from +.003147 to −.003046 on 596 scored keys
present in every version. This intersection is selected after
the fact, includes one scored forecast for 29 April 2014, and
cannot supersede the original 598. Identify the source of the
difference before interpreting any fixed-score sensitivity.

## Account for the change

Recreate all nine histories from the same data. Fix the intersection
of scored (REC, cue, predicted role) keys. Count different predictor
vectors, outcomes, and prior row IDs by date. For each version
relative to the original, change the training and held-out vectors
together (including the match flag) or neither. Independently
change the training outcomes and the held-out outcomes or keep
them original. Refit on the same six dates per fold. Show all
distinct 2×2×2 sets of gains, keeping labels of identical versions.
Report direct change at the original fit, the remaining change
from refitting on updated outcomes and then the residual from
changed inputs, in that order. Require these pieces sum to the
observed change within 1e−10. Verify prediction agreement with the
independent FL296 solver. Require the original and updated endpoint
gains from FL297 within 1e−8.

Remove April 29 from both fitting and scoring and rebuild the
same comparison over the remaining six dates. The hypothesis is
that the direct switch from X3516 to X3514 is sufficient to flip
the sign, all differences vanish without April 29 and the effect
cannot support a general claim. A change persisting without April 29, or another changed
target, rejects the single-date explanation. No test of biological
meaning, no choice of preferred scoring subset.
