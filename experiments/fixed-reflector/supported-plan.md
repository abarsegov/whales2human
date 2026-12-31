# Can the one-track counterexample use only confirmed pressure peaks?

FL293 · @abarsegov with OpenAI Codex · 31 December 2026 UTC.
One ambiguity in [FL291](rates-plan.md) is now concrete. On 446
the first feasible substitution, the later peak in B for A2758737,
missed the [FL292](audio-plan.md) check. The earlier A peak in
B6804100 failed too. A putative alternative using one of these
marks has weak pressure support. Can the ambiguity survive removing
all failed times? Results and control counts above are known.

Keep the same 12 selected rows and the FL292 raw detector exactly.
Use only the observed single merged peak for the merged instrument.
On the separated side allow a choice of the first or second
observed peak. Require FL292 recovery at each end, using the
original four-millisecond gate. First use ordinary hits. Then
require no rival within 3 dB. If a trigger lacks support at either
end leave that entire file unscored for the corresponding test.
Also check the original two pairs separately as defined in FL292.
Never fill in missing data or split the merged peak.

For each panel take the earliest surviving peak per station, then
the peak with the largest 12-frame summed energy per station (ties
earlier), both without looking at inter-launch intervals. Finally
enumerate all supported first/second assignments on the separated
side. At 20 m/s use the same joint bounded ratio screen and
whole-file numerical relaxation as FL291 at 4 ms. Show which of
the two fixed choices survive and how many assignments survive
both checks. Give the first feasible pattern with the fewest
second choices and lexicographic order in native A time, zero for
first. If a later peak was necessary because of a miss, count
that choice too. Report the exact time differences and the lower
bound for the selected illustration. Check numerical results
against the rational rejection in every case.

Call a file fragile to peak choice among verified marks only
if both receivers are covered at every trigger and some permitted
assignment passes the relaxation. Distinguish any fixed-rule
success from an assignment chosen in hindsight. A fit is a
necessary timing check. A late mark used instead of a real first
arrival requires an additional physical explanation. This question
does not test propagation geometry, a source label or any behavior.
