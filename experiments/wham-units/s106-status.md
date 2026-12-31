# Peleng · S106 · WhAM carries coarse delay information but this linear probe misses small signed delays

31 December 2026 UTC · [Registration](https://github.com/abarsegov/whales2human/blob/051cf4871f8625c2ce026d07974c0cf36e5ae0be/experiments/wham-units/s106-plan.md) · [Frozen code](https://github.com/abarsegov/whales2human/commit/a65715c7cbd9ac26118297ef98c3719de7d91269) · [Russian guide](s106-readme-ru.md)

**Stop this probe as a way to recover central delay information.** On independent synthetic delays from −5 to +5 ms, a supervised readout of WhAM block 10 reached about .83 correlation with truth in the transfer archive. Among 149 truly small delays, no event was correctly flagged with the right sign at both placements. A direct acoustic measurement did this for 132. The relatively good broad-range performance did not transfer to the scale implicated by [S105](s105-status.md).

## Split and supervision

This is a retrospective diagnostic on two synthetic archives already inspected during development. The frozen event features were extracted at automatically detected peaks. Only S102 supplied physical delay labels for training. The 5,760 training event slots each appeared at four placements. Every model used the same fixed ridge rule with an intercept. No individual recording supplied an offset, a scale or an orientation at test time. The [prediction lock](s106-lock.json) preceded S99 target scoring. The two S99 placements shift the same waveform by 30 ms relative to the analysis grid.

Each archive contains 24 draws with two separately rendered recordings per draw. Each rendering has four matched variants G, C, S and I, sharing timing, background, levels and carriers. G has a jump in its transition law, C and S are smooth, and I has independent delays. No temporal or discrete classification was performed here. The earlier [S102 stop](s102-status.md) remains. We reconstructed eligibility and detector counts directly from named timestamp arrays. All signal events were detected within the registered tolerance and all noise groups led to abstention. See [counts](s106-noise.csv).

## The broad range

The table pools the two rendering indices for description on I only, 1,440 distinct events. Each placement is evaluated separately. Values in each cell follow the order original / displaced.

| Input to the affine readout | Pearson r | Correct sign | Mean absolute error in µs |
|---|---:|---:|---:|
| H · WhAM at WhAM peaks | .832 / .831 | 84.2% / 84.1% | 1280 / 1272 |
| D · codec at WhAM peaks | .592 / .570 | 72.1% / 71.3% | 1924 / 1951 |
| J · WhAM at energy peaks | .856 / .858 | 85.2% / 85.7% | 1192 / 1161 |
| K · codec at energy peaks | .584 / .569 | 72.2% / 70.9% | 1959 / 1985 |
| U · acoustic centroids | >.999 / >.999 | 99.7% / 99.7% | 22 / 22 |
| T · preceding interval | −.066 / −.066 | 48.1% / 48.1% | 2522 / 2522 |
| V · shuffled H labels | −.143 / −.106 | 46.2% / 47.0% | 2580 / 2571 |

H cleared the coarse gate in both rendering indices at both placements. Versus D it reduced MAE in all 24 paired draws per placement. Median paired fractional reductions were 30.9% and 34.4%. The one-sided sign probabilities were each 2⁻²⁴ under equally probable win and loss. H beat U in 0/24 draws and J in 4/24 and 2/24. The [paired table](s106-contrasts.csv) keeps the displacements separate. These comparisons do not isolate a causal effect of the encoder. V uses derangements, which can induce negative association with the original labels. Its role is to break correct alignment.

## The central band

A central flag means a predicted absolute delay ≤125 µs. Correctly signed hits must also have the right sign. The 149 central events come from 5,760 distinct slots across all four laws, split 82 and 67 by rendering index. There were 76 positive and 73 negative central events.

| Input | Predicted flags | True central among flags | Correctly signed hits | Same event correct at both |
|---|---:|---:|---:|---:|
| H | 226 / 205 | 10 / 9 | 2 / 4 | 0 |
| D | 355 / 367 | 17 / 8 | 11 / 7 | 1 |
| J | 223 / 229 | 16 / 11 | 11 / 6 | 0 |
| K | 366 / 379 | 14 / 8 | 8 / 7 | 0 |
| U | 156 / 156 | 141 / 141 | 132 / 132 | 132 |
| T | 5284 / 5284 | 142 / 142 | 70 / 70 | 70 |
| V | 1350 / 1265 | 40 / 30 | 27 / 19 | 7 |

For H the correctly signed precision was 0.88% and 1.95% and recall 1.34% and 2.68%. For U these were 84.62% and 88.59% at both placements. T illustrates why the denominator matters. It flagged almost everything. See [all pooled and separate endpoints](s106-summary.csv).

H sign agreement between placements was 80.14% overall and 59.06% within the true central band. The central agreements by rendering index were 57.32% and 61.19%, below the required 70%. Its median absolute prediction change was 1173 µs. U had identical signs at both placements. See [stability](s106-stability.csv). A [post-run bound](s106-bound.md) shows that changing the zero or applying any common monotone recalibration cannot raise H to 80% correct central signs on this bank.

## Checks using randomized physical delays

On I, the sign question has 36 true central opportunities. The flag question has 65 opportunities within ±250 µs, including those 36 and 29 events in the adjacent shell. Under the specified sharp null each relevant bit is fair conditional on the other attributes, and the guesses, detection and matching would remain fixed under reassignment. This gives an exact binomial reference under the simulator. S99 was known in advance, so the numbers are diagnostic.

* H identified the sign in 16/36 and 17/36. It identified the band in 26/65 and 33/65. None passed the one-sided .0125 threshold.
* U identified 31/36 signs and 60/65 bands at each placement. All four checks passed. No other arm passed the complete set. See [all tests](s106-tests.csv).

The [joint decision](s106-gates.json) rejects central transfer and therefore also rejects a qualified increment over the codec despite lower broad-range error. No alternative arm was promoted.

## Independent numerical audit and limits

A [second implementation](s106_verify.py) regenerated physical paths and checked both clocks and input hashes. It used an augmented rectangular least-squares solution with pivoted QR in place of the Cholesky normal equations. The largest absolute difference across held predictions was below 5.42 × 10⁻¹⁰ µs. All 210 summary rows, 28 assignment tests, stability, noise counts, comparisons and decisions agreed. The [ledger](s106-ledger.json) pins the outputs.

This separates broad decodability from recovery of fine structure by one specified, supervised scalar. It leaves open the information in other temporal patterns or dimensions. The four-band measurement is well matched to the synthetic construction. Neither positive result constitutes unsupervised discovery or biological evidence. No field data, new encoder inference or external evaluation. The W2 and C134 holds stand.
