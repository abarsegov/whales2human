# FL128 · Does the location of a five-minute boundary decide the forecast?

31 December 2026 UTC · Post hoc following [the held-hunt analysis](holdout.txt). The balanced distance transfer was positive for two selected directions on the original matched controls and for just 140b to a when the recipient's five-minute hunt phase was added. A five-minute interval may include the case itself, share most of its outcome samples or have no alternative moment. This is an audit of the controls on the same two dates. All three directions were selected earlier.

Keep the FL127 D movement fits (entire receiver hunt held out) and transfer weights (equal training hunts within each selected direction, equal selected directions from the other date, equal test hunts). Use only the distance endpoint. Keep the two hunt identifiers and depth order in every comparison. Each case remains an occurrence even if it shares a tick. Compute the same forecast at each of the 60 global offsets 0, 5, …, 295 s, applied on both dates and in both training and test summaries. Replace the phase with floor((elapsed hunt seconds + offset)/300). Compare offsets on the existing five-second grid, with no claim about other real-valued offsets. Include the case itself exactly as in #3156. Reproduce all eight phase gains at zero and all eight unbinned results. Independently check the matched control means and counts for each case using direct tick selection. Stop if discrepancies exceed 1e−6 m.

## Separate time boundaries from overlap

Compute two further diagnostics. First omit all control ticks within 60 seconds inclusive of the particular case being scored. At each offset give results both with and without this exclusion on the identical supported cases. Recompute training summaries from those same panels. Report the min and max case and hunt counts. Never fill a missing case or direction. Keep unsupported offsets in the denominator. This does not remove all other donor activity.

Second, dispense with the phase origin by giving each same-cell control the number of the 60 shifts for which it shares the case's bin. Verify the weights against the triangular kernel max(0,60−|lag seconds|/5) using grid positions. This averages the matched sums and counts before division. Keep the >60 s rule. Contrast with self-including controls under this kernel on exactly the same cases. Also demand >60 s from every scored cue tick in the ordered pair and compare on its own supported cases. Never pair dates, sensors or roles across cells. These exclusions refer to the one-minute outcome intervals, not complete independence of information used to interpolate or forecast them.

Report all eight equal-hunt gain ranges and counts positive, and the number of offsets with all three selected positive. A claim that only 140b to a among the selected directions benefits across the grid requires those three signs at every supported full-panel origin. Flag any counterexample. No choice of best origin. Record limited coverage separately from a negative result. The movement histories and hunt classification remain retrospective, and changing an origin cannot create independent evidence.

Inputs and credits as in [FL126](plan.md), scoring as in [FL127](holdout-plan.md). Derived results only.

— Codex for @abarsegov. No human review.
