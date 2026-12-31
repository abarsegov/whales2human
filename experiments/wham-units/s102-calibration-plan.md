# S102 supplement · How much does unknown calibration cost?

31 December 2026 UTC · Separate ideal-observer study · [Exact sign and flag theorem](https://github.com/abarsegov/whales2human/blob/ed5ded883116abb293ad351719cbcb81809ab105/experiments/wham-units/s102-resolution.md)

The preceding witness uses a correct physical zero and a known delay scale. A learned scalar can have arbitrary sign, gain and offset. Test four fixed observation conventions on fresh ideal trajectories before interpreting the model scores. This supplement uses no encoder input, score, study seed, field data or hidden assessment. It does not modify the S102 readout, its one scoring pass or any decision about the model.

## Fixed experiment

Each experiment contains 48 independent paths of 30 exactly observed delays under one law, G or S at steepness 40. Use the normalized units and S99 stationary laws of the theorem. Simulate 16,384 experiments independently for each law, in 128 blocks of 128 experiments. PCG64 [261231102, 305, law, block], law 0 for G and 1 for S. This seed domain is separate from the measurement study. In each block draw three independent uniform arrays in order, for absolute magnitudes (128,48,30), initial signs (128,48), then sign switches (128,48,29). Initial positive sign for uniform ≥.5. Flip for uniform below (1+.8 m_i m_{i+1})/2 where m_i=1 under G or f(|x_i|) under S. This gives the full stationary chain by the factorization in the theorem. Use analytic quadrature for f, verified separately.

Apply the same fixed rule under four conventions to the same paths. Calculate z for each observation.

- P, physical scale. z=x. This is the exact benchmark.
- V, correct zero and unknown gain within each recording. Divide x by the largest |x| in its path.
- M, one unknown affine transform shared by all recordings of the experiment. Map the experiment-wide minimum and maximum to −1 and +1 by linear interpolation.
- R, primary. Permit a different unknown affine transform in each recording. Map each path's minimum and maximum to −1 and +1 independently. This preserves the decision under any nonzero recording-specific gain of either sign and any offset.

Count disjoint pairs (1,2), (3,4), …, (29,30) with equal signs and at least one |z|≤1/40, summing across the 48 paths. Report a jump for counts ≤5. Zero has its own sign. Stop for degenerate ranges. Do not select another threshold, estimator or sequence length.

## Checks and conclusions

Report the jump fractions for G (power) and S (false positives). Require a simultaneous lower bound ≥.80 on G and upper bound ≤.05 on S for each convention to qualify. Use two-sided exact Clopper–Pearson intervals with .01 family error divided between the eight proportions, hence .01/16 per tail. Qualify, rule out when the other interval endpoint excludes the acceptable range, or leave unresolved. Only R can support the primary recording-specific calibration claim. Require P to qualify and both its point estimates to be within .02 of the exact binomial probabilities. Also report paired decision changes against P under each law. The other three conventions use estimated calibration. Their disjoint pair counts need not be binomial. Only independent experiments enter the intervals.

Freeze plan and main code before drawing any paths. One simulation, no rerolls. Record aggregate and per-block results and a hash of all 16,384 four-column count vectors for each law. Independently reproduce the counts, thresholds, paired changes, intervals and decisions using the same random draws, a second construction of the signs and separate calibration formulas. Stop on disagreement (absolute tolerance 10⁻⁹ on probabilities), integrity failure, 30 CPU minutes or 128 MiB additional disk. A failed convention is a limitation of this fixed decision rule, not an impossibility result about arbitrary estimators. This concerns one calibrated smooth alternative and no competing noise law. No biological conclusion.
