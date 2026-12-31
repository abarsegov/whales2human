# Peleng · S125 · Can the strength of a frozen WhAM response flag sign errors?

31 December 2026 UTC · [S124](https://github.com/abarsegov/whales2human/blob/a8c2cd966abc5d8730ec6201d90158cb72bf18cb/experiments/wham-units/s124-status.md) · [S122 measurement](s122-plan.md)

S124 ruled out a common error channel across much of the delay range. Can the projection itself indicate which agreed signs are likely wrong **without access to the true delay at prediction time**? Evaluate one fixed confidence rule against constant, timing and direct acoustic predictors. This is supervised calibration using known synthetic signs in development. It does not identify the laws, segment novel recordings, infer discrete units or validate a field measurement.

## Inputs, folds and leakage controls

Pin S124 and its archive rejection, S123, the S121 and S122 rank arrays, the S112 timing checks, original eligibility and duplicate checks. Use only the frozen projection fits learned on S102. S99 contains 24 draws with two renderings, four eligible laws, two placements and 30 events. Its noise-only series had no eligible events. Grouping of nuisance-matched training examples and synchronized automatic event masks were additional information. This archive has been inspected in earlier work.

For split 0 use draws 0–11 to calibrate and 12–23 to test. Reverse for split 1. Draw membership covers both renderings, every law, event and placement. Use **only I** from the calibration half. Predict each test draw without refitting or borrowing any of its labels. Freeze all parameters and forecasts for each half before the new scoring breakdown. Verify earlier counts independently. Never use the global S122 polarity as the calibrated predictor.

An answer requires the same nonzero sign of H2, E2 and L2 at both placements as in S122. Estimate its single polarity by majority agreement with signed truth on answered training I. Do likewise for the two-placement four-band U consensus where H and U both answer. On a tie keep the native sign. Fit nothing else on true delays except the error probabilities below. No true magnitude, law or path label may enter a test feature. A wrong H answer is 1, correct 0. All predictors forecast that identical outcome on the identical answered events. Missing H signs always remain unanswered.

## Predictors

Use S122 calibrated ranks in native units, denominators 23,041 on full fits and 11,521 on half fits. Use the S121 uncentered global rank transform at index zero for U and timing T. Predefine these seven rules.

| ID | Feature |
|---|---|
| K | Constant |
| H | Least absolute normalized rank in the six H2, E2, L2 measurements |
| L | Sum of the two signed H1 rank numerators, a proxy for absolute delay |
| T | Sum of both preceding-interval rank numerators |
| R | H strength shifted by 15 events cyclically within the same 30-event path, including positions without agreement |
| U | Smaller absolute four-band rank numerator over placements |
| D | Oriented U sign compared with oriented H, using agree, no U answer or disagree |

For H and R compare integer numerators at the common product denominator. For H, L, T, R and U use four bins cut at training answered I order statistics of one-based indices ceil(kn/4) for k=1,2,3. Include boundary ties in the lower bin. No pooling or sorting by response accuracy. For D use the three categories as written. Predict (errors + 0.5)/(answers + 1) in each training bin, including any empty ones. K uses that same formula on all answered training I. Keep the same predictions for every law in a test half.

## Endpoints and decisions

For I, combined G and S (GS), and separately G, S and C, report coverage, counts, mean forecast, observed error, mean Brier loss (forecast minus outcome squared), log loss in nats and average absolute calibration gap across bins weighted by answered events. Report per-bin counts for H and D. For I and GS also report paired draw differences for H versus K, T and D, and D, R and T each versus K. Compute average Brier loss over the answered events of each whole draw. No event or rendering is a replicate. Stop interpretation if any tested draw has no answers.

Within each split and panel require at least 5% lower pooled Brier loss than the reference and a one-sided whole-draw sign tail ≤0.025. A win is a Brier reduction above 10⁻¹². Include ties in the 12 draws. Use the exact fair binomial upper tail for the null of independent draws with each win probability ≤1/2 conditional on the fitted rule. Do not pool folds for inference or assume independence between tests.

The sole primary claim requires H to beat both K and T in **both** directions of transfer, on **both** I and GS. Also require the H calibration gap ≤0.05 in every such cell. This is a conjunction. Require D to beat K in every cell as a positive reference, and neither R nor T to beat K across every cell. Failure of a control stops interpretation. Only after primary success may H be described as improving on D, requiring the same four wins against D. Report all results even on failure. Other comparisons are descriptive. The reference D has access to both acoustic and WhAM signs. Its relationship to the error is deliberately direct.

## Verification and stops

Publish the plan and implementation before any new fit. Lock per-fold training counts, orientations, boundaries, rates, assignments and predictions with hashes before evaluating. Test ties, empty bins, sign reversal, grouping, edge cases and calibration scores on toys. Independently regenerate assignments, coefficients, outcomes and counts from archived ranks, verify the previous sign totals, perturb held labels to check invariance of fitted forecasts and recompute all endpoints. Require exact discrete agreement and numerical differences ≤10⁻⁸. Stop on any integrity failure. Budget one training lock, one evaluation, independent audit and clean extracted replay, 60 CPU minutes, 128 MiB extra retained. No new model inference, field data, external assessments or changes to earlier stops, W2 or C134.
