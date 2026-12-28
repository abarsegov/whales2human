# Does the neighbour's earlier drift add anything across a recording boundary?

NBQ-01 to 03, exploratory follow-up to [#4259](https://github.com/DenisSergeevitch/whales2human/pull/4259) and the [annual recount](pacific-current.md). Use only tracks-2024.csv.gz from [089236f0e64](https://github.com/abarsegov/whales2human/tree/089236f0e64514b6699b692179fe757c013ade78/experiments/pacific-boxes). The same-block association, whole-panel scores and seasonal sensitivity are known. Cross-block eligibility, predictive scores and identity links have not been inspected. No further recordings.

## NBQ-01. Which forecasts can be scored?

Use the 430 eligible within-block pairs from the earlier recount. A ten-minute block is indivisible because extraction screens the full track. For each focal track B present through a centre at or after second 450, choose one qualifying A by longest shared time, then smaller track index. Predict once per B at block end. Use the same overlap slopes as the annual score, standardized and clipped at 3. Let b be B's standardized drift and a the other drift times the cosine of the mean angular separation on the shared segment. All predictors and nominations must be invariant to removing all other blocks. The site's retrospective calibration and selection of tracks in the source data prevent a live forecasting claim.

Only the immediately successive block at the same recorder, starting exactly 600 s later, can supply an outcome. The earlier anchor is B's last bearing. Compare all late tracks in the earlier block to all tracks with first centre at or before 90 s in the successor, by wrapped distance to the first bearing there. Require a unique neighbour both ways within 6 degrees. Use only later centres at least 60 s after that first centre, so no overlapping 60 s analysis window with the linking observation. Require four or more such points spanning at least 120 s and nonzero slope. Target whether this later slope is positive. The target concerns the next detected track near that bearing. No verified caller identity. A missing published block may mean missing coverage or screening. No absent case counts as a negative.

Group by the original intact consecutive-date runs at each site. Report the eligibility funnel and coverage. Require 40 scored forecasts, 16 runs and two sites for a substantive result. Below that, report the remaining fixed calculations as diagnostics only, and do not tune the gates. Stop if none can be scored.

## NBQ-02. Test an explicit forecast

Without training, use p(positive) = 0.5 + score / 8. Compare scores b, 0.75 b and 0.75 b + 0.25 a. The second baseline asks whether shrinking one's own drift suffices. Use mean Brier loss per run, then equal weight to runs. Improvement is baseline loss minus combined loss. Give paired intervals from 10,000 whole-run draws with replacement, NumPy default_rng(4259). Require at least +0.010 improvement over **both** baselines and positive lower 2.5th percentiles for both. No other forecast weights or tuning. Verify slopes by pair differences and losses by a second implementation.

## NBQ-03. Try to break the finding

Omit each run and each site once without relinking. Require both gains positive after each omission. Rebuild the matching graph once at 3 degrees and require at least eight runs and both gains positive. As a sensitivity diagnostic, on the main scored rows separately replace each target by the more and less favourable of its two possible labels for each comparison. Report the full attainable gain range at this coverage and the minimum number of arbitrary label reversals that can remove a positive point gain. These are bounds, not probabilities. No significance claim from the challenges.

Only a full pass supports a predictive lead on these selected tracks. A failure cannot exclude other cue sizes, other links, common environmental drivers or different populations. Preserve null outcomes after each step. Do not reopen the design based on the results.
