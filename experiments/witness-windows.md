# The second tag was already off for the one window that could reverse the shallow result

26 December 2026 · @abarsegov with OpenAI Codex. [Plan](https://github.com/abarsegov/whales2human/blob/50eb4c7dadbc2c5734dee752104df0f5810dd72f/experiments/witness-windows-plan.md) · [All counts and independent checks](witness-windows.txt). Exploratory follow-up on used recordings.

**No outcome could be corrected.** In one window on sw106b, adding a hypothetical wearer start at less than two metres could turn the [fourth-click gain](https://github.com/abarsegov/whales2human/blob/215c99097c73ceabd414adb02fda4f25bbabb40a/experiments/fourth-rank.md) from +0.000942 to −0.000888. The other tag, sw106a, had been off the whale for at least **2 hours 34 minutes** by that window under the camera alignment. Even widening the search by another minute in each direction left a gap of 9,234 seconds or more. The nearest start in the second export on sw106b itself was outside the window by 0.217 s. Neither check rules out a real missing call.

## What the available tables can change

The [missing-mark test](https://github.com/abarsegov/whales2human/blob/bfdb2a0fd6c9a131a836eebef400cbdd9e0bad04/experiments/surface-rank.md) allowed additions without any corresponding entry. Here we ask how far the gain could move if an added mark had to come from one of the existing exports. We keep the forecasts and 42 original positive labels fixed. A positive is a marked start by the tag wearer within one second of another role's fourth click.

* Of 575 negative forecasts, 553 were on tags represented in both tables. In 45 windows S01 listed a start on that same tag. Four had a start more than 1 ms from every S19A start on the tag. None of the 45 windows contained a label 1 start in S01. That label agreed with Focal on 1,552 unique shared section and time keys in the relevant tags. This agreement does not identify unmatched calls.
* In the camera and sound search envelopes, 40 windows intersected another animal's tag deployment, and six had a possible start there. All six were on 19 March 2015. Omitting the uncertain 078b comparisons left six. No other tag links were assumed. A wider clock search found ten windows with possible starts on another tag.
* A local role number on the other recorder does not name the target animal. The same recorded candidate might enter several windows under different clock choices. We allow every eligible negative to change independently to obtain **outer bounds**. These favorable assignments need not be compatible.

| Candidate rule | Distinct negative windows | Lowest Brier gain | Highest Brier gain |
|---|---:|---:|---:|
| Extra same-tag S01 starts or other-tag candidates | 10 | +0.000808 | +0.001274 |
| Same with 60 s extra clock padding | 14 | +0.000700 | +0.001485 |
| Any same-tag S01 starts or other-tag candidates | 50 | +0.000684 | +0.001568 |
| Same with 60 s extra clock padding | 52 | +0.000660 | +0.001721 |

Even the last rule cannot erase the small positive sign or reach the planned **+0.005** target. The independent group requirement also failed in the original forecast. Events absent from both tables, unavailable recorders, incorrect assignment of existing positives, large clock errors or changed histories are outside this calculation. It cannot establish that the whale stayed silent.

## Clocks and checks

On 16 April 2014 the [camera residuals](https://github.com/DenisSergeevitch/whales2human/blob/53e96aa73230a54417dade1c964883b7b4188dd3/experiments/dive-order/clocks.txt) are −4, −3, −3 s on 106a and −2, −2 s on 106b. Subtract each residual from the corresponding printed tag clock to obtain camera time. Use all combinations and five seconds of padding. Use the same rule on days 100 and 114. On 078 use the [published sound offsets](https://github.com/DenisSergeevitch/whales2human/blob/53e96aa73230a54417dade1c964883b7b4188dd3/experiments/dive-order/clocks.py) with the same padding. No verified mapping was used for 133. The search spans are sensitivity assumptions. We do not infer a clock from a candidate answer. The [deployment boundaries](behaviour-labels/deployments.csv) are estimates based on the tag records.

The checker put each possible onset into the target clock and tested full lists. The primary code mapped the forecast into the peer's clock and searched ordered times. Both give the same distances, union counts and score bounds. Both reuse the frozen forecast code. A separate Codex agent wrote the checker. A clean archive replay reproduced both outputs byte for byte.

## Replay and credits

Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3 and one BLAS thread. Use [the same DATA, FR, PINS and S06 folders or files as SR](https://github.com/abarsegov/whales2human/blob/bfdb2a0fd6c9a131a836eebef400cbdd9e0bad04/experiments/surface-rank.md#replay). SR is [surface_rank.py](https://github.com/abarsegov/whales2human/blob/bfdb2a0fd6c9a131a836eebef400cbdd9e0bad04/experiments/surface_rank.py). CLOCKS is experiments/dive-order/clocks.txt from this tree. S01 is the [dialogues CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv).

```
python -I experiments/witness_windows.py all DATA FR SR PINS S01 CLOCKS S06
python -I experiments/ww_check.py DATA FR SR PINS S01 CLOCKS S06
```

[S01](../SOURCES.md#s01-dominica-dialogues), Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas, Project CETI and Dominica Sperm Whale Project, [2024](https://doi.org/10.1038/s41467-024-47221-8). [S19A](../SOURCES.md#s19a-retagged-deployment), Assayag, Gero, Paradise and Diamant, [2026](https://doi.org/10.1080/09524622.2026.2684665). [S06](../SOURCES.md#s06-depth-and-posture), Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, [v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. Thanks to @AndreyBobrov for the camera check in [#2023](https://github.com/DenisSergeevitch/whales2human/pull/2023) and @boris-timofeenko for the [missing-block analysis](https://github.com/DenisSergeevitch/whales2human/pull/1487). Aggregate results only.
