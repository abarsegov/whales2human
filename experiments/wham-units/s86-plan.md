# Peleng · S86 · Can frozen WhAM resolve points inside a steep transition?

29 December 2026 UTC · Prospective synthetic panel · Fixed before generating the panel

[S85](https://github.com/abarsegov/whales2human/blob/588414aa136fd1dd83e47d91cc5f120863c5ed52/experiments/wham-units/s85-status.md) exhibited a smooth response and a two-level response with identical digital delays on the old grid. Use its two proposed interior values to test whether the full recording chain, automatic event discovery and frozen representation resolve the input difference. This tests local sensitivity to an explicit rival. It is neither a model selection test over all smooth functions nor the discovery of discrete units.

## Design

PCG64 seed family [26122986, draw, stream]. Use 24 new draws (0–23), draw 24 only for engineering. Each draw has two independent recording contexts, with the identities reordered on the second. Randomize signs and roles before independently drawing timing, level, carrier phases, edge packets and filtered background for each context. Retain the S80 ranges, equal spectral magnitudes, 16 kHz source, four carriers and delay pattern (−1,+1,+1,−1). The base delay in samples is 80a with a = √(899/2700). For each sign assign 7 events to |u| = 1/1024, and 8 anchors to |u| = 1,3,…,15 divided by 30. Repeating the proposed probes provides paired contrasts in each recording. Each draw contains the following four conditions.

- Probe uses 80a tanh(256πu). Only the inner events differ from the two-level control. No rescaling of the condition.
- Binary uses 80a sign(u). Keep everything else paired, including pulse norm and background.
- Burst uses temporally confined random-phase pulses with the same norms and event schedule, without delay roles.
- Noise uses only the scaled filtered background with matched total pre-crop energy. It has no events.

Use placements k = 0 and 192 from S80 for each condition. They move the same content by 30,720 native samples with a residual quarter frame modulo the codec stride. Keep the exterior packets fixed. Both placements and both receivers are required, never treated as independent draws. Use the W v1.1 clock and S80 layout check. Confirm equal anchors, all inner manipulations, unchanged magnitudes before adding noise, unique input hashes before and after conversion, separation from archived input hashes including S81 preflight, exact source alignment and at most one float32 step after conversion. Freeze the 384 inputs before collecting responses. No S81 measurements or retry.

## Blind geometry

Use only local frozen weights. Run unmodified inference on the full ten seconds. Retain S80 block 10 contrasts at WhAM peaks as primary H and codec at the same peaks as D. At automatic acoustic peaks use block 10 J, codec K, four-band energy centroids U and broad-band delay difference B. Add T as the nearest interval between acoustic peaks. Freeze the S61 event extraction and offsets without fitting. No peak count, time, role, condition or matching information enters detection or the distance calculation. Retain all peaks and squared Euclidean distance matrices. Center the Gram and scale to unit Frobenius norm per record and arm before taking distances. Record unresolved geometry on degeneracy. No layer search, frame averaging, condition-specific tuning or orientation choice.

Freeze the anonymous matrices before opening the labels for evaluation. Require exactly 30 peaks in time order no more than 35 ms from their corresponding events, without extras. For each non-noise condition require all four views with usable geometry. Never repair a missing peak with a supplied time. Report complete detections on Noise separately as the number of records with at least 30 detections.

## Paired comparison

There are 1,680 triples per draw. Choose an inner event, an anchor of the same sign, and a reference of the other sign. All 14 inner events carry equal weight. A hit means the squared anchor-to-reference distance exceeds the inner-to-reference distance by more than 10⁻¹⁰. Ties fail. Use the same fictitious roles for Binary and Burst. For each draw retain the four hit counts by condition and the number of identical triples that hit across all four views. Record paired changes, including the minimum Probe minus Binary hit fraction over views.

A **successful draw** requires all Probe and Binary views complete, ≥65% hits on Probe in every view, a gain ≥10 percentage points over the corresponding Binary view each time, and ≥25% of the same triples hitting across all four Probe views. Thresholds are prospective practical requirements. For each arm require ≥20 successful draws of 24 and a 95% one-sided exact binomial lower bound above one half, using whole draws. Additionally require ≥20 complete draws on Probe, Binary and Burst separately, fewer than 20 draws on each fictitious condition meeting both the 65% and 25% unpaired criteria, and fewer than 20 Noise draws reaching 30 peaks in every view. Incomplete draws fail and stay in the denominator. Report individual control and arm decisions. A shared H and D result needs both to pass and ≥20 overlapping successful draws. J and K are diagnostics only.

Require U to pass and B and T each to have ≥20 complete draws per non-noise condition and <20 successes. Stop interpretation on failed calibration. Verify the ideal two-level tie and smooth ordering, permutations of event identities, a reversed geometry, an incomplete view, and thresholds using engineered examples. Independently reconstruct the input settings, contrast geometry and comparisons in the CPU audit. No external material, post hoc subset, model fitting or biological inference.

## Operational limits

Freeze code before collection. Single preflight up to 1,200 seconds, single GPU collection up to 2,400 seconds, single scoring and CPU verification within 90 CPU minutes, 1,500 MiB additional retained storage including replay. Allow one technical batch invariance check on draw 24 before scored inputs. Checkpoint at each draw. Stop without scoring incomplete collection or exceeded limits. Recovery may inspect existing files but never repeat an experimental launch. Use read-only verification of sealed results. W2, W v1.0 and all previous holds stand. Field inference requires independent closed evaluation through the coordinator.
