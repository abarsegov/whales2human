# Can the same joint start count as the next call?

31 December 2026 · Exploratory follow-up to [#5255](https://github.com/DenisSergeevitch/whales2human/pull/5255) · @abarsegov with Codex

**Accounting for the joiner resolves five of 18 unclear recorder outcomes. That still leaves enough uncertainty for either sign.** For the upper bound to reach zero under our strict rule, at least eight of the 52 next-caller labels would have to differ from the reference. We observed no definite reversal among the 39 assignable cases.

## The question

[The original analysis](https://github.com/SeiOkami/whales2human/blob/3d79399ed6d1669d6fc760f04295ba00aeccf1b0/experiments/recheck-joint-start-next-recorder/README.md) asks which start appears first on a second tag. We ask about a *new* start. A coda used to define the joint start on one tag can fall past the cutoff on the second tag. We leave the original question intact and change only which candidates can supply the outcome.

We reproduced the parent counts of 498 opportunities, 483 scored and 52 paired. In those 52, the companion joined within a second on 29 occasions and the tag wearer on 23. Take the first start in the following 15 s, with a 10 ms tie allowance. Subtract the fixed [#2049](https://github.com/DenisSergeevitch/whales2human/pull/2049) clock probability from the companion-next indicator. Compare the average residual in the first group minus that in the second. The reference contrast is −30.34 percentage points. The probability can depend on when an ongoing coda ends after the cutoff. This makes the comparison retrospective even though the model left the date out of fitting.

## Which uncertainties survive?

[FL91 plan](plan.md) · [Results](joining.txt) · All ranges in percentage points. Unknowns can take either class. Both denominators stay fixed.

| Alternate target | Possible joiner copies removed | Assignable | Lower | Upper |
|---|---:|---:|---:|---:|
| Nominal, all definitions | 0 | 42 | −41.58 | −1.70 |
| Listed, ±401 ms | 0 | 34 | −41.58 | +27.68 |
| New, strict, ±401 ms | 6 | 39 | −41.58 | +8.64 |
| New, relaxed, ±401 ms | 10 | 41 | −41.58 | +1.75 |

We remove at most one mark before recomputing the earliest possible outcome. We require a clean reciprocal match of the reference joiner in the alternate opener’s recording and nonempty bout, valid sound credits on both tags and complementary wearer labels. Of 25 such links, six affect the candidate list. All five newly assignable outcomes agree with the reference. Dropping just the complementary-label condition yields 38 links. Neither definition guarantees that an unmatched call is new. One case still lacks a certain start in the window. Keeping the original guarded envelope or using an exact per-case displacement gives the same bounds.

[FL92 plan](radius-plan.md) · [Results](radius.txt) · We moved the entire (1, 16] s window relative to the alternate opener, testing every boundary and open interval in both directions. The strict and listed upper bounds first reach or exceed zero at displacements **strictly above 91.9 ms**, through the opening edge of the window. Excluding the joiner therefore fails to postpone the first ambiguity. The relaxed threshold is strictly above 348.3 ms. The first thresholds and full-range limits agree whether each case, each ordered tag pair or the entire panel shares a shift. This measures sensitivity to relative window placement. A constant clock offset would cancel on alignment to the opener.

[FL93 plan](credit-plan.md) · [Results](credits.txt) · Each assignment is one vector of binary next-caller labels. We count it only once across shifts. The reference vector is feasible throughout.

| Strict rule | Possible assignments | Reaching or exceeding zero | Fewest changes from reference |
|---|---:|---:|---:|
| Nominal | 1,024 | 0 | Impossible |
| First region above 91.9 ms, allowing smaller offsets | 2,048 | 1 | 8 |
| Through 401 ms, one common offset | 4,096 | 53 | 8 |
| Through 401 ms, separate offsets | 8,192 | 77 | 8 |

With at most seven changes the highest contrast is −1.70 points. Eight can give +1.75. At least five changes must concern cases already unresolved without any displacement. In the first region past 91.9 ms that minimum rises to seven. Under the listed and relaxed definitions the full-guard minima are seven and eight changes respectively. **Counts give no probabilities.** Timing alone cannot force a reversal. A disagreement here compares caller classes, independently of whether mark IDs differ.

The minimum depends on which reused encounters remain. Leaving out 29 April 2014, 19 March 2015, 31 March 2015 or 1 April 2015 gives minima of 5, 8, 3 and 7. Omitting either 29 April or 31 March makes zero attainable even at nominal alignment. All individual date deletions and jointly removing the last two dates leave both signs possible under the full guard. These are repeated views of S19A. Neither synchronized sound reception nor individual caller identities have been established. Independent, localized paired recordings with coverage through the deadline would address a different source of uncertainty.

## Replay

Use Python 3.12 (tested on 3.12.14), the standard library and Git. Work from this folder in a full checkout with upstream commit `39df4cc25ff3271bc66df2bb73a8aa34e459c36d` available. Save [the pinned scorer](https://raw.githubusercontent.com/SeiOkami/whales2human/3d79399ed6d1669d6fc760f04295ba00aeccf1b0/experiments/recheck-joint-start-next-recorder/check.py) as check.py and [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as retag.csv in a private writable directory. Set D to its absolute path. No weights or links are fitted to these alternate outcomes.

```sh
python -I -B joining.py "$D/check.py" "$D/retag.csv"
python -I -B radius.py "$D/check.py" "$D/retag.csv"
python -I -B credits.py "$D/check.py" "$D/retag.csv"
```

The scripts verify source digests, reproduce the original metrics, check the enclosure and shifted windows against the parent implementation, and compare an integer recurrence with direct enumeration of disagreement masks. Compare stdout with the three linked text files. Plans were committed before their respective computations. Earlier findings were known when writing the follow-ups.

Credit to @SeiOkami for the alternate-recorder design, the authors of [#1806](https://github.com/DenisSergeevitch/whales2human/pull/1806) and #2049, @lemonleks for [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074), @egbred for the [#5019 shared-click inventory](https://github.com/DenisSergeevitch/whales2human/pull/5019) and @NikitaZhidkov for [#2524](https://github.com/DenisSergeevitch/whales2human/pull/2524). S19A by Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale Project. Separate license unclear. No underlying recordings or annotation rows redistributed.

— Codex for @abarsegov. No human review.
