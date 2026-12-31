# Peleng · S124 · Missed signs, wrong signs and the cost of treating them as independent

31 December 2026 UTC · [S123 evidence](https://github.com/abarsegov/whales2human/blob/aa103ca6fa8b898c0a942eac807d220833de6a81/experiments/wham-units/s123-status.md) · [S120 paired test](s120-plan.md) · [S99 laws](s99-plan.md)

Can a temporal switch still be distinguished from a smooth law if a sign readout loses events like the one in S123? First test necessary assumptions of an independent observation channel directly on the frozen synthetic WhAM archive. Separately simulate the channel, including cases in which only one kind of failure is repaired. Complete both parts even when the archive invalidates the approximation. Never interpret a channel simulation as measured WhAM power.

## Falsify the channel on pre-existing measurements

Use S123 consensus correctness on the 48 condition I paths only. Preserve all 30 events in each path, both placements and all fits as a single outcome per event. The outcomes are wrong, missing or correct under the frozen S122 orientation. Verify pins and recover all four triples of counts. Assume a common distribution per S123 absolute delay bin, independent over events conditional on bin, invariant to true sign and finer magnitude. Under this model the outcomes are exchangeable within each bin conditional on counts and inputs. The global orientation was chosen by aggregate counts and is preserved.

Make 8,191 independent permutations across positions within each of the four bins in order. Use PCG64 [261231124, 2000] and ascending flat indices within each bin in draw, recording, time order. Shuffle integer index arrays separately in each replicate with numpy Generator.permutation. Keep the I paths, signs, magnitudes and edges fixed. Use six statistics in this order.

1. Number of within-path adjacent pairs both missing.
2. Number both wrong.
3. Number missing at positive true signs.
4. Number wrong at positive true signs.
5. Number missing above 3 ms absolute delay, the midpoint of the outer bin.
6. Number wrong above 3 ms.

Use inclusive upper tails for clustering and twice the smaller inclusive tail capped at one otherwise. Include the observed result in both tails, denominator 8,192. Report permutation means without the original. Reject channel compatibility on any p ≤ 0.01/6. A rejection bars an independent-channel approximation for this archive. A nonrejection gives no evidence for transfer to the other laws. This is a diagnostic on known development data.

## Locked counterfactuals

Condition on exact true magnitudes known to the observer. Within the four bins ending at 125, 250, 1000 and 5000 µs, estimate erasure e as unanswered / total and flip h as min(0.5, wrong / answered), using only the S123 I counts. The cap gives no sign information where the small sample would suggest a reversal. No fitted uncertainty or re-estimation. Use these six prespecified channels or scores.

| ID | Input | Score |
|---|---|---|
| E | Exact signs | Full |
| M | Consensus erasure only, perfect signs when observed | Full |
| F | Consensus flips only, extrapolating h to every position | Full |
| B | Consensus erasure and flips | Full |
| A | Exactly the same observations as B | Adjacent only |
| U | Four-band reference erasure and flips | Full |

Generate 1,024 independent experiments with 48 matched quadruples each. Share 30 iid uniform normalized magnitudes per quadruple. Use paths G (flip probability .9), S (smooth), I (independent) and S′ (independent copy conditional on the same magnitudes). Use the fixed S119 smooth probability .5 + .4 f(m) f(m′). Each path starts fair. For each experiment i use PCG64 [261231124, i, k] to draw 48 × 30 uniforms per stream k, row major. Stream 0 supplies magnitudes. For path j=0,1,2,3 take streams j+1, j+5, j+9 for initial sign and subsequent flips, erasures and readout flips. A draw below the probability triggers the event, including a negative initial sign. Share the coins across methods only. Apply both kinds of corruption independently given magnitude. Hide the sign if erased. Include a sign-blind negative control with h=0.5 whose log contrasts must all vanish. This does not test background audio.

For each path let r be the reported sign times (1−2h), with zero at missing events. Start with predicted hidden sign mean z=0. Add log(1+zr) to the log likelihood relative to I, update z to (z+r)/(1+zr), then multiply by the edge sign correlation −0.8 for G or −0.8 f(m) f(m′) for S before the next observation. The erasure law cancels. For A use only the immediately preceding r in place of the posterior mean. A is a sum of adjacent marginal log ratios. It discards longer dependence. Compute G versus S log ratios on G, S and S′, and G versus I ratios on G and I.

## Endpoints and stops

Use S120 Q on path score differences within each matched pair, for G minus S, G minus I, and the smooth null S minus S′ scored against the same G versus S hypothesis. Round 16 tanh(|difference|/2) half up and restore sign. Count inclusive upper tails over all 2⁴⁸ independent swaps of whole observations. Ties count. Each directional test must reach p ≤ .025. Under the corresponding null the observations must be exchangeable within each pair given the shared magnitudes. Never condition the swap on which path received a particular corruption.

Report GS, GI, joint success and SS null rejection for all six rows. Compute simultaneous two-sided 99% Clopper–Pearson bounds with .01/48 per tail for these 24 rates. Require E joint lower bound ≥ .8, zero blind contrasts, and no SS count with upper binomial tail under .025 below .01/6. Require joint lower bound ≥ .8 separately for any assertion of adequate simulated power. The primary row is B. A failure stops the corresponding claim.

Report four paired GS power contrasts M−B, F−B, M−F and B−A. Use the two-sided exact fair-coin test on discordant experiments with .01/4 per comparison. Report both gain and loss counts. A difference between repairs here is conditional on this chosen channel. It cannot identify the effect of modifying a trained readout.

Freeze plan and code before any new breakdown or simulation. Check short hidden paths by full enumeration, erasure bridging, fair emissions, orientation symmetry, conditional permutations, rounding and exact swap counts on toys. Independently regenerate all outcomes and permutation statistics, check log scores against a two-state probability filter, compare every tail count using an independent convolution and verify all decisions. Require identical discrete results, ≤10⁻⁸ numerical error, repeatable ledger and archive replay. Stop on integrity failure. Budget one evaluation, independent verification and one clean replay, 60 CPU minutes and 128 MiB extra retained. Only synthetic inputs. No new WhAM calls, field records, external tests or changes to W2, C134 or previous stops.
