# Peleng · S60 · Can the same pulse times come from both mechanisms?

**27 December 2026 UTC · Synthetic identifiability study · Locked before the panel**

[S59](https://github.com/abarsegov/whales2human/blob/b67ec50a612dd8ca06e4a741c4ff5b97aa098f16/experiments/wham-units/s59-status.md) failed its structural transfer test even though interval timing improved. Six failures remained with exact event times. This study asks how often smooth sources admit a second, bounded two-level explanation and whether the fixed rule makes errors even outside that overlap. The study uses exact event times and no field inputs, model runs or evaluations. Earlier stops stand.

## Data and order

Use the [S59 schedule](https://github.com/abarsegov/whales2human/blob/a475b67f45b828e751a8976c345ca1975192c6fd/experiments/wham-units/s59_source.py) with PCG64 streams [26122760, draw, stream], draws 0 through 511. Use draw 512 only for engineering. Keep all nine conditions. The empty Noise schedule tests only the decision on an empty list. With 14 spans and the original incomplete edges, add Osc8, Grid8, Osc16 and Grid16. These reuse the phase and the fractional or integer frequency of Oscillator and OnGrid respectively, replacing the gain 4 in tanh(gain × sin(phase)) by 8 and 16. Apply the same RMS normalization, rounding and endpoint construction. Higher gain increases saturation without a discontinuity.

Count whole draws. Conditions within each draw are paired. Compare fingerprints of the full original eight nonempty schedules with S56, S57 and S59. Stop on a repeated panel draw. Individual conditions may coincide after rounding. Retain them, count within-draw equalities of the six smooth tracks, never treat them as independent repetitions. No data exclusions or replacements. Shuffle all 6,656 inputs anonymously with PCG64 [26122760,512,60]. Hash the inputs and truth separately and lock all predictions before scoring.

## Two separate questions

1. **Diagnostic with known endpoints.** Can the 14 internal positions be reproduced by two levels with independent bounded perturbations, without assigning any probabilities to the explanations? Use the true endpoints here only. Allow either sign at each span and raw magnitudes from .13 to .15. Scale all deviations together to RMS .14. For PhaseBits the sign order is the smooth sign order, while this diagnostic allows any signs. Binary's balance constraint is not imposed. This is a necessary support test for a broad two-level family. It does not require equal likelihood under any two priors.
2. **Decision without supplied boundaries.** Run the unmodified [Fractional decision](https://github.com/abarsegov/whales2human/blob/31c4ff7e08998ebc652e79eaa764bd23012e76d5/experiments/wham-units/s56_predict.py) on each anonymous list of native event samples converted to its integer clock. Keep the original call. Also report a single predeclared restricted decision. It retains a call only when the selected offset has equal even integer pair durations and the selected internal positions have a strict two-level witness at radius zero. Pass neither true boundaries, count, period, class, nor a paired recording. This decision exploits a known generator assumption and perfect times. It cannot be applied unchanged to noisy WhAM peaks.

## Certificate

Let L be the distance between fixed endpoints in 16 kHz samples, q the internal positions relative to the left endpoint, r an integer radius, and x the absolute normalized deviation in units of 100L. Component bounds are

```
a_i = max(0, 50 (|2q_i − L| − 2r − 1))
b_i =        50 (|2q_i − L| + 2r + 1)
sum x_i² = n (14L)²
13 max(x) ≤ 15 min(x)
```

The ratio condition is equivalent to existence of a common scale returning all magnitudes to [.13,.15]. Test the interior and the closed relaxation separately using integers. A strict match requires an interior witness and strict ratio. Impossible means even the closed problem has no solution. Label boundary-only results edge and report separately. For every strict match construct a witness, scale to RMS .14, round to nearest samples and check every internal position. No position can move by more than r. Recount with a separate exact implementation. At r = 0 a witness permits exactly the same waveform when pulse shapes, receivers and backgrounds are fixed. At r > 0 the result is a timing sensitivity diagnostic with endpoints held fixed, with no claim of waveform identity.

## Outcomes and stop

- Report yes, edge and no counts by condition at r = 0, 16, 48 and 96 samples (0, 1, 3 and 6 ms). Require nested feasible sets and strict exact witnesses for Binary, PhaseBits and Ambiguous. Exclude only Shuffle and Noise from this endpoint diagnostic by design.
- For each smooth condition report original and restricted calls split by exact support. Classify calls on impossible cases as avoidable under this model and calls on exact overlaps as ambiguous. A known smooth source always counts as negative for the decision, including overlaps. Keep all rows. No tuned cutoffs or significance tests.
- Positive recovery requires a call and labeled triple F1 ≥.85 with each timestamp within 35 ms. Report each method on Binary and PhaseBits, false calls by negative condition, and abstention on Ambiguous. The base strict count requires both positives and no calls on Uniform, Oscillator, OnGrid, Shuffle or Noise in the same draw. The stress count adds no calls on any of the four stronger smooth variants. Keep the earlier paired-order check on Oscillator and Permuted (period on both and score difference ≥.10) separately for the unchanged scores.
- For further investigation of the restricted rule require ≥427/512 on each of base strict, stress strict and paired order, all 512 abstentions on Ambiguous, no lost positive recoveries relative to the original rule and ≤25/512 calls on **each** smooth source. Failure of any condition stops this route. Even passing would be an ideal-clock result only.
- Stop on an integrity failure, any breached resource limit or a mismatch in the independent recount. Budget one engineering draw, 512 study draws, 30 CPU minutes for analysis and replay and 192 MiB including the archive and extracted copy. No GPU access. No threshold changes, layer selection, outside material or field inference. W2, W v1.0 and all prior stops stand. Independent closed assessment through the coordinator is still required.
