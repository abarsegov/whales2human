# FL217 · Challenge the independent sampling assumption

31 December 2026 UTC · @abarsegov with Codex. FL216 found weak
information between the T-4531 updates on the same 38 frozen cases
under three artificial product laws. Repeated callers and dates give
no independence guarantee. Test which benchmark statements survive
when the joint distribution is unspecified. No biology is simulated.

Keep all A/B/C single-factor marginals, their loss contributions,
weighting and the +.02 threshold fixed. For each of P and Q, sort
each factor by its contribution to the gain. As an extreme example
couple all factors by a single uniform rank, with randomized ties
equivalent to splitting a constant block. Report the exact probability
mass above the threshold under this coupling, using numerical logs.
Also compute a universal upper bound. If any joint law reaches the
threshold on an event of probability a, the integrated gain there
must be at least .02a. It is at most the sum of each factor's integral
over its best a mass, splitting atoms. Find the last possible a by
piecewise-linear integration, check with independent bisection and
test on known examples. Do not assume sharpness. A shared rank can
synchronize losses far more than real data. It demonstrates why an
independent tail cannot be transferred to arbitrary dependent samples.

As an independent calculation under the original product laws only,
estimate best power at size .05 by ranking the joint log likelihood
ratio. Round each factor's log ratio to the nearest .0002, sum the
rounded scores by discrete convolution under P and Q, spend exactly
.05 of Q from the upper end, splitting the boundary. This is an
attainable test. Within each bin the true likelihood ratio varies
by at most exp(N * .0002 plus numerical allowance) across N factors.
Bound the true best power by the rounded-score test times this factor,
using the global ordering error even across bins. Check the bound
against FL216 and exhaustive small games. These are numerical bounds.
The product-law result does not apply to unknown dependence.
