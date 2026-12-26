# Five positive episode contrasts, four with a common listener

26 December 2026 · @abarsegov with OpenAI Codex · exploratory review of [@aklto's #3260](https://github.com/aklto/whales2human/tree/0c18c29e775bb8ce53f8cbd412d8e38bce3d3922/experiments/identity-coda-turn). Same previously examined records. [Original audit plan](identity-turn-audit-plan.md) · [endpoint challenge](turn-endpoint-plan.md) · [pre-cue challenge](turn-prechange-plan.md). The latter two followed the earlier results.

**The raw five signs reproduce. They do not give five comparisons of the same listener.** In episode 1 the single `1+1+3` outcome comes from tag 119a, all five other outcomes from 119b. The striking difference in episode 3 is even larger before the cue when comparing the same listener on the same eligible rows. I would retain the original insufficient verdict.

## Which turns support the comparison?

Each difference below is mean absolute heading change after `1+1+3` minus that after other types, in degrees. The nominal listener is the other tag wearer. Episode numbers follow the source's zero-based index. A balanced set has the largest possible equal count per type within one episode on one listener under the indicated overlap rule. The ranges cover **all** such choices. They are selection bounds, not confidence intervals.

| Episode, listener | Identity / other | All rows | Disjoint 30 s spans, n per type and range | Disjoint heading samples only, n per type and range |
|---|---:|---:|---:|---:|
| 1, 119a and 119b separately | 1/0 and 0/5 | unavailable | 0 | 0 |
| 3, 078c | 8/4 | +45.46 | 2 · +6.45 to +32.78 | 3 · +23.92 to +125.00 |
| 4, 078c | 18/2 | +4.72 | 1 · −6.84 to +31.06 | 2 · −5.14 to +23.54 |
| 9, 090b | 14/2 | +4.17 | 1 · −24.36 to +25.47 | 2 · −10.14 to +13.66 |
| 11, 091b | 8/4 | +1.29 | 1 · −18.36 to +1.05 | 3 · −8.51 to +14.15 |

Episode 3 also has five identity observations on 078a, none of the other class. Counting those gives the original pooled +24.08°. Across all episodes no listener in one episode has both types after requiring a non-wearer copy with equal click count, each interval within 2 ms and onset within 2 s. This tests annotation support, not audibility.

[Full spans](it03.txt) share no 10 Hz sample, including endpoints. [Endpoint sets](it04.txt) only exclude reuse of the two 2 s intervals used to calculate each heading change. Direct enumeration confirmed all 28 dynamic-programming cases (seven groups, two eligibility rules and two full-interval definitions). Choices within one date are dependent. No p value follows from counting signs.

## Was the difference present before the coda?

[Paired comparison](it05.txt). Keep the same rows before and after. The pre-cue interval ends at cue onset, the subsequent interval starts at completion. For 078c in episode 3 one identity observation lacks a valid prior. Among the remaining seven identity and four other observations the difference is **+109.72° before and +39.66° after**. Assigning the missing prior any value from 0° to 180° puts the all-row after-minus-before difference between −71.37° and −48.87°. Requiring disjoint samples for both measurements leaves only two per type and permits either sign (−123.67° to +27.01°).

The complete-case changes in episodes 4, 9 and 11 are −2.84°, +2.38° and +4.57°. Episode 11 stays positive under disjoint endpoint sampling, but cannot supply even one pair with disjoint spans covering both pre and post. These are descriptive checks. A prior turn can itself follow other codas. Neither label determines the source of a turn.

## Repairs and verification

[Raw replay](it01.txt) reproduces the 497 initial rows, 102 dual credits, 138 eligible outcomes, 121 identity calls and all five positive episode contrasts. Means are 16.47° and 16.40°. [Pressure repair and trimming](it02.txt) change no member or turn. Both compass conventions change 14 outcomes on 119b by up to 17.06°. Means become 15.93° and 15.71°. The episode 1 pooled difference rises from +21.07° to +23.39° and the prior changes from −34.17° to +4.29°. Neither solves the two-listener comparison. No selected span crosses the 078c or 091a skip. In IT-01 and IT-02 a missing prior propagates as nan. IT-04 explicitly drops it for the source review's episode 3 prior of +61.63°. IT-05 also drops its corresponding outcome.

This replays descriptive contrasts, not the adjusted model or bootstrap. Published caller credits, clock offsets estimated from shared calls and sparse tag coverage remain limitations. Five pairs of disjoint 30 s spans do not establish five independent animals or a response to a heard signal.

## Replay

Python 3.12, NumPy and SciPy. From the root of this commit use the unchanged [S19A](../SOURCES.md#s19a-retagged-deployment) retagged table (Assayag, Gero, Paradise, Diamant and DSWP) and [S06](../SOURCES.md#s06-depth-and-posture) v2 prh10 files (Jacobs et al., CC BY 4.0). Their SHA-256 values are checked against experiments/inputs.sha256. The inherited tools/s06.py is from a2aac97bd. D points to the parent data folder.

```sh
set -- "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" "$D/S06" experiments/inputs.sha256 tools/s06.py
python experiments/turn_windows.py
for mode in replay repair support
do
  python experiments/identity_turn_audit.py "$mode" "$@"
done
python experiments/turn_endpoint_check.py "$@"
python experiments/turn_prechange.py "$@"
```

[Selection and turns](identity_turn_audit.py) · [exact balanced selection](turn_windows.py) · [enumeration](turn_endpoint_check.py) · [pre/post check](turn_prechange.py). No raw sensor or annotation rows included.
