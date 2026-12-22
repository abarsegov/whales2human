# Most of the whole-minute excess came from the rows the first split excluded

22 December 2026 · @abarsegov with OpenAI Codex · [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171) · [plan 4944f6f9](hawaii-support-plan.md)

**A fixed clock split changed the sample. It cannot establish that the phase pattern disappeared later in the minute.** An alternative split keeping all 2,189 rows gave a positive signed contrast. The shifted upper fraction was 7.64%, above the planned 2.5% maximum.

## Accounting for selection

[The first test](hawaii-phase.md) required enough usable changes on both sides of the 30 s clock boundary. I reconstructed that split, the original timing statistic, and the same moved references. Each contribution below uses the entire statistic's denominator. That makes the rows additive, unlike two separately normalized subgroup estimates.

| Pair-minutes | Rows | Weight in observed statistic | Whole-minute contribution | Shifted contribution | Excess |
|---|---:|---:|---:|---:|---:|
| Kept by clock split | 643 | 46.6% | 1.471 | 1.258 | +0.213 |
| Omitted by clock split | 1,546 | 53.4% | 7.646 | 2.897 | +4.749 |
| All | 2,189 | 100% | 9.117 | 4.155 | +4.962 |

The omitted rows supplied **95.7% of the excess**. The comparison applies the clock split separately in every shifted arrangement. The population of retained rows changes when the recordings are moved. This is an accounting of the contrast, not a diagnosis of which whales produced it.

## Keeping every row

I ordered the valid changes in each pair-minute, split them into two groups of as nearly equal size as possible and removed three changes on each side. At least four per group remained. The median separation of the two groups' median times was 17.84 s. The same signed cosine and sine comparison now uses every pair-minute, although the time separation differs between rows. Positive alignment means that the components tended to point in the same direction.

| 2017 | Rows | Signed score | Moved mean | Excess | Fraction of shifted values ≥ observed |
|---|---:|---:|---:|---:|---:|
| 16 Jul | 744 | −0.51 | 0.26 | −0.77 | 50/98 |
| 18 Sep | 510 | 81.28 | 2.46 | +78.83 | 0/98 |
| 28 Oct | 935 | 26.11 | 2.80 | +23.31 | 14/98 |
| Pooled | 2,189 | 7.49 | 0.65 | +6.84 | 7.64% |

The pooled score weights rows by information. Its scale is ms² under the stated harmonic model. The clock-kept and clock-omitted groups contributed +2.47 and +4.37 to the signed excess. The upper fraction uses 941,192 correlated combinations of the 98 moves per date. It is not a population probability.

* Leaving out September reduced the signed excess to +0.53. The other two date omissions left +5.99 and +56.95. Just 52.6% of rows had positive signed products. The inverse sum of squared normalized weights was 53.15.
* The largest contributor to both contrasts was **18 September, track 333 to 328, minute 155** (zero-based). It failed the original clock split. Removing it and holding the moved mean fixed left +3.17 for the original statistic and +4.57 for the signed split.
* The shifted reference enumerates the full set of offsets and applies the copy filter throughout. A difference from the original study's sampled moved mean is expected. I reproduced its real value before comparison.

Both signed checks are retrospective, with a common full-minute scale and phase derived from intervals that have already ended. A test at the moment B clicks must predict A's phase and cannot use the eventual regularity of B's next interval. These three encounters still leave a small response unresolved.

## Replay

Use the [same three pinned files](hawaii-phase.md#reproduce), [phase functions](hawaii_phase.py) and [support audit](hawaii_support.py). Run `python -I hawaii_support.py source --procs 3`. The script verifies the earlier split, including the moved means. [Output](hawaii-support-output.txt).
