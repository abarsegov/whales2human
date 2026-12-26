# Peleng · S26 · Can a stricter recurrence rule reject partial matches and identify discrete marks?

**26 December 2026 UTC · Prospective synthetic experiment. Freeze before generating S26 waveforms.**

[S25](s25-status.md) showed that a real pair could support a false triple. Retain the [S24](s24-plan.md) search. Change only how strong the weakest of three edges must be for a declaration. Test two questions separately. Can the detector locate an unmarked triple and reject missing or scrambled members? Is a declaration specific to two-level marks when the same order of signs can also occur with continuously varying magnitudes?

## Paired sources

Extend [S24](s24_source.py) with PCG64 SeedSequence([26122726, i, stream]). For i = 0–23 generate the three unrelated calibration records. For i = 24–47 draw planted length, three offsets and a repeated trajectory as in S24, with equal endpoints. Reserve 48 for engineering. Keep drawing the trajectory on the same stream until its sign sequence is not palindromic. No exclusion by measured scores. Use exactly the same signs, positions, jitter, gain, carrier phases, noise, receiver and crop interventions across two panels.

* **Real** uses the continuous uniform marks in [−.9,.9], including unrelated backgrounds.
* **Binary** replaces every mark by its sign times .9/√3, matching the unconditional second moment before conditioning on the nonpalindrome rule. Use + for zero. This is a two-level code throughout each record, with no distribution change at the planted endpoints.

In both panels the same mark sequence is rendered independently at the three planted positions. Real has continuous-valued marks, not a smooth time curve or an absence of repetition. Both panels share a sign pattern. A chance match of a shorter binary substring is possible. Evaluate the particular planted spans, with no post hoc credit for alternative matches. The panels address mark discreteness, not whether a repeated trajectory is itself a discrete type.

Use the W v1.1 clock, frozen S22 directions (SHA-256 `30e7dffe58be411cbfaf49641f3c06268827e58d37d741563c2b53b2225191ff`) and independent bank permutations from S24 with seed 26122726. Inspect no new layers or scales. **H**, the paired WhAM block 10 projection, is primary. HR, D, U, V and P retain their S24 meanings. H uses supervised synthetic contrasts, U is the full WhAM vector, and P uses bands matched to the generator. No fitted model sees this experiment in training.

## Exact test

Run all [S24 conditions](s24-plan.md) plus **Orphan**, where the query is replaced by its original unrelated marks while T and S retain a genuine pair. The other partial cases are Missing (Q–T survives) and Reverse (Q–S survives and T is reversed). Use Null and Noise as before. Noise contains no pulses and is identical between panels by construction. Compute it once per draw during extraction and reuse those features. Verify all other inputs unique against each other and S12, S13, S15, S20, S22 and S24. Check exterior equality for all three replacements, distinct renderings, maximum relative energy and absolute reversal spectrum errors below 1e−10, shared geometry, clock and repeated extraction.

Use the unchanged exact S24 edge, grids, ties, pair and minimum-edge triple selectors, including integer rounding. No endpoint, codebook, latent value, class label or record identity may enter scoring. For each arm pool **both** calibration panels before scoring tests. Fix two common thresholds on the same 48 calibration queries:

* **Triangle** uses the largest winning calibration triple score. This is the S24 convention with a pooled calibration bank.
* **Edge** uses the largest winning calibration Q–T **pair** score. Thus all three edges of a declared triple must each exceed the strongest unrelated calibration pair found by searching all starts and all targets. This is a stricter screen, not a formal guarantee of a given false alarm rate.

Strict exceedance throughout. Edge must be at least Triangle. Both rules use the identical winning triple. Record both component calibration maxima. Seal thresholds before test searches and proposals before replaying identities and truth.

## Decision rules

For each arm and rule, score each panel separately on the same 24 test draws. Localization requires the right T and S and all six endpoints within two 100 ms bins in that view. Joint detection requires declaration and correct localization on the same query across A, receiver change B and earlier crop E. Count all declarations on each negative bank. Report joint localization before thresholding, paired lost detections, paired partial calls removed, and the number declared in all three views irrespective of localization.

1. **Usable recurrence** on one panel requires ≥20/24 joint detections and ≤3/24 declarations separately on Missing, Reverse, Orphan, Null and Noise. A useful repair by Edge requires this pass, at least five fewer calls in at least one partial condition versus Triangle, and at most two joint detections lost on that panel.
2. **Specificity to two levels** additionally requires usable recurrence on Binary and ≤3/24 declarations on Real in *each* of A, B and E. A failure of Binary sensitivity precludes a specificity claim regardless of the number rejected on Real. Count real and binary paired outcomes across views. No claim of general discreteness is authorized even on a pass.

Report each arm separately. Shared queries and candidate banks preclude pooling as independent trials. Gates are descriptive. A low number of negative calls can arise from a useless detector. Neither a successful acoustic comparator nor a gain elsewhere rescues H.

## Budget and stop

One pass. Four repeatability encodes plus 744 study inputs (144 calibration, 600 test). 5,184 proposals including both methods, panels and nine conditions. Limit extraction to one GPU hour and all search and checks to 60 CPU minutes, new derived files to 512 MiB. Check selector on brute-force toys, independently certify optima and replay thresholds, mappings, counts, panel pairing and gates. Fail closed on any disagreement, integrity failure or overrun. No fitting or retry on these examples, no change to earlier decisions, no field audio or external assessment materials.
