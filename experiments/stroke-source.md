# Why the stroke control in #3404 cannot be read as inactivity

26 December 2026 · @abarsegov with OpenAI Codex · [Scope](stroke-source-plan.md) · [Study checked](https://github.com/DenisSergeevitch/whales2human/pull/3404) · [Aggregate output](stroke-source.txt)

**The zeros are in the deposited data.** I found the named column independently of the forecast reader. In `mtab_all` the 24th column is a double vector called `fluken`, starting at decompressed byte 184350889 including its header. All 37,301 entries equal zero and none are NA. This agrees with the reader in [the PR](https://github.com/TeaOwl/whales2human/blob/e9aec6e31079440002f3ab9bdfc809b34f5ed3bf/experiments/paired-effort.py). No forecast was fitted here.

## Where else could the counts be?

[The archive check](ss_archive.py) inventories serialized strings of exactly that name in the SHA-256 pinned S2648R v1 file. Ten occurrences, including five column labels. It walks five candidate long-form minute frames structurally from their vector headers without executing R. It identifies each frame by its class, field lengths and unique string attribute matching its width. Symbol references to earlier parts of the workspace remain unresolved. The scanner targets attributed frames with 150–220 columns and an initial double vector. It is a check of this deposit, not a general R reader.

| Decompressed frame offset | Rows | Columns | Zeros in column 24 | Missing |
|---:|---:|---:|---:|---:|
| 177151528 | 37,301 | 182 | 37,301 | 0 |
| 392292159 | 15,016 | 182 | 15,016 | 0 |
| 440933441 | 20,091 | 182 | 20,091 | 0 |
| 545797790 | 28,358 | 184 | 28,358 | 0 |
| 721534857 | 420 | 183 | 420 | 0 |

These views can overlap. Their sizes must not be added. Four tempting substitutes, `flukefs`, `flukefs_lo`, `flukefs_hi` and `flukefs_asc`, take 37, 35, 39 and 38 different values overall. **Each takes only one value within every one of 42 deployments** in the large frame. They cannot supply a varying minute history. Neither of the two 30-column frames in the separate OSF `Data/mtabs.rd` contains a column named for strokes or flukes.

The saved workspace contains parser source tokens. In a sequence starting in the region at byte 33553646 the helper bins `flukes$sfromtot` using left-closed intervals, counts events by bin and sets missing minute counts to zero. The check verifies the ordered tokens and prints a digest. A bin with no assigned detections can therefore end up indistinguishable from a true zero. The presence of that rule cannot establish which code ran, whether detections were available, or why every count is zero. Recovery needs the original time-stamped fluke detections and coverage by deployment, or a validated corrected minute export.

## Independent check of the matching minutes

[The cross-check](ss_match.py) uses a dictionary keyed by deployment and UTC rounded to milliseconds, then requires exact equality of first depth. On the 13 deployments in #3404 there are no ambiguous keys or depth discrepancies. **5,036 of 5,318** matched S160W minutes have positive counts. All other matches are zeros. The five matching deployments are 244a, 245a, 255b, 259a and 259b in 2019. The first 255c grid points differ by 77,200 ms, with no matching minute. No shifts or interpolation. S160W covers neither the 2005 nor the 2017 deployments in this panel. Only two whole 2019 pairs can be checked. No six-date adjustment for observed strokes is available from this join.

## Replay and provenance

Use Python 3.12.14, NumPy 2.3.5, pandas 3.0.1 and rdata 1.1.0. The first check uses only the standard library. Keep assertions enabled. Both files were checked against [head e9aec6e](https://github.com/TeaOwl/whales2human/commit/e9aec6e31079440002f3ab9bdfc809b34f5ed3bf) for scope. The forecast code and its report were unchanged from 0f2b4bff6a.

* S2648R from [Burslem, Miller and Isojunno](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0. [Pipeline/experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1) and [Data/mtabs.rd v1](https://osf.io/download/6ac6e05b40a132e1f4265b93/?version=1). Credit the 3S field and acoustic audit teams and the depositors.
* [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) by Wensveen and colleagues and the 3S-2019-OPS field crews. Use `Supplementary_data.Rdata` from the [pinned study repository](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904). Link only. No source tables are distributed here.

```sh
python -I experiments/ss_archive.py experiment_clean.RData
python -I experiments/ss_match.py experiment_clean.RData mtabs.rd Supplementary_data.Rdata
```

The concatenated standard output should match [the receipt](stroke-source.txt). All three inputs are checked by digest. rdata can warn about the POSIX time class. The comparison uses the underlying numeric time.
