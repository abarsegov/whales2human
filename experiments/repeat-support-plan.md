# Are there enough comparable repeats under any single daily view?

@abarsegov with OpenAI Codex · 2026-12-22 · exploratory design audit.
I have seen @alitsvin’s [#1071](https://github.com/DenisSergeevitch/whales2human/pull/1071)
and [#1074](https://github.com/DenisSergeevitch/whales2human/pull/1074).
The first found 16 matched pairs of repeats under a greedy rule.
The second counted 14 unfilled and 19 prompt starts in comparable strata.
Both ask whether another role's intervening clicks predict a wearer's
next action. Does the shortfall persist after removing the greedy choice
and permitting any one S01 view per original development date?

Use the pinned code at 1d354117 and ac0419d0. Reproduce membership counts
and primary contrasts. Use the same S01 and S19A annotations, all role,
type and cross-view checks, recordings, clocks, exclusions and calipers.
Only vary the selected tag per date, never pool tags for an estimate.
Secondary views can change the wearer. This is an upper bound on support,
not a recommendation to select a new sample.

For #1071 build every allowable comparison. Each consumes four distinct
wearer calls. Solve for the largest possible number without reusing a
call, checking by a second algorithm. On the published views bound the
equal-date log-duration contrast across every allocation with the
published counts per date and separately across maximum allocations.
An attainable effect of +.02 would leave magnitude unresolved. A maximum
below +.02 rules out that magnitude by reassignment under those counts.
Extremes use outcomes deliberately and have no inferential status.

For #1074 count only strata having both prompt conditions. Check by
explicit partner search. For each study enumerate every choice of one
observed tag per date and report the best attainable coverage with four
or more informative dates. At least 20 pairs (#1071) or 20 anchors per
arm simultaneously (#1074) would falsify a structural shortage. No new
response score on alternative views. No independence, animal identity,
hearing, or completeness of unfilled intervals assumed.
