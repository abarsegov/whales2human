# Can different minute weights rescue a late-buzz prediction?

FL282 · 31 December 2026 UTC · @abarsegov with Codex.
Exploratory follow-up to @TeaOwl's [#5434 plan](https://github.com/DenisSergeevitch/whales2human/pull/5434)
at 927fa41b214f45af9a6d13f6c3594a5ca9f5b1ab and
@weals-theater's [#553](../surface-budget-plan.md).
The earlier endpoint, timing idea, missing marks and failures are
known. No new scores seen. The requested coverage check belongs
to the authors. This separate question concerns the **largest**
gain from any recency profile with #5434's maximum leverage.
The upper limit may rule out a family. A favorable outcome chosen
with hindsight has no prospective interpretation.

## Source, clocks and issue rule

Use only the four 2019 S160W pairs from #553, 241a/b, 244a/245a,
255b/c and 259a/b on Aug 30, Sep 2, Sep 12 and Sep 16, keeping
each whole pair in a separate group including any continuation.
Use Supplementary_data.Rdata from 0a36e4c with SHA-256
aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
No additional views as independent tests. Primary BUZZ_pres with
missing marks restored as in #2964 via [#3375](../buzz-key/reference.csv)
(blob b1ab92d91f4b0b15540919bc07a9231688b00381).
Treat add_starts_per_row > 0 as presence, one-based inclusive rows,
verify 140 on 244a and 117 on 255b. Repeat on original flags and
with contaminated dives excluded from the original baseline.
For exclusion follow [plots.py](../buzz-marks/plots.py), maximal
runs outside depth_first <15 m containing at least five restored
marks on a tag lose baseline status on that tag. Require ten runs.
Do not infer true absence from a zero.

Use [surface_budget.py](../surface_budget.py) blob
ba6dcbe7c7eac03c8986f71b0c097b8669f6f3b0 with published UTC
minute starts, complete 60 s steps, finite depth and fitBool_baseline.
In each direction reset on invalid coverage and every B depth
≤10 m. Issue at the first such depth after any ≥100 m within a
valid segment. Require all readings −5 through +15 valid. Need five
complete valid B minutes before issue with finite fluken and
buzz presence. Likewise A for its five minutes ending 30 to
strictly under 90 s before issue, latest such history only, no
skipping. Score the count of depths ≤10 m on B at +1 through +15.

Hold out one group at a time. Fit ridge on the other three with
equal group then equal issue weights summing to one, training
weighted means and population SDs, drop constants, free intercept,
penalty 0.2 times sum of squared slopes. B uses count and max depth
on the preceding consecutive >10 m segment plus missing earlier
shallow boundary indicator, issue depth, issue minus −5 depth,
mean fluken and positive minutes over the last five complete minutes.
Joint adds A final minute start depth, last minus first depth and
mean fluken. Baseline for timing adds A positive minute count to
joint. Also compute B-only and training mean. Clip predictions to
[0,15] after each adjustment. Use equal mean absolute error per
pair then across pairs. Require all four groups nonempty.

## A ceiling with the answers available

For flags x oldest first subtract sum(w_i x_i) from the unclipped
baseline. Allow **every** nondecreasing w with zero sum and
w_last − w_first ≤ 1, including all zeros. Later starts should
predict fewer shallow minutes. This keeps leverage at most one
reading when a mark moves first to last. #5434 uses adjacent
increments of .25. Write the four increments as d ≥ 0 with
sum ≤ 1. The change at boundary k is d_k times the sum of flags
to its right minus their count expectation under uniform placement,
(5−k) sum(x)/5 for k=1..4.

Use the actual outcomes to maximize the reduction in equal-group
MAE over the count baseline. Enumerate all vertices from the simplex
boundaries and the per-issue breakpoints of adjusted predictions
at zero, outcome and 15, keeping ties and feasible solutions within
1e-9. On each resulting cell a minimum occurs at a vertex. Check
the winner by directly centering the five weights and summing over
bits. Cross-check the upper limit independently by a dense grid
at increments of 1/20 and a rounding error bound using the mean
sum of absolute contrast coefficients divided by 20. No fit or
row selection changes after inspecting a direction.

Show the original linear adjustment, maximum saving and maximum
saving on each individual group and scoring omission (same fits).
Report number of nonconstant histories per group and count changes
from the corrections. A strict upper bound below .05 readings
eliminates the family's chance of meeting #5434's main gate. Also
flag if even an oracle cannot beat B-only or training mean or
achieve a positive gain on 241. Otherwise the corresponding
condition remains possible in isolation. Do not infer joint
feasibility, timing specificity, reception or ecological effects.
Shared dive phase and clustered returns can suffice. This is an
exploratory limit on one fixed baseline and scale. New paired
episodes with direct timing would be needed to confirm a forecast.
