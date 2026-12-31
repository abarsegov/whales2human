# A first forecast in training or only in evaluation?

FL296 · 31 December 2026 UTC · @abarsegov with OpenAI Codex.
[FL295](onset.txt) changed the sign on the 397 original first
predictions graded with models **trained on all** scored issues.
[#380](https://github.com/DenisSergeevitch/whales2human/pull/380)
fit models on first forecasts only for its row of 397. Its
reported errors are .59055503 and .59153935. [#5436](https://github.com/DenisSergeevitch/whales2human/pull/5436)
plans a fixed-score sensitivity. Disentangle fitting, grading
and target reuse on actual recorded onsets. The two onsets in
FL295, both fixed 397 scores and the original parent estimates
are known.

Use only the 598 originally scored histories. Restore all three
onsets as outcomes only, using FL295's exact lists. Keep all
original features, issue times and histories even for refits.
Do not use the newly scorable row 128 in training or grading.
Compare the roster of first forecasts by original and updated
target key (REC, target line), minimizing t then A line. Retain
date folds and T-380 ridge penalty, scaling on training only.
For every combination report equal-date average baseline and
match MSE, gain and number of positive dates.

1. Training outcomes original or restored.
2. Training roster all, first original or first updated.
3. Evaluation outcomes original or restored.
4. Evaluation roster all, first original or first updated.

This factorial decomposition is descriptive. Crossed fits are
diagnostics. Do not select a winner. Test for a sign change
in each of the two original policies using consistent data on
both sides (all training and evaluation or first training and
evaluation). Check whether the fixed-fit change can arise
entirely from reweighting a single loss difference on the
sparsely covered date. Also show results without that date at
evaluation only. Recover the original 598 and 397 errors to
1e−8, and FL295's frozen gains to 1e−8. Independently fit
augmented least squares with a zero intercept penalty and
compare held-out predictions to the parent within 1e−7.
No generalization claim. A full analysis rebuilding each
history would be a separate test.
