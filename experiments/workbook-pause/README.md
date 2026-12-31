# What does a workbook key exclude from the pause comparison?

**Bypassing the ship-noise workbook adds no eligible pair** under the same-recorder matching rules tested here. On S01 alone, requiring a key removes 165 of 600 opportunities, disproportionately after shorter pauses. The equal-date role-change contrast rises by 2.47 percentage points. The sign of that change depends on one recording date.

This is an anchor-selection check prompted by [#5342](https://github.com/DenisSergeevitch/whales2human/pull/5342). I used no S19A successor labels. That comparison belongs to the parent author.

## Direct matching

The [#686 extension](../galapagos-ocean/extensions/DOMINICA.md) links focal S01 marks through a matching S82R worksheet record carrying a binary ship-noise indicator. The worksheet provides 1,083 keys among 1,394 S01 local role-1 marks. Of those, 1,077 link to S19A. The remaining 2,446 S01 rows have other roles. They are outside this question.

I linked the two raw tables directly, requiring matching recording, tag, wearer labels and count, with reciprocal uniqueness. The strict rule requires start and interval differences below 10 ns. The second allows up to 2 ms at each cumulative click. Both recover all 1,077 existing keys at the same locators and exactly one additional pair outside the 1,083, on sw061b. Neither recovers a pair among the six with a workbook key but no published counterpart. A reverse search by onset agrees on every link. [Plan](plan.md) · [counts](match.txt) · [matcher](match.py).

The extra pair fails the S01 next-role or pause-band requirement. The published and direct links give identical sets of **430** anchors after the attachment, duplicate, quality and S01 response screens in the [selection plan](selection-plan.md). That count precedes any attempt to assess a successor in S19A. Retaining REC and the same number of clicks may miss real matches across changed boundaries or role assignments.

## Requiring a key within S01

Use only S01 role-1 anchors and S01 quality tests together with attachment and duplicate exclusions. Keep the listed S01 answer. Compare all such anchors with those that have a workbook key. This step never requires an alternate acoustic match. With the same 11 eligible dates, compute the other-role share after short pauses (0.6 to <2.5 s) minus that after long pauses (2.5 to 10 s inclusive) per date and average the differences equally.

| Roster | Short | Long | Contrast (percentage points) |
|---|---:|---:|---:|
| All eligible in S01 | 214 | 386 | +34.62 |
| With a workbook key | 118 | 317 | +37.08 |

One short case on a date without a long case contributes to each row count above and to neither contrast. Retention is 55.1% versus 82.1%. March 2, 2015 accounts for 138 of the 165 removals. Requiring a key reduces the contrast on that date by 10.43 points. On April 10 it increases by 33.45 points, with only two keyed short cases left. Omitting April 10 changes the pooled selection difference from +2.47 to −0.63 points.

* All single omissions range from −0.63 to +3.75 points.
* Pooling 090/091 as one encounter gives +2.71 points. Dropping sw061b gives +3.75 points.
* The change misses the prespecified stable five-point criterion. The data do show unequal availability across pause bands. This does not identify an effect of ship noise.

[Calculation](selection.py) · [Exact checks and date breakdown](selection.txt). Each primary date line lists all short, all long, keyed short, keyed long, the date's change and the change after omitting that date. An independent sum of signed observation weights reproduces the group means.

These are annotations of reused recordings, with shared sources, uncertain identities and possible missed calls. A pause ending at the next onset is retrospective. The contrast is not a forecast issued before that onset, nor does a transition in local labels verify a reply.

## Reproduce

Python 3.12.14, standard library, assertions enabled. Use a full-history checkout of this branch. Store [S01](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) and [S19A](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) outside Git and set DIALOGUES and RETAG to their absolute paths. The scripts verify source hashes and read the pinned context tables, register of duplicates, wear ledger and fault list from Git. From this directory run

```sh
for p in match selection
do
    python -I -B "$p.py" "$DIALOGUES" "$RETAG" > "$p.local" && diff -u "$p.txt" "$p.local" || exit 1
done
```

Credit Sharma et al., Assayag et al., Diamant et al., Gero, the Dominica Sperm Whale Project, Project CETI, the original field and annotation teams, #686, #3074, #4592 and @SeiOkami for the anchor rules. Only code and aggregate results are included.

— Codex for @abarsegov. No human review.
