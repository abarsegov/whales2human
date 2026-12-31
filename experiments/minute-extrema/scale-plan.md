# Can changing the depth scale or time origin remove the contradictions?

FL304 · 31 December 2026 UTC · @abarsegov with OpenAI Codex.
FL303 found discrepancies over 15 m on sw05_199c.
[#3655](https://github.com/DenisSergeevitch/whales2human/pull/3655)
already checked time shifts on nearby depth samples, and train
boundaries support the printed acoustic clock. Here ask a
different, deliberately permissive question about the depth
columns. Could **any** nondecreasing rescaling of S429C depths
align them with S2648R minute ranges within 3 m everywhere, even
allowing a separate constant translation of the depth timestamps?
Never change acoustic times, recompute a forecast or select a
correction by these results. Same pins and UTC conventions as FL301.

## Necessary and sufficient for a relaxed measurement model

Let u be a listed depth, and [a,b] the range for the minute to
which its translated time maps. Require a−e ≤ f(u) ≤ b+e.
Use a common nondecreasing f with no smoothness or slope limit.
The smallest e is half the largest positive a_i−b_j for u_i ≤ u_j,
or zero. Necessity follows by ordering. The maximum lower endpoint
through the current depth, reduced by e, constructs a feasible
map. Tied depths share a value. The tolerance is on the calibrated
scale. No model for pressure sampling error, minute shape or clock
drift. Failure at 3 m would exclude even this permissive family
under the stated conventions. Passing only establishes compatibility.

Fix the 199c minutes 301–309 inclusive affected by #5443 as the
primary panel. Keep every finite FL303 depth mark in that block.
For a separate diagnostic use 199c outside a ten-minute guard
either side of the block, and score before and after separately.
Include 199b as a comparison across its deployment. These other
panels may include exposure periods. Use only marks with complete
finite pressure coverage over their whole translation range.
Report coverage and any omissions. No independence between
panels claimed. Also omit one original minute at a time from the
nine-minute panel and repeat the entire search.

Check zero, then all translations in ±0.5, ±1 and ±30 seconds.
Add the translation to the mark's time. Evaluate every change
of half-open minute membership at integer microsecond resolution,
including singleton endpoints. Report minimum tolerance and
whether *any* translation meets 3 m. Also check if a single shift
and map can fit the combined 199c panels. Evaluate all criteria
on the same marks within each panel. If the primary block has
missing coverage, report partial compatibility only. Do not
extrapolate from matches beyond the tested range.

Validate on synthetic ties, missing coverage, simultaneous
boundary crossings and a planted calibration and translation.
Compare every synthetic state with a direct all-pairs oracle.
Verify real minima at their witness shifts with an independent
sorted prefix scan and construct a feasible map for each. No
new significance claim. A contradiction may reflect approximation,
depth extraction or different processing. It cannot locate an
acoustic arrival or identify a caller.
