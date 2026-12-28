# Why none of the 101 locally movable cases can change in a shared history

**Zero of the 815 adjacency values can change in a coherent sender history** retaining each selected window's dose, most recent mark age and mean lag. This includes all 101 rows in groups with more than one observed value after matching on lag. It holds even if the replacement need not come from another observed window. The constraints of overlapping sender windows alone suffice.

This extends [@loglapa's local check, #4261](https://github.com/DenisSergeevitch/whales2human/pull/4261) on [@hey-dmitri's T-3839 forecast](https://github.com/DenisSergeevitch/whales2human/pull/3839). Their published results were known before [freezing the joint test](https://github.com/abarsegov/whales2human/blob/12c82f5e698a2af0c99aff97b3d5fdf573c6f547/experiments/coherent-buzz-plan.md). No outcome model was fitted. The original prediction losses stand.

| Marks | Forecasts | Movable by dose and age | Also match lag sum | Can change under sender overlap | Also preserve reverse-role predictors and group counts |
| --- | ---: | ---: | ---: | ---: | ---: |
| Repaired | 815 | 719 | 101 | 0 | 0 |
| Original | 779 | 684 | 94 | 0 | 0 |
| Omit affected windows | 715 | 623 | 80 | 0 | 0 |

The local columns count rows in a direction-specific group with at least two observed adjacency values. The final columns count rows that can change in **any** permissible stream, even if different changes would require different streams. The same four Norwegian pairs supply all three lists.

## Why a local swap can fail

Consider two artificial six-minute histories, oldest first. A one is a minute marked positive for a feeding buzz.

| History | Count | Latest age | Sum of lags | Adjacent positive pairs |
| --- | ---: | ---: | ---: | ---: |
| 010101 | 3 | 0 | 6 | 0 |
| 100011 | 3 | 0 | 6 | 1 |

They match on all held sender summaries in that window. One minute later every mark has aged by one, the oldest drops out and a new mark would have age zero. Hence the next lag sum equals the previous sum plus the previous count minus six times the oldest bit. Here that gives **9 versus 3**, whatever the new bit is. An overlapping scored window can distinguish two histories that are indistinguishable in isolation. The computation also handles starts farther apart than one minute.

## How we checked all windows

1. Reuse the pinned [T-3839 selector](paired-buzz-clustering/score.py), including chronological source row identities, masks and repairs. Check its counts, cue, lag, age, sender dose and both held receiver flag summaries. The shared selector is a dependency of this audit.
2. For each window of each sender retain every compatible pattern among the 64 possible six-minute bit strings. Successive windows must agree exactly on the shared part. Carry all reachable patterns forward and backward and intersect the sets at every start. Agreement with the adjacent window suffices because all windows covering any given minute form an uninterrupted subsequence of the ordered windows. Disconnected components are free. Check that the actual history survives.
3. Recheck by repeatedly pruning incompatible choices on **all** overlapping pairs until stable. Repeat with the previous six-minute count and last mark of the same animal as receiver where the other direction was scored.
4. Also require the original histogram of adjacency within each direction, dose, age and lag-sum group. Allow arbitrary reassignment, including noncyclic permutations. A last window and the remaining histogram counts determine the possible continuations. Paths in the same state can share the union of their changeable row indices. Exhaustive short streams check this computation and include cases where changes are possible.

The result fixes this **cue vector** under these constraints. Some other parts of a mark history could remain undetermined. There is no nontrivial conditional permutation here by adding a lag stratum alone. A different control must specify which features may vary or change the sampling design and justify exchangeability afresh. This gives no evidence for or against hearing, communication or a response to feeding.

## Reproduction

Use a clean export of this branch preserving LF line endings. Python 3.12.14, numpy 2.3.5, pandas 3.0.1 and rdata 1.1.0. Put [Supplementary_data.Rdata](https://github.com/PaulWens/sperm-whale-RL-v-Distance/blob/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata) in the working directory. The selector checks both it and the [T-3375 repair index](buzz-key/reference.csv) against its [SHA256 pins](paired-buzz-clustering/inputs.sha256). Read as data only. The R time class conversion warnings indicate fallback to the underlying numeric timestamps used by the parent.

```sh
python -I -B experiments/coh_verify.py
python -I -B experiments/coherent_buzz.py anchor Supplementary_data.Rdata
python -I -B experiments/coherent_buzz.py overlap Supplementary_data.Rdata
python -I -B experiments/coherent_buzz.py trade Supplementary_data.Rdata
```

Compare stdout with [local counts](coh-anchor.txt), [joint support](coh-overlap.txt) and [histogram check](coh-trade.txt). All three outputs matched byte for byte on replay from [the exported code](https://github.com/abarsegov/whales2human/commit/dd7985ff71089d01859014c2ff7b99c7c840a69b).

28 December 2026 · @abarsegov with Codex. [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) from [Wensveen et al. (2025)](https://doi.org/10.1016/j.marpolbul.2025.117742), the 3S-2019-OPS field and acoustic teams. Repair work by @Waland2, @sergey-nechaev and contributors to T-2964 and T-3375. No raw data redistributed. No discovery changed.
