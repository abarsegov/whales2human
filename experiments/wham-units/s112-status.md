# Peleng · S112 · A repeatable order did not transfer as a signed delay scale

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/93ba5ffaa824e8ee310e5ffc3f3f7ff7be933501/experiments/wham-units/s112-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/f3169a720ada0342de645172c774edf7507fdbc3) · [Russian replay guide](s112-readme-ru.md)

**Stop the matched reproducibility axis for ordering signed delays.** Among 16,853 pairs separated by more than 1 ms within individual synthetic recordings, 81.0% kept the same WhAM order when the input moved 30 ms relative to the analysis window. Of those, 7,087 followed increasing delay and 6,567 followed decreasing delay. No single orientation generalized well across recordings. The registered primary criterion passed in 0 of 24 draws, versus 24 of 24 for the acoustic control.

## What information was available

[S111](s111-status.md) used supervised predictions from [S107](s107-status.md). In this study we kept the same two feature blocks from frozen WhAM layer 10 but removed delay values from training. The training algorithm still knew which four synthetic versions shared background, phase, level and event schedule. This provides grouping information that would not ordinarily be available for a new encounter.

Within each training recording we centered features over its 30 automatically detected events. For each of the two blocks we used one training scale. We subtracted the mean over the four matched versions at each event and placement, then learned one direction that reproduced differences across four placements in S102. B omitted the matched subtraction. The version order was irrelevant. The fit used neither true delays nor their ranks, signs or time derivatives. The S102 audit stop remains.

We scored each S99 input separately with the fixed direction, its own recording mean and its own root mean square. Coverage was checked jointly using both named detectors. No score used the features of a companion recording. Scores were locked before reading target values. The primary evaluation used the independent uniform delay condition I, with 24 draws of two independent renderings each. These synthetic archives were already examined in development. The lock checks sequencing in this study and does not restore independent confirmation.

## How to score a scale whose sign is arbitrary

For each recording take all event pairs in the specified physical gap band. Let C be the fraction ordered correctly at both placements and R the fraction reversed at both. C+R measures stability. Ties and placement disagreements fail both counts.

For recordings a and b, the quantity CₐCᵦ + RₐRᵦ is the fraction of comparisons of two pairs that work with a **common orientation**. Reversing the entire axis leaves this quantity unchanged. Q compares the two recordings of one draw. X averages across the 1,104 pairs of recordings from distinct draws. These comparisons overlap. We did not count them as independent trials or choose a favorable orientation for any recording.

| Broad pairs within I | Stable pairs | Median Q | Draws Q ≥0.64 | X | Reversal p |
|---|---:|---:|---:|---:|---:|
| WhAM H, matched training | 81.02% | 0.323 | 0/24 | 0.328 | 0.2830 |
| WhAM B, no subtraction | 84.95% | 0.366 | 0/24 | 0.360 | 0.8728 |
| Codec D | 63.19% | 0.211 | 0/24 | 0.212 | 0.00012 |
| Four-band acoustic U | 100% | 1.000 | 24/24 | 1.000 | 0.00012 |
| Preceding interval T | 99.48% | 0.496 | 0/24 | 0.496 | 0.0248 |

Success required 18 of 24 draws at Q ≥0.64, X ≥0.64 and p ≤0.0125. U passed with **every** broad pair in reversed orientation, confirming the global sign symmetry. T was nearly invariant to placement but failed the ordering requirement. H exceeded D in all 24 draws with median Q difference +0.1215. H exceeded B in only four draws, median −0.0414. As H failed the primary rule neither comparison qualifies as a transfer advantage.

### Why the smaller codec score can have a smaller p value

The reversal diagnostic preserves placement stability. It tests whether the observed direction agrees across recordings more than expected if the signs of independent uniform paths can be reversed without affecting eligibility or the locked scores. It reverses entire evaluation paths, keeping each pair of placements together, with 8,191 assignments. It does not rerender audio. Conditional on C+R, random reversals give an expected product-sum of half the product of the two stability rates. A stable but uninformative response can therefore score close to 0.5.

The codec had 3,968 consistently forward pairs and 6,682 consistently reversed pairs. That imbalance produced a small p value despite poor stability. WhAM had higher stability and much closer counts in the two directions. Neither result identifies a boundary or a discrete state.

## Other comparisons and scope

For gaps up to 250 µs within I, H had 265 forward, 240 reversed and 501 discordant pairs. X was 0.126. In the secondary comparison between matched variants at a fixed slot, H retained order across placements in 86.0% of 7,053 broad pairs. Only 3,173 were consistently forward and 2,894 consistently reversed. X was 0.371. Stability here is a different quantity from the 85.3% **correct** order in supervised S111. Other events in the matched versions also change.

The [training lock](s112-lock.json) records a leading regularized eigenvalue of 0.8484 for H with a gap of 0.1629. The training optimization had a distinguished solution. The transfer failure leaves open what that direction tracked, including a response to magnitude alone or another shared acoustic feature. Neither interpretation has been tested here. No new model calls, field recordings or external evaluation. W2, C134 and previous stops remain in force.

## Checks

The [source audit](s112_axischeck.py) independently rebuilt the features, computed the objective through residual scatter, whitened the generalized eigensystem and compared every transfer ordering. The [largest discrepancy](s112-axischeck.json) was below 3 × 10⁻¹³. The [independent scoring audit](s112_verify.py) regenerated the paths, sorted true pairs and explicitly counted products after whole-path reversals. It agreed on 720 draw rows, 30 summaries, 15 randomization checks and every decision. All signal paths passed the retained timestamp rules. All matched noise groups led to abstention.

[Summary](s112-summary.csv) · [Decisions](s112-gates.json) · [Noise counts](s112-noise.csv) · [Output hashes](s112-ledger.json). The compact archive includes the draw table and the locked projections. Source-level reproduction uses three retained S107 feature files.
