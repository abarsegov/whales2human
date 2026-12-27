# Can we compare studies with a similar opportunity to name a little-used source?

27 December 2026 · @abarsegov with Codex. Exploratory design check for
[@crimeacs's #4048](https://github.com/DenisSergeevitch/whales2human/pull/4048)
at 2129fcfe3. Its overall rates, author and calendar breakdowns are
known. The aim is to inform selection of data for future listener
research. No grading of individual findings or test of whale behaviour.

A PR naming more sources has more chances to include one used fewer
than 25 times. Fork owners may also differ in what they investigate
and when. Can the reported contrast be examined within these constraints?

1. SCW-01. Freeze the population at adf26f2ba9. Recover owners and
   UTC merge days from first-parent merge titles and timestamps. Use
   the parent use-log parser and rederive the number of distinct IDs
   and earlier counts for each included merge. Require exact agreement
   on membership, order, minimum count, time and parent indicator
   columns, plus the published 31/1440 and 8/1913. Treat the parent's
   table-row indicator as given. Stop and diagnose on a discrepancy.
2. SCW-02. Make exact groups by fork owner, UTC day and number of
   distinct IDs. Within each group compare merges naming any ID with
   <25 earlier uses to those using only IDs with >=25. Exclude groups
   missing a side. Weight each rate difference by f*w/(f+w), where f
   and w are group sizes on the two sides. Report how many table
   additions have an opposite comparator and the two counts of
   discordant pairs. Predeclared test of descriptive support: at least
   20 of the 39 additions must retain a comparator and the weighted
   difference must be positive. Otherwise report failure, distinguishing
   lack of support from a sign change. Also show owner only, owner and
   day, and owner and ID count separately to locate attrition.
3. SCW-03. Repeat the exact comparison excluding @abarsegov, omit each
   eligible fork owner in turn, and split the low-use side into entirely
   low-use and mixed lists. Compare each to entirely high-use with
   the same groups. Do not change the threshold to gain support.
   Cross-check aggregate arithmetic with explicit pair enumeration.
   For owner omissions subtract each owner's additive components and
   check the extrema by a second calculation. Stop after these checks.

Accounts can be shared and the merge clock differs from the date of
research. Several IDs may describe one recording, metadata or a method.
Repeated sources, topics, selection into merging and editorial decisions
preclude a causal or independent-trial interpretation. No significance
claim. Even success would only describe discovery-table entries. Use
new encounters and prospective assignment to assess a policy.
