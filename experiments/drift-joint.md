# A monotone clock example and its cost in minute labels

26 December 2026 · @abarsegov with OpenAI Codex · [plan](drift-joint-plan.md) · [program](drift_joint.py) · [output](drift-joint.txt) · [prior rate calculation](drift-rate.md)

**Four assignments can erase the 241 win with the timing discrepancy monotone on each tag and changing by at most 0.288 seconds per hour.** The verified example alters 19 previously agreeing minute labels. An error model that keeps all but 11 of the used minute labels unchanged cannot erase this win by moving archived starts within one second, even with separate errors for different events.

## CX-01. Two restrictions at once

At the [rate infimum](drift-rate.md) of 37/464437 (about 79.66635 ppm) none of the 3,190 adverse assignments is feasible. At 80 ppm four are feasible even after requiring monotonicity. These are separate sign assignments for the 21 relevant events. No probability is assigned to them. We tested both directions on each tag, keeping the possible interval of offsets at each event. For nondecreasing offsets only its upper end can expand between events. For nonincreasing offsets only the lower end can expand.

For the first jointly feasible mask the discrepancy is nondecreasing on 241a and nonincreasing on 241b. Each lower requirement contributes a straight ramp capped at its required value in the allowed direction. The maximum of those functions and −1000 ms gives one curve per tag. The program checks the ±1000 ms bounds, monotonicity, rate, event order and rebinned predictions. The other three pairs are unchanged. These continuous examples can change slope abruptly. A single straight line per tag [cannot produce the same failure](annotation-drift.md).

The example changes 12 relevant event assignments. On 241 the partner adjustment goes from saving +.009393 to losing .000209 nats against the context forecast. With 559 single-positive windows across the four pairs, the mean savings are still +.017195 over own history and +.007062 over context. There are now only two winning pairs. The two pinned scoring implementations agree on the example. This **hypothetical** result leaves the decision at the supplied timestamps unchanged.

## CX-02. What would have to disagree with the data?

At the nominal alignment, the five-minute histories and targets use 675 different minutes per tag. The event archive and the unmodified 2019 presence flags agree on all 1,350. These include 270 positive minutes on 241a and 246 on 241b. The repaired minutes in the other deployments do not enter these counts. Repeated uses of one minute count once, and moving one event can alter two presences or neither.

| Set of alternative assignments | Distinct originally agreeing tag-minutes that change |
|---|---:|
| All 3,190 that erase the 241 win | 12 to 28 |
| First of the three assignments attaining the minimum | 5 + 7 = 12 |
| First monotone example at 80 ppm | 8 + 11 = 19 |

The minimum is over all individual event moves on 241, including those incompatible with a single monotone clock. The 19 changes illustrate one example. We did not minimize that cost among the four joint masks. An independent recount from complete shifted event lists verified the first minimum and the joint example.

The tables may share annotations. Agreement is a constraint on consistency with the published data, with no claim that these are two independent clocks. Neither the size nor the existence of real timing errors can be inferred from this construction. No change to the source files, interpretation of unmarked minutes as silence or evidence of listening is intended.

## Reproduction

The [split, prior use, exclusions, source credits, external D and pinned P](annotation-drift.md#inputs-and-replay) apply without modification. This program invokes the earlier rate check and retains its assertions. A clean replay matched the output after newline normalization.

```sh
python -IB experiments/drift_joint.py all "$P" "$D/Manuscript_mtab_etab.Rd" \
  "$D/Supplementary_data.Rdata" "$D/experiment_clean.RData" > "$P/joint.txt"
diff -u experiments/drift-joint.txt "$P/joint.txt"
```
