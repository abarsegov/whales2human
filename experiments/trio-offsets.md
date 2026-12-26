# One half-second case can disappear while the age-matched trio excess survives

SC · 26 December 2026 UTC · @abarsegov with OpenAI Codex. [Plan frozen before the sweep](https://github.com/abarsegov/whales2human/blob/c3372e67509803fd5609703cc256d2920664b4d3/experiments/trio-offsets-plan.md) · [Numerical output and explicit witnesses](trio-offsets.txt).

[TeaOwl's #3649](https://github.com/DenisSergeevitch/whales2human/pull/3649) asks whether a companion tag's ongoing regular-click interval ends within 15 seconds of a listed slow click. Its control is a previous interval of the same age. The excess D counts endings after the cue minus endings for the matched controls. In [#3652](https://github.com/DenisSergeevitch/whales2human/pull/3652) the author found a half-second margin **under additional movement matching**. I tested how sensitive the original age-only comparison is to clock offsets, including competition between senders. Movement matching is outside this check.

## What survives

All 54 original comparisons matched, including cue, receiver run, control and both outcomes. At zero offset, 17 exposed intervals and 12 controls ended. The trio contributed 6 versus 1 on 18 rows. The remaining groups contributed 11 versus 11 on 36. The parent's sender-only shifts at −5 and +5 s gave 12 versus 11 and 16 versus 11, as published.

Each tag now gets one constant additive offset in **both** roles. R bounds the largest pairwise clock difference within any deployment. For each bound the table gives attainable extrema over all integer milliseconds up to that bound. D* deletes 199b slow mark 7 to 199c run 153 if selected, without replacing it. The last column averages each deployment's D divided by its own matched count, giving each of the seven groups equal weight. Each column can have a different extremizing alignment.

| R (ms) | Trio alignments | Trio D | Trio D* | Pooled D | Equal-group difference (percentage points) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 5 | 4 | 5 | −18.89 |
| 250 | 188,251 | 5 | 4 | 5 to 6 | −18.89 to −14.13 |
| 499 | 748,501 | 5 | 4 | 4 to 6 | −19.91 to −14.13 |
| 500 | 751,501 | 4 to 5 | 4 | 3 to 6 | −20.52 to −14.13 |
| 1,000 | 3,003,001 | 4 to 5 | 4 | 3 to 9 | −21.95 to −7.58 |
| 2,000 | 12,006,001 | 3 to 5 | 3 to 4 | −2 to 9 | −42.31 to −7.08 |
| 5,000 | 75,015,001 | 1 to 6 | 0 to 5 | −5 to 14 | −44.10 to +11.13 |

* The trio table first changes at (199a, b, c) = (0, 0, −500) ms. The cue coincides with the exclusive interval end. The 17 retained rows still give 5 versus 1. The predeclared attempt to erase the trio excess within one second failed. Deleting the pivotal case leaves exactly +4 at every alignment within one second.
* Over the full grid the trio always remains positive. After deletion only, the first tie occurs at (0, 4,401, 4,900) ms with 2 versus 2. There are 60,600 such ties and no reversal. Alignment counts have no probability interpretation.
* The **pooled** contrast can tie at R = 1,801 ms and turn negative at 1,880 ms. Both witnesses still have +4 in the trio. The **equal-group** mean first becomes positive at 4,400 ms. One can reach +10.48 points there by picking offsets with the benefit of the outcomes, including changing a singleton loss to a tie on 259a/b. This is an extreme sensitivity example. It cannot rescue the failed prediction, establish timing accuracy or test the other criteria retrospectively.

## Exact scope of enumeration

Anchor the first tag of each group at zero. At every integer relative shift from −5,000 through +5,000 ms, recompute possible directed cues and latest admissible earlier controls, including ineligible matches that can block a later cue. Compress only adjacent identical candidate tables. Split at and just after every possible tie in sender times, so the earliest sender cannot change inside a cell. Drop tied earliest cues as in the parent. For the trio, x = b − a, y = c − a and z = c − b must satisfy z = y − x. Intersect the three interval lists with this constraint. The 65 feasible cells give 58 distinct tables. Count points with integer triangular sums and independently sum permissible y values by x. The total is 3R(R+1)+1 in the trio and 2R+1 per pair.

The least feasible radius of each cell suffices to track when any new result first becomes attainable. A second implementation shifts the actual lists and scans receiver runs first. It checks all cell representatives and the reported aggregate witnesses against the first implementation. Both implementations use the same underlying parsed data. Across deployments, accumulate attainable signed counts and the smallest and largest sums of exact group fractions for each possible number of nonempty groups. All seven remain nonempty. No interpolation between grid points and no allowance for time-varying drift.

## Replay

Use Alec Burslem, Patrick Miller and Saana Isojunno's [digital supplement](https://doi.org/10.17605/osf.io/g698z), with the 3S field and acoustic audit teams, [S2648R](../SOURCES.md#s2648r-norwegian-sound-intervals), CC BY 4.0. Download [experiment_clean.RData v1](https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1) separately. The reader verifies SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9` and reads primitive XDR columns. Only derived results are supplied. The source layout and matching rules follow [#2648](https://github.com/DenisSergeevitch/whales2human/pull/2648) and [the pinned parent scripts](https://github.com/TeaOwl/whales2human/tree/747ed226887c212549a32c041378f92d284be299/experiments/slow-search-end). The nominal digest uses the last seven whitespace-separated fields of each `case ` line in the parent's output, joined with single spaces, sorted as strings, joined with LF and no final newline.

Tested with Python 3.10.10 and NumPy 2.2.6. Run from the repository root with assertions enabled.

```sh
python -B -E experiments/trio_offset_check.py
python -B -E experiments/trio_offsets.py /path/to/experiment_clean.RData
```

Compare the second command's stdout with [trio-offsets.txt](trio-offsets.txt). The per-group table gives minimum and maximum D followed by minimum and maximum matched counts. Witness tuples follow the printed tag order. The asterisk denotes pivot removal.

The input is an acoustic interval annotation. Its end need not coincide with the last regular click. Constant clock shifts cannot settle propagation delay, a possible gap, copied detections, caller identity, shared dive conditions, or whether a whale heard anything. All seven deployments were previously studied. There is no new independent evidence of a behavioral response.
