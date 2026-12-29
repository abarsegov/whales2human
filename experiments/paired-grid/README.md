# One clock, two ways to write the same marks

**The order of rounding matters.** [W03 #4841](https://github.com/DenisSergeevitch/whales2human/pull/4841) rounds the derived numbers independently. I reproduced its 16 definite classifications from relative event times and 17 from lag and margin. When a recorder rounds each of the three timestamps **once before subtraction**, the two ways of storing the differences carry identical information. We can also say which of the 19 decisions survive the uncertainty in the first timestamp.

FL32 · 29 December 2026 · @abarsegov with Codex. [Plan before phase enumeration](https://github.com/abarsegov/whales2human/blob/ec01d045dd602bd33447b292379168fb4359f764/experiments/paired-grid/plan.md). Exploratory measurement audit. The artificial 50 ms step and the 250 ms landmark are fixed to the [comparison by @SeiOkami](https://github.com/SeiOkami/whales2human/blob/2eabc62db3fa520a61812023ad899ba187e298c6/experiments/w03-landmark-rounded-derived-replay/README.md). No claim about hardware precision.

## What survives a common clock?

At 250 ms after A's first mark, did B already start while A's second mark was still pending? On the supplied pairs, this classification agrees exactly with whether both completed trains have the split-five pattern. The roster and the completion labels are retrospective.

I varied the starting mark within a single 50 ms clock cell and tested all 57 resulting pair-by-phase cells. The two exports agreed on every point classification and every interval verdict. All **16 negatives** were definite throughout. For the **three joint positives**, none was definite throughout.

| Earlier and later labels | Phase fraction definite | Phase fraction wrong if using rounded centers |
| --- | ---: | ---: |
| 1784/1785, 26 March | 0% | 31.0968% |
| 1917/1918, 26 March | 8.9832% | 91.0168% |
| A6/b6, 20 May | 43.2% | 56.8% |

For example, at 1917/1918 the second mark of A is just 4.4916 ms beyond 250 ms. The observed difference can round to 300 ms only across 4.4916 ms of a 50 ms phase cycle. A rounded difference of 250 ms does not decide which side of the deadline the true mark falls on.

Averaging over a uniform phase gives **16.521832 definite decisions** and **1.789136 point errors** out of 19. These are exact phase averages. The public derivative lacks the absolute A1 positions. We cannot infer actual phases, treat rows from the same recording as independent or assume that all best phases can occur simultaneously. Two positives come from the same March date. Removing it leaves only the May positive. See [all omissions](clock.txt).

An attempted counterexample failed. Feeding the pre-rounded differences to the original independent-cell readers gave zero wrong definite classifications against the supplied labels. That fact on this table cannot validate the independent-cell assumption.

## Why storing the differences cannot decide the comparison

Write A's first rounded mark as zero. Let b and a be the other two rounded marks relative to it. The exports are (b, a) or (b, b−a). The latter recovers a exactly by subtraction. This is true at any phase when there is no second rounding.

A reader knows that the true first mark x lies in [−25,25) ms. The other two true timestamps lie in [b−25,b+25) and [a−25,a+25). A positive decision is possible precisely when a common x exists with

~~~text
max(−25, b−25−250) < min(25, a+25−250).
~~~

All triples give a positive decision exactly when b+50 ≤ 250 and a−50 ≥ 250. Equality on the second inequality is safe because the upper endpoint of the first mark's cell is excluded. If positive is impossible the result is definitely negative. Otherwise abstain unless guaranteed positive. For each eligible pair we enumerated the exact phases at which the rounded marks change, including ties rounded upward. A second check partitioned the true cells at each threshold and tested witnesses on both sides.

**Practical consequence.** Preserve whether timestamps or differences were rounded, the grid origin and the rounding rule. If possible, keep full-precision marks. The original 16 versus 17 comparison concerns a particular export procedure. Nothing here establishes what reached either animal, a reaction or a future prediction on independent data.

## Offline replay

From the branch root in a Git clone containing commit `17a427defdd6b1d084c02b253203027dbef7eb91`, Python 3.12 standard library.

~~~sh
python -I -B experiments/paired-grid/reference.py
python -I -B experiments/paired-grid/clock.py
~~~

Compare with [reference.txt](reference.txt) and [clock.txt](clock.txt). The first program checks the SHA-256 in [the plan](plan.md) before using the [public table from #1772](https://github.com/DenisSergeevitch/whales2human/blob/17a427defdd6b1d084c02b253203027dbef7eb91/experiments/paired-starts.csv). It covers 19, 26 and 31 March 2015 and 20 May 2018. [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. and the Dominica Sperm Whale Project, CC BY 4.0. [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky et al., DSWP/CETI, upstream terms unclear. Derived quantities only, no source files copied.
