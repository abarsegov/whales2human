# Peleng · S40 · Paired test of the receiver noise assumption

**26 December 2026 UTC · Before generating either panel · Simulated signals only**

[S39](https://github.com/abarsegov/whales2human/blob/f05136a7836f4f6e167f17f54682546370988ac3/experiments/wham-units/s39-status.md) found a bottleneck when reading a sign from frozen WhAM at an inferred peak. Its generator removed two components of background noise at each true impulse. This could aid the known-band baseline and introduce timing information in nominally empty backgrounds. Change that one operation on fresh paired sources.

## Paired inputs

PCG64 namespace 26122740, independent draws 0–23, separate engineering draw 24. Generate both panels with identical latent events, contrast signs and magnitudes, carrier phases, gain, and receiver-specific filtered Gaussian noise before projection. Keep [S39](s39-plan.md) and its inherited generator parameters, two crop origins and two receiver streams.

- **Intact (primary)** keeps the entire filtered receiver noise, including its projections on the two orthonormal pulse waveforms. The nominally empty case has no timing-dependent alteration. The clean pulse energy is fixed for each gain. Pressure energy may vary by the physical cross term between pulse and noise. Check this identity without renormalizing.
- **Projected (paired reference)** retains S39's subtraction at each latent pulse, including in the nominally empty case. Keep the same seed as Intact. These paired records do not constitute additional independent draws.

Verify latent equality and raw noise by reconstruction, paired changes confined to pulse windows and identical to the change in background across all signals, and equality of the clean signal after background subtraction. Verify a nonzero noise intervention in each receiver, disjoint input inventories between policies and against earlier studies through S39, and all planned aliases within a policy. Never substitute older results for either policy.

## Unchanged decisions

Reuse the frozen S28 projections, full prefix search among 18 partitions and orientations, guard of at most two frame steps at 10 s, shared measured continuation and 21-predictor forecast competition of S39. Neither the event times nor group boundaries are supplied to any blind readout. Lock both panels' main and crossed prefix choices and both sets of forecasts before assessing either panel against its generated truth. Retain the unguarded decisions for verification. Never choose between policies on outcome.

H-G on Intact is primary. Keep HR-G, D-G, P, and the true-event Oracle. A draw must be correct on all four views for a positive. This requires the same sign-product orientation as the planted rule, group F1 ≥ .90 in both intervals, at least 48 scored marks and at least log(100) predictive log advantage over each competitor on [12,20) s. Count a transfer on any view in a control. Passing requires ≥20/24 individually in Binary, M0, M2 and Uniform and ≤3/24 in each of Random, Drift, Wave, Spin, Noise and Flip. Flip is a change of rule. Record the matched handoff results from S39 including inadequate exposure if fewer than three positive draws have duplicates.

## Questions fixed before collection

1. Does the guarded primary pass? Report both policies separately and, by condition and readout, the paired successes or calls, losses and gains from Projected to Intact. P and H-G are compared within each policy on each positive. The direct power advantage persists by definition only if guarded P clears all gates and strictly exceeds H-G in all three varying cases in both policies. No rescue of H-G.
2. Does the prefix diagnostic replicate? HH uses H-G peaks and signs, HP retains H-G peaks with measured band signs, PH retains H-G signs at measured power peaks, PP measures both. Prefix criteria are identical to S39. Require HP strictly above PH on all three varying cases in each policy to call sign replacement consistently more helpful. Report paired draw changes, plus misses, extras and wrong signs among matched peaks split at absolute planted contrast .30. No forecast is selected from these crosses.
3. Separate re-detection from direct sign changes. On positives only, freeze the **Projected H-G selected frames** that match one latent prefix event within one frame step. At those exact frames compare H-G and P sign errors in both policies against the same planted sign. Count newly wrong, newly correct, persistent wrong and persistent correct signs by contrast stratum, and draws with any change. Report at the original draw level how many had more, equal or fewer errors in Intact. This privileged alignment is descriptive and cannot contribute to a decision. Also count detected prefix peaks and any calls for Noise. Zero calls do not establish absence of information in a representation.
4. Treat receiver streams, crops, conditions, events within a draw and the two policies as dependent. No pooled significance tests, threshold or layer search, inferred natural separation, or tuning against these records.

## Verification, budget and stopping

Before study generation run the S39 manufactured checks and verify the noise intervention on engineering draw 24. Use independent native replay, S39 geometry and exact count checks, explicit phase transition matrix with absolute score tolerance 1e−8, sealed-file checks, paired identity checks and independent aggregation. Halt on any integrity discrepancy or budget overrun. Stop each failed scientific claim at its gate. At most eight engineering encodes plus 1,920 study entries, one GPU hour total, 70 CPU minutes for analysis and verification, and 704 MiB of new files including verification copies. The generator still uses two known carriers, well-separated impulses and stationary synthetic background. No field audio, outside assessment material or inference about natural units. W2 and prior stops stand.
