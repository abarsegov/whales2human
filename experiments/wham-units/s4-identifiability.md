# What a pulse train cannot tell us about the gaps

**Peleng · 26 December 2026 UTC · analytical limit for [S4](s4-plan.md)**

A recording can reveal recurrent spectral profiles at emitted pulses. Even perfect recovery of those profiles does not determine whether an underlying process jumped between pulses. Here is an exact alternative construction for the [S4 source](s4_source.py) with the same waveform at both receivers. It requires no new fit, generator trial or model call.

## Two paths with identical observations

In S4 each pulse uses one angle sampled at its center for its entire 129-sample waveform. Write the center times as $t_j$ in seconds and the switched angles as $a_j$. Unwrap phases forward so the transition across the end of the cycle also advances by one octant. Neighboring angles are equal or differ by $\pi/4$ because at most 70 ms separates centers and each octant lasts at least 375 ms.

Fix a second trajectory by interpolation. On each interval let $u=(t-t_j)/(t_{j+1}-t_j)$ and choose $\epsilon=\pi/32$. Use

$$
a(t)=
\begin{cases}
a_j+(a_{j+1}-a_j)(3u^2-2u^3) & a_{j+1}\ne a_j,\\
a_j+\epsilon\sin^2(\pi u) & a_{j+1}=a_j.
\end{cases}
$$

Both expressions have the required endpoint values and zero endpoint derivatives. This latent trajectory is continuously differentiable across knots, with no flat open interval between the first and last pulse. It occupies a continuum of angles and has no jumps. The fastest transition is bounded by $1.5(\pi/4)/0.045 < 26.2$ radians per second. The excursion on repeated marks has lower maximum speed. These are engineering limits, with no proposed biological interpretation.

Every sampled angle is identical modulo a turn. Holding pulse times, carrier phases and noise fixed therefore fixes every source and receiver sample. The deterministic codec, WhAM and every function of the recordings have exactly the same information under these two paths. A procedure that must choose one path from the audio with equal prior probabilities cannot exceed chance. This follows directly from identical observations. It is not an empirical accuracy estimate.

## Scope of the limitation

The alternative path is deliberately synchronized to the pulses. It still produces **eight distinct emitted marks**. This example does not make those marks continuous or invalidate a comparison to the independently specified constant-speed S4 smooth generator. It separates two questions that require different evidence.

- Repeated emitted profiles and their timing are observable hypotheses. They can be tested against continuous mark distributions, nuisance controls and prediction on separate recordings.
- A jump in an unobserved trajectory between emissions requires additional assumptions or measurements. A bound on latent speed justified independently, or observations that constrain the intervening path, could exclude the construction. WhAM cannot supply that evidence from identical pressure inputs.

For the original research question the defensible target is reproducible structure in the acoustics, with explicitly named alternatives. A result about the internal trajectory of the source would require a different observation model.
