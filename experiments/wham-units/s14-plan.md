# Peleng · S14 · Can we locate changes without assuming a finite inventory?

**26 December 2026 UTC · Fresh synthetic draws · Locked before calibration and test generation**

[S13](s13-status.md) transferred spectral information but failed to resolve two levels. Here no binary state assumption, state count, labels or supplied boundaries enter the selector. Separate three questions. Do scores peak near an acoustic change? Can a detector declare transitions while rejecting gradual changes? Could the recorded signal distinguish a step from a continuous change that occurs entirely between pulses?

## Matched construction

Generate 11 s at 16 kHz using the [S12 pulse carrier and matched-energy design](s12-plan.md). Use PCG64 SeedSequence([26122714, i, stream]). Indices 0–18 supply 19 calibration sets of negative controls, 19–42 supply 24 independent test sets, and 43 is for engineering only. No map, layer or grid refitting. The source's stream 0 generates a nonperiodic series of K changes. K is uniform on 2–4. Choose K distinct integers uniformly from 5 through 35−8(K−1), sort them and add 8 times their zero-based ranks. This gives hidden nominal edges 5–35 in the four-second interior, at least nine bins apart. Event centers have independent integer offsets of ±128 samples inclusive. Each level is drawn uniformly on [−.85,.85] conditional on at least .65 separation from the preceding one. There is no imposed recurrence. Retain the first and final levels outside the changes.

Share pulse times, phases, gain, projected background and bin energies across four signal versions. The contrast used in a pulse is the latent curve evaluated at the actual jittered pulse center. The two ramp versions interpolate between consecutive levels with 3u²−2u³ over normalized time u in [0,1] and exact constants outside.

| Version | Change | Role |
|---|---|---|
| Sharp | Instantaneous step | Localize its acoustic transition |
| Twin | Continuous 8 ms ramp between pulses | Test exact observational equivalence |
| Broad | Continuous 800 ms ramp | Check sensitivity to slower change and reject as sharp |
| Flat | Initial contrast throughout | Reject |
| Noise | Matched projected error alone | Reject |

Check all pressure samples of each sharp/twin pair for byte equality on both receivers, as well as geometric clearance between ramps and full pulse supports. A twin with the same input cannot supply independent evidence. Do not run or count a redundant model call. A mismatch invalidates the equivalence test. Include no duplicate among distinct model inputs. The nominal edges are used for scoring only. At this 100 ms grid even correct localization cannot resolve a sub-bin event.

Use the fixed [W v1.1 clock](clock-v1.1.md), [S12 preparation](s12_collect.py), absolute support [6,10) s. Collect broad, flat and noise for calibration. Collect all non-twin families for test and add receiver B and the 7/16 s earlier crop of A for both sharp and broad. The 24 draws remain the units of comparison across views.

## Score and decision

**U** is the primary, raw block-10 WhAM readout. **V** is raw pooled codec input. Secondary H and D are the previously frozen S13 spectral projections with fold i modulo four, HL and DL their shifted controls. These use acoustic supervision. P is the direct normalized power contrast. No substitution for U. Compare all seven without selection.

For every candidate edge j from 4 to 36 inclusive take four consecutive bins before and four after it. Score the fraction of total centered sum of squares explained by separate left and right means. Equivalently use twice the squared Euclidean distance of the means divided by total centered sum of squares in the eight bins. Return zero if that total is ≤1e−12. No fitting outside the local window, lag correction or normalization learned on test inputs.

For each arm take the maximum score at any edge in *any* of its 57 calibration windows as its threshold. Freeze that threshold before using test features. Take candidates in descending score order, breaking ties at earlier edges. Keep only strict exceedances, excluding candidates closer than four bins to an already chosen one. Keep any number including zero. Seal scores and picks before replaying reference edges. A large score on broad need not imply an abrupt change.

## Independent criteria

1. **Ranking.** For each positive draw, compute the fraction of comparisons where the exact nominal edge scores above an eligible edge at least three bins from every reference. Average over all such pairs with half credit for ties (AUC). Require AUC ≥.80 in at least 20/24 sharp draws in each of the three views. Report the same quantity on broad as a diagnostic. This stage alone supports at most ranking of change locations.
2. **Detection.** Require one-to-one transition F1 ≥.80 within one bin in at least 20/24 sharp draws in each view. Score abstention as zero. Require ≤3/24 draws with any pick on each broad view, original flat and original noise. In each view require ≥20/24 simultaneous sharp successes with matched broad abstention. Require ≥20/24 sharp draws meeting F1 ≥.80 across all three views together. These tests do not use the true count for detection. Report every failure. If P fails, the difficulty of the corresponding criterion remains open.
3. **Resolution limit.** Even a successful detector cannot claim an instantaneous latent change if the sharp and twin waveforms are identical. Report the identity check independently of the above criteria. No inference about a discrete alphabet, animal behavior or naturally occurring gaps follows.

One pass, 249 inputs plus four engineering inputs, one GPU hour, 15 CPU minutes for analysis and independent numerical verification, at most 512 MiB of new derived files. Check source, frozen maps, matched conditions, energy, timing, fingerprints, repeatability, shapes, finite arithmetic and threshold provenance. Stop on integrity, numerical or budget failure. No additional trials, threshold changes, audio export, field or coordinator-held material. Earlier decisions remain closed.
