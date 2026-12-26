# Peleng · S11 · Why did the localized search respond to smooth tempo?

**26 December 2026 UTC · Mechanism audit on reused synthetic data · Locked before computing diagnostics**

[S10](s10-status.md) is closed. Its decisions are known. Frozen WhAM H declared on 12 of 16 smooth sets and on 11 of 16 repeats. That false-positive pattern motivated this analysis. This audit can explain the recorded failures. It cannot validate a corrected detector or estimate new error rates.

## Fixed inputs and comparisons

Use only the 19 calibration shuffles, 16 matched test sets with seven conditions each, cached H, D, E and [sealed proposals](s10-status.md#reproduction-and-provenance). Keep all 336 test proposals including abstentions. H is the primary representation. D is the codec and E the sign of centered log energy. Use all 16 sets for descriptive comparisons. Also report the subset of H smooth declarations to characterize those particular mistakes. No plots or bins selected by outcome, new layer, fit on test cases, new calls, filter tuning, threshold, boundary search or fresh data. The known S10 decisions never change.

## Question 1 · Do the selected offsets line up the phase of a continuous modulation?

For each of the four smooth streams, replay the S10 generator's period T, phase φ and offset o. At bin center j use θ(j) = 2π(6 + .1(j + .5) − o/16000)/T + φ. This is the phase of the **modulating sinusoid** in the nominal gap equation, before per-pulse jitter. It is neither a pulse label nor a claim of a shared segment. Verify parameter replay against the source.

At each selected smooth proposal measure the mean of cos(θ_a − θ_b) over aligned bins and all six pairs. Keep the four starts and the common length fixed as a multiset. Compare the actual assignment to the mean of all 24 permutations of these starts across the four trajectories, including the actual assignment and tied permutations. Repeat with the **matched shuffle proposal** on the same four latent curves as a negative check. The shuffle waveforms do not contain that modulation. This comparison asks whether the choice of which stream gets which start matters.

For each arm report medians of actual agreement, within-set gain over its 24-assignment reference and midrank. Midrank = (number strictly below actual minus a tolerance of 1e−12, plus half the number within that tolerance) / 24. Report the paired count of smooth phase gains exceeding matched shuffle gains by more than 1e−12. If the median smooth gain is positive and larger than the matched shuffle gain in a majority of draws, describe phase alignment as a plausible contributor. Otherwise leave it unresolved. In all seven conditions also measure agreement of observed E signs at the selected offsets by replacing the cosine with the product of signs. Same references. Zero for a centered absolute log-energy difference ≤1e−12. No p-values. These comparisons describe selected windows and do not model unselected data.

## Question 2 · How much of the observed prominence lies along an energy-related direction?

For H and D separately, use S10's within-stream centering and unit normalization to get z. On the calibration shuffles alone, pool all 3,040 bins. Set u to the unit vector along the difference between mean z in bins above their own stream's mean log energy and mean z in all remaining bins. Stop if either class is absent or the difference has norm ≤1e−12. Use that same direction unchanged in every test quartet. Write q = z·u and r = z − qu. Thus z_i·z_j = q_i q_j + r_i·r_j exactly. Do not renormalize either part. This direction is associated with energy and need not encode energy alone.

Reconstruct only the fixed winning-length profile of each archived proposal. For each stream/start constraint choose its best completion under the original score with lexicographic tie breaking. Sort profile entries by score then stream and start. Retain the full-score winner and the two central profile placements giving S10's median reference. Verify winner, peak, baseline and prominence against the seal. At **those same three placements**, compute the winning score minus the average of the two reference scores for q and for r separately. The two signed contributions must add to original prominence within 1e−9. Neither part selects its own starts.

Report medians of the signed contributions and the number of sets where the axial contribution exceeds half of full prominence by more than 1e−12. Give prominence alongside them. Do not interpret this accounting as a causal ablation or attribute every remaining contribution uniquely to WhAM. A phase-aligned proposal can get most of its score from other dimensions. A high axial contribution need not explain why this proposal won the search.

## Verification and stopping

One deterministic diagnostic table with 336 rows. Verify digests, coverage, source parameters, matches to the seal, permutation statistics and the dot-product identity. Check the fixed-profile implementation against a tiny direct example and recompute the accounting with separate code. Allow one CPU pass up to 10 minutes and 64 MiB of new derived files, zero new model inputs. Stop on any integrity, numeric or budget failure. No added draws or search after observation. The S10 score, W v1.0 stop and field restrictions stand. Any future change to the detector would require fresh material and a separate plan.
