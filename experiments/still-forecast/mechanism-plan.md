# Where does the change in the forecast come from?

29 December 2026 UTC, after challenge.txt. This is an explanation of fitted predictions on reused outcomes. No selection, hypothesis upgrade or replacement of the primary model.

The coefficient on the newest non-wearer indicator is positive in every fold, yet the average forecast shifted shallower for both indicator values. In weighted ridge with an unpenalized intercept, write p for baseline prediction, q for full prediction, z for current 0/1 indicator, and b for its fitted coefficient in metres. Regress z on baseline predictors alone with exactly the same training folds, scaling and penalty. Call the fitted prediction h. The normal equations for the shared coefficients imply

    q − p = b (z − h).

Here h is a linear fit, not calibrated as a probability. For z=1 a shallower shift with b>0 requires h>1. This raises a specific suspicion that the apparent gain after non-wearer labels depends on extrapolation of the fitted role outside its possible interval.

- Verify the identity on every forecast to 1e−7 m. Summarize min and max h and counts outside [0,1] by date and credit. Use the unrounded h, count strict violations. Partition the original weighted MAE reduction by credit and whether h lies outside the interval.
- As a diagnostic, cap h at its closest endpoint in [0,1] and use p + b (z − capped h) for the same frozen test rows. Report the date-balanced gain overall, per-date reduction and MAE within each credit, and compare with the frozen 5% overall threshold. Repeat the component deletion calculations using their corresponding training fits. If gain stays ≥5% and positive on each deletion, extrapolation alone cannot explain why this forecast looks useful. If the cap removes more than half of the overall reduction, flag material dependence on extrapolation. Otherwise describe the amount without assigning a cause.
- Decompose h into its training mean plus each centered standardized predictor times its coefficient. Report the predictor with largest absolute contribution to the most extreme h (farthest outside the interval, first in tag and time order for ties), its training range and how far outside that range the test value lies, on the original scale. This is a feature diagnostic, not a reason to retune. No event IDs or individual outcomes.

Keep the original inconclusive verdict whatever these diagnostics show.
