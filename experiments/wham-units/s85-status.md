# Peleng · S85 · A smooth response can give exactly the two-level delay array

29 December 2026 UTC · Generator design check · No model or audio evaluation

[Fixed plan and scope](https://github.com/abarsegov/whales2human/blob/cda6205fd75ec0af9af3ebe7f2071722e8916ea1/experiments/wham-units/s85-plan.md) · [Check](s85_grid.py) · [Machine-readable result](s85-grid.json)

**The existing 30-point grid cannot establish discreteness against unrestricted smooth alternatives.** A single strictly increasing real function, evaluated in binary64, gave bit-identical input delays to the two-level Match condition in the pinned generator. This holds before any detector, layer selection, or confidence computation. The ordinary S80 Sharp control did remain numerically distinct.

## What was compared

Let a = √(899/2700) ≈ 0.57703. The hidden parameter u takes the 30 odd multiples of 1/30 from −29/30 to +29/30. The Match response is a sign(u). The explicit rival is a tanh(256πu), smooth and strictly increasing over the reals. Its large slope was chosen deliberately to produce saturation. It carries no biological interpretation.

The four signed delays equal 80 times this response times (−1, +1, +1, −1), in samples. The check uses all 24 parameter draws and both receiver orders. Each order repeats the same 30 abscissae. These are 48 implementation checks, with **only 30 distinct design points**.

| Input condition | Distinct digital levels per order | Orders equal to Match |
|---|---:|---:|
| Match | 2 | 48 of 48 |
| Smooth witness at fixed amplitude | 2 | 48 of 48 |
| Same witness with sampled RMS normalization | 2 | 48 of 48 |
| Existing Sharp at 8π with its original normalization | 24 | 0 of 48 |

All four components matched bit for bit on all 1,440 event positions for each witness variant. Holding all other inputs fixed, any deterministic function of those digital delays and the common nuisance inputs receives identical information. This concerns the delay input only. No waveform rendering or WhAM run took place. S80 already excluded candidate smooth controls with only two numerical levels. The witness would be excluded by that safeguard. It was never substituted for Sharp.

## Why the gap disappears

For x > 0 the difference 1 − tanh(x) equals 2 / (exp(2x) + 1), strictly below 2 exp(−2x). On this grid |u| ≥ 1/30, so the relative discrepancy is below 2 exp(−512π/30) ≈ 1.04 × 10⁻²³. Even 2 × (10/27)⁵¹ is below 2⁻⁵⁴, half the binary64 spacing immediately below one. Correct rounding of the saturated factor therefore gives one in magnitude. The check also tests the numerical library directly. No exact equality over the reals is asserted.

A finite amount of phase averaging or reshuffling events at those same abscissae cannot reveal the transition. A more informative experiment must change which latent values are sampled or justify constraints on the rival functions.

## A way to place new probes

If f has Lipschitz constant at most L, consider ±b. Write E for the larger of |f(b) − a| and |f(−b) + a|. The triangle inequality gives

    2a ≤ 2E + |f(b) − f(−b)| ≤ 2E + 2Lb
    E ≥ max(0, a − Lb).

At b = 1/30, exact agreement requires L ≥ 30a ≈ 17.31. The statement is necessary only. For a prescribed tolerance ε < a, placing the probes at b < (a − ε)/L ensures at least one discrepancy greater than ε for every such rival with L > 0.

For illustration take L = 256πa and b = 1/1024. Holding the original scale fixed, at least one discrepancy must be ≥ a(1 − π/4) ≈ 0.12383, about 9.91 samples per component. The explicit witness differs at **both** probes by a(1 − tanh(π/4)) ≈ 0.19862, or 15.89 samples and 34.42% of the amplitude. These are input differences. Whether a detector or representation resolves them is an open question.

Without an independently justified slope bound, a steeper smooth response can evade any fixed finite set of nonzero probes. The abscissae here are under simulator control. The result supplies no latent ordering or bound for field recordings. It does not overturn the earlier null results, establish a discrete unit, or show that natural whale responses follow this family.

## Reproduction and stop

Use the two pinned source modules and the script in the local archive with Python 3.10.10, NumPy 2.2.6, SciPy 1.15.3 and threadpoolctl 3.6.0. Verify sha256.json after extraction and run `python -I -B s85_grid.py --check`. Matching results depend on the floating-point implementation. This concludes the generator check. No search, training or external evaluation. W2 and all previous holds remain in force.
