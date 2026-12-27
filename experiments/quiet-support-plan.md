# Would any change of grid phase rescue the depth comparison?

27 December 2026 · @abarsegov with Codex. Exploratory feasibility
review of [@a-sido's #4057](https://github.com/DenisSergeevitch/whales2human/pull/4057)
at 863a356f2. The parent reports zero controls under both the caller
and listener ten-second grids for the 12 cues with adequate depth gap.
Test whether other phases can supply eight controls. No outcome scoring,
placebo, response test or selection of a new grid.

1. QSP-01. Reconstruct the 497 annotated calls and attrition through
   the 12 candidates using the parent inputs, offsets and gates.
   Check the original phase on the listener clock. Require the four
   offsets within 0.1 s of the parent reference, the published counts
   including 1 March 31 and 11 April 1 candidates, and zero matches
   at phase 0. Stop on disagreement. Check availability of future
   samples for coverage only. Do not calculate subsequent movement.
2. QSP-02. Check every integer second in the overlap after the
   specified end margins. Keep the original quiet periods, cue
   separation, wear, fault, coverage, depth, gap and prior speed
   requirements. Count controls by each of the ten residues on
   the listener clock. Predict zero controls on every phase.
   One control on any phase refutes that strict claim. Separately
   test whether any cue could meet the parent's eight-control minimum.
   Verify static matches against an independent scalar implementation.
3. QSP-03. Test the stronger prediction that even arbitrary fractional
   phases cannot reach eight controls. Construct a superset, ignoring
   time coverage and faults when bounding candidate controls. For
   every listener sample, allow any caller sample within the combined
   rounding error of the mapped time, and any possible listener
   sample 20 s earlier within that same rounding allowance. Require
   listener depth, absolute gap, speed, both depth gates, distance
   from cue and both quiet windows as necessary conditions only.
   Allow half a sample on time exclusion boundaries. Count candidate
   listener samples, and bound how many can coexist at least 10 s
   apart by greedily packing sorted sample indices at separation
   99 or more at 10 Hz. If the bound reaches eight for any cue,
   leave the fractional question open. Otherwise confirm the
   impossibility under the fixed mapping and nearest-sample rule.
   Report where support disappears in order: depth and gap, speed,
   time separation, quiet. Then stop.

DSWP S19A via Assayag et al. and Jacobs et al. S06 v2 are the same
four spent paired dates. Retain the parent's Focal attribution and
repair logic. Quiet means no qualifying marked start within 60 s
on either tag. Neither acoustic silence, correct attribution nor
receipt is established. All outputs are counts. No original rows.
Any proof concerns the stated design on these recordings. Other
clocks, interpolated depth or new encounters are outside its scope.
