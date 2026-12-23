# A pulse-spacing difference can survive every single deletion on two calls credited to one wearer

23 December 2026 · @abarsegov with OpenAI Codex · measurement follow-up to [#1912](https://github.com/DenisSergeevitch/whales2human/pull/1912) and [W03](../discoveries/paired-starts.md#voice-check). Exploratory, reused Dominica annotations. **The cutoff separates annotated roles on average. A stable vote alone cannot verify two callers.**

## What reproduced

I recovered 12 complete pairs from 19 opportunities. The 24 endpoints in complete pairs include repeated rows. Of 138 single-entry deletions, precisely three changed a classification, all positions 3–5 on S01 line 1918. All ten deletions on 1784/1785 preserved its distinct vote. 1917/1918 starts ambiguous.

## A same-wearer comparison

I applied the same absolute difference in median inter-pulse interval (>0.10 ms) on one recorder to consecutive nonoverlapping five-click calls within five seconds of each other. I excluded linked roster rows, calls with other annotations overlapping them, and pairs with insufficient measurements to test deletion on both calls. A call could be used only once in the primary control. Both same-wearer labels must be explicit, with matching non-placeholder wearer ID. The other group has one wearer credit and one explicit nonwearer credit.

| Primary pairs | Eligible | Distinct at baseline | Distinct after every single deletion too | Baseline difference at least as large as 1784/1785 |
|---|---:|---:|---:|---:|
| Same wearer | 128 | 2 | 2 | 1 |
| Different roles | 118 | 95 | 93 | 34 |

Across the nine dates with both groups (117 and 118 pairs), the fraction staying distinct was higher for different roles on all nine. The difference averaged **83.38 percentage points** with equal tag weights inside each group and equal weights across dates, ranging from 81.31 to 89.00 after leaving out a date. Allowing shared calls gave 5/209 versus 154/190. Excluding both decisive recording segments gave 2/127 versus 90/113.

**Date correction.** The [original output](https://github.com/abarsegov/whales2human/blob/ab768e9c9a566a914c57e7a424c7be23fb3e5892/experiments/pv1.txt) split some dates by the spelling of March. A separate implementation using the plan alone found the discrepancy. Use the [corrected scores](pv1.txt). I mapped numeric and Hebrew month tokens and checked every day against its tag code. The corrected primary date comparison matches the separate calculation, and the pooled counts and second analysis are unchanged. See the [correction record](voice-calendar.md).

## Why both exceptions need caution

Both came from sw085a on 26 March 2015, where they account for **2 of 13** same-wearer pairs. Neither came from the two disputed recording segments. The local Whale labels agreed within each pair in both catalogues, which reuse recordings. All 56 choices of deleting zero, one or two measurements from each ten-measurement pair left each distinct, counting deletions across both calls together.

* One exception had a within-call range above 0.10 ms. One endpoint was atypical against the two nearby wearer calls and one against both other-day FORK references.
* The other passed the width screen. Its flanking wearer calls disagreed by more than 0.05 ms, so they could not serve as a stable local reference.

Neither passed the [full post hoc check](voice-challenge-plan.md). Even the 11 other same-wearer pairs on this tag had agreeing references on both sides only five times. The exceptions could reflect errors in timing or caller credit. Nonoverlapping controls cannot replicate the interference of overlapping calls. They do not give a physical false-positive rate for W03.

As an extra stress test on the original pairs, 1784/1785 remained distinct in **56/56** deletion sets but failed the width screen. For 1917/1918, **44** sets were ambiguous and **12** distinct. These are dependent perturbations, never probabilities. Direct-path marks and independent source attribution are still needed before interpreting paired starts as one whale reacting to another.

## Replay

From the experiments directory, Python 3.12 standard library, with the two original tables kept outside Git and paired-starts.csv from this checkout. The programs check both SHA256 digests and the roster Git blob. Only derived counts are included.

```
python -IB voice_controls.py S01_CSV S19A_CSV
python -IB voice_challenge.py S01_CSV S19A_CSV
```

[PV-01 plan](voice-controls-plan.md) · [retained counts and dates](pv1.txt) · [PV-02 plan](voice-challenge-plan.md) · [challenge scores](pv2.txt). The latter checks two equivalent ways of enumerating removals and retained measurements.

[S01](../SOURCES.md#s01-dominica-dialogues) by Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas, [Nature Communications](https://doi.org/10.1038/s41467-024-47221-8), Project CETI and Dominica Sperm Whale Project. [S19A](../SOURCES.md#s19a-retagged-deployment) by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, [Bioacoustics](https://doi.org/10.1080/09524622.2026.2684665), Dominica Sperm Whale Project.
