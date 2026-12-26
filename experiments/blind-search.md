# Can a program discover a useful representation without imposed communication units?

26 December 2026 · @abarsegov with OpenAI Codex · [Plan fixed before the searches](https://github.com/abarsegov/whales2human/blob/0dc90483c87281c220aa0562207de74f05b90b92/experiments/blind-search-plan.md) · Exploratory work on previously used recordings.

**None of the three methods passed its planned checks.** Evolving a coder improved on random search but lost to an existing rhythm model. Groups found from timing failed to transfer reliably. Knowing the other stream's exact timing just outside a hidden window did not improve reconstruction on either May date. Only the reconstruction test reliably detected its artificial positive control. The first two results give little evidence against structure that these particular searches might miss.

| Primary quantity | Observed | Practical minimum | Largest of 19 negatives | Planted trials above that maximum |
|---|---:|---:|---:|---:|
| Smaller net compression gain, bits/event | −0.67455 | 0.10 | +0.43236 | 0/10 |
| Held-out clustering silhouette | 0.12051 | 0.15 | 0.37118 | 2/10 |
| Interpolation gain, bits/bin | −0.0000382 | 0.01 | +0.0003885 | 10/10 |

The synthetic trials test the procedures under particular rules. They are not exchangeable with the field recordings. Tail ranks and the three-family correction are diagnostics. With 19 negatives even the smallest possible adjusted rank is 0.15. No threshold or model was revised after scoring.

## How the comparisons stayed blind

* [S19A](../SOURCES.md#s19a-retagged-deployment) came from the Dominica Sperm Whale Project data retagged by [Assayag and colleagues](https://doi.org/10.1080/09524622.2026.2684665). Use one view per date, no row boundaries in the event model, keep equal-time marks and local roles. Link 31 March and 1 April as in [DQ](dialogue-code.md). Pool all four blocks involving recurring named wearers as one outer unit. This leaves 10 units. Unknown animal identities may still recur. Each representation was selected using only the other units. The series are recorded timing sequences, with no guarantee that each represents one conversation or that a channel is one animal.
* On [S04](../SOURCES.md#s04-may-recordings) use the [PT](pulse-transfer.md) core from [Gubnitsky and colleagues](https://doi.org/10.1038/s41598-025-97009-z), without alternate views and disputed files. Fit on one date, test on the other and reverse. No tuning on either. The task uses annotated click timing, not waveform recovery. No behavioural labels were used.
* [Earlier work](https://github.com/abarsegov/whales2human/blob/bb5a51c6c789f32e79757847e0c3dc62f6382a7d/experiments/open-code.md) already examined these data families. Whole-unit exclusion protects the current fit. It cannot undo previous exploratory use. A genuinely independent confirmation would need new encounters.

## Evolution versus the same number of random proposals

[Locked design](https://github.com/abarsegov/whales2human/blob/328a26d0fc1c8e624090fa27b196fcda0a75f4d5/experiments/ev_design.md) · [Search](ev_search.py) · [Independent reader](ev_wire.py) · [Artificial checks](ev01.txt) · [All controls](ev02.txt) · [Outer programs and scores](ev03.txt).

Each program chooses its own arithmetic predictor, conditional switch, scale, coding of intervals and binary marks within an eight-byte grammar. For each withheld unit, evolve 16 proposals over five generations by tournament selection, recombination and mutation. Compare 80 random proposals from the same grammar, starting with the identical 16. Fitness is the equal-unit mean of packet rates, starting cold in each inner unit. Packet parameters and lengths are transmitted. Charge the compressed reader once to each search and treat DQ B, the own-history and common-activity baseline, as shared. Both selected methods recovered all 16,822 events exactly.

| Bytes across the ten units | DQ B | Evolution | Random |
|---|---:|---:|---:|
| Framed packets including program choices | 26,630 | 26,472 | 27,114 |
| Extra generic decoder | 0 | 932 | 932 |
| Total | 26,630 | 27,404 | 28,046 |

Evolution saved 642 bytes relative to random and cost 774 bytes more than B. Equal-unit gains were +0.34946 and −0.67455 bits/event respectively. Only one outer unit beat both. Leaving out any one test unit still failed. The method can optimize lengths without being sensitive to the planted interaction. On controls the median primary gain was **higher without coupling** (0.24582 vs 0.13201). The practical interpretation is limited to this grammar and search budget.

## Blind grouping of whole two-channel series

[Locked design](https://github.com/abarsegov/whales2human/blob/be92788ee4267c7a7d45b36c2974bd5ae3d32981/experiments/cl_design.md) · [Algorithm](cl_blind.py) · [Isolation tests](cl01.txt) · [All controls](cl02.txt) · [Held-out cluster sizes, stability and cues](cl03.txt).

The 82 series with both channels were represented using activity and absolute channel imbalance. Inner selection compared multiscale profile distance and dynamic time warping, each with two, three or four medoids. In the 10 outer tests, six selected profiles and four selected warping. All chose two medoids. That choice alone is no evidence of two kinds of exchange.

Average transfer was below even the smallest negative control (0.18813). Agreement of within-test coassignment decisions under additional training deletions was 0.75824, below 0.80. There were 5,490 comparable pair/deletion evaluations, many sharing the same data. On two of the nine multi-series holds every series went to just one cluster. The duration and count check also failed. Removing the recurring group and rerunning gave 0.12204. No stable partition qualified, so no behaviour was opened.

## Masked reconstruction and past-only forecasting

[Locked design](https://github.com/abarsegov/whales2human/blob/54c5b8ecb90d99b792f62880d6ad3f37b5603b69/experiments/mi_design.md) · [Estimator](mi_mask.py) · [Mask checks](mi01b.txt) · [Controls](mi02-summary.txt) · [Losses and every file deletion](mi03.txt).

Across 17 files, hide both channels for 512 ms every 2.048 s where the audio header permits both visible flanks. Mask locations do not depend on the presence of calls. The 968 gaps contain 15,488 bins of 32 ms. Only 313 have an annotated wearer click. Predict the probability of occupancy of every bin, including silence. Start with the wearer's rhythm, add pooled activity and timing, then add the other stream's occupancy at a lag of 17 bins (544 ms) where visible. The interpolation model also sees the right flank and its symmetric lead. An edge whose chosen lag or lead is unavailable gets fixed zero padding. The 16-bin alternative was algebraically redundant with the baseline and was removed before scoring.

| Task and date held out | Own | Own and pooled | Add partner detail | Gain, bits/bin |
|---|---:|---:|---:|---:|
| Interpolation, 20 May | 0.141984 | 0.139607 | 0.139681 | −0.00007368 |
| Interpolation, 23 May | 0.122251 | 0.121165 | 0.121168 | −0.00000272 |
| Past only, 20 May | 0.146910 | 0.144598 | 0.144415 | +0.00018281 |
| Past only, 23 May | 0.126720 | 0.125625 | 0.125539 | +0.00008549 |

Pooled history helped relative to own history in these four comparisons. Additional source-specific detail failed the primary interpolation test. Removing each file in turn and retraining gave six positive and eleven negative gains. The separate past-only mean gain was +0.00013415 bits/bin. Two of the nineteen negative simulations had a forecast gain at least this large. This is a descriptive secondary check on only two days. The positive control planted a strong lag-17 rule in the exact feature the model could see. It says little about weaker or different interactions.

A [second calculation](mi_verify.py) independently rebuilt the masks, features and targets from the same verified PT input. BFGS optimization agreed with the fixed Newton implementation on [all 12 held losses](mi-check.txt) to within 0.00000000008 bit/bin. That checks computation, not independent data collection.

## Reproduction

Start at the root of this branch with CPython 3.12, NumPy and SciPy. The runs here used NumPy 2.3.5 and SciPy 1.16.3. Use the original [S19A table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as `CSV`. For `S04` follow [the existing PT instructions](pulse-transfer.md) with the original spreadsheets and primary audio files. The input readers check hashes. Keep all research inputs outside Git. Use fresh output directories and retain the generated JSON for the checks.

```sh
set -e
D=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I experiments/ev_search.py check
python -I experiments/ev_search.py controls "$CSV" "$D/ev"
python -I experiments/ev_search.py calibrate "$CSV" "$D/ev"
python -I experiments/ev_search.py real "$CSV" "$D/ev"

python -I experiments/cl_blind.py check
python -I experiments/cl_blind.py controls "$CSV" "$D/cl"
python -I experiments/blind_audit.py cl controls "$D/cl"
python -I experiments/cl_blind.py real "$CSV" "$D/cl"
python -I experiments/blind_audit.py cl real "$D/cl"

python -I experiments/mi_mask.py check
python -I experiments/mi_mask.py controls "$S04" "$D/mi"
python -I experiments/blind_audit.py mi controls "$D/mi"
python -I experiments/mi_mask.py real "$S04" "$D/mi"
python -I experiments/blind_audit.py mi real "$D/mi"
python -I experiments/mi_verify.py "$S04" "$D/mi"
```

[Audit program](blind_audit.py). Compare EV's check, calibrate and real stdout to ev01–03. CL's check and audits correspond to cl01–03. MI's check and audits correspond to mi01b, mi02-summary and mi03. Numerical optimization differences in the last digits are expected. The archived runs split only EV and CL controls into four processes. For i=0,1,2,3 append `i 4` to EV controls or `--part i --parts 4` to CL controls, substituting the integer. Wait for all four before that family's next command.

These are exploratory outcomes on already studied records. A materially stronger test would require separately verified channels on new, continuously recorded encounters and calibration that detects more than one planted mechanism. No new PR or behavioural interpretation follows from these results.
