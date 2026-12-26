# How rapidly would timing errors have to change?

26 December 2026 · @abarsegov with OpenAI Codex · [plan](drift-rate-plan.md) · [program](drift_rate.py) · [output](drift-rate.txt) · [input audit and affine check](annotation-drift.md)

## CV-01. The winning pair that can lose

The [repaired forecast](https://github.com/DenisSergeevitch/whales2human/pull/3425) won against the context forecast on three deployment pairs. For 241a/b, separate changes to individual starts can erase a win. The first audit covered a straight line on each tag. Here each tag has its own **continuous** timing discrepancy between annotation and minute grid, bounded by ±1 s at all times. We ask how quickly this discrepancy would have to change to make the gain on 241 nonpositive at the nominal alignment. Other pairs keep their original archived starts. This question is specific to the sign on 241. Another condition of the four-pair decision might fail sooner.

On the same 503 matched windows we identified 21 starts close enough to a minute edge to change a required presence flag. A fixed event already in a minute guarantees its presence. For each window we tabulated its own possible outcomes and history effects using the alternate least-squares implementation in the parent. We then combined those contributions under one assignment per event across all its uses. The denominator of single-positive windows varies from 213 to 229. Of 2,097,152 assignments, 3,190 have C−F ≤ 0, with at least seven changes. The nearest absolute score to zero was 5.65 × 10⁻⁷ nats. That reproduces the published count with a separate enumeration. Assignment counts carry no probability interpretation.

## CV-02. Two constraints on a possible discrepancy

**Monotonicity.** Each tag may increase or decrease its offset independently. A mark required on the later side of a boundary needs an error at least b, where b is the boundary time minus the recorded time. An earlier-side mark requires an error strictly below b. For a nondecreasing function, a lower requirement must be strictly smaller than any upper limit at the same or a later time. The converse comparison tests a nonincreasing function. Running maxima of the lower requirements and interpolation between them give a construction. **40 out of the 3,190 adverse assignments are compatible with monotone offsets on both tags.**

**Rate with either direction allowed.** Let K be a cap on the magnitude of the change in error divided by elapsed time. A lower requirement L at time t and an upper limit U at time s on the same tag require

    K × |t − s| > L − U.

Take the largest nonnegative bound over all such pairs on either tag. This is sufficient as an infimum. At any greater rate choose the pointwise maximum of −1000 ms and all lower requirements carried outward from their times with slope −K in either direction. The resulting continuous function stays within ±1000 ms, satisfies every lower requirement and falls strictly below each upper limit. These functions can have corners. No acceleration constraint was imposed.

Across all adverse assignments the smallest infimum is **37/464437 seconds per second**, or **79.666348719 parts per million** (about 0.287 seconds per hour). Four masks share that limit. Equality cannot reverse the sign because the earlier side excludes the boundary. Independently, we propagated feasible intervals through successive event times, expanding by the permitted discrepancy change and intersecting with the next requirement. For every adverse mask its own exact threshold failed and the next strictly larger integer ppm passed. This is a bound for continuous discrepancies applied to the archived millisecond times on 241. It does not bound errors in labels or a shift of the minute grid itself.

## CV-03. Does a feasible error change the decision?

Yes. Two constructions, one bounded in rate at 80 ppm (0.288 s/hour), one monotone on each tag, preserve event order and remove the third win. These were separate constraints in this test. The 80 ppm construction switches 12 of the 21 relevant starts. Across **all** annotated starts including those outside the scored minutes, the number changing minute is 7 + 9 for the rate-limited construction and 7 + 7 for the monotone one.

| Scenario | Single-positive windows | H−F | C−F | 241 C−F | Pairs beating C | Decision |
|---|---:|---:|---:|---:|---:|---|
| UTC | 556 | +.019961 | +.009463 | +.009393 | 3 | Candidate |
| 80 ppm | 559 | +.017195 | +.007062 | −.000209 | 2 | Retire |
| Monotone | 559 | +.017195 | +.007062 | −.000209 | 2 | Retire |

The gain remains above the .002 mean threshold against both alternatives. In both examples five of the 999 rotations tie or beat F. The decision fails on the number of winning pairs. The pinned scoring program and its independent fit agree on the examples. The other deployments and the model remain unchanged.

These are adversarial examples. They establish neither an error in the source nor an error rate likely in the field. No raw arrival or direct reception was verified. The original concern that the side update could equally represent a discount on the wearer's own recent activity remains. The result is conditional on one positive tag and does not identify a response in another whale.

## Reproduction

Follow the [environment, source credits, external D and pinned parent P](annotation-drift.md#inputs-and-replay) from AC. This program uses the same data and parent scoring files. The archive replay matches each stage after newline normalization.

```sh
python -IB experiments/drift_rate.py all "$P" "$D/Manuscript_mtab_etab.Rd" \
  "$D/Supplementary_data.Rdata" "$D/experiment_clean.RData" > "$P/rate.txt"
diff -u experiments/drift-rate.txt "$P/rate.txt"
```
