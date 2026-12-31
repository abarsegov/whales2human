# Peleng · S106 · Can a linear readout recover very small signed delays?

31 December 2026 UTC · Retrospective supervised information diagnostic · [S105 benchmark](https://github.com/abarsegov/whales2human/blob/a659685e4011049c6802bce1d773c1f7c5aea08d/experiments/wham-units/s105-status.md) · [S104 stop](s104-status.md)

## Scope

S105 isolated a loss of information when the sign of a very small delay is erased. Test the existing frozen block 10 event contrast from WhAM at this resolution. Supply explicit physical delay targets for fitting on one synthetic archive only. A successful probe would demonstrate recoverability by this pipeline under supervision. It would establish neither autonomous discovery of units nor a jump in the law. Failure would constrain this one readout, not all information in WhAM.

S102 and S99 were both inspected in previous work. S102's original audit stop remains. Use its archived event vectors and rebuild timing and coverage from named arrays. No result here is independent validation. No new encoder calls, field data or external tests. Keep W2, C134 and previous stops.

## Split and one frozen calibration

Use every signal recording in S102 for training only. Test every signal recording in S99. Both have 24 draws, two separately rendered recordings per draw and four paired signal laws G,C,S,I per rendering. Within a rendering the laws share timing, carrier and background. I has independent signed physical delays uniform on [−5000,5000] µs. G is the jump and C,S are smooth alternatives. N denotes matched noise. Do not split a rendering, count shifted copies as replication, select laws after scoring or tune on S99. Verify sealed inputs, timing and uniqueness of native and converted hashes including engineering inputs. Never load earlier predictions as features.

Use existing detector peaks only. Rebuild eligibility without truth for each bank. Require at least ten strictly ordered detections per detector, equal counts across both detectors and placements, and maximum spread 70 ms at a given ordinal position. Stop for any eligible group without 30 detections. Use all eligible signals, with no dropping events. Require every signal group eligible and all peaks within 35 ms of the corresponding truth on both detectors. Match by order only. Background supplies a separate abstention check and never receives a target. A positive decision requires zero eligible noise groups in either bank. Truth times have no role in regression, feature extraction or prediction.

Use H (primary, block 10 at WhAM peaks), D (codec at those peaks), J,K (same two representations at energy peaks), U (four acoustic energy centroids), T (preceding interval) and V (H with deranged training labels). For V draw one permutation of 30 slots per S102 draw d and rendering r using PCG64 [261231106,d,r], rejecting permutations with a fixed point. Reuse it for all laws and placements of that rendering. Fit one linear regression per arm. No searches or alternative readouts. Use the existing ±45 ms neural contrasts and unmodified archived acoustic features.

For a design matrix X centered at its pooled training column means and y centered at its training mean in µs, use

```
lambda = .01 trace(XᵀX) / dimension
w = (XᵀX + lambda I)⁻¹ Xᵀ y
intercept = mean(training delays) − mean(training features)ᵀ w
```

All 23,040 rows have equal weight, representing 5,760 event slots at four placements k=0,64,128,192. No per-recording centering, scaling, clipping, reorientation, bias correction or alignment to test targets. Apply the same fitted affine map to each S99 vector at k=0 and k=3 (30 ms displacement), separately. Only eligibility may look across placements. Freeze fits and anonymous predictions before parsing S99 truth. File hashes may be verified beforehand.

## Endpoints and controls

At each placement report per rendering index and pooled over the two, for each arm, all signal laws together and each law separately. These are descriptive counts on paired data. The central band is |y|≤125 µs. Flag |prediction|≤125 µs. Define positive sign as value ≥0.

* Record central prevalence, flag count, intersection, correctly signed intersection, ordinary and correctly signed precision and recall, sign accuracy within the true band even if unflagged, and sign AUC among true central events. Report full-range signed Pearson correlation, sign accuracy, mean absolute error (MAE), median absolute error and central MAE. Report undefined ratios as missing and fail the relevant check.
* Require ≥40 true central events per rendering index pooled over laws. In each such index and placement a usable central readout needs correctly signed precision and recall ≥.50 and central sign accuracy ≥.80. For coarse transfer on I require Pearson r≥.80 and full sign accuracy ≥.80 at each placement and rendering index. Require the primary and U to pass and T and V to fail each composite for a positive claim. No replacement by J, K or any other arm.
* In each rendering index, pool laws and require ≥.80 of all events and ≥.70 of true central events to have the same predicted sign at both placements in H and U. Also report median absolute change and both-correct signed central flags. Stability by itself is insufficient.
* On I only, test two sharp nulls. For true central events, conditional on absolute delays, independent signs are fair. Separately, for |y|≤250 µs, conditional on signs and magnitudes modulo 125 µs, membership in the central band versus the adjacent shell is fair. Each null asserts that changing those assigned bits leaves detection, eligibility, matching and the frozen prediction vector unchanged. Under it the number of correct fixed guesses has a Binomial(n,.5) law even with dependence between predictions. Use one-sided upper tails for sign and flag respectively, pooling both rendering indices. Require ≥20 sign and ≥40 flag opportunities. Test each placement separately, never pooling shifted copies. Require all four H probabilities ≤.0125 and the same criterion for U. Report controls descriptively and veto a positive claim if T or V passes all four. These are diagnostics under ideal simulator randomization. Prior exposure to the banks precludes confirmatory interpretation.
* At each placement compute the mean absolute error on I for each draw, averaging both renderings. Report paired changes H versus D,J,U and V as baseline MAE minus H MAE, the median fractional reduction, wins, losses and one-sided exact sign probability excluding ties. Require ≥18/24 wins and ≥10% median fractional reduction over D at both placements for an increment claim, conditional on all preceding criteria. No claim of an advantage over raw acoustics from a codec comparison.

Retain all failures. No unit or temporal-law decision in this study. No pooling of probabilities. Require analytic fixtures and remote freeze before the one lock and score. Independently regenerate delays and clocks, check all fits by a different solver, all predictions within 10⁻⁷ µs, all tables and decisions including sign and shell tests, and reproduce the calculation from an extracted package. Stop on integrity, coverage, support, numerical, verification or budget failure. Allow 90 CPU minutes and 3 GiB extra disk.
