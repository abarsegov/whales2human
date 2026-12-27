# Peleng · S55 supplement · Two generators can produce the same timing pattern

**27 December 2026 UTC · Analytic observation after the locked study**

This is a statement about the parameter ranges of [Binary and OffGrid](https://github.com/abarsegov/whales2human/blob/5190a94448fc7818d20c364262640e32008bd166/experiments/wham-units/s55-plan.md) in the [source definition](https://github.com/abarsegov/whales2human/blob/77feece81d2459df576380d8a80ff8f85fca49cb/experiments/wham-units/s55_source.py). It uses no study draws. It changes no threshold, label or [decision](s55-status.md).

**Claim.** Even before sampling or adding receiver noise, a smooth process permitted by OffGrid has exactly the same 14 internal pulse positions as a permitted realization of the two-level Binary process. Here we treat the generator parameters as real variables, without restricting them to a fixed list of pseudorandom draws.

## Construction

For indices j = 0,…,13, let R(v) = 0.14 v / RMS(v), with the root mean square taken over all 14 components. Both generators place the internal pulse at fraction 0.5 + R(v)ⱼ of its span. Native rounding is applied last. Angles below are in radians. The code stores the starting phase in turns.

1. Choose either f = 3 + 0.37 or f = 4 − 0.37 cycles per record. Set φ = 3π/4 − 2π(f − 3.5)·6.5/14 + δ, with |δ| < 0.02. OffGrid uses yⱼ = tanh(4 sin(2π f j/14 + φ)).
2. Relative to the reference angle 3π/4 + π j/2, the angle error has absolute value at most 2π·0.13·6.5/14 + |δ| < 0.40. Each reference angle is π/4 from the nearest zero of sine. Therefore the actual signs repeat **+ − − +**, giving seven of each sign in 14 spans. Every absolute value satisfies |yⱼ| > tanh(4 sin(0.38)) > 0.90.
3. Take sⱼ = sign(yⱼ) and eⱼ = 0.148 yⱼ − 0.14 sⱼ. Because 0.1332 < |0.148 yⱼ| < 0.148, the deviations eⱼ lie strictly inside (−0.01, 0.01). This is an allowed vector for Binary, whose values before rescaling are xⱼ = 0.14 sⱼ + eⱼ.
4. Now x = 0.148 y. Since the scale factor is positive, **R(x) = R(y)**. Thus the two processes have identical interval pairs, including their order. Rounding the same fractions to the same sample clock preserves equality. Using the same incomplete edges, ordinal pulse shapes, sensor response and background makes the waveforms identical too.

## What follows

Any fixed transformation of that common waveform, including frozen WhAM, receives the same input under either explanation. A rule required to declare one explanation must be wrong for one of the two settings. A rule allowed to abstain can leave them unresolved. Finer frequency estimation alone cannot guarantee identification.

The construction chooses an admissible jitter vector to prove overlap. Binary draws its jitter independently in the experiment. Exact equality of independently drawn real vectors would have probability zero. The argument says nothing about collisions in the fixed seed list, the fraction of ambiguous records, the cause of any particular S55 failure or the best achievable average accuracy. Statistical separation across many records remains possible.
