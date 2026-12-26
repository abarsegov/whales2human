# CL frozen design (Codex)

This is a preregistered exploratory test, not independent confirmation. The existing S19A reader validates its exact SHA-256 and fixed row rules. Use all 82 series with both local bits. Keep March 31/April 1 together and pool all four recurring-wearer blocks into one outer unit (10 units total). Unknown animals need not be independent. Series are recorded-series proxies, not verified conversations. No behaviour is read by this script beyond what the supplied reader already parses for grouping; only millisecond time and anonymous bit enter features. No acoustic waveform or voice identity is available, so “acoustic” here means click-timing organization.

## Fixed representation and distances

Subtract the first timestamp, divide by last-minus-first (floor one millisecond); no event is discarded. For each of 6, 12 and 24 equal bins, compute sqrt(total count / series count * bin count), and absolute channel-count difference / (bin count total + 2). Zero bins become zero. This representation is invariant to local role swapping; it deliberately loses the sign of channel dominance. Euclidean distance is root mean squared difference of concatenated level features, each level divided by sqrt(number of bins). DTW uses only the 24-bin two-coordinate trajectory, squared coordinate-mean local cost, standard three-step recurrence, radius 4, and sqrt(total cost / 24). There is no fitted scaling, smoothing choice, raw duration or event count feature.

## Six choices, nested selection, no labels

Choices in tie order: Euclidean k=2,3,4, then DTW k=2,3,4. Weighted deterministic k-medoids starts at minimum weighted total distance, then farthest-point initialization; ties choose earliest training index. Each training unit has equal total weight. Assignment ties choose first medoid. Updates choose minimum within-cluster weighted distance; stop at unchanged medoids or 30 updates. Too few points or any empty cluster invalidates a fit; invalid fits receive transfer -1. Never repair clusters using held data.

For each outer unit, choose among all six choices by mean transfer over whole-unit inner holdouts. Each inner silhouette compares the held series' mean distance to training members of its nearest-medoid cluster with the smallest mean distance to another training cluster. Within each reference cluster, average first within training unit, then across represented units. Average held series within each held unit, then average units equally. Distances are independent pair functions, so computing the full matrix does not learn held information. No fit or hyperparameter selection accesses outer rows or columns. All six choices are rerun for every synthetic copy.

Stability deletes each additional training unit, repeats the complete inner choice, refits, and compares pair co-membership on the unseen outer series. Average pair agreement within each deletion, then unit; singleton units have no pair estimate and are excluded from this stability average. Report comparable/possible pairs. Require every eligible pair comparison and at least two nonsingleton held units; unavailable comparisons fail the gate. Labels across folds are never aligned or interpreted as one final taxonomy.

## Locked gates and cues

Primary statistic: equal-unit outer transfer. Require >=0.15, pair agreement >=0.80, all fitted clusters supported by at least two training units and two members, and at least 80% of nonsingleton outer units assigned to at least two clusters (at least two eligible units). Report per-fold training counts, unit support, held counts, and choices. Require positive mean after deleting any one outer score. Rerun the entire nested analysis after removing the recurring-wearer unit from training and testing, requiring positive transfer and its stability, comparable, support, noncollapse and deletion gates.

Additional cue gate: fixed log1p(event count), log1p(duration) cues never enter clustering. For each test/cluster comparison, recompute acoustic silhouette using the closest half of that cluster in cue distance (ceil half, minimum two or all available). Cue distance uses training-only coordinate standard deviations, floor 1e-6. Require this equal-unit matched silhouette >= max(0.15, 75% of primary). Also measure silhouette of the acoustic assignments using only cue distances and the same equal-unit reference averaging; primary must exceed that cue silhouette by >=0.05. This is a conservative diagnostic, not proof of freedom from all possible duration/count effects. These cue gates are applied to primary runs; recurring omission additionally reports them but requires only positive transfer and the robustness gates listed above.

## Synthetic controls

Negative seeds 401–419; positive 501–510. Each copy preserves per-series exact channel counts, series ordering and fold membership; timestamp scale follows source span, but sampled endpoint span need not match exactly. Conditional on a shared piecewise linear activity intensity (nine lognormal knots, log-SD 0.45), both channels are sampled independently on a 4096-point normalized grid. Counts are conditioned on, not resampled.

Positive generator independently chooses one of two hidden organizations per series: a narrow early activity peak, or two separated peaks. Peaks have SD .055, centres .25 or .20/.80, floor .04; multiply by the same variable shared activity. In the two-peak organization 85% of second-channel events are copied from a random first-channel event with lag .008 plus SD .001 jitter, clipped to [0,1]. Labels are never returned to fitting. Convert to integer milliseconds and retain ties. The positive controls assess this specific observable timing family, not all possible structures or actual biological meanings.

Run complete nested selection, stability reselection, cue diagnostics and recurring omission on each control. Require >=8/10 positive primary values and their median to beat the largest negative primary. Real primary must beat that maximum as well as all other gates. Report plus-one tail rank (1 + number negative >= observed)/20, and min(1, 3*rank) only as calibration diagnostics. Nineteen nulls cannot establish family-wise significance across EV/CL/MI. Failures mean no supported groups under this test, not proof that groups do not exist. Never open behaviour automatically, even after a passing gate. Any further interpretation requires a locked grouping and separate authorization/protocol.

## Execution, retention, reproducibility

Python 3.12 and NumPy only. Sibling pulse_source.py is imported only for real input and control shape loading. Script adds its own directory to sys.path to support Python -I. Freeze this file before any controls. Outputs retain all fold diagnostics, seeds and script SHA-256 in cl-SEED.json and cl-real.json. Refuse overwriting existing results. Real mode requires all 29 control files with the identical script hash. On interrupted controls, retain completed files and restart into a new directory; no score-based changes are allowed.

Commands after placing the two files under experiments/:

    python -I experiments/cl_blind.py check
    python -I experiments/cl_blind.py controls CSV OUTDIR
    python -I experiments/cl_blind.py real CSV OUTDIR

Check uses a small, deliberately degenerate artificial fixture: role swap, distance symmetry/diagonal, held matrix mutation, full outer-choice isolation under held stream replacement, finite JSON-safe output and synthetic shape. It does not calibrate thresholds or exercise real inputs. Only that check has been executed by the implementer. Runtime depends on CPU; DTW is vectorized across series pairs and fit/selection caches are confined to a single analysis. The complete 29-control run was not benchmarked before freeze; the intended budget is minutes, with no runtime-based candidate/seed truncation. Keep all diagnostics if a resource limit prevents completion.
