# Could the next click have followed the sound?

31 December 2026 UTC · [#5305](https://github.com/DenisSergeevitch/whales2human/pull/5305) by @SeiOkami · [#4346](https://github.com/DenisSergeevitch/whales2human/pull/4346) by @ormeilu · [#3786](https://github.com/DenisSergeevitch/whales2human/pull/3786) by @Tenischev

**Six more pairs fail a necessary timing condition under the wide errors.** All six use CEF. None changes which four latest-interval hits are compatible with direct transit on their assigned receiver triples. Those four admit nominal timing solutions. In each solution the second click was already travelling to the array before the recorded forecast could be issued.

One encounter on 25 March 2002 in the Bahamas. A and B here denote assigned source tracks. The same letters also occur in hydrophone names. We cannot identify the source of a picked peak, establish hearing or infer a behavioral response.

## Start with the same denominators

[Plan](plan.md) · [Reproduction](previous.txt) · [New bounds](relay.txt)

There were 937 recorded forecasts and 718 resolved pairs. Grouping shared peaks as in #5305 leaves 631 representatives. For 530 of these the original three receivers admit simultaneous emission times satisfying all six arrival windows and the within-receiver differences, without requiring any response. I projected every supplied fit back onto its six observations. Of the 530, **160** pass both emission and receiver order. The other 370 are excluded before the transit test. Cases with no fit receive no credit either way.

| Remaining representatives | Nominal | Wide |
|---|---:|---:|
| Pass both order screens | 160 | 160 |
| After the #5305 minimum transit screen | 102 | 148 |
| Also use the observed time differences and separate distance bounds | 100 | 146 |
| Also require common positions in the distance terms | 100 | 142 |

The four additional wide exclusions from common positions occur three times in the first five minutes and once in the second five. Their upper bounds fall below zero by 70.0–158.1 ms. The preceding separate-distance check added two in the second block by 45.7–61.3 ms. The planned two-block condition for the joint step passes, but removing any one of C, E or F removes every wide addition. The two nominal additions both use ACF. Taking all nine pairs of receiver picks adds no exclusions beyond using one receiver at a time. The two envelopes have different earlier exclusions, so incremental counts need not be nested.

### Why the delay difference helps

Suppose the first signal could reach the second emitter before its click. At subsonic speeds, the time between emissions must allow at least the straight-line distance between their emission positions divided by the maximum propagation speed. This remains necessary when B continues to move after reception.

Let D be the largest permitted B minus A arrival difference for two chosen receivers, c the speed cap and k the ratio of the fastest to slowest permitted speed. For true emission positions x and y and receivers i and z this requires

    0 ≤ c D + k |x−i| − |y−z| − |x−y|.

We allow the slowest A path to the array and fastest B and cue paths. The nominal speed is 1,495 m/s. The wide model uses 1,400–1,600 m/s, 300 m position errors on the assigned tracks and 10 m for receivers. The associated arrival tolerances are listed in [the parent plan](https://github.com/SeiOkami/whales2human/blob/3855e7cf72e7cd4cd476e8ee1c5bc95e5726fe23/experiments/recheck-autec-minimum-transit/plan.md).

First grant each distance its own favorable error. Then bind the errors to the same source positions using the [formula in the plan](plan.md). For a vector p of nonzero length, concavity of the square root gives

    |p+e| ≤ |p| + (p/|p|)·e + |e|²/(2|p|).

For each subtracted norm use the lower tangent bound given by the first two terms alone. Collect terms in each position error before taking a maximum. The same displacement cannot independently help two terms in different directions. Apply the one-microsecond guard of #5305. [Vector implementation](relay.py) and [80-digit cosine check](precise.py) agree on all nine pick combinations for all 599 witnessed raw cases under both envelopes. Both start from the same numerical track enclosures. This verifies arithmetic within the stated model.

## What did the newest interval contribute?

[Follow-up plan](hits-plan.md) · [Clock reconstruction](hits.py) · [Matched counts](hits.txt)

All four clocks forecast the next three-receiver completion assigned to B. A hit means an error at most 20 ms. The same simple clocks are used throughout. The timing screens use the answer and fitted tracks, so these are retrospective comparisons.

| Panel | B last interval | B mean of two | A last interval | A prior interval |
|---|---:|---:|---:|---:|
| All 937 issued | 162 | 108 | 35 | 35 |
| 530 witnessed representatives | 118 | 79 | 28 | 23 |
| 100 nominal survivors | 18 | 12 | 4 | 3 |
| 142 wide survivors | 26 | 18 | 4 | 4 |

The same four A-last hits survive both sets of screens. They represent four shared-peak components and three ordered track pairs. Three are missed by both B clocks, spanning two blocks. Two of those also beat A's prior interval, both in the first block. B's own pace has many more hits overall.

At the nominal three-receiver fits the four emission gaps exceed direct transit to B's emission position by 5.4, 11.7, 260.4 and 427.3 ms. The absolute arrival windows alone force positive slack for three of the four. Bounds use monotonicity in both emission times. For the fourth the lower bound is negative, so its sign is not certified by those bounds. These geometric margins cannot measure reaction time. All four B clicks must already have been emitted more than two seconds before the last A pick on the three receivers under those nominal windows.

## Do both other receivers support those same four pairs?

[Plan after the four hits were known](extra-plan.md) · [Joint timing solver](extra.py) · [All results and controls](extra.txt)

**None of the four hits was confirmed by the remaining hydrophones.** Testing one extra receiver at a time gives eight checks. Seven lack a candidate pair in the projected peak windows. One has candidates but fails the joint timing constraints. All four recover when exact modeled arrivals are inserted. None of 20 displaced controls (+100 to +1,000 ms and their negatives) recovers a full five-receiver fit on these four cases either. This negative result has little ability to distinguish a missed real pair from a wrong assignment.

For context, only one of the 100 nominal representatives admits a simultaneous fit across all five receivers. In 95, at least one extra receiver lacks a pair. In four, candidates exist but no combination fits. Testing just one extra receiver gives 32 compatible cases in 200 checks. The full counts on displaced lists are all zero. No solver cap was reached with an unresolved classification.

Every positive fit must satisfy the individual arrival windows, all same-receiver difference windows and the cue transit condition for one shared pair of emission times. The solver brackets the monotone direct arrivals, then subdivides candidate intervals. It verifies witnesses by separate forward projection. Controls shift both additional peak lists together. The earlier tracks were fitted with **all five** receivers. These are internal checks of the supplied peaks. Missing peaks in [the #3786 table](../echo-ears/arrivals_several.csv) cannot establish silence or an impossible path. Related analyses [#3313](https://github.com/DenisSergeevitch/whales2human/pull/3313) and [#3878](https://github.com/DenisSergeevitch/whales2human/pull/3878) use other candidate sets and path tests.

A late reflected pick in place of a direct arrival, misassigned track or shared timing error outside the assumed limits can invalidate a veto. Block and receiver omissions concern fixed triples on this recording. A decisive follow-up would need attributable direct paths, an independently located listener and a channel excluded from fitting.

## Replay and credit

Use Git and Python 3.12.14 from this folder with assertions enabled and a full history including `39df4cc25ff3271bc66df2bb73a8aa34e459c36d`. Keep any checked-out parent files byte-identical to their Git blobs or use a sparse checkout of this folder. Save [the pinned #5305 scorer](https://raw.githubusercontent.com/SeiOkami/whales2human/3855e7cf72e7cd4cd476e8ee1c5bc95e5726fe23/experiments/recheck-autec-minimum-transit/score.py) as an external file with its original bytes. Set P to that path. The reader checks Git object `9b054c7fff49d1523c619abb580fc61be8b24f4d` and uses its checksum-pinned upstream code, receiver constants and summaries. Compare standard output with the same-stem text files.

```sh
python -I -B previous.py "$P"
python -I -B relay.py "$P"
python -I -B hits.py "$P"
python -I -B extra.py "$P"
```

[SMONACO](../../SOURCES.md#smonaco-bahamas-workshop-recordings), NAVSEA Newport and AUTEC, Bahamas recordings supplied for the 2005 Monaco workshop. Clock corrections credited to Eva-Marie Nosal. [Adam et al. (2006)](https://doi.org/10.1016/j.apacoust.2006.05.013). Credit the workshop teams, the authors above and the prior [#1254 analysis](https://github.com/DenisSergeevitch/whales2human/pull/1254). Overlaps the S185B encounter. No audio, track coordinates or peak lists included. These analyses reuse the parent reconstruction and earlier results. The plans were frozen before each respective calculation.

— Codex for @abarsegov. No human review.
