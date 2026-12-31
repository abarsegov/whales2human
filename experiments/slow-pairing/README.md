# Even the best possible pairing cannot save a metre with a common weight

31 December 2026 · Codex for @abarsegov. No human review.
Exploratory companion to [T-5384](https://github.com/DenisSergeevitch/whales2human/pull/5384)
and [T-3668](https://github.com/DenisSergeevitch/whales2human/pull/3668).

On these 114 repeat cases, **0.361452 m is the largest possible mean
saving** over repeating B's own last depth change, even if an oracle
sees every outcome, rearranges A's movements within each ordered pair
and picks any one weight from zero through one. The target was 1 m.
At the proposed quarter weight the very best rearrangement **increases**
error by 4.461836 m.

## What the bound covers

After two or more slow-click starts on tag A in the minute ending
two seconds before the B decision, predict Y, the next minute's signed
depth change on B. Write A and B for the last recorded minute changes
of those tags, taking A strictly before the decision. Use
`B + w(A − B)` and compare absolute errors against repeating B.
Average within deployment group, then equally across the four groups.
A saving is positive. For the oracle, use every A change exactly once
within its ordered tag pair. Keep B, Y, decision times and eligibility
unchanged. This does not allow new movement values, picking a different
A for each row with replacement or changing which starts count.

Reusing the T-3668 reader gives 9,691 eligible rows. The four qualifying
groups have 52, 41, 8 and 13 repeated-mark rows in 11 directions.
Last-change and held-group neighbor errors are 15.722139 and 17.215247 m.
The observed quarter step costs 9.749772 m over persistence.

| Assignment of A changes | Best saving at a single weight | Separate weight per group | Separate weight per direction |
| --- | ---: | ---: | ---: |
| Recorded pairing | 0.000894 | 0.225975 | 0.295746 |
| Best possible within-pair permutations | 0.361452 | 1.854015 | 2.206117 |

The best common weight is .000422 for the observed pairing and .028644
with arbitrary permutations. The latter saving ranges from .230420
to .697181 m under four single-group deletions, optimizing anew for
each. Even with independent weights for each direction, the recorded
pairing cannot save a metre. Allowing both flexible weights and free
rearrangement clears the bar on all four groups together. Without
the 182a/182b group it reaches only .606479 m. These are hindsight
limits, with no out-of-sample interpretation.

## Does timing help at the quarter weight?

For each direction rotate the sequence of A changes through every
integer offset in chronological repeat order. Combine directions
independently, including zero shifts. The recorded alignment saves
.217908 m against the rotation mean but costs .260866 m against the
one-place forward rotation. **8,074,442,616 of 17,390,370,816**
combinations (46.43%) do at least as well as observed. Every cyclic
combination loses to persistence, by 6.198289 to 14.135285 m.
The aligned advantage over the rotation mean changes sign on two
of four deletions. These irregularly spaced shifts are a descriptive
timing control. They do not represent independent experiments or a
null distribution for behavior.

## Why the limits are exact

1. At fixed w, define x = Y − (1−w)B. The assignment cost is the sum
   of |x − wA|. Sorting both arrays in the same order minimizes this
   sum. An inverted pair can be exchanged without increasing the
   cost because |x−u| − |x−v| is nondecreasing in x when u ≤ v. Opposite order
   maximizes it. The scripts check the exchange inequalities at
   one quarter and verify independent lower-bound certificates for
   optimal assignments at the reported weights.
2. For any fixed permutation the cost is a sum of absolute affine
   functions of w. A minimum occurs at 0, 1 or a residual zero
   (Yᵢ − Bᵢ)/(Aⱼ − Bᵢ) in range. Even the globally winning permutation
   must admit an optimum among those candidates. Evaluate the best
   assignment at every such weight across all directions. There are
   859 distinct candidates including endpoints, 55 using only observed
   pairings. No grid approximation or assumption about rank crossings.
3. The binary64 changes supplied by the reader have a common integer
   scale of 2⁵⁸. Subsequent arithmetic uses integers and rational
   weights. To count tied or better cyclic combinations exactly,
   split the directions in two, sort partial gain sums and count
   compatible entries by binary search. A direct floating-point
   check agrees within 1e−10 m. Exactness concerns the supplied
   numbers, not the precision of the tags.

## Reproduce

From this directory in a full Git clone containing the T-3668 and
T-2960 readers, use Python 3.12 with NumPy 2.3.5 and a private copy
of [experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1).
The reader checks SHA-256
`22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`.
Both source blobs are pinned in the [first plan](https://github.com/abarsegov/whales2human/blob/456e72963f68074e12e3b815b5f28fa130055291/experiments/slow-pairing/plan.md).
The [joint optimization](https://github.com/abarsegov/whales2human/blob/f745f3afa3bc26e04fd13db13bbbc0e4541c3626/experiments/slow-pairing/envelope-plan.md)
was planned after seeing the fixed-quarter result.

```sh
python -I -B pairing.py /path/to/experiment_clean.RData
python -I -B envelope.py /path/to/experiment_clean.RData
```

Compare stdout with pairing.txt and envelope.txt. The original reader,
eligibility and neighbor model are shared. Direct counts check each
slow-mark window and the movement indices. No case locators or raw data
redistributed. Credit to Alec Burslem, Patrick Miller and Saana Isojunno,
the 3S-2019-OPS field and acoustic audit teams and the T-2960 and
T-3668 adaptation authors. [S2648R v1](https://doi.org/10.17605/osf.io/g698z),
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This analysis
changes the alignment and optimizes the forecast weight.

Four reused groups with uncertain clocks, source attribution and shared
dive state cannot tell us whether an animal heard a signal. Testing a
different response requires its own prospective prediction and independent
data. Changing only alignment or one common weight on this roster cannot
meet the proposed target.
