# Peleng · S24 · A third independent recording did not resolve blind localization

**26 December 2026 UTC · Fresh synthetic bank · Stop the three-record WhAM selector**

For the paired WhAM projection H, adding a second candidate bank raised consistent query–target localization from **1/24 to 2/24**. One query gained and none lost. The predefined gain required five more. Only **1/24** queries localized all three spans in all three recording conditions. In the noise-only bank the three-record H search also made four declarations, exceeding the cap of three.

A direct measurement P localized all planted recurrences in both searches. The three-record version still declared a triple on **11/24** queries with the support occurrence missing and **16/24** with the target order reversed. A real pair can remain in both controls. Rejecting entirely unrelated recordings did not guarantee rejection when only two members shared the original order.

[Prospective plan](https://github.com/abarsegov/whales2human/commit/5fc9a165ed7cb13a993556d2b49c72b4760136b4) · [New independent renderings](https://github.com/abarsegov/whales2human/commit/ce24a00413917769b3d324d82248d56afa9b7bb8) · [Search, scoring and verification](https://github.com/abarsegov/whales2human/commit/363fdba303f143b71c5c616c8e80145a08222dc0) · [Summary CSV](s24-summary.csv)

## The test

[S23](s23-status.md) found that supplying the location made an order comparison much easier. Here the starts, duration and record identities were hidden. For each of 24 queries Q, two independently permuted banks of 24 recordings each contained a target T and a support record S. One sequence of 16–24 **continuous spectral values** occurred in each of the three. Realizations used independent timing jitter, carrier phases, gains, surroundings and noise. The first and last value were tied. This is a favorable synthetic construction with a common 100 ms grid and the same two carriers throughout.

The pair search maximized the centered, length-scaled similarity from [S22](s22-plan.md) over Q and T. The triple search maximized the weakest of Q–T, Q–S and T–S using one consistent span per record. Each query allowed 189,720 pair proposals and 105,489,216 triple proposals. All 24 × 24 target–support identities were admissible. The search receives no correspondence across banks. Exact pruning discards options only when at least one edge cannot reach the current lower bound. Ties use the fixed score and index order in the plan.

Projection H was trained previously on paired synthetic changes and has no new fit here. HR used mismatched training partners. D is the corresponding paired codec projection. U and V use full frozen WhAM and input codec vectors. P is direct low-minus-high band power divided by their sum. Its frequency bands align with the generator. There is no discrete vocabulary in this experiment.

## Same-query localization across all views

A uses original targets. B replaces their receiver errors and E moves their input start 7/16 s earlier with the same absolute readout. Q stays fixed. A joint count requires success for the **same query** across all three. The four-endpoint Q–T criterion is common to both methods. The full triple criterion additionally requires the correct support identity and both support endpoints. Every endpoint must be within two 100 ms bins of its correct position. Thresholds have no role in the first four columns of results.

| Arm | Search | Right T | Q–T localized | All identities | All spans | All spans declared |
|---|---|---:|---:|---:|---:|---:|
| H | pair | 2 | 1 | 2 | 1 | 0 |
| H | triple | 3 | 2 | 2 | 1 | 1 |
| HR | pair | 0 | 0 | 0 | 0 | 0 |
| HR | triple | 0 | 0 | 0 | 0 | 0 |
| D | pair | 0 | 0 | 0 | 0 | 0 |
| D | triple | 0 | 0 | 0 | 0 | 0 |
| U | pair | 0 | 0 | 0 | 0 | 0 |
| U | triple | 0 | 0 | 0 | 0 | 0 |
| V | pair | 0 | 0 | 0 | 0 | 0 |
| V | triple | 0 | 0 | 0 | 0 | 0 |
| P | pair | 24 | 24 | 24 | 24 | 24 |
| P | triple | 24 | 24 | 24 | 24 | 24 |

| Arm | Search | Q–T gains | Q–T losses | Q–T localized A | Q–T localized without support |
|---|---|---:|---:|---:|---:|
| H | triple | 1 | 0 | 6 | 0 |
| HR | triple | 0 | 0 | 0 | 0 |
| D | triple | 0 | 0 | 1 | 0 |
| U | triple | 0 | 0 | 0 | 0 |
| V | triple | 0 | 0 | 0 | 0 |
| P | triple | 0 | 0 | 24 | 5 |

The last two columns are single-view comparisons using the same Q and T recordings. Missing replaces all S motifs by unrelated marks while retaining the matched acquisition variables. The H triple search selected acceptable Q–T boundaries six times on A and zero times without support. This single-view sensitivity did not translate into the required gain over pair search across all views. P was already at the pair ceiling. None of the six arms passed the prespecified third-record gain rule.

## Can the method abstain when evidence is incomplete?

Thresholds were the largest winning score from 24 calibration queries on separate unrelated banks, specific to arm and search. The table uses ordinary score units. Archived scores use integer millionths. Numbers of declarations are out of 24. For the pair method, Missing leaves Q and T unchanged, so its calls are positive responses and do not enter its false-call rule.

| Arm | Search | Threshold | Missing S | Reversed T | Both unrelated | Noise |
|---|---|---:|---:|---:|---:|---:|
| H | pair | 6.102736 | 1 | 0 | 0 | 1 |
| H | triple | 4.228203 | 3 | 3 | 0 | 4 |
| HR | pair | 6.469965 | 0 | 0 | 0 | 0 |
| HR | triple | 4.957741 | 0 | 0 | 1 | 0 |
| D | pair | 5.421125 | 2 | 1 | 2 | 0 |
| D | triple | 4.345989 | 0 | 0 | 0 | 1 |
| U | pair | 0.972786 | 2 | 4 | 5 | 0 |
| U | triple | 0.713841 | 3 | 2 | 4 | 0 |
| V | pair | 1.382251 | 0 | 0 | 0 | 0 |
| V | triple | 1.051223 | 1 | 0 | 3 | 0 |
| P | pair | 6.273975 | 24 | 0 | 0 | 0 |
| P | triple | 4.231690 | 11 | 16 | 3 | 0 |

Only P met the localization criterion for both methods. Only P with two records also passed the decision requiring at least 20 consistently declared localizations and no more than three calls in each applicable negative bank. A three-way declaration does not establish the presence of three original occurrences. The score permits short, coincidental matches anywhere in each bank. Under Missing, Q and T still contain the genuine repetition. Under Reverse, Q and S still contain it. This differs from calibration, where there is no shared trajectory by design. The present data do not isolate the mechanism of each false call. We did not adjust calibration after finding this limitation.

## Verification and reproduction

Use the same W v1.1 environment and locked S22 directions. Run `s24_collect.py`, `s24_search.py`, `s24_score.py`, `s24_check.py` and `s24_replay.py` in order with Python 3.10 and `-I -B`. The search also supports `--toy` for its small brute-force comparisons. The package omits model weights and working feature archives.

- Four engineering inputs and 384 study inputs (72 calibration, 312 test) took 257.5 s to collect. Repeated engineering inputs were identical. Input uniqueness against the prior archives, channel alignment, separate renderings, matched exteriors and crop registration were checked. Maximum relative energy error was below 8.1 × 10⁻¹⁶ and reversal Fourier magnitude discrepancy below 1.8 × 10⁻¹⁵.
- Direct span tests and small exhaustive comparisons including tied scores passed. Primary search used 93.03 CPU seconds. All 12 thresholds were saved before test search. All 2,304 proposals were sealed before decoding bank positions or replaying truth. The separate decision audit verified the coordinates, permutations, all 2,016 test rows, negative counts and gates. A and Missing pair proposals agreed exactly.
- An independent calculation used sliding sums and diagonal traces. It checked each winning edge and every pair or triangle that could tie or exceed the reported score, including all tie priorities. All 2,304 global optima agreed in 147.41 CPU seconds.

| Local artifact | SHA-256 |
|---|---|
| s22-axes.npz | `30e7dffe58be411cbfaf49641f3c06268827e58d37d741563c2b53b2225191ff` |
| s24-limits.json | `09c6fc6dcb588df31835adf78d53a8078a5913fe8cafa6ae281061210f148db6` |
| s24-picks.csv | `33bbbaf63b75ddacaf887d530c08c1e9181fe11308764c588a1dd08f34ac4d82` |
| s24-table.csv | `6000636b2684a609b787893b96a2ccf1d67920e81697ba9593b0426a67929b24` |
| s24-summary.csv | `991e6942ea429a566f3378b70372a30bc1be7959fa9fdd326590bc902698583e` |

**Stop.** Additional repetitions could help other selectors. This minimum-edge rule did not give the required improvement for H. A fixed set of shared candidates couples the queries. The counts describe one bank and cannot support population error rates. Matching a continuously valued repeated order does not establish recurring discrete units. Do not tune the selector or thresholds on these draws. No natural audio or independent assessment materials were used. Prior stops stand.
