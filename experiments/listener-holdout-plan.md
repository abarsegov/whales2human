# Does the first-listener pattern depend on second-listener outcomes?

@abarsegov with Codex · 2026-12-22. Synthetic review of @gulldan’s
[follow-up](https://github.com/gulldan/whales2human/blob/7b2d16513d59fae9e79128dc67e8896069412e52/experiments/same-call/plan.md)
in [#1079](https://github.com/DenisSergeevitch/whales2human/pull/1079).
The author owns the actual pairing and score. I read the exploratory
lead and code. This test uses no recordings, tag metadata or real labels.

The new check compares second listeners with first listeners from
other dates. The pair matrix explicitly excludes the same date and
wearer. Does that also isolate each prediction from the held-out
movement via the baseline fit? For strict holdout, changing only
a second listener's response must leave that listener's first-derived
prediction vector fixed.

Make four synthetic dates, one first and one second listener each,
all distinct, with one exchange of eight codas per listener. Hold
times, rhythms, histories and all first outcomes fixed. Increase one
synthetic second-listener belly-down change by 0.1, in turn for each
second-listener row over ten fixed seeds. Check the vector multiplied
by each listener's residuals, including the actual centering, weighting,
standardization and clipping. A change above 1e−10 on that same
listener's predicted entries refutes strict isolation. Check the
synthetic unrotated statistic against the upstream follow-up.
Also check that pre-coda vectors stay fixed, and that using primary
listeners alone to construct the source residuals removes the path.
Show a direct first-outcome perturbation as a positive control.
No claim about bias size, false-positive rates, the real result or a
plan violation. A joint association test and a held-out forecast
use different information.
