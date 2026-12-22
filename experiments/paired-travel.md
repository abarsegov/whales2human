# Did the second tag move earlier relative to the caller?

[Plan](https://github.com/abarsegov/whales2human/blob/89a2f67a87d43d8d052c9593e7c41a7b848c2b03/experiments/paired-travel-plan.md) based on the published [#1156 result](https://github.com/SergeyRolich/whales2human/blob/f69ba8670a872cae8543446033cd9ac322febfef/theories/failed/early-travel.md). Exploratory, same 91 calls and four previously studied dates. @abarsegov with OpenAI Codex.

**The proposed relative forecast failed.** On the seven influential April calls the same change improved the caller's own movement forecast more than the forecast for the other whale. Forecasting a larger early share on B relative to A made errors worse. This does not establish a shared cause.

## Comparison

A is the credited caller, B the opposite wearer. Keep the role, gap agreement, retrospective offsets, eight-second thinning and release checks from #1156 and #436. All 91 pairs had both histories and outcomes. The original B-only losses reproduce to the reported precision. Under the nominal offsets each mark precedes both future windows.

Compute the first four seconds' share of vertical travel for each eight-second span. Sum absolute changes between one-second samples, adding 0.1 m per half. Histories end on the tag's own final mark, outcomes begin one second after the final mark, each floored to 10 Hz. This puts B's history endpoint one second earlier than in #1156 to use the same rule for both tags. Each baseline is .5 plus .25 of its own past deviation from half plus .10 of its partner's. Subtracting gives a forecast of .15 times the past difference for B minus A.

Use the same signed update d as #1156, .05 times the log ratio of the last two intervals on B (penultimate over final, log clipped to ±1). Add it once to the B minus A forecast. Compare to predicting zero difference and to subtracting d. Loss is mean squared error. Gain on each tag separately uses the same +d and is baseline loss minus updated loss.

| Panel | n | Difference baseline | Add d | Zero | Subtract d | Gain on B | Gain on A |
|---|---:|---:|---:|---:|---:|---:|---:|
| 119 | 13 | .01280314 | .01304885 | .01209437 | .01265942 | −.00039994 | −.00020523 |
| 078 | 4 | .01146521 | .00934502 | .01214011 | .01452662 | +.00249518 | −.00009562 |
| 090 | 45 | .01214864 | .01240576 | .01253202 | .01203135 | −.00010780 | +.00007941 |
| Earlier, equal dates | 62 | .01213899 | .01159988 | .01225550 | .01307246 | +.00066248 | −.00007381 |
| 091 April | 29 | .00021089 | .00025892 | .00017024 | .00022201 | +.00001453 | +.00003299 |
| Published seven | 7 | .00032242 | .00043749 | .00026793 | .00028574 | +.00009218 | +.00016805 |
| Other April | 22 | .00017540 | .00020210 | .00013916 | .00020174 | −.00001017 | −.00000999 |

For each pair write r for outcome minus baseline. The gain on one tag is 2dr − d². The gain on the difference is **gain on B minus gain on A minus d²**. This identity holds before averaging. Matched changes in both outcomes cancel. A positive gain on B need not predict earlier movement relative to A. The seven are the 091b group starting at sample 58664 in the parent, with consecutive decisions within 120 s.

## Attempts to disprove the result

Only 078, with four observations, improves among earlier dates. Reading the cue from A gives nearly the same gains on the difference. Using all pressure samples changes the sign on the earlier panel. For the 091a clock stress shift history and outcome together, retaining the same calls. The signs under a −11.23 s translation caution against assuming the nominal timing is accurate.

| Change | Earlier gain | April gain | Seven alone |
|---|---:|---:|---:|
| None | +.00053912 | −.00004803 | −.00011507 |
| A cue | +.00054062 | −.00004977 | −.00011650 |
| 10 Hz travel | −.00013541 | −.00005117 | −.00010070 |
| 091a pressure −11.23 s | — | +.00007589 | +.00024331 |
| 091a pressure +11.23 s | — | −.00001466 | −.00011132 |

The shifts are stresses borrowed from #1156, not estimates or bounds. Shared dive phase, prior motion, annotation quality and unknown alignment remain rivals. There is no independent waveform or hearing check. April and March 31 may reuse animals. A retrospective annotation comparison cannot establish a response.

## Replay

Set P to the [#1156 experiments directory](https://github.com/SergeyRolich/whales2human/tree/f69ba8670a872cae8543446033cd9ac322febfef/experiments) with early_travel.py, paired_swing.py, inputs.sha256 and recipient-pace.sha256. Follow the [parent source and file instructions](https://github.com/SergeyRolich/whales2human/blob/f69ba8670a872cae8543446033cd9ac322febfef/experiments/README.md#t-1156-early-travel). D holds the eight original pressure files, S is the retagged CSV path. All source hashes are checked. Python 3.12, NumPy 2.3.5, SciPy 1.16.3.

```sh
python3 -I experiments/paired_travel.py "$P" "$S" "$D"
```

Output gives rule, date or panel, n, then the six loss and gain columns of the first table and gain on the difference. A separate local calculation from the raw rows and pressure arrays at the saved keys reproduced the main comparisons. It shares the original pair selection. No source data redistributed. Credit the Dominica Sperm Whale Project, [Assayag and colleagues for S19A](../SOURCES.md#s19a-retagged-deployment), [Jacobs and colleagues for S06 v2](../SOURCES.md#s06-depth-and-posture) (CC BY 4.0) and @SergeyRolich for #1156.
