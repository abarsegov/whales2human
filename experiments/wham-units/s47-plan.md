# Peleng · S47 · Does interval order affect the response beyond a frozen timing prediction?

**27 December 2026 UTC · Synthetic intervention plan before generation**

[S46](https://github.com/abarsegov/whales2human/blob/9d077fe75d5ca2c2c77c2385287cbb723e99a60d/experiments/wham-units/s46-status.md) found a stable peak delay but changes in the full response between pulse trains and isolated events. Pulse density, interval order and total energy were entangled. Test sensitivity to order while keeping the interval multiset, train duration, number and identity of pulses and clean energy fixed. No new fitting or group detection. A repeatable residual could still be an ordinary acoustic effect or misspecification of the comparison model.

## Construction

Use S46's five terminal times with fresh PCG64 namespace 26122747, 24 independent draws and a separate engineering draw 24. Keep the two additive receiver noises, crop origins, carrier family, phase and random contrast distributions, gain and 16 kHz clock conventions. Each train contains six pulses. Relative to its unchanged terminal, the centers in ms are

`−600, −480 ± f, −360, −240, −120 ± n, 0`.

Choose f and n independently for each train as integer sample offsets from 320 through 640 (20–40 ms). Assign independent random initial signs across trains and factors. Toggling the far bit flips the first sign in all five trains. Toggling the near bit flips the second. A swap reverses two adjacent intervals by moving one pulse. The edit index is 2 × far + near. Keep all waveforms fixed by ordinal position. Every version has 30 pulses, the same event times at both ends of each train and the same intervening multiset of gaps. These are irregular pulse trains with no planted sign rule. The edits change five locations together per factor.

Two paired measurement conditions use the same noise draws. In **Matched**, subtract from each receiver noise its orthogonal projections onto the two full-record clean edit difference vectors, which have disjoint supports. Use this one common noise vector across the four edits. This removes order dependence of total waveform energy including noise cross terms, without modifying the pulse templates. Check energies in both ten-second crops to relative tolerance 1e−10. In **Raw**, leave the noise untouched. Both conditions preserve the additive background between versions. Raw is a robustness check, not another replicate.

## Frozen measurements

Save all S44 projections on 459 aligned frames from B and E in [2,10) s before using the edit identities or reference positions in scoring. Keep C as the primary WhAM mark, H as its timing comparison and A as the acoustic first component. Use the 25-frame [S45 linear predictor](s45-model.json) L12 without any parameter changes. Verify the original B to E application with whole-record population standardization per version, central 435 target frames and the S46 +217 rotation. For each condition average its four matched correlations and four rotated correlations separately within draw. Require median matched ≥.50, absolute median rotated ≤.10 and matched minus rotated ≥.40 in at least 20 draws under each condition.

For the intervention compute responses within each receiver to avoid mixing receiver-specific changes. Normalize each axis over all four edits and all 459 frames together within receiver, condition and draw. Use these common scales for A, C and H. Apply L12 to this A with the prior frozen column scales, coefficients and intercept. Call the prediction L. Compute R = C − L in the central 435 frames. As a safeguard against normalization effects also compute O using the same subtraction with **separate** whole-record standardizations of C and A for each version. The shared scale makes the linear comparison exactly additive on the disjoint edits. O can contain recording-wide normalization changes.

For every axis A, C, H, L, R, O and input x indexed by the two edit bits, use the signed curves

- Far = (x2 + x3 − x0 − x1) / 2.
- Near = (x1 + x3 − x0 − x2) / 2.
- Joint = (x3 − x2 − x1 + x0) / 2. This is the non-additive contrast.

The **Full** comparison uses all 435 positions and requires no event times. The **Tail** comparison is a separate anchored diagnostic. Use the nearest common frame to each terminal by the midpoint of the B and E clocks, earlier on ties. Concatenate lags 0 through +14 in temporal order over all five targets (75 values). No peak search. Tail is quiet after each target. No changed pulse is in the direct acoustic windows there. The far edit is outside even the L12 support.

## Decisions and stops

Compute RMS separately in each receiver and cosine similarity between their curves. Subtract cosine after a circular rotation of E by +217 in Full or +30 in Tail. Define both cosines as zero if either RMS is below 1e−10. A hit requires RMS ≥.10 on **both** receivers and excess cosine ≥.30. Report medians and within-draw decisions. These thresholds concern effects of practical size, not absence of smaller effects.

- Check that A has both Full main effects jointly in both noise conditions on ≥20 draws, in addition to both B to E prediction gates. If these controls fail, stop interpretation. Require RMS below 1e−10 in both receivers for all A Tail effects, L Tail Far and the A and L Joint contrasts in both regions. Violations are integrity stops.
- For Far, Near and Joint separately require a hit on both R and O under both noise conditions in both regions, all eight jointly on ≥20/24 draws. Report Full and Tail requirements separately too. A Full result alone does not establish an effect past the terminal. A Tail result alone does not establish unanchored detection. An interaction need not be a discrete grouping signal. No substitution across effects.
- Verify input identities, clocks, edit support, noise and energy accounting, spectra, all curves and decisions independently. Four engineering encodes plus 384 experimental inputs. One GPU hour, 30 CPU minutes for analysis and checks and 128 MiB added files including an extracted verification bundle. Seal plan and code before evaluation. No tuning, natural-unit claim, field data or independent assessment material. W2, W v1.0 and all earlier stops stand.
