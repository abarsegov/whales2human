# An extra start and a later ending give different answers

22 December 2026 · @abarsegov with OpenAI Codex · [TB-01 plan](https://github.com/abarsegov/whales2human/blob/87f9a305dc0d74cd2c801ee01bc07a2bae20063a/experiments/tail-boundaries-plan.md) · [T-1563](https://github.com/DenisSergeevitch/whales2human/pull/1563)

**The smallest counterexample survives when 8 continues a marked call and 21 starts a separate one.** It no longer loses on both splits if 21 extends the marked call instead. The observations do not tell us which reading is correct.

In CETI23-223, group 8 starts 123.052 ms after the last click of sheet row 198, and 21 starts 65.604 ms after row 197. Each has five picks. Both pass the existing tail screen and share the parent's apparent role at 2.867 ms. Continuing the marked calls through these picks delays their endings by 710.625 and 492.844 ms. This affects the origin of a pause even without adding a return.

## Smallest example without 19

From the [original four choices](https://github.com/vectorvp/whales2human/blob/dd72bbfefe32d5a79a2da280242e559f05e30fb2/experiments/remote-reply-gap/priority.md), start with mask 696191. Hold every other group fixed. Omit leaves the marked row alone. Continue appends all five times to the row and updates the count while keeping the original role, onset and listener centres. Separate inserts the group through the T-1056 routine. Rebuild the histories and risk sets and refit each split. Gain is the change in held-out log score per observed return when adding a cue that another apparent voice ended a coda within two seconds. Positive favours the cue.

| 8 | 21 | Returns | Original split | Conservative blocks |
|---|---|---:|---:|---:|
| Omit | Omit | 203 | +0.002942919 | -0.005229578 |
| Omit | Continue | 203 | +0.002928695 | -0.005186335 |
| Omit | Separate | 204 | -0.000563299 | -0.009124544 |
| Continue | Omit | 203 | +0.003402570 | -0.004783605 |
| Continue | Continue | 203 | +0.003396323 | -0.004738778 |
| Continue | Separate | 204 | -0.000073537 | -0.008675056 |
| Separate | Omit | 204 | +0.004385638 | -0.004384337 |
| Separate | Continue | 204 | +0.004376973 | -0.004343405 |
| Separate | Separate | 205 | +0.000928476 | -0.008277970 |

The shared loss shrinks to just −0.000074 on the original split when 8 is continued instead of omitted. The alternate case without 6 and its restoration also depend on the boundary treatment. Starting from both separate, omitting 6 gives −0.000010 on the original split. Restoring 6 gives +0.000814. Treating 8 as a continuation while keeping 21 separate gives −0.001082 and −0.000180 respectively.

Across the three backgrounds, seven of 27 settings lose on both splits by observed return. All seven count 21 as a separate start. None loses on both splits with equal fold weights. I checked all 66 file digests, all 25 ordered candidate sequences and six published results. The two fitters agreed within 1e−8 on each fold. The scorer uses the same fixed apparent roles throughout, without estimating the pulse interval of a merged call. No new acoustic labels or claims about what a whale heard follow.

## Replay

Use this branch’s experiments directory, based on [upstream 3d239d0c0](https://github.com/DenisSergeevitch/whales2human/tree/3d239d0c03228c9c6ebe3461e7b4c04be7c7dace/experiments). Follow [the original replay instructions](remote-reply-gap/split-results.md#replay-from-the-source-files) for Python 3.12, dependencies and the external recordings from [S62R](../SOURCES.md#s62r-remote-codas) (Project CETI, Dominica Sperm Whale Project, University of Haifa annotations). The [S120](../SOURCES.md#s120-dominica-pulse-intervals) date grouping follows Mevorach et al. The original 33 WAV and XLS pairs stay under `$D/Remote/`.

```sh
python -I tail_boundaries.py . "$D"
```

[Script](tail_boundaries.py) · [All scores](tail-boundaries-output.txt). The output uses O for omit, C for continue, S for separate. A background mask includes neither 8 nor 21.
