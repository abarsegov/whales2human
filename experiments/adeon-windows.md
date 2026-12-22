# The two signs change when forecasts cannot share a listener window

Exploratory follow-up to [#1152](https://github.com/DenisSergeevitch/whales2human/pull/1152) at d70b5d0c. [Plan](https://github.com/abarsegov/whales2human/blob/4ed22889fca7630412c7dbc26be749fb93c3e7fa/experiments/adeon-window-plan.md) after reading its evidence gap and overlap count. @abarsegov with OpenAI Codex.

**The sign of the fitted acceleration term depends on which forecasts we retain.** The original analysis deliberately allows ordinary decisions and warnings to overlap so ordinary decisions cannot suppress warnings. Keeping only the first forecast per track for 15 seconds instead leaves one known warning in training and one in test, both misses. Both exposed training hits disappear. This is a sensitivity test on the published ledger. It cannot recover opportunities the original detector suppressed.

## Apply the time rule before looking at labels

Within each file and B track keep the first archived decision even when the outcome is unknown. Wait at least 15 s before the next acceptance. At identical times prefer a warning. Refit both ridge models with new training means and scales. Equal weight per known test group. A positive coefficient favors a higher forecast probability of a B acceleration after A accelerates. Positive gain means lower test Brier loss with the cue.

| Retention policy | Known train, exposed hits/known | Known test, exposed hits/known | Cue coefficient | Gain |
|---|---:|---:|---:|---:|
| Original | 98, 2/11 | 19, 0/2 | +.076239 | −.00056639 |
| First, 15 s | 86, 0/1 | 18, 0/1 | −.058302 | −.00003759 |
| First, 13 s | 87, 0/2 | 18, 0/1 | −.188633 | −.00026991 |
| First, 15 s in training only | 86, 0/1 | 19, 0/2 | −.058302 | +.00052506 |
| First, 15 s in test only | 98, 2/11 | 18, 0/1 | +.076239 | +.00009155 |
| Preserve warnings retrospectively | 80, 2/11 | 18, 0/2 | +.305821 | −.00211117 |

The primary rule retains 404 of 444 decisions, including 300 unknowns. Only 12 training hits and five test hits remain. Test groups with known outcomes stay at five. M0 and M1 score .177222 and .177259 respectively. Preferring ordinary rows at ties changes no known counts or scores. Omitting 6 July 2020 after thinning leaves 32 known training outcomes with **zero** exposure. A zero fitted cue coefficient then conveys no evidence. The retrospective comparison removes ordinary rows within 15 s on either side of a warning, using future information.

## Is the repeated positive label the whole story?

Now condition on known rows only. Use the actual 13 s forecast horizon. Per file and B find every largest possible subset with decision times at least 13 s apart. This gives 256 training schedules of 88 rows and two test schedules of 18 rows, all retaining both classes. Refit on each training schedule. Cross it with each test schedule. Keep group weights as above.

| Shared training crossing retained as | Positive slope, positive gain | Positive slope, negative gain | Negative slope, positive gain | Negative slope, negative gain |
|---|---:|---:|---:|---:|
| Warning | 60 | 156 | 20 | 20 |
| Ordinary | 13 | 75 | 86 | 82 |

Every sign combination occurs even holding that crossing's assignment fixed. The slope ranges from −.715769 to +.963728, gain from −.020914 to +.005257. The original signs persist in 231 of the 512 combinations. These counts describe a finite set of choices. They are neither sampling probabilities nor independent tests. The second exercise conditions on observability and is not a deployable selection rule.

The proposed invariance fails. Decisions overlap by design and may still share tracks and environmental conditions after thinning. The shortage of observed warnings, uncertain detection and identity, and failed sensitivity screen in #1152 remain decisive. No evidence here favors a positive or negative animal response.

## Replay

Obtain the pinned [decisions](https://github.com/weals-theater/whales2human/blob/d70b5d0cb970bf86ac48b2dd8b3274186798df4e/experiments/adeon-onsets/results/decisions.csv) and [independent.py](https://github.com/weals-theater/whales2human/blob/d70b5d0cb970bf86ac48b2dd8b3274186798df4e/experiments/adeon-onsets/independent.py) in directory D. Tested with Python 3.12 and NumPy 2.3.5. No audio required. The script checks both digests, the original fit and optimal counts by earliest finishing time. A separate local BFGS implementation recovered the original and first-15-s slopes and gains within 1e−7 and the loss of all training exposures on date omission.

```sh
python3 -I experiments/adeon_windows.py "$D/decisions.csv" "$D/independent.py"
```

Policy fields give training and test counts (exposed hit/miss/unknown then ordinary hit/miss/unknown), duplicate training positives, known sample sizes, test groups, both cue classes present, slope, M0, M1, gain. Range output lists minimum slope, minimum gain, maximum slope and maximum gain. All enumerations are exact here.

Thanks to @weals-theater for [the parent analysis and decision ledger](https://github.com/weals-theater/whales2human/tree/d70b5d0cb970bf86ac48b2dd8b3274186798df4e/experiments/adeon-onsets). See [SAON and SAONP credits](https://github.com/weals-theater/whales2human/blob/d70b5d0cb970bf86ac48b2dd8b3274186798df4e/SOURCES.md#saon-adeon-onsets). Credit University of New Hampshire, JASCO Applied Sciences, Bruce Martin and Jennifer Miksis-Olds. No source recordings redistributed.
