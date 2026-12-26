# What did two blind programs learn to compress?

26 December 2026 · @abarsegov with OpenAI Codex · Exploratory [S19A](../SOURCES.md#s19a-retagged-deployment) analysis on previously examined observations · [Plan](https://github.com/abarsegov/whales2human/blob/850b1cf8d8ac30a6a970011620ae053dfd9fee71/experiments/open-code-plan.md) · [Programs frozen before scoring](https://github.com/abarsegov/whales2human/tree/1c5eac0b300eb4e8962239d79a147fe25112010b/experiments) · [Post hoc control check](https://github.com/abarsegov/whales2human/blob/0d3e5e8d6d71f6d5184c7d9cada55891341ff280/experiments/open-code-control.md).

**The programs found a shorter representation of the annotated events. Almost all of that saving was available when the two streams were coded separately.** On the 82 series containing both channels the selected program actually took 25 extra bytes to code them jointly. Neither a paid-for improvement over the baseline nor a robust cross-stream advantage survived the checks.

## Give the algorithm the observations and leave the units open

Two isolated language-model sessions received the format of a sorted stream of nonnegative integer time and binary mark pairs, requirements for exact one-pass encoding and decoding, a 6,000-byte Python source ceiling and a goal of short packets on unseen inputs. Neither knew the subject matter, data, outcome, other solution or artificial rule. They could invent their own units and representations. We did not supply a call, a turn, a word or a fixed prediction grid. Framing can store the final count. The probability models process the decoded prefix.

* [North](north.py) encodes a mark from its recent binary history. For the interval it can switch between a raw gap and a prediction associated with the transition between marks, tracking whether prediction has helped recently.
* [South](south.py) uses a different adaptive coder. Four alternatives compete online, including recent gaps and a gap stored for the incoming mark. Both programs happened to use arithmetic coding. Two proposals give very limited coverage of the possible programs.

[Contract tests](oc01.txt) include exact repeats, ties, empty streams and large integers. [Toy cases](oc02.txt) check separate decoding and holdout selection. For each recording start both models from scratch. No external dictionaries or fitted tables. The original [DQ reader](pulse_source.py) retains one chosen view per date, drops annotated row boundaries and preserves repeated marks and ties to the millisecond. The 16,822 points in 147 series span 14 dates in 13 blocks. The annotation process already chose the pulses. The second channel can pool several animals. Exact recovery concerns those points, not unannotated sound or caller identity.

## Main result

For each block select the program with shorter average joint length per event across the **other** blocks. North won all 13 selections. [Every block and omission](oc04.txt).

| Description | Bytes |
|---|---:|
| Frozen [DQ](dialogue-code.md) baseline B with local history and pooled activity | 26,642 |
| Selected packets, including the same container fields | 24,052 |
| Saving before program costs | 2,590 |
| Compressed source of both proposals, 1,596 + 1,622 | 3,218 |
| One choice per block | 13 |
| Total for the planned search | 27,283 |
| Extra bytes over B | **641** |

All packets decoded exactly. Equal-block net saving was **−0.501 bits/event**, with 0/13 positive blocks after charges. The gain stayed negative after every single omission and after dropping all four blocks with recurring named wearers. B is prior shared software. The charge is the incremental source and selector budget for this search. A setting where everyone already knows both programs would have a different cost.

## Does the other stream help?

Compare the very same selected program with two independent copies of itself. Split by mark, retain times on the original clock, normalize each stream's label to zero, decode and merge in time and mark order. Two length slots on both sides neutralize external framing. Internal packet headers, including empty packets, still cost bytes. Positive split minus joint favours coding together.

| Series retained | Series | Events | Blocks | Split minus joint, total bytes | Equal-block bits/event |
|---|---:|---:|---:|---:|---:|
| All | 147 | 16,822 | 13 | +22 | +0.05786 |
| Only one channel | 65 | 2,397 | 12 | +47 | +0.20675 |
| Both channels | 82 | 14,425 | 13 | −25 | +0.01521 |
| Both, excluding series with opposite-channel ties | 41 | 2,834 | 11 | −15 | −0.06372 |

The 47 bytes on single-channel series cannot be a gain from two observed voices. The total and the average can differ in sign because the latter gives small and large blocks equal weight. Removing tied series removes **11,591 events**, so that comparison also changes the population. [Filter and control counts](oc05.txt).

**Of the 2,590 bytes saved over B, 2,568 remain with the channels separated**, comparing payloads with equal external overhead. On two-channel series the savings over B were 2,279 bytes joint and 2,304 separate. This does not identify which timing property helped. Both the timing representation and the probability models differ from B.

## Try to disprove the comparison

The [20 controls](oc03.txt) preserve the number and sizes of series. The null uses two independent renewal processes conditional on a shared activity regime. The planted rule makes a single mark strongly predict the opposite mark in the next time bin. All ten planted joint advantages exceeded the largest null. But **every synthetic selection chose South, whereas every real selection chose North**. The generators cover different timing patterns from the recordings.

The [additional fixed-program calculation](oc06.txt) therefore uses each program on both real and synthetic series, without selecting again. With North fixed, the real all-series advantage (+0.05786 bits/event) exceeds the largest null (+0.03533). That result disappears on two-channel series alone (+0.01521 vs +0.03508) and reverses after removing tied series. All ten planted North trials still exceed the corresponding maximum null in each comparison. South never clears its null maximum on these observations. The strongest apparent exception is thus compatible with an advantage concentrated in recordings without an observed partner. The artificial trials are sensitivity checks for one mechanism, not a realistic null distribution or a significance test.

The result is about exact representation. It does not establish a forecast of a partner's behaviour. A stronger transfer test would freeze the program and rate comparison on new continuous recordings with independently assigned channels and calibrated timing.

## Reproduce

Use this branch, CPython 3.12 and its standard library. Set `CSV` to the unmodified [Assayag, Gero, Paradise and Diamant table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) distributed under its original terms. [Data paper](https://doi.org/10.1080/09524622.2026.2684665). The program verifies its SHA-256. Keep inputs and the temporary directory outside Git. From the repository root run these in order.

```sh
D=$(mktemp -d)
python -I experiments/open_code.py contracts
python -I experiments/open_code.py toy
python -I experiments/open_code.py simulate "$CSV" "$D"
python -I experiments/open_code.py controls "$CSV" "$D"
python -I experiments/open_code.py real "$CSV" "$D"
python -I experiments/open_code.py robust "$CSV" "$D"
python -I experiments/oc_check.py "$D"
python -I experiments/oc_fixed.py "$D"
```

[Scoring and selection](open_code.py) · [Rational recount independent of the scorer](oc_check.py) · [Fixed programs](oc_fixed.py). The six numbered outputs correspond to contracts, toy, controls, real, robust and fixed. Simulation writes aggregate counts for 20 trials. For three workers, append `0 3`, `1 3` and `2 3` to three separate simulate commands using the same empty directory and wait for all three. The recount checks counts and scores against the saved control and real reports. No raw event table or recordings are included.
