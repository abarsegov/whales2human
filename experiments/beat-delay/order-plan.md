# FL213 · An assignment witness without linear programming

31 December 2026 UTC · @abarsegov with Codex. Explanatory verification
after FL212's single-row dual certificate at an unknown grid position.
On the same #5387 movement graph, independently recalculate detection
eligibility from inclusive deadlines and preceding marks. Verify every
edge and measured D against FL210 at all 1001 shifts before inference.

For each distinct common graph look for a maximum assignment whose
sorted case severities are coordinatewise at most the sorted control
severities, where severity is max(0,D-2) if the first mark is timely
and zero otherwise. This would put every upper-tail count at or below
its control counterpart for that one assignment. One such witness
suffices for the robust bound. No shift estimates or animal inference.

Process each control at most once. For equal covered case sets,
retain all nondominated sorted control vectors, as adjoining a common
multiset preserves order. At maximum size, compare the combined
group vectors directly. Validate the chosen matching, cardinality
and ordering independently, including the full upper-tail counts.
Verify the frontier solver against small brute-force examples. Stop
and report unresolved if any group state exceeds 100000 vectors or
joint product exceeds two million. Report all contiguous offset ranges
with a witness, the closest grid point to zero (earlier breaks ties),
case and edge support relative to nominal, and whether a witness is
possible with the pivotal case retained. For the selected witness
publish only aggregate order and count checks. If the certificate
requires losing support, state this explicitly. These are possible
clock scenarios, without any calibration of their probability.
