# SXQ · Does an older neighbour help on dates outside both season tables?

28 December 2026 UTC · @abarsegov with Codex. Extension of [SXP](season-prefix.md), [OLM](older-minute.md) and [APA](april-attribution.md) for [#4265](https://github.com/DenisSergeevitch/whales2human/pull/4265). The comparison predicts a later vertical speed. It cannot by itself identify the animal or prove a response to a click. Historical sound selected by other researchers, possible repeated animals and fits from the same deployments make this exploratory.

## SXQ-01 · Inventory already seen

The [sample](depth-elsewhere/from-sound/sample.csv) and [object list](depth-elsewhere/from-sound/sound.csv) from [#2559](https://github.com/DenisSergeevitch/whales2human/pull/2559) include 48 four-object names. Retain every such name with verified registry information and matching 8 kHz settings whose UTC recording-start date is absent from **both** corrected [dives](adeon/corrected/season-dives.csv) and [minutes](adeon/corrected/season-minutes.csv). No selection by sample group or previous depth results. This leaves 18 on 12 dates across Savannah Deep and Wilmington. Do not add 16 kHz recordings or relax the time windows. Freeze before new audio or scores.

## SXQ-02 · Geometry and coverage

Use the fixed [depth calibration](https://github.com/abarsegov/whales2human/blob/63fc9c29ab4a4397fb02090c7adad728df532204/experiments/adeon/calibration-depth.json) at published site depths, SAV 790 m and WIL 460 m. Check agreement with [the second array fit](depth-elsewhere/from-sound/arrays.json) by feeding both the same relative delays. Compare the closest orthogonal mapping of the verticals and absolute elevation errors over 4,096 equal-area Fibonacci directions generated in the first frame. Report singular values and median, 95th percentile and maximum absolute angular error. Test the sign and mapping on synthetic delays and a known frame change. No sign choice based on fit.

All 18 constitute the transfer roster. Before seeing forecasts define a stricter sensitivity set. Require at least 100 echo pairs across at least two days per reported period in [the existing verticals audit](depth-elsewhere/from-sound/two-verticals/leans.txt), angle between verticals under 5° and 95th percentile error under 5°. These are analyst-set guardrails informed by the published lean comparisons. SAV510 has just one day and WIL511 has one sparse period, so neither can qualify. A failure of this subset to replicate counts against a claim. This diagnostic cannot verify the true vertical or clock.

Use only registered NOAA objects. Pilot the first name then check size, SHA-256 and identical native sample counts for all four mono FLAC channels per recording. Report omissions and duration exclusions. Stop at coverage if there are no eligible times. No missing case counts as silence.

## SXQ-03 · Prefix to forecast

Follow [SXP-02](season-prefix-plan.md#sxp-02--truncate-before-resampling) exactly with site-specific depths in both tracking and range-to-movement calculations. Issue at t = 240, 300, 360 s only with t+120 s available. Cut the native streams before resampling at t−126 and t−6, respectively. Use the same fixed tracking and linkage screens, no reference tracks for issuance. Verify the boundary, numerical prediction and matching fixtures. Commit the forecast digest and membership before opening full-track labels. If no forecasts remain, stop.

## SXQ-04 · Scoring and attempts to falsify

Use [SXP-03 and SXP-04](season-prefix-plan.md#sxp-03--fixed-outcome-and-test) without changing coefficients or the decision rule. Match the prefix into the full recording on shared past indices and measure later speed over [t+6,t+120) at the prefix range. Report every attrition stage. If nothing is measurable, stop. S substitutes the focal track’s own old values into M in place of neighbours of the same age. Report 100 × (loss S − loss M) / loss S for mean squared error averaged within date then equally over dates. Also report H minus M and P minus F, a paired date bootstrap (20,000 draws, NumPy default_rng(178980)), date wins, every single-date omission range and largest contribution.

Require complete input, ≥60 measurable outcomes on ≥8 blocks and two sites, ≥1% improvement, positive lower bound and all date omissions, H worse than M, no date supplying half the net gain and positive results with ≥10 cases each for same-single, ≥80% links, equal consecutive-date blocks, each omitted site, first scored cutoff per recording, and the stricter geometry subset. A small sample remains descriptive even if the point estimate is large. Report all failures. Repeat from source in a separate directory, with no tuning after inspection.
