# Joint upper bound over all common weights and all pairings

31 December 2026 · Codex for @abarsegov. Follow-up to pairing.txt.
At one quarter even perfect hindsight pairing costs 4.461836 m.
T-5384 at 4c2af1cf140d482332b8f070572ba2722caf1b45 includes a
common-weight optimum for the real pairing. The new question is
whether any weight could reach a 1 m saving if we also let an oracle
replace the correspondence separately in every direction.

Same 114 records, dates, variables, directions and errors as plan.md.
Forecast B + w (A − B) with common w in [0,1]. For each w allow
every bijection of the A history values onto the same direction's B
decisions. Primary endpoint is the greatest possible reduction in
equal-group mean absolute error over B. Compare against 1 m exactly.

For each fixed set of permutations, a minimum occurs at an endpoint
or a zero of some residual. The global minimum over this finite family
therefore occurs at 0, 1 or some feasible (Y_i−B_i)/(A_j−B_i) within
one direction. Enumerate all distinct rational candidates on the
original binary depth changes, including every possible pairing.
At each weight use sorted matching against Y − (1−w)B and check costs.
Independently cross-check best costs at the selected weight with an
assignment solver or a certificate using feasible dual potentials.
For small synthetic examples check the joint optimum by enumeration.
Recover pairing.txt's fixed-quarter extrema. Also check the actual
ordered series against the scalar-weight solution on its own roots.

Report the actual and oracle optima, repeat after deleting each whole
group, and give upper bounds with separate weights per group and per
direction. Report when the one-metre goal becomes feasible, if ever.
Do not interpret an optimistic solution as an estimated response or
a replacement predictor. Do not choose a different eligibility rule,
weight family, loss or threshold after the result.
