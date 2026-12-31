# How much warning is already in the pressure trace?

FL236 · 31 Dec 2026 UTC · @abarsegov with Codex. Exploratory.
I have seen the five-date results and analysis of #5415 at
7db08ccc44c1d61ae661c4c2be92d8fc552b5216, the related net-depth studies
and our own past work. These records are spent. #5415 examined the
order of gaps at coda end. Here the rival gets no pressure from the
coda itself. The question is whether the mean click rate adds to
a short, fixed inertial predictor measured before the first listed click.

## Lock

Use #5159's 38 role-zero cases in still-bouts/result.txt as in #5415.
Use the S19A and S06 pins in still-listener-coda/plan.md at upstream
78a081996c67239df27178f3bed317eab64bed8d. Use the same Track reader
with known pressure faults, repairs, deployment limits and 078c cutoff.
Exclude suspect s19a-rows lines, invalid durations or invalid first
nClicks-1 gaps, no reselection. Verify still history, full coverage,
published trend and change within 1e-6 m. Verify counts and headline
H and HR concordance from #5415 before accepting any extension.

Time since tag start, binary64. Let a = TsTo, t = a + Duration,
i = floor(10t). Wait from t for the first of 10 consecutive pressure
samples all >= 2 m deeper or all >= 2 m shallower than z[i], looking
at samples i+1 through i+300. Code unresolved as 301. Among pairs
with equal tag and click count discard ties in wait. Larger scores
predict earlier exit. Correct=1, wrong=0, tied score=0.5. Average
pairs in tag, tags in date (year and day), then dates. Equal weights
at each step. No cross-animal independence assumed.

Let j = ceil(10a)-1 and require complete valid 30 s through j.
Use only z[j-300:j+1] for these three features.

* V = absolute change over the final 5 s. A coarse cue for motion
  underway, with no fitted scale.
* E = absolute change over the first 5 s as a stale cue.
* P = total vertical travel at 1 s steps over those 30 s.

At t obtain R=(nClicks-1)/Duration. H = total vertical travel over
30 s through t on the #5415 grid floor(10*(t-k)), k=30,...,0.
Report E, V, P, H, R, VR, PR, HR and the published H*R*first/last gap.
No fitting or choice among scores. Record exclusions, changed orders
and wins/losses, date contributions and leave-one-date-out ranges.

## Decision

Primary VR minus V. Require >=0.05 absolute gain on >=12 informative
pairs over >=4 dates, positive after each date omission, also positive
on clear=1 and separately still_at_start=1 and using PR vs P. Otherwise
no robust incremental result for this rule. To credit recent motion
itself require V-E >=0.05 and positive on every date omission. Report
HR minus V as an operational benchmark only, since both clock and
inputs change. Check run-length detector against interval minima and
maxima, include returns and boundary ties, audit pre-onset indexing.
No inferential p-values. Stop if inputs or parent checks disagree,
repair and document before interpreting.

These are retrospective ranks conditional on a selected end, including
future duration and click count for matching and future coverage. The
onset and other-whale label can be wrong. Pressure preprocessing may
smooth across timestamps. An earlier index is a chronology check on
distributed samples, no claim of real-time detection, independent
test, direct reception or causation. Unknown synchronization, recycled
comparisons and repeat animals limit behavioral interpretation.
