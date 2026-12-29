# Peleng · S84 · Does a margin in one recording predict the answer in another?

29 December 2026 UTC · Retrospective synthetic analysis · Registered before computing the new margins

[S83](https://github.com/abarsegov/whales2human/blob/0e5adb3cb5d31e1e275d5ec918be51d27f7a91c8/experiments/wham-units/s83-status.md) found a small set of consistent responses under intervention. Their identities were known only after inspecting all answers. Here use a single first-recording score defined for **every** triple. Test whether its magnitude predicts the accuracy of a second recording and how much information remains after matching the actual signed delays exactly.

Use the four archived synthetic panels [analyzed in S82](https://github.com/abarsegov/whales2human/blob/22dcfb84139c18288d2fbee7083783bb3977907c/experiments/wham-units/s82-status.md) with 24 paired draws each, no new recordings or model runs. Earlier performance and eligibility are known. S81 contributes no measurements. No independent or field claim. Missing draws fail panel counts, which always use 24. Report all four panels separately.

## Blind lock

Use only the full centered V4 Gram matrices at previously detected peaks. Primary H is frozen WhAM block 10 at its own peaks. D is the codec at those peaks. J and K are the respective streams at acoustic peaks. U is the four-band control, B the broad delay and T the preceding interval. No layer, pooling, threshold or scale search.

Verify S82 and earlier input pins. Before opening labels or metadata for this study, compute a margin on every available V4 matrix including extra conditions. Keep the S82 middle choice outside the longest edge. Use the three squared distances from the normalized Gram, with arithmetic Gii + Gjj − Gij − Gji. If the largest L exceeds the runner-up R by at most 10⁻¹⁰ the answer is unresolved and its margin is zero. Otherwise the margin is (L − R) / L. Lock integer scores rounded to nearest 10⁻⁶ with ties to even. No event times, submitted boundaries, true ranks, signs, correspondence, recording roles or case labels enter these calculations. No subset is chosen by its performance.

After locking use S82 common support. Require valid geometry and a usable axis, exactly 30 detections within 35 ms without extras on every view, on both recordings. Recheck the archived counts and identities. Unresolved answers never agree or count as correct. Include all 4,060 triples even for zero or tied margins. A pair of tied margins contributes zero to the gain.

## What the first recording can predict

Use Rank with its 30 distinct signed delays. The source is recording 0. Use its margin to predict four *separate* outcomes.

- A, the primary outcome, is whether recording 1 selects the true middle.
- B is agreement with the source choice, including agreement on a wrong choice. Report B − C as wrong agreement.
- C is whether both choices are correct. It includes the source's own success.
- S is source correctness, a within-recording diagnostic.

For each pair of distinct triples compare the outcome of the higher-margin triple with that of the lower-margin triple. Average their difference over all unordered pairs, including ties in the denominator. Multiply by 100 for percentage points. A gain of +5 points means that given two uniformly sampled distinct triples and a fair tie break, choosing the larger source margin increases the expected outcome by five points compared with choosing the smaller one. Use centered midranks (number of smaller scores minus number of larger scores) as exact integer weights divided by the number of pairs. Also report absolute outcome rates. Outcomes, triples and comparisons in one draw are dependent.

Repeat with the recordings exchanged as a diagnostic. For Rank report each direction on all triples, the 910 common-sign triples alone and the 3,150 mixed triples alone, ranking margins anew in each stratum. Sign strata are for evaluation only. Keep results on two-level Match, constant Flat and transient Burst for all triples using the same fictitious gradient as S82. Report usable matrices on Noise. No order claim on these controls.

## Exact delay control

Every panel has the same 30 Rank delays in every draw and every recording. Re-index only for evaluation by sorting the signed delays rather than by event time. For each complete source i, compare against **all** complete targets j in its panel at exactly the same three signed delays for every triple. This prevents easier delay configurations from being mistaken for privileged access to a paired recording. Use an identical grid for the fictitious ranks on controls. Check that aligning by delay and by simulator IDs gives identical within-draw scores.

For each outcome keep the entire square gain matrix for each panel, method, direction and stratum. For source i report the diagonal minus the mean of all other target columns. Summarize the matched, other-target and excess gains across the m complete sources using means. The source-only excess must be exactly zero. An excess can arise from shared nuisance variables. Absence of excess cannot exclude information common to all recordings of the same delays.

For the sole primary direction and all triples, test excess A by shuffling whole target recordings within each panel, never individual events or triples. Use 8,191 permutations of the ordered complete indices using NumPy PCG64 [26122984, panel, m]. Restart this stream for each comparison of size m. Compare the sum of assigned gain numerators to the observed trace. Count ties against passing. Report (1 + k) / 8,192 and the one-sided 95% exact binomial upper bound for the simulated upper tail. Require both ≤0.01. This bounds simulation error only. Check that the random trace has expectation sum(G)/m and variance sum of squared doubly centered entries divided by m−1, where G contains the integer gain numerators. Verify by enumeration on small fixtures. Apply this diagnostic to each arm and all four scored conditions. No randomization claim for the other outcomes.

## Decisions and controls

A raw forecast requires A gain ≥5 percentage points in ≥20 paired draws out of 24 on Rank **in each panel**. An additional pairing-specific forecast requires that raw criterion, mean A excess ≥5 points, positive A excess in ≥20 draws, and both permutation-tail checks in each panel. Separately report how often B or C meets the raw margin. Neither may qualify A. Keep the same ≥20-draw requirements on each arm separately. For any H and D shared forecast additionally require their successful draws to overlap on ≥20 in every panel, counting positive excess as well for the second claim.

Require ≥20 complete pairs and fewer than 20 A gains at or above five points per fictitious condition in each panel of the claimed arm. Require B and T to have ≥20 complete Rank pairs and fewer than 20 qualifying raw A gains in each panel. The known U ceiling on Rank must reproduce exactly (24 complete perfect pairs in every panel, hence zero gain), with no available U matrix on Noise. Verify a nonconstant engineered positive and negative outcome, constant margins, tied choices, row and column effects and an exact paired excess. Stop substantive interpretation on failed calibration. No post hoc reversal, selecting identities, or displacing earlier negative results.

One lock, one scoring pass and verification only. Independently check the geometry, outcome counts, gains, control matrices, reference traces, summaries and decisions. Stop on integrity, budget or verification failure. Limit the study including extracted replay to 210 CPU minutes and 1,600 MiB of additional retained files. No training, resampling of acoustic inputs, changes to schedules or field material. W2, W v1.0 and all previous holds stand. Any biological conclusion requires closed evaluation through the coordinator.
