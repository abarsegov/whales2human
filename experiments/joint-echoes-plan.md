# BRG · Can one moving source fit several earlier reflections at once?

28 December 2026 UTC · @abarsegov with Codex. Extension of @astandrik's [one-recorder timing audit](https://github.com/DenisSergeevitch/whales2human/pull/4400) at [c9d0ad6318](https://github.com/astandrik/whales2human/commit/c9d0ad6318538238b1e6319e750703b61be3d510). The [original position test](before-reply/witness-plan.md) fits one early pair at a time. Here all pairs assigned to B in a proposed path must agree simultaneously with each other and the later B. This is a feasibility check on retrospectively selected sound. It cannot certify identity.

## BRG-01 · Reproduction

The published counts, single-pair results, failed forecast, waveform rules and aggregate exclusions were known before this extension. The quick checks and the 74 input hashes have already passed. Run the original scripts without alteration, including the forecast, and compare with the supplied summaries. Stop for any unreconciled difference affecting the selected windows. No new labelling or model selection. Keep raw data, file lists and the local working directory outside the repository.

## BRG-02 · Lock observations before the joint fit

Keep all 12 windows with passed=1 in [boxes.csv](before-reply/boxes.csv), keyed by phase and index, including the cases without a separate catalogue A. Use the same 16 kHz direct and image samples from the primary earlier window, first B pulse and A reference. Recover all three directions per arrival with the original catalogue/beam and both waveform fits. Verify each ordered triplet of elevated angle limits and time gap against the released row. Reproduce the original per-pair position counts, check rails, and fail closed on mismatches. Do not discard a difficult case. This plan precedes inspection of the recovered per-window directions and the joint fit.

## BRG-03 · Constructive test

The primary proposition is that **at least six of the twelve windows, spanning at least four distinct UTC dates, admit a common B trajectory for every accepted prior pair at both assumed receiver depths**. A separate trajectory can be chosen for each window and depth. Membership must include the same actual pairs at each depth. Do not combine trajectories across windows. Report distinct dates, files and repeated references. No independent-trial assumption.

Use the [original witness](before-reply/witness.py) environment of uniform 1,500 m/s, a flat surface and receiver depths H of 868 and 900 m. Hold A at 500 m slant along its normalized three-direction mean, replacing a nonpositive elevation by 0.5° as in the prior follow-up. Every direction must be within 5° of **each** reading, including the two re-picks and the reference direction. A and B stay strictly between the receiver and the surface.

Search a simple vertical B path. Fix its horizontal radius R at one of 5, 10, …, 10,000 metres and one azimuth shared by the entire path. For each echo, let D be the measured sample delay times sound speed. At fixed R, depth below the surface is

    z = D/2 × sqrt(1 + R²/(H² − D²/4)).

Verify the difference of reflected and direct distances explicitly. Intersect the azimuth intervals allowed by all spherical caps for the direct and reflected rays. Use the first central B azimuth as the unwrap origin. Require the last position to fit all three central B directions too. Hold it through the central B pulse. Emission times are direct arrival times less direct slant divided by sound speed. Between the earlier emissions join the positions by straight vertical segments with positive elapsed time and at most 20 m/s, without spending additional distance allowances. No acceleration bound. Use a deterministic radius and angle tie rule and check each positive witness again with an independent scalar calculation. A failed search is restricted to this construction, grid and measurement precision.

Also find the largest number of anchors on a single feasible path by allowing omissions. For each radius try endpoints of the compatible azimuth intervals including possible terminal caps. Use a longest chronological chain under the same movement constraint. Report strict majority (more than half the original anchors) and individual support. The maximum at one depth need not use the same subset at the other. A large subset cannot rescue the all-anchor proposition.

## BRG-04 · Attempts to disprove and calibrate

1. Repeat at 5 m/s, with the same geometry and no tuning. Report all-anchor and majority support separately.
2. At each speed, permute the interior anchor packages (lag, direct and image directions together) over the original direct arrival times. Keep the first, final and central measurements in place. Use 199 shuffles per window, NumPy default_rng(440028) in sorted (phase,index) order, reusing each draw across both depths and speeds. Rerun the full all-anchor radius and azimuth search, or use its exact permutation-invariant feasible radii and recompute all emission intervals. Count how many shuffled windows pass at both depths and show per-window frequencies. If the angular intersection is empty the shuffled case fails too. This is a diagnostic of temporal selectivity conditional on a previously selected, smoothed train. It is not a null model of unrelated whales or a significance test.
3. Report single-date omissions without redefining the denominator or success rule. Do not turn a feasible path into a biological claim. If the permutation check often succeeds, emphasize compatibility and its limits. If no path is found the original conditional result can still hold with only one correctly assigned pair. The [alternative positions](before-reply/positions.csv) without an earlier link remain possible.
