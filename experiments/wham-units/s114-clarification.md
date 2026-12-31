# S114 · Endpoint convention before scoring

31 December 2026, 15:56 UTC · [Initial plan](https://github.com/abarsegov/whales2human/blob/033378d479e1701f135cde02ef6b7927a5411ea2/experiments/wham-units/s114-plan.md)

An exact fixture with ten occurrences each of −1, 0 and 1 in every path has anchors −1, 0, 1. Excluding b from [a,b) would leave zero right support in each gap. This rejects three perfectly reproducible levels solely because of an endpoint convention.

Before running the scorer, use closed, reflection-symmetric intervals in each gap. With t = (score − a)/(b − a), take 0 ≤ t ≤ 1/8, 3/8 ≤ t ≤ 5/8 and 7/8 ≤ t ≤ 1 for L,V,R respectively. A shared anchor can support either neighboring gap in its own calculation. There is no pooling of counts across the two tests. Require the exact three-level fixture to pass. Assignment at the midpoint between anchors still goes upward. All other thresholds, controls, split, budget and stops in the initial plan are unchanged. No panel outcomes were inspected.
