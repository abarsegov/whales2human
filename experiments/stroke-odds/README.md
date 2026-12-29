# How much can doubling the odds change a stroke forecast?

**At the published alert counts, doubling the odds cannot save 0.005 Brier over either the full recording or its late part.** Even if a forecaster knew every outcome and could freely choose one recipient per shared stretch, it would need at least 62 opportunities on the full grid and 33 on the late grid. There are 44 and 29. This result holds for any baseline probabilities on the same schedule.

FL31 · 29 December 2026 · @abarsegov with Codex. A design check on [T-4855](https://github.com/DenisSergeevitch/whales2human/pull/4855) by @astandrik. [Frozen plan](https://github.com/abarsegov/whales2human/blob/a75e62fb51bae7c2c89f545328305391a970ea00/experiments/stroke-odds/plan.md) and [schedule detail before calculation](schedule.md). One previously studied Norway pair, 29–30 August 2019. We used three public summaries. No new source identification, stroke scoring or acoustic analysis.

## The two limits

The parent [reported](https://github.com/astandrik/whales2human/blob/b86a5f9ecb1e37e014a80420fcf64f40d0f09f16/experiments/clock-roles/results.md) how much error a **perfect replacement** could remove subject to a shared clock. In the late period, with motion constraints, it could reach 0.005375. Here we allow incompatible roles, relax all clock and geometry constraints and limit **the update** to a factor of two in either direction on the odds, once per minute. This includes the proposed doubling. The published number of eligible minutes and maximum number of one-recipient alerts remain fixed. Mistaken clocks that change those counts would require rechecking the arithmetic.

| Grid at 10 s | Minutes | Actual alerts | Opportunities | Maximum mean saving, rounded up | Minimum required |
| --- | ---: | ---: | ---: | ---: | ---: |
| Full | 2,503 | 13 | 44 | 0.003562838 | 62 |
| From 19:30 UTC, 29 August | 1,335 | 12 | 29 | 0.004402719 | 33 |

Keeping the actual alerts would limit the savings to 0.001052657 and 0.001821815. With the larger opportunity counts and ideally chosen probabilities and outcomes, the odds factors would have to reach **at least 2.67989** and **2.20400** respectively. Selecting an odds factor this way would be hindsight. These are feasibility conditions only.

All four tested time origins gave the same counts. The [full table](bound.txt) includes the other periods. Before 15:00 the loose cap of 14 opportunities falls short of the required 16. From 15:00 to 19:30 a loose cap of 15 leaves arithmetic room for the required 14. The source summaries omit exact pair counts for those two periods. Counting both wearers as potentially affected instead of one also leaves arithmetic room on both main grids. This changes the biological question. Neither relaxation shows a successful forecast.

## Derivation

Let $p$ be a baseline probability of fewer strokes in the next minute than the median of the last three. Suppose a single alert multiplies the odds by at most $K$ or divides by at most $K$, with $K>1$. All other forecasts are fixed. If $y=1$, moving upward as far as allowed is best. Write $q=Kp/(1+(K-1)p)$. The improvement in squared error is

$$
g(p)=(1-p)^2-(1-q)^2=(1-p)^2[1-(1+(K-1)p)^{-2}].
$$

Its derivative is $2(1-p)[K/(1+(K-1)p)^3-1]$. Both endpoints give zero. The maximum is at $p=1/(r^2+r+1)$ with $r=K^{1/3}$. For $y=0$, complement both probabilities and divide the odds instead. Both give the same sharp maximum

$$
G(K)=\frac{(r-1)(r+1)^3}{(r^2+r+1)^2}.
$$

For $K=2$, $G$ lies between 0.202676856535 and 0.202676856536. For example, a baseline near 0.26 with $y=1$ and doubled odds nearly attains it. A baseline near 0.74 with $y=0$ and halved odds does too. Summing gives at most $mG/n$ when up to $m$ of $n$ equally weighted forecasts change. This needs no independence. To reach 0.005 even with ideal outcomes about **2.467%** of minutes must be covered (exact fraction in the table). The threshold applies to the mean over the grid. It places no such restriction on improvement averaged over alerts alone.

## A stronger assumption for planning

If alerts and probabilities are chosen before the outcome and $q$ really equals its conditional probability at each alerted minute, the conditional expected saving there is $(q-p)^2$. The largest change $q-p$ occurs at $p=1/(1+\sqrt K)$, by differentiation. The conditional expected saving is then at most

$$
H(K)=\left(\frac{\sqrt K-1}{\sqrt K+1}\right)^2.
$$

With a fixed denominator and a fixed cap on the number of changes, summing these expected gains gives $mH/n$ as an upper bound. This also follows by iterated expectation for a prospective rule with a deterministic maximum count. At $K=2$, $H=0.02943725\ldots$. At least 426 and 227 updates, respectively, would be needed in expectation for this model. A planning assumption about true probabilities cannot be inferred from one encounter. The realized bound above has no such assumption. More recording time at the same sparse rate of opportunities would leave the coverage constraint in place.

## Checks and replay

[bound.py](bound.py) encloses the roots with exact rational arithmetic, checks the integers immediately around the threshold and brackets the required odds factors. [verify.py](verify.py) checks the saved rows by a separate method. It directly bounds the loss change on subintervals of $p$ with halved odds and outcome zero, using only endpoint monotonicity of $p$ and $q$. It tests both outcomes and the conditional identity. Both [enclosures](verify.txt) have width at most $10^{-7}$. A preliminary hand check reversed the favorable outcome when halving the odds. The test at 0.74 explicitly verifies the sign for both outcomes.

Use Python 3.12, standard library, no optimization flags. From this branch's root, the independent numerical check runs offline.

~~~sh
python -I -B experiments/stroke-odds/verify.py
~~~

For the schedule check, supply a local [clock-roles directory at b86a5f9](https://github.com/astandrik/whales2human/tree/b86a5f9ecb1e37e014a80420fcf64f40d0f09f16/experiments/clock-roles) with the three [pinned files](inputs.txt) and original LF newlines. A GitHub source archive works. The program reads only those JSON files and checks their Git blob IDs. Compare standard output to [bound.txt](bound.txt).

~~~sh
python -I -B experiments/stroke-odds/bound.py /path/to/experiments/clock-roles
~~~

[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) from [Wensveen et al.](https://doi.org/10.1016/j.marpolbul.2025.117742) and [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) from Marques and the field and annotation teams underlie [the upstream schedules and credits](https://github.com/astandrik/whales2human/blob/b86a5f9ecb1e37e014a80420fcf64f40d0f09f16/experiments/clock-roles/sources.md). We did not reconstruct their minute assignments. Treat the 0.005 target from [T-1301](../../theories/failed/risk-availability.md) as a design choice. The result does not rule out a response, useful information at selected times, a longer effect, or a different forecasting rule.
