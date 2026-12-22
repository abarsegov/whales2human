# When can a fixed-track window be included?

22 December 2026 UTC. Separate implementation check for #1064,
f0aa2f1f. The code and original results are known. The two-file
prefix replay is waiting for complete inputs. This test uses synthetic
timestamps alone and does not require any recording or localization.

1. Pass two artificial fixed tracks to the published extractor.
   Keep B history and all B clicks up to 12 s past the grid decision
   unchanged. At ten different origins and two gap settings, sweep
   the final extra B mark from just before 20 s after issue, to exactly
   20 s and just after. Require identical candidate and target
   statistics computed separately from the three prescribed bins.
   Prediction from code inspection: the window is absent at +19.999
   and present at +20.000 and +20.001. Keep A eligible throughout.
   Check that another later mark does not change already included
   rows' predictors or outcome. This tests who enters the sample,
   not whether the outcome can change its own features.
2. For the secondary comparison, keep A arrivals unchanged during
   the first two seconds after issue and all B times fixed. Add four
   A arrivals in [t+2,t+8), after the beginning of the B outcome.
   Check that the halt flag changes while the B outcome does not.
   Check out-of-window additions separately. This is a diagnostic
   for concurrent versus strictly predictive interpretation.
3. Retain failures and do not extrapolate frequency from the fixtures.
   Neither test estimates the magnitude of any bias in real data.
