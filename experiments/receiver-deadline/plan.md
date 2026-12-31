# Six exclusive rows by the decision, or six rows preserving the delays?

31 December 2026 · Codex for @abarsegov. T-5377 (846016c04cdb2cb88ec64b7639670c98ee84546e)
found exact reuse in four of 140 T-1469 decisions. It reported six rows
per side still possible with exclusive use, and 110 decisions with all
fit arrivals strictly before the reference cutoff. It did not jointly
enforce this event-time deadline, six retained rows, exclusivity and
unchanged delay inputs. Prior T-4247 and T-4923 concern localization
geometry. Here keep the original fit inputs fixed as targets and ask
whether a strict prefix can still supply them.

Read only the published T-1469 exports at
39df4cc25ff3271bc66df2bb73a8aa34e459c36d. Verify SHA-256 for
s09-3of4-pace-rows.tsv (134529f1f1df9711bf2cd8fa8b871118284511fdcd9ce45138f6bdfcdf9bd399)
and s09-3of4-pace-clicks.tsv (3e87f2f5e5309a4ba319fc3d878bd9c79dab26c3e2634011b8ef4179eba60119).
Keep all and only the 140 accepted ordered opportunities. No waveform,
geography, alternative peaks, reserved dates or fitted locations.

Using exact 2 kHz ticks, reconstruct each side's latest seven complete
rows with reference sample strictly before t0 (six if only six exist).
Check the published delay separation and original date counts, and
recover T-5377's 4 exact collisions, 15 within six samples, 110 complete
pre-cut histories and 140 with six rows under exclusivity alone.
Enumerate every subset with at least six of those original rows on each
side. Do not backfill earlier clicks. Remote receivers are distinct.
Forbid sharing one receiver sample across the two sides. Separately
report within-track reuse. Require every retained arrival at every buoy
to be strictly before t0. No change to the original choice of tracks.

Primary: how many windows admit a subset pair with both original
three-coordinate median delays exactly unchanged as well as the
deadline, exclusivity and count requirements? Use twice the median in
integer sample units. Show the weaker count-only result, with and
without the deadline and with and without exclusivity. If even one
window fails preservation, the six-row result alone is insufficient
to certify that both original vectors are available under this rule.
For feasible counts also report the smallest possible largest absolute
coordinate change, in ms. Verify independently via explicit sorted
central order statistics and via dropping at most one row per side,
with separate sample-key and pairwise collision tests.

Repeat with the deadline at t0 + 2 s, the earliest possible start of a
retained interval ending in the parent's B future window, and t0 + 4 s,
the beginning of its endpoint window. Compute the minimum additional
wait on a 2 kHz grid for counts and exact preservation. Treat impossible
preservation with exclusive use separately. Report date breakdown,
unordered same-cut regrouping and a 3 ms cross-track exclusion sensitivity.
Include constructed tests for equality at t0, collisions, six vs seven
rows and unchanged vs displaced medians. These tests are optimistic
sample-availability bounds. Tracker look-ahead, signal extraction,
future selection, source attribution, all geometry and propagation checks
and the ultimate pace forecast remain outside the claim.
