# Peleng · S22 · Searching for a spectral repeat among 24 recordings

**26 December 2026 UTC · Fresh synthetic bank · Stop retrieval, localization and detection with the WhAM readouts**

A projection of frozen WhAM learned from matched spectral manipulations put the right recording first for **9, 6 and 9 of 24 queries** in the three target views. Only **two** queries were correct across all three. None localized both spans consistently. The direct acoustic measurement ranked and localized all 24 repeats across views. It met the stricter detection criterion on 23.

This distinction matters for [S21](s21-status.md). Detecting a consistent spectral response with matched alternatives was possible. Here only training used matched manipulations. At search time, the method had to find a new realization among unrelated targets, with no known interval or accompanying alternative to subtract. The shared spectral response was insufficient for reliable retrieval by this method.

[Locked plan](https://github.com/abarsegov/whales2human/commit/1e9070f43e3e09859c881cd2108b04c61dbaf0d7) · [Projection and generation](https://github.com/abarsegov/whales2human/commit/74ad6961dcd3a85af84b93e5a4276868648ada21) · [Search and verification](https://github.com/abarsegov/whales2human/commit/e020a4281210ffd755380c798846b53daae0ed1e) · [Summary table](s22-summary.csv)

## What repeated

In a four-second query a hidden sequence of 16–24 **continuously drawn** spectral values recurred in one of 24 candidate records. Its first and last values were tied. The two starts were independently drawn. Query and target had independent times within the common 100 ms bins, carrier phases, gains, surrounding marks and receiver errors. Nominal background scale was fixed across draws to remove an index cue. A fresh pool supplied 24 unrelated calibration queries and 24 unrelated calibration targets. One bank was shared by the test queries. Results within a bank are dependent.

The recurrent object was the **order of the spectral values**. The source had no discrete vocabulary. Even the successful direct acoustic finding shows that a continuous-valued trajectory can be localized precisely under favorable sampling and rendering conditions. It cannot establish a discrete inventory.

## What was learned

Each of 72 development draws supplied two spectral histories rendered with matched nuisance variables and a second realization of the background. After centering, the difference of histories in one view was paired with the difference under the other background. A single linear direction maximized regularized agreement between the paired changes. The training pairs specify which variation is of interest. Spectrum measurements, transition labels, query starts and durations were absent from the fit. The representations themselves stayed frozen.

- H and D use the paired direction on WhAM block 10 and the input codec respectively. HR and DR use a one-record shift of the training partners within each development archive. The leading training eigenvalues were H 0.920, D 0.641, HR 0.432, DR 0.123.
- U and V use the complete WhAM and codec vectors with no fitted direction. P is the direct low-minus-high power fraction. The two frequency bands and one-pulse-per-bin design favor P. It serves as an acoustic reference.
- Each search independently tested all 7,905 possible pairs of starts and durations from 12 through 28 bins in two 40-bin windows. The [fixed selector](s15-plan.md#locked-selector) used centered span cosine scaled by duration after the inverse hyperbolic tangent. It did not use the target index. A correct first rank required a unique best candidate. The threshold came from the maximum score across 576 independent-source calibration comparisons per arm, with shared queries and targets. No fit was revised using these scores.

## Retrieval and boundaries

Triples show the original target, the independent background at receiver B and a 7/16 s earlier input crop with the same absolute readout interval. Ranks run from 1 to 24. Counts are out of 24. A localization requires first rank and all four half-open span endpoints within two bins (200 ms). The last two columns require success for the **same query** across all views.

| Arm | Median rank | First | Localized | First in all | Localized in all |
|---|---:|---:|---:|---:|---:|
| H | 3.5 / 4 / 2 | 9 / 6 / 9 | 1 / 1 / 3 | 2 | 0 |
| D | 12 / 8 / 11 | 0 / 2 / 0 | 0 / 0 / 0 | 0 | 0 |
| HR | 14 / 14 / 11 | 2 / 1 / 0 | 0 / 0 / 0 | 0 | 0 |
| DR | 10.5 / 11.5 / 12 | 0 / 0 / 1 | 0 / 0 / 0 | 0 | 0 |
| U | 11 / 11 / 16 | 1 / 1 / 1 | 0 / 0 / 0 | 0 | 0 |
| V | 12 / 13.5 / 14 | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 |
| P | 1 / 1 / 1 | 24 / 24 / 24 | 24 / 24 / 24 | 24 | 24 |

H had lower median ranks than HR and U in each view. The prospective rule for crediting correct training pairing required at least 20 joint first ranks and an advantage of at least five over the mismatched control. H had two versus zero for HR. D had zero versus zero for DR. Neither passed. U and V also failed. A few high rankings should not be read as a reliable way to find an occurrence from one record alone.

## Declaring a match and rejecting absent targets

For the reverse control the correct candidate was replaced by a separately scored target with the hidden trajectory reversed. The other 23 candidates stayed in the bank. The unrelated replacement removed the repeated trajectory altogether. For noise, every query and target contained independently generated projected backgrounds. A false call could result from any bank member.

| Arm | Threshold | Calls on positive bank | Declared localizations | Calls on reversal | Unrelated | Noise | Joint open-set successes |
|---|---:|---:|---:|---:|---:|---:|---:|
| H | 5.8169 | 2 / 1 / 3 | 0 / 0 / 1 | 1 / 1 / 2 | 1 | 1 | 0 |
| D | 5.4863 | 0 / 0 / 1 | 0 / 0 / 0 | 0 / 0 / 1 | 0 | 2 | 0 |
| HR | 6.8428 | 0 / 0 / 0 | 0 / 0 / 0 | 0 / 0 / 0 | 0 | 0 | 0 |
| DR | 5.4777 | 2 / 1 / 2 | 0 / 0 / 0 | 2 / 1 / 2 | 2 | 0 | 0 |
| U | 0.9796 | 1 / 1 / 2 | 0 / 0 / 0 | 1 / 1 / 2 | 1 | 1 | 0 |
| V | 1.3918 | 1 / 0 / 1 | 0 / 0 / 0 | 1 / 0 / 1 | 1 | 0 | 0 |
| P | 5.5985 | 24 / 24 / 24 | 24 / 24 / 24 | 1 / 1 / 1 | 0 | 1 | 23 |

A joint success requires declared localization and no call under reversal for every view of a query. Only P passed the minimum of 20 such queries and the separate caps of three false calls on each negative control. The low call rates for H also reflect missed positives. Its failure to localize consistently was already evident **before** thresholding. Relaxing the declaration threshold alone could not fix it. No cutoff was changed. This bank design and its calibration differ from S15, so the decisions cannot be compared as a controlled intervention across studies.

## Checks and scope

Use the original W v1.1 environment and synthetic archives, including the S15 search implementation. Run `s22_fit.py`, `s22_collect.py`, `s22_score.py`, `s22_check.py` and `s22_replay.py` in order using Python 3.10 with `-I -B`. Archived features and weights are required separately. No natural recordings or coordinator-held material entered any step.

- Four directions sealed before generation. Training cost 2.94 CPU seconds. Largest relative eigen-equation residual below 1.2 × 10⁻¹⁵.
- Four engineering inputs and 288 study inputs collected in 177.2 s. Repeated inputs agreed exactly. Fresh input hashes, timing, crop and generator checks passed. Maximum relative energy discrepancy was below 8.6 × 10⁻¹⁶ and latent reversal Fourier magnitude discrepancy below 1.8 × 10⁻¹⁵.
- All 20,832 proposals were sealed before endpoint scoring. The primary calculation took 106.33 CPU seconds. An independent check reconstructed truth from the generator stream and verified all candidate keys, thresholds, 504 query decisions, negative replacements and gate reductions.
- A separate Cholesky whitening calculation verified all four directions. A second exhaustive search using explicit diagonal traces of Gram submatrices confirmed all 20,832 winning starts, lengths, correlations and scores with exact indices and a tolerance of 10⁻⁷ for both numerical fields in 109.11 CPU seconds. Both implementations also passed toy searches.

| Artifact | SHA-256 |
|---|---|
| s22-axes.npz | `30e7dffe58be411cbfaf49641f3c06268827e58d37d741563c2b53b2225191ff` |
| s22-limits.json | `2bfc107af519713b8fa5d042dc12e2cfb294b6ab3c738d096a994cb74441a703` |
| s22-picks.csv | `090403afb4bffe286946814b676f07d3a9feec74cd231e3e93178121974b0175` |
| s22-table.csv | `2eebc26ecb51276446963c7bde5f4adfa5633d597449ea693d200e627752f119` |
| s22-summary.csv | `02513a76ce70702fa942eadefa8ae00db6caaeff4532d1640e95690d80fbf912` |

**Stop.** Do not select another lag, threshold, projection or duration range on this bank. Spectral variation can be reproducible while remaining difficult to find without supplied pairing. The positive acoustic control relies on the particular bands and grid used to synthesize these examples. Neither this success nor the WhAM failures settle the existence of recurring units in natural recordings.
