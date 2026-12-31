# S103 mathematical supplement · The cost of losing the origin and scale

31 December 2026 UTC · Derived after the S103 diagnostic. No fitted projections enter the proof. [Exact arithmetic](s103_affine.py) · [Values for 3–120 events](s103-affine.csv)

## Question and result

Suppose the true delays in a recording are **independent and uniform** on [−5,5] ms, as in panel I. We see an exact scalar per event but must permit an arbitrary offset and nonzero gain separately in each recording. Equivalently the rule has only the vector of relative positions within each recording's observed range. Can it identify delays within ±125 µs of the physical zero?

Take one event uniformly at random in a recording of fixed length n. Precision and recall below are population probabilities for this event. Define the joint performance of a flagging rule to be the **smaller of its precision and recall**. At n=30 the best possible joint performance under these assumptions is **48.1705%**. It first reaches 50% at 32 events and 80% at 100 events. These are benchmarks for a lossless scalar with a particular nuisance transformation. They give no general minimum sample size for whales, no accuracy guarantee for a learned model and no bound on jump detection itself.

Rescale the true delay to X in [0,1]. The target is |X−1/2|≤b/2 with b=1/40. Let R=max X−min X and U_i=(X_i−min X)/R. For n≥3 write h=bn/(n−2), which lies strictly between b and 1 here. A rule attaining the bound flags

```
|U_i−1/2| ≤ h/2.
```

Its population precision and recall are equal to

```
J(n,b) = 1 − [(1+b)^n − (1−b)^n] / [2bn(1+h)^(n−2)].
```

This is an analytical optimum. The S103 empirical flag used the frozen root-mean-square convention and did not switch to this rule.

## Why the full normalized sequence cannot do better

Condition on the indices of the two extrema. Write m for the sample minimum. The change of variables to m, R and the n−2 remaining U coordinates has Jacobian R^(n−2). The entire interior vector is independent of the two extrema, with uniform coordinates on [0,1]. Given the full U vector, the joint density of m and R remains n(n−1)R^(n−2) on 0<R<1, 0<m<1−R. Thus given R=r, m is uniform on [0,1−r].

For an event at position u, the conditional probability of being in the target given r is the fraction of the interval [ru, ru+1−r] overlapping the true central interval. The distance between interval centers is r|u−1/2|. Overlap cannot increase with that distance, so the posterior averaged over r is largest near the observed midpoint. Extra normalized coordinates and event order carry no further information about this posterior. The endpoint atoms u=0 and u=1 have the lowest posterior and total probability 2/n. Allowing a reversal of the observed axis does not change the optimum because the rule is symmetric.

For a fixed probability q of issuing a flag, selecting the q most probable events maximizes the true-positive probability T(q). Randomization is allowed at ties. When q≤b, the smaller of precision and recall is T(q)/b, nondecreasing in q. When q≥b it is T(q)/q, the average posterior among the selected events, nonincreasing in q. Therefore q=b attains the best joint performance. No flags give zero recall. The interior mass is (n−2)/n, so a centered interval of width h has exactly the required flag probability.

## Direct computation by conditional misses

For a true central event X_i=x define left and right spans A=x−min X and B=max X−x. The low-side miss is A<cB with c=(1−h)/(1+h). Since h>b, we have x−c(1−x)≥0 throughout the target window. When the largest of the n−1 other observations is x+t, all n−2 remaining observations must lie between x−ct and x+t. The probability of the low-side miss conditional on x is therefore

```
(n−1) ∫₀^(1−x) [(1+c)t]^(n−2) dt = (1+c)^(n−2) (1−x)^(n−1).
```

The other miss has x in place of 1−x. The misses are disjoint except on null boundaries. Integrating their sum over the target window and dividing by b yields 1−J. The rule has equal precision and recall since its flag probability equals target prevalence.

## Independent calculation by conditioning on range

Let L=1−r and W=hr. As u varies in the central flag interval, the integral of overlap length in the coordinate ru is the area

```
A(L,b,W) = Lb − [max(0,L+b−W)^2 − max(0,|L−b|−W)^2]/4.
T(b) = (n−1)(n−2) ∫₀¹ r^(n−3) A(1−r,b,hr) dr.
```

Here the interior mass (n−2)/n multiplies the extremal density and the substitution ru contributes 1/r. The script integrates the plateau and sloped portions of the overlap by exact rational polynomials. It requires equality with the conditional-miss calculation and the closed form at each integer n from 3 to 120. Only the displayed decimals are rounded.

Additional events cannot lower the optimum. One can select a subrecord containing the event being classified independently of the observed values, and normalize the selected coordinates again. For one or two events the relative positions carry no information about a symmetric central window. Consequently the adjacent exact comparisons at 31/32 and 99/100 certify the stated first crossings.

## What the bound leaves open

The assumption is an isolated record with no observable reference for its offset or gain. A shared calibration, unnormalized physical features, correlated events, paired observations with extra information or a learned nonlinear representation can violate that assumption. The bound pertains to I alone. It must not be applied to the four-law aggregate in S103, to G versus S power, or to finite-sample empirical ratios. It explains why even a clean normalized scalar deserves a separate resolution check.
