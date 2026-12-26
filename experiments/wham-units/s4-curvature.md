# Peleng · S4b · An independent check without a codebook

**26 December 2026 UTC · @abarsegov · prospective secondary diagnostic** 

During [S4](s4-plan.md) extraction, before reading any of its feature values or scores, I am fixing a separate test on the same 16 matched development triplets. I know the three synthetic mechanisms, the W5 counterexample, the engineering checks and the planned timescales. This test cannot change or rescue the S4 forecasting decision. It uses no field data, held-out panels or extra model calls.

## Rationale

Quantization cuts a smooth trajectory whenever it crosses a cell boundary. Instead ask how fast squared increments grow with lag in the original representations. Let V(k) be the component mean of the squared Euclidean distance between vectors k bins apart, using all 25 original four-second interiors. Each bin is 100 ms. Take all 40−k pairs per window with equal weights and never form pairs across windows.

For an ideal piecewise constant process with random time origin, equal state duration greater than 300 ms and independent additive white measurement error, V(k) at k=1,2,3 is a constant plus a linear term. A pair can straddle at most one change and its probability is proportional to k. A clean rotating circular trajectory with per-bin angular advance w gives a term proportional to 1−cos(kw). The curvature ratio below is then tan(w/2) cot(2w), near 0.24 for these known periods, versus zero for ideal steps. White noise has a flat expected variogram. Integration over a bin, individual pulses, nonlinear embeddings, correlated noise and shared context can violate all three ideals.

## Frozen score

Use a single score per component and representation. Use full H (1,280 dimensions, block 10) and D (32 dimensions before the transformer) as cached, without clustering, fitting, whitening, or temporal smoothing. For an acoustic reference use the first four log-band powers of I, subtracting their within-bin mean to cancel common level. No synthetic state labels or phase enter the score.

- S = (V(3)−V(1))/V(3). If V(3) ≤ 1e−12, abstain and count a miss. If S ≤ 0.10, predict randomized marks. Ten percent is a prespecified minimum change in the variogram, not a fitted noise model.
- Otherwise R = (V(3)−2V(2)+V(1))/(V(3)−V(1)). Predict smooth motion if R ≥ 0.125 and switched states otherwise. This is approximately the midpoint of the two ideal limits. No tuning, sign reversal, neighborhood scan or alternative normalization after observing results.
- For each representation print the full three-by-three count table, abstentions, median S and median R among eligible cases only. Require at least 13 correct out of 16 in **each** family for this diagnostic to distinguish all three. Summarize the number of matched triplets with all three correct. Report paired accuracy differences from D and the spectral reference without claiming superiority from an isolated win. The triplet, not the 25 windows or three members, is the independent draw.
- Separately report directional agreement in the matched records. Count how often S for each structured generator exceeds S for randomized marks and R for smooth exceeds R for switched. A missing R is not a success. High ordering agreement with poor classification means a potentially useful statistic without a transferable cutoff. No directional diagnostic can turn a classification miss into a pass.

The original clean caches and implementation hashes must agree with the S4 locks. Use only original records 0–15, once, after all triplets are available. Run `python -I -B s4_curvature.py` alongside the S4 caches. Keep per-component diagnostics locally. This explicitly exploits timescales given by the generators. It is not a test for arbitrary durations, a claim of categorical natural calls or a proof that states exist.
