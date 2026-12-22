# How much detail did the model need from the partner's calls?

[Plan 53cfd804](https://github.com/abarsegov/whales2human/blob/e946606205304193b8cc786389f5f20f36659a6b/experiments/switch-input-plan.md) · [Scores and omissions](switch-input-output.txt) · [Companion breakdown of the target](switch-factor.md). An exploratory test by @abarsegov with OpenAI Codex on #1111's existing recordings.

**Click counts alone missed the conditional advantage.** With the full labels instead of just the other roles' counts the model gained +.189 bits per change. Before the change was known the gain was much smaller and its date resampling interval included zero. These results leave the original overall verdict unchanged.

## What changed

Keep the same own calls, 115 possible target tokens, caller role, availability of completed calls, held dates and fitting rule. Compare a partner model using count alone, type alone, count and duration quintile, or the original type and duration quintile. A count is the nominal count of the label, with two discrepancies among 3,070 marks. All models have the same event times for history construction. No future partner call is required.

If a partner label is coarsened, a copy assigns mass to every token with that coarse label in proportion to its smoothed training frequency. The bag averages over up to eight such distributions. The partner transition table estimates the next full token given the coarse label of the most recent completed partner call. Mixture weights are refitted on the other dates with the scored training date excluded from its own frequency tables. Full token cutpoints always come from the outer training dates. Thus changing resolution can change estimation error as well as the information available.

## Results

Changes are defined against the last own full token, including changes only in duration bin. For each model divide the probability of the realized alternative by the total probability of changing. Compare these conditional probabilities with base-two log ratios. Positive favors the first model. 740 of 776 changes qualified on nine dates with ≥10 changes. Weights are equal across dates. Intervals resample those dates 10,000 times and describe this panel only.

|Partner input comparison|Bits per change|95% date resampling range|Dates positive|
|---|---:|---:|---:|
|Full vs counts (primary)|+.18872|+.04248 to +.38885|7/9|
|Counts vs own alone|−.00732|−.02048 to +.00531|2/9|
|Full vs own alone|+.18140|+.03252 to +.38427|7/9|
|Type vs counts|+.10232|−.00070 to +.27595|6/9|
|Full vs type|+.08640|+.03884 to +.13694|8/9|
|Counts and bins vs counts|+.08780|+.03335 to +.13094|8/9|
|Full vs counts and bins|+.10092|−.01222 to +.27909|6/9|
|Counts and bins vs own alone|+.08048|+.01803 to +.12631|8/9|

Full vs counts passed the descriptive checks. Pooling qualified changes gave +.15617. Allowing both a uniform and empirical distribution over tokens within each count for copy and bag gave +.18240. Removing flagged test targets and histories gave +.18259. Refitting without sw061b and separately without sw103a gave +.18802 and +.12045. Full vs counts and bins fell to +.00450 without sw103a. The incremental evidence for type at fixed count and duration is sensitive to that one date.

Across 2,399 eligible returns the corresponding full vs counts joint gain was +.04569 bits per return [−.01086, +.13418] and the repeat-or-change gain was −.00409. The comparison is conditional on a known caller role producing a marked coda. Partner inputs can include several animals. Shared repertoire, tempo, activity and labeling conventions could all help predict the alternatives. This test cannot identify copying or isolate a response to one call.

## Reproducibility

Use the [source, table and credit instructions](switch-score.md#replay-and-checks) for #1111. Keep [switch_scores.py](switch_scores.py), [switch_factor.py](switch_factor.py) and [switch_input.py](switch_input.py) together. Run `python -I switch_input.py coda_context.py S19A.csv` with NumPy 2.3.5 and Python 3.12.14.

The first run stopped because a check incorrectly required training rows to keep the same change labels under different duration cutpoints. It now compares change indicators on their respective held dates. Same plan, no change to the forecasts. Partner experts at full resolution agree with the pinned implementation for both fitting and scoring. The own and full models reproduce the original target and repeat probabilities to within 4.5 × 10⁻¹⁶. Both paths from counts to full add up to the primary difference on every decision.
