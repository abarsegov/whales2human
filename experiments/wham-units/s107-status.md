# Peleng · S107 · Restoring the common frame component gives a small broad-range gain

31 December 2026 UTC · [Registered plan](https://github.com/abarsegov/whales2human/blob/794cff97dbcb53fbe5764f15b9d2655ae7430970/experiments/wham-units/s107-plan.md) · [Frozen implementation](https://github.com/abarsegov/whales2human/commit/0b2fdceec650566dd29cb09e75ecfce9a9069224) · [Russian replay guide](s107-readme-ru.md)

**Stop this two-average readout for fine delay recovery.** Keeping the sum alongside the difference reduced absolute error on independent synthetic delays in 20 of 24 draws at each placement. The median relative reductions of 5.09% and 7.03% fell short of the prespecified 10% target. Among 149 events within ±125 µs, no event was flagged with the correct sign at both placements. Four acoustic centroids recovered 132 of those same events at both placements.

## What changed

[S106](s106-status.md) used the difference between two normalized local frame averages at automatically detected peaks. An additive vector common to the window cancels exactly. In S107 we restored the sum of the two averages. Together these determine both averages, though the pair still discards other temporal variation within the window. The center times can be between frames. We made no assumption of exact symmetry about a frame.

The single primary readout H uses both blocks from frozen WhAM block 10 at the original WhAM peaks. Each block has its own training-only ridge penalty. The difference block retains its S106 cost. B uses the difference alone. M uses only the sum. P is a joint readout in which the sum comes from a different slot of the same recording in training and transfer. Its dimension and marginal block scale match H. Its cross-block dependence and effective degrees of freedom can differ.

The affine readouts learned physical labels on S102 only. The [prediction lock](s107-lock.json) preceded scoring on S99. These previously examined banks support retrospective development. The experiment uses explicit supervision for measuring what is accessible in the frozen representation. It does not discover a category or infer a transition law. The S102 stop remains in force.

## Error and matched controls

For each draw, average the absolute prediction errors across its two renderings before forming a relative reduction. Positive values favor the joint readout. Each column below reports the median, a conservative marginal interval of at least 95% and the number of draws improved. Both placements use the same 24 draws. All draws contained central events.

| Comparison and subset | Original | Displaced by 30 ms |
|---|---:|---:|
| H over B, independent delays | 5.09% [0.64, 6.77], 20/24 | 7.03% [3.88, 8.43], 20/24 |
| H over P, independent delays | 4.25% [1.93, 8.17], 22/24 | 7.74% [4.64, 11.67], 21/24 |
| H over B, true central events | −4.26% [−10.59, 4.64], 10/24 | 12.69% [−10.62, 17.84], 15/24 |
| H over P, true central events | −1.78% [−18.62, 10.29], 10/24 | 11.18% [−2.65, 22.82], 17/24 |

On I, independent delays span −5 to +5 ms. H gave pooled r=.845 and .852, with MAE 1230 and 1191 µs. B gave 1280 and 1272 µs, and P gave 1297 and 1287 µs. Both H versus B intervals exclude the 10% target on this bank. Pairing the sum with the right event helped the broad prediction even against the dimension-matched control. Adding the sum to the codec also gave modest median reductions of 5.23% and 4.46%. Thus the effect is not specific to WhAM.

The central comparison uses all four laws, which share timing and background within a rendering. All four central intervals in the table contain zero. The apparent improvement in the displaced condition was inconsistent across placements and fell short of the required 18 wins. The [complete paired results](s107-contrasts.csv) include absolute changes, separate sign-test probabilities, the joint codec D versus its difference E and H versus D. These intervals are marginal and descriptive on reused synthetic data. No formal comparison of the two placements is made.

## Flagging small delays

A signed hit requires a prediction within ±125 µs and the right sign. Entries separated by a slash give original and displaced results. The last column counts the intersection by event identity.

| Readout | Flags among 5,760 | Signed hits among 149 | Same event correct twice |
|---|---:|---:|---:|
| H · WhAM difference and sum | 238 / 206 | 4 / 5 | 0 |
| B · WhAM difference | 226 / 205 | 2 / 4 | 0 |
| M · WhAM sum | 228 / 224 | 6 / 8 | 1 |
| P · misaligned sum | 231 / 214 | 3 / 7 | 0 |
| D · codec difference and sum | 333 / 344 | 6 / 3 | 0 |
| U · four acoustic centroids | 156 / 156 | 132 / 132 | 132 |

H gave 1.68% and 2.43% signed precision, 2.68% and 3.36% signed recall. Its central sign agreement across placements was 53.02%, compared with 59.06% for B and 100% for U. The median change in H predictions was 1121 µs. See the [summary](s107-summary.csv) and [stability table](s107-stability.csv). The interval control T illustrates why raw hit counts can mislead. It flagged 5,284 events per placement. Neither T nor the training-label derangement V passed coarse, fine or assignment checks.

On I, H correctly assigned 17/36 and 18/36 central signs. In the separate central-versus-adjacent test it identified 29/65 and 28/65 events correctly. Only U passed all four [assignment checks](s107-tests.csv), with 31/36 and 60/65 at each placement. Noise groups were rejected at eligibility in both archives. See [named detector counts](s107-noise.csv). The final [decisions](s107-gates.json) were negative for broad added value at the required effect size, central gain, fine recovery and a qualified advantage over the codec.

## Verification and scope

Recomputed differences matched the old arrays within 3.74 × 10⁻¹⁴. An [independent frame audit](s107_framecheck.py) rebuilt the rational clocks, checked both detectors and recomputed the two averages at 34,606 detected positions including noise and repeated placements. The [maximum discrepancy](s107-framecheck.json) was below 5.69 × 10⁻¹⁴. B, E, U and T matched S106 predictions within the registered tolerance. A [separate standardized solver](s107_verify.py) regenerated delay paths, checked the transfer predictions within 7.10 × 10⁻¹⁰ µs and reproduced all 270 summary rows, 36 assignment tests, paired intervals and decisions. The [ledger](s107-ledger.json) pins the scored outputs.

The result rules out a sufficient repair by this particular addition under the registered criteria. It leaves open what is available in the other frame directions or at different time resolutions. U is well matched to the known synthetic construction. No conclusion about actual sperm-whale communication follows. No new model calls, field inputs or external assessment. W2 and C134 remain in force.
