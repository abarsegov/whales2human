# Peleng · S110 · Can the sampling locations resolve a jump without a supplied cut?

31 December 2026 UTC · Prospective synthetic design analysis following [S109](https://github.com/abarsegov/whales2human/blob/efdf8d79fdaf26a5474b9bd67439b18a69438ebe/experiments/wham-units/s109-status.md)

## Scope

S109 showed that a steep continuous coordinate can trigger a sign residual criterion. Before fitting another WhAM readout, ask whether a calibrated response could distinguish a step from a **bounded** continuous family at all. Freeze the following calculations before accessing the individual archived designs in this study. No new observations will be drawn. All archive inputs have already been used in development.

The running variable x is synthetic delay in microseconds. The step boundary is unknown in [−2500, 2500]. A value strictly below the cut gets −1 and all others get +1. The direction, plateau values and running variable are known. There is no event selection or WhAM score here. This is an observation-design check for a possible controlled intervention, conditional on those assumptions. It cannot discover units or establish an acoustic boundary.

## Alternatives and observation noise

The continuous comparator is any function into [−1,1] with absolute slope bounded in the Lipschitz sense by 1/w per µs. Include corners. Use w=125 and 12.5 µs separately. These cover tanh(x/w) and shifted versions, and include a clipped linear ramp from −1 to +1 across 2w. No uniform claim against sharper curves. Use independent additive Gaussian noise with known standard deviation σ=0.25 or 1 in response units. Each repeat is a new noise realization. No model fit or inference that WhAM has this noise law.

Use bounded position error δ=0, 3.125 or 31.25 µs. The last is half the period of a 16 kHz grid, an illustration without assuming audio quantizes delay. The null allows each measurement to be taken at any position within δ of its nominal value. Errors may vary by position and are fixed before the measurement noise. This is stronger than a common clock offset. For fixed designs quantify power **conditional on a sharp split of nominal positions**, including exact positions. Arbitrary position errors could scramble the step near its boundary. Only the active guarantee below accounts for such errors under the step as well.

## Fixed designs and checks

Use I from S99 and S102. Keep all 48 individual sets of 30 delays per archive, and also analyze a hypothetical common response on each pooled set of 1,440 delays. No placement replication. Compare deterministic midpoint grids of 30, 60, 120, 240, 480, 960, 1440, 1920 and 3840 equally spaced positions across ±5000. Evaluate every distinct split allowed by the central interval, including any constant assignments. Report zero as a known-cut reference. No choice based on response data.

Sort x and split into left and right. Let a=w−δ. If either side is empty or the gap g between adjoining positions is at least 2a, the step exactly coincides with a comparator at the sampled positions. Set distance d to zero. Otherwise choose t with balanced sums of positive deficits

```
u_i = max(0, x_i−t+a)/w on the left
v_j = max(0, t−x_j+a)/w on the right
sum u_i = sum v_j
d² = sum u_i² + sum v_j²
```

Do not force t into the gap. The candidate continuous mean is −1+u on the left, +1−v on the right. Document the closest-point argument and its realization with a ramp and outward errors. Check the balance, the projection certificate and bounds. Report the worst (smallest) distance, maximum gap, number of indistinguishable splits and known-zero distance. Count cuts by assignments, not by interval length.

Use size 0.05 per prespecified design and noise scenario. For r repeats and d>0, the best known-split power is Φ(√r d/σ − z₀.₉₅). With K possible splits an unknown-cut scan attains at least Φ(√r d/σ − z₁₋₀.₀₅/ₖ) at that split by Bonferroni. At d=0 any level-0.05 test has power at most 0.05 and no positive separation is certified. Give minimum integer r for 80% power under each bound at the worst split. No estimate of the exact optimal scan power. Compare total observations N r for the least costly certified grid among the listed candidates, breaking ties by smaller N. Report individual and pooled archives separately. More repeats at identical positions cannot remove a zero distance.

## Independent validation after adaptive localization

Use the same scenarios. This is a different, active experiment. Its aim is to allocate measurements without knowing the cut. Start with the full boundary interval of length 5000. Probe its midpoint J times in succession, using r fresh observations of each current midpoint. If their mean is nonnegative retain the left half enlarged by δ toward the right. Otherwise retain the right half enlarged by δ toward the left. Intersect with the current interval. A probe farther than δ from the true cut has correct direction with probability Φ(√r/σ). Inside the ambiguous band either update retains the cut. After J rounds the width is at most

```
B = 5000 / 2^J + 2δ (1−2^(−J)).
```

Take n new observations on each side, δ+0.125 µs beyond the bracket. Test the right-minus-left mean against the largest allowed continuous difference b=min(2,(B+4δ+0.25)/w). Use a one-sided Gaussian threshold z₀.₉₅ with noise σ√(2/n). Conditional on all scouting data the validation positions are fixed. The repeats must be independent of the scout noise. Under the step a conservative power bound is

```
Φ(√r/σ)^J × Φ((2−b)√(n/2)/σ − z₀.₉₅).
```

For each scenario find the smallest J r + 2 n with this bound ≥0.80 among J=1..18, r=1..64 and n=1..4096. Break ties lexicographically by J,r,n. Report no certificate if none qualifies. This is a bound for this design class. It is not a general lower bound on observations. If δ≥w check the stronger observational equivalence by allowing a null ramp to mimic the nominal step at every query.

## Integrity and stops

Pin the S109 ledger, input lock and both truth files. Regenerate all 96 paths from the original seeds. Require distinct finite positions within each design. Check hand cases, translation and reflection, and an explicit adaptive ambiguous probe. Freeze code, run fixtures, then one deterministic calculation. Independently verify every distance with a different root algorithm, reconstruct all summaries, and check integer budgets and decisions by direct tails and discrete search. Compare distances to absolute tolerance 10⁻⁸, other floating values to 10⁻⁷ absolute or relative for large quantities, integer and flag fields exactly. Preserve the ledger and replay from a clean archive. Stop for discrepancies, missing inputs, failed checks, 30 CPU minutes or 256 MiB additional disk. No new audio, model inference, field data, external assessment or schedule changes. Earlier holds including W2 and C134 remain.
