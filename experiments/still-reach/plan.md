# FL234 · Can changing the matched calls unlock a fourth date?

31 December 2026 UTC · @abarsegov with Codex. Exploratory coverage
challenge to @TeaOwl's [#5410](https://github.com/DenisSergeevitch/whales2human/pull/5410)
26638690c. I know six pairs on three dates have references and that
changing one reference can reverse the adjusted contrast. [#5300](https://github.com/DenisSergeevitch/whales2human/pull/5300)
changed call pairs without testing reference availability. Could
different calls with comparable prehistories meet the minimum of eight
complete pairs and four dates? Score support only. No new outcome
comparisons. Same spent S19A and S06 deployments, grouped by tag then
year and day of year. 119a/b are two views on one date.

## Inputs and eligibility

Use [#5159](../still-bouts/plan.md), its score.py Track and
[SHA-256 list](../still-listener-coda/plan.md) at 78a081996c67239df27178f3bed317eab64bed8d.
From the [#5300 inventory](https://github.com/khakhulin/whales2human/blob/6292f2fd9ff948cdad7669c76f2ae2fc738eb4f5/experiments/still-matches/results.txt)
only 2014 119a/b and 2015 061b,078a,085a,090a have eligible ends on
both sides. Recover 273 of 328 covered ends on these six tags, the
other 55 are other-labelled only according to the inventory. Verify
each two-sided count and the original 30 paired ends. Use all 3,933
rows to index source lines (header 1). Coda t = TsTo + Duration in
binary64 seconds, >=3 clicks and nonmissing Focal, 0 other or 1 wearer.
Use pressure only, 10 Hz, floor(fs*time), zero based. Require closed
[t−30,t+30] finite and on the animal from deployments.csv inclusive at
on, exclusive off, inside the file repaired for S06 faults and end.
Exclude padded fault spans from round(start fs)−round(fs) through
round(end fs)+round(fs). Keep t−30, t and intervening integer seconds
within 10–400 m depth with range <=2 m. Labels can reflect visibility.

For each eligible end check every integer u strictly before t−60 on
that same recorder using [#5410's primary rules](https://github.com/TeaOwl/whales2human/blob/26638690c4fce5a496a1527a83f4c1f32ef88724/experiments/still-reference/plan.md).
Require the same coverage and stillness checks as for t, with valid
coverage from 120 s before through 30 s after both t and u. Reject
any same-tag listed interval touching [u−30,u] including endpoints,
whatever the label and click count. Do not filter by later marks.
Depth at u within 20 m of t, preceding 30 s change within 1 m.
Agree on whether any sample in the preceding 120 s through issue is
shallower than 10 m. Also restrict to no intervening sample shallower
than 10 m and continuous valid pressure u through t for the same-dive
sensitivity. Permit reference reuse. Check 16/30 singles, 6/15 pairs
on three dates and 4/30 singles with zero complete pairs in that
sensitivity. A missing listed mark does not imply silence.

## Count ceilings

For each rule count supported pairs with the published calls held
fixed. Then rematch all two-sided ends before thinning. Work by tag,
pair 0 to 1 within 20 m, require every pair of selected ends at least
60 s apart. Do not restrict reuse of earlier reference seconds, costs,
or which original pairs must survive for the optimistic ceiling.
Maximize pair count independently by tag. Also cap at the original
tag pair counts (1 each 119a/b, 2 on 061b, 1 on 078a, 8 on 085a,
2 on 090a). A cap can only truncate the best schedule in this
downward-closed problem. Count distinct dates with at least one pair.
No cross-tag ordering, movement threshold tuning or biological test.

Validate coverage and reference existence independently, verify every
selected endpoint, and compare optimal sizes to time-packing bounds or
a second search. Stop on parent mismatch. Failure even at the relaxed
ceiling blocks tighter matching at this sample size. A pass would need
a separate test of whether the supported comparisons also fit the
original #5300 movement, time and depth budgets. No outcome-based
reference selection.
