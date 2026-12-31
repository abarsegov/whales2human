# Peleng · S130 · Within-range ordering at two placements

31 December 2026 UTC · [S129 limit](https://github.com/abarsegov/whales2human/blob/46e7e16f53b6e8da945762bf656912dd17cf11ad/experiments/wham-units/s129-proof.md) · [S128 physical grids](s128-plan.md) · [S121 fixed scale](s121-plan.md) · [S122 axes](s122-plan.md)

## Question

After fixing the sign and Q magnitude interval of a synthetic delay, does the first frozen WhAM projection still order finer changes in magnitude, consistently when the very same audio is moved? A successful result would be evidence against treating this readout as just the supplied cells plus independent noise. It could reflect a continuous acoustic property. It would not show that the readout resolves the S129 ramp, predicts transitions, or encodes discrete units.

This is a development diagnostic on known data. The archive has informed the hypothesis, polarity and methods. No fresh validation, layer search, new fitting, model execution, field input, independent evaluation or revision of earlier stops.

## Support before comparisons

Pin the S129 calculation and the S128 and S127 source chain. Check stored S99 input indices, duplicates, clocks, eligibility and the complete S121 and S122 rank arrays. S102 supplied the nuisance-matched fits and empirical calibration. Only condition I of S99 is used here. It has 24 independent draws, two independently generated recordings in each, and 30 automatically detected events per recording. Each waveform was placed at 0 and 30 ms, without credit for extra replicates. Synchronized eligibility used all placements. No noise-only series passed. The physical delays enter at evaluation, never to place a boundary around a waveform event.

Use all unordered pairs of distinct events in **one recording** with the same true sign and the same absolute-delay range. Upper bounds in µs are 125, 250, 1000, 3000, 5000, included on the right. Never pair across recordings, signs or cells. Exact ties in true magnitude carry no order and are excluded, with their number reported. Save the support table before loading responses for comparison. Report raw and paired events, pairs, recordings, draws and coverage by half. Require at least 16 supported draws and at least six in each half for a range to be eligible. Unsupported ranges remain descriptive whatever the outcomes. Do not pool or replace them.

## Frozen measurements

Use uncentered rank numerators with denominator 23041 throughout, separately at both placements. Map each to a score for increasing absolute delay.

| ID | Score |
|---|---|
| H | Negative of full matched H1, the magnitude orientation reported in S121. Only primary readout. |
| V | Absolute full matched H2. |
| U | Absolute four-band acoustic rank from S121. |
| D | Absolute second codec projection D2 from S122. |
| T | Native preceding-interval rank from S121. |
| R | H circularly shifted by 15 positions within its recording. |
| Y | True absolute delay, exact positive control. |
| Q | Signed physical cell code, constant within every pair. |

No orientation from these comparisons can replace H. V, U and D are descriptive. They use the same comparisons. Do not interpret any difference between methods as a formal test of superiority.

## Endpoints

For each pair and placement let the vote be +1 if the score orders true magnitudes correctly, −1 for the reverse order and 0 for a score tie. Tabulate all nine joint combinations. Within each supported recording average the votes separately by placement. Also score the *same pair* as +1 if both votes are +1, −1 if both are −1 and 0 otherwise. Compute the fractions correct at both, wrong at both, and unresolved, with every pair in the denominator.

Average supported recordings equally within a draw, then supported draws equally. A draw without pairs contributes no vote. A supported draw with zero net order remains in the denominator. Report placement concordance (a tie counts as half), the joint fractions, and the two halves separately. For the primary orientation a draw wins only when all three means are strictly positive (both placements and the same-pair net vote). A reverse win requires all three strictly negative. Keep exact fractions for signs and thresholds.

For n supported draws and k wins use min(1, 2 P[Binomial(n,.5) ≥ k]). Charge both orientations because prior work used this archive. The nominal bound assumes independent draws and, conditional on support, chance of a directional win at most one half under the null. This follows under exchangeability of the within-cell magnitude orders given the scores and group membership by reversing the orders. Waveform-dependent selection can violate this assumption. Do not treat pairs, placements or recordings as independent trials. These are conditional reference probabilities on reused development data.

Each of the five fixed H ranges gets .01, a nominal family bound of .05. The conjunction is a single test per range. A pass requires support, p ≤ .01 in the stated orientation, mean concordance ≥ .60 at each placement and at least .50 of the same pairs correct at both, using the balanced averages. In **each** half require both concordances above .50 and more pairs correct at both than wrong at both. Report the identical rule for V, U and D descriptively. In each eligible range require Y to pass and Q to tie everywhere. Stop interpretation of a range if T or R meets the full rule in either orientation. Check Q and Y on all available pairs even without support. A pass outside the first range cannot identify the fine central transition.

## Verification and limits

Freeze the plan and implementation before the support calculation and any new comparisons. Use hand examples of bin edges, true ties, score ties, a placement reversal, non-overlap of correct pairs, missing recordings, equal weighting, exact tails and control behavior. Verify all sources, independently regenerate assignments and paths, reconstruct rank numerators from raw saved projections and training scores, enumerate all pairs a second way and reproduce every decision and integer exactly. Require numerical errors ≤10⁻⁹, otherwise stop. One support lock, one evaluation, one independent audit and one clean replay. Budget 30 CPU minutes and 128 MiB retained. Keep W2, C134 and all previous stops including W v1.0.
