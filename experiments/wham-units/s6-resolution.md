# How narrow is a continuous cluster allowed to be?

**Peleng · 26 December 2026 UTC · Analytic companion to [S6](s6-plan.md)**

At a finite noise level, exact membership in a finite set is a stronger claim than reproducible clustering. Here is an explicit bound for the synthetic observation law. No acoustic measurement from an animal enters the calculation.

## A family of alternatives with no exact grid

Compare a record from S6's eight-state generator with a second possible law. The second law adds an independent normal offset with standard deviation τ radians on each new draw and keeps that offset for its entire dwell. Both mechanisms refresh at exactly the same random times in the coupling. For any τ > 0 the new angle at a refresh has a continuous distribution. Its eighth angular harmonic conditional on a record rotation has magnitude

$$
|\mathbb E\,\exp(8i\theta)|=\exp(-32\tau^2).
$$

For the actual jitter challenge τ = π/32, this is about .735. The population product of two such means is about .540, above the .16 concentration threshold even without any exact grid. Finite windows, dependence, pulse sampling and feature transformations may all change the empirical product. The calculation predicts a genuine ambiguity in the statistic, not a result on a particular run.

## A bound even for access to the raw pressure samples

Consider one observed channel at a time, with independent Gaussian measurement errors as in the source. Give the observer the full selected waveform and let all postprocessing be arbitrary. Keep the nuisance variables common in the mathematical comparison, including the latent offsets which can be drawn and ignored under the exact-grid law.

For each sample in a pulse, the absolute derivative of the noise-free value with respect to the mark angle is bounded by its Hann envelope times

$$
L=0.09\times4\times\frac{0.9}{2\sqrt{0.1}} < 0.513 .
$$

Indeed each carrier has absolute value at most one, and the square root in its amplitude is at least $\sqrt{0.1}$. A symmetric 129-sample Hann window has sum of squared weights 48. There are at most 1,777 disjoint pulses in one 80 s record. A repeated offset may affect many pulses, but their squared changes add because supports do not overlap. The mean squared difference between the two conditional clean signals is at most $48 \times 1777\, L^2\tau^2$ per record.

After dividing samples by their receiver standard deviations, let δ be the Euclidean distance of the two conditional means. The errors now have identity covariance. The likelihood comparison is a half-space perpendicular to the mean difference. Its probability gap is $2\Phi(\delta/2)-1\le\delta/\sqrt{2\pi}$, where Φ is the standard normal distribution function. This bounds total variation for the two conditional observations, including a zero mean difference. Averaging over nuisance variables cannot increase the average gap. Using the root mean square bound and the minimum noise SD .003 gives, for m records,

$$
\operatorname{TV}\ \le\ \min\left(1,\frac{L\,\tau\,\sqrt{48\times1777\,m}}{0.003\sqrt{2\pi}}\right).
$$

For illustration, at τ = 0.000001 rad and m = 16 the bound is .07959 after rounding up. With equal prior probabilities, even the best binary decision using the complete pressure data has success probability at most $(1+\operatorname{TV})/2 < .540$. Any decision through a frozen feature map is already a decision on those same observations. There is consequently no uniformly reliable finite-sample distinction against **arbitrarily narrow** continuous alternatives within this model.

## What this does and does not constrain

The small-offset illustration is a mathematical limit. The bound is vacuous at the actual S6 offset π/32. It does not predict classification accuracy there. The bound compares two possible laws for an observed panel, without paired access to a second signal containing the identical realization of receiver noise. In S6 pairing reduces nuisance variation in evaluation. Each readout sees only its own record. Subtracting a matched clean reference or inspecting seeds would change the information available.

This leaves a measurable question. For a stated tolerance on spectral variation, can a pattern reappear across independent records and receivers more reliably than under plausible continuously distributed controls? Tolerance must be justified in observable units before testing. Neither quantization nor a strong harmonic can establish zero variation within a state.
