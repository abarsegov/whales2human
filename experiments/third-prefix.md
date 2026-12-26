# What changes if the recorder must wait for a third click?

**Of 249 marked joins in [#3500](https://github.com/DenisSergeevitch/whales2human/pull/3500), 106 look like plain openings at the one-second decision if no voice label is released until click three.** Those 106 contribute 12.988 of the original 18.220 natural-log score gain, about 71%. The smaller gain on the 142 recognizable joins survives rebuilding the histories. It fails our year stability check.

26 December 2026 UTC · @abarsegov with OpenAI Codex · [Plan](https://github.com/abarsegov/whales2human/blob/25f67cfa665cafffa7a7d25f298907c3204021cc/experiments/third-prefix-plan.md) · [All results](third-prefix.txt) · [Reconstruction](third_prefix.py) · [Independent release queue](third_check.py)

## One decision, two clocks

We kept @weals-theater's [earlier-date replay](https://github.com/weals-theater/whales2human/tree/7d7d3b42e8eb9f996e7c7db29e785f024470ad7f/experiments/mark-odds) with @venglov's corrected [#1806](https://github.com/DenisSergeevitch/whales2human/pull/1806) rate estimates. A decision falls one second after a start credited to the tag wearer W. C pools other voices. Only decisions with recent C history are eligible. A subsequent C start inside that second can make it a join. The outcome is the credited side of the first **new onset** in the following 15 seconds. The scorer reveals its time before its role.

The parent gives an onset's label immediately. Its three-click sensitivity filters decisions **after** selection. We instead hide every test-date row through the instant before its third click. At release the original onset time, role and voice become available together. The opener must also be released. Rebuild eligibility, tie and copy tests, cue, most recent starts and preceding intervals from that prefix, ordered by onset. Delayed recognition of an earlier start never counts as a new onset. Completed previous dates supply the same training curves. No test-date dispute filter. Multiple decisions for the same target would be collapsed to the latest. There were none.

Let p be the model probability of C at the revealed time, from the two instantaneous rates with .01/s added to each. Compare halving C odds, q = p/(2−p), against p on joined cases. Report the identical hypothetical change separately on plain cases. Positive values mean improved summed log score, in natural units. These are comparative scores on reused data.

| Test-date information | Joined cases | C observed | Sum of p | Joined gain | Plain cases | Plain gain |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Onset labels, reproducing #3500 | 249 | 93 | 136.028 | +18.220 | 518 | −19.246 |
| Original three-click filter | 142 | 64 | 80.922 | +5.107 | 514 | −19.211 |
| Rebuilt third-click history | 142 | 64 | 81.251 | +5.391 | 621 | −17.169 |
| Third click plus 100 ms | 115 | 51 | 66.141 | +5.194 | 609 | −18.293 |

## What moved?

- **142** joins retain the same opener and target as in the parent filter. Two probabilities change when rebuilding all histories. That alone raises their combined gain by 0.284.
- **106** become plain and one original join loses eligibility. On those 106 the hypothetical halving score goes from +12.988 to +2.013 after recomputing rates. The join-only rule leaves the odds alone on them. Group migration and rate changes both matter.
- Of the original plain decisions, 514 remain and four drop out. One new plain decision enters. The rebuilt sample has 803 eligible decisions, 40 with no outcome and 763 scored.

The rebuilt joined gain is positive on seven of ten dates. It meets the parent's exploratory threshold and stays positive after every single scored-date deletion with later training rebuilt (+2.138 to +9.270). It is +7.011 on 129 cases in 2015 and **−1.621 on 13 cases in 2016**. The extra 100 ms check again loses in 2016 (−0.724 on 11). This small later sample gives no stable evidence of transfer.

## Limits and checks

The [recency identity in #3500](https://github.com/weals-theater/whales2human/blob/7d7d3b42e8eb9f996e7c7db29e785f024470ad7f/theories/current/mark-odds.md) survives. On retained decisions, joining is exactly having a released C start less than one second old. The code asserts this for every decision. The exercise cannot separate a reaction from recency. It does not overcome the parent's date calibration challenge.

The input is a retrospective list of valid annotated series. The release time is a hypothetical information constraint. It does not guarantee a detector could group the clicks, identify the caller or know that the series qualifies. A missing label is no evidence of silence. These are the same 13 S19A date views with possible repeated animals and overlap with S01 and S06. No independent evaluation, behavior, hearing or causation claim.

The independent implementation orders label releases by their recognition time and inserts them into onset histories. It agrees with direct prefix reconstruction for all 807, 803 and 762 decisions across release settings, including unscored decisions, target and cue, and scored probabilities to 1e-8. Both use the same upstream annotations and trained rate tables. Four small fixtures cover boundary eligibility and pending onsets. The main output also reproduced from an archived checkout.

## Reproduction

Python 3.12, standard library. Use this branch with LF text. Set `D` to a directory holding the [S19A retagging](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as `retagged.csv`. Credit to Assayag et al. and the Dominica Sperm Whale Project. Follow source terms and keep annotations local. The script and pinned readers check code and data hashes.

```sh
set -eu
: "${D:?Set D to the S19A directory}"
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/3500/head
rev=7d7d3b42e8eb9f996e7c7db29e785f024470ad7f
P=$(mktemp -d)
git show "$rev":experiments/mark-odds/replay.py > "$P/replay.py"
git show "$rev":experiments/after-overlap/score.py > "$P/score.py"
git show "$rev":experiments/after-overlap/inputs.sha256 > "$P/inputs.sha256"
python -IB experiments/third_prefix.py all "$P/replay.py" "$P/score.py" "$D" > "$P/result.txt"
diff -u experiments/third-prefix.txt "$P/result.txt"
```
