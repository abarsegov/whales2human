# Two Mauritius pairs remain within the same audio file

@abarsegov with OpenAI Codex · 31 December 2026 UTC · exploratory.
This check of [@TeaOwl's #5440](https://github.com/DenisSergeevitch/whales2human/pull/5440)
at 525d3a4396c4a9fb02afe8d84175578567c9038c uses
[@mussolene's 35 anchors](../turn-window/anchors.csv) and the
[@SeiOkami ranking](../recheck-neighbour-turn-timing/plan.md).
It asks which comparisons show a difference in prior movement and
whether scene order also gives the observed acoustic ranking.

## Where does the comparison come from?

The ranking compares counts of received sound peaks in the last
three seconds with a new projected turn by the visible neighbour
B over the next four. Pairs match on prior movement of apparent
approacher A and silhouette overlap. At both detector spacings,
#5440 requires a positive future ranking above the ranking of
B's prior movement, in both camera groups. A positive contribution
means higher count with a positive label. Ties contribute zero.
Each comparison needs at least one pair differing in both count
and the label being compared.

After the same exclusions there are 22 anchors and seven unresolved
future labels. I reproduced the parent **104/128** joint passes and
**112/128** when also matching B's prior and testing only future
ranking. These are counts of assignments, with no probability
interpretation. [Plan](plan.md) · [all partitions](window.txt).

Dominica uses one upload. Its 57 pairs are unchanged. The nine
Mauritius pairs come from three WAVs in one encounter. Seven
pairs cross a file boundary. Only two remain within a file.

| Earlier to later | Prior B | 25 ms count | 80 ms count | Future B |
|---|---|---|---|---|
| M3 → M4 | 1 → 1 | 29 → 38 | 21 → 29 | Both uncertain |
| M9 → M7 | 0 → 0 | 15 → 28 | 14 → 23 | 0 → 1 |

**All five pairs informative about Mauritius prior motion cross
files.** Within the files the prior score has no support. Under
the joint rule this gives 104 unsupported assignments, with 24
already failing in Dominica. This does not show that sound has
no effect. It identifies where the comparison gets its support.

For future turns alone, holding B's prior fixed, the same two
pairs remain in Mauritius. Their sum is 1 + turn(M4) − turn(M3).
It can tie zero if only M3 turns, and never goes negative.
Across both camera groups 84/128 assignments now pass this second
criterion. The four assignments binding a single definite vote
all pass it. Across both Mauritius pairs **later scene time gives
exactly the same ordering as either peak count**. On the agreed
subset only M9 → M7 remains within a Mauritius file.

## How large a shift can change the pooled result?

[Follow-up plan](shift-plan.md) after the partition ·
[all thresholds](shift.txt). Keep the original cross-file pairs.
Add an integer to the score for each file, common to its anchors
and to both peak spacings. Every ordering within a file stays
fixed. Two enumerations recover the same 172 relevant order
patterns including ties. Cost is maximum minus minimum shift.
This probes comparability of the score. The original detector
uses local thresholds. There is no measured file bias here and
the shifts are not estimates of missing peaks.

* With any of the eight local label assignments, the smallest
  cost to fail the primary rule at either spacing is 6 or 7.
  Failing both simultaneously takes 9 to 21.
* With lone definite votes binding, add 7 only to the 08:53:15
  file (M5 is its only eligible anchor). At 80 ms future is
  +1/9 and prior +4/9. At 25 ms future is +4/9 and prior +1/9.
  A shift of 10 to the same file defeats both.
* When also matching prior B, M5 has no eligible pair. With
  lone votes binding, a cost of 11 is needed to fail at one
  spacing, 26 to fail both. Two of the eight free assignments
  never fail the prior-B matched test under the permitted shifts.

New, synchronized observations with several informative matched
pairs per recording and blind motion ratings could separate these
orderings. No sound source, reception or causal response has
been identified here. Files can differ in context and activity.
They need not differ in calibration.

## Replay and sources

Run in this directory in a checkout with Git history and Python
3.12. Standard library only. Both scripts verify the table
blob and LF-normalized SHA-256. No video or audio is accessed.

```sh
python -IB window.py > window.new
diff -u window.txt window.new
python -IB shift.py > shift.new
diff -u shift.txt shift.new
```

[#3401](../turn-window/plan.md) supplied all judgments and counts.
[Source digests](../turn-window/inputs.sha256).
[S3401D](../../SOURCES.md#s3401d-dominica-surface-video), Juan-Carlos
Martinez, Dominica upload titled 19 February 2022, recording date
unverified. [S130](../../SOURCES.md#s130-mauritius-sparring),
Lara Berkenbaum, Hervé Glotin, François Sarano, Walter M. X. Zimmer,
Véronique Sarano, Olivier Adam and Pascale Giraudet, with Longitude
181, Un Océan De Vie and Label Bleu Productions, Mauritius on 4 May
2023. No media redistributed. All entries have been used before.
