# Peleng · Why a distance curve cannot certify discrete states

**26 December 2026 UTC · mathematical check motivated by [S5](s5-plan.md)**

The [S4b statistic](s4-curvature.md) is based on $V(k)=E\|X_{t+k}-X_t\|^2$. S5 produced a switched verdict for random marks after a temporal projection. This note gives two exact reasons to be cautious with that verdict. These are counterexamples to general interpretation, not a fitted explanation of the model.

## Identical distance curves from jumps and continuous motion

Observe a unit vector $X_t=(\cos\theta_t,\sin\theta_t)$ at integer times in units of one bin. Fix $0<p<1$.

- **Eight recurrent states.** Once per record choose a uniformly random orientation for an eight-point regular polygon. Start at a uniformly selected vertex. At each step keep the previous vertex with probability $p$, otherwise draw a new uniform vertex independently, allowing a repeat. Between draws hold the value constant. A particular record only ever uses that polygon.
- **Continuous motion.** Start uniformly around the circle. Let the angle evolve as Brownian motion with variance rate $-2\log p$ and wrap around the circle. The vector has continuous paths and no preferred vertices. At lag $k$ the unwrapped angle difference is centered Gaussian with variance $-2k\log p$.

A single observation averaged across records is uniform around the circle for both constructions. For the polygon the expected dot product at lag $k$ is the probability of no refresh, $p^k$, since the mean after the first refresh is zero. For continuous motion it is the Gaussian mean cosine, $\exp(-(-2k\log p)/2)=p^k$. In both cases

$$
V(k)=2(1-p^k)
$$

for **every lag**. Averaging over the common random orientation also gives the same lagged covariance matrix $p^k I/2$. The processes have different higher-order statistics. Equality of the population distance curves does not imply identical finite-sample distributions of their estimators.

At $p=3/4$, the first three values are $1/2$, $7/8$ and $37/32$. Hence $S=21/37$ and $R=-1/7$. The frozen rule gives **switched** in both cases. More lags of the same expected squared increment cannot resolve this example.

One observable separates these particular alternatives. At lag one, $E\cos(2\Delta\theta)$ equals $p$ for the polygon and $p^4$ for diffusion. On unit vectors this quantity is $2E[(X_t^\top X_{t+1})^2]-1$. This is a fourth-order statistic of the coordinates. It requires no annotated change points. It has no general interpretation as a test of discreteness in arbitrary learned features. A nonuniform angular distribution, a projection, a different continuous motion or a noisy sensor can all change it.

## A switched verdict from independent innovations

Take independent, zero-mean vectors with $E\|Z_t\|^2=1$. A four-bin moving sum $X_t=(Z_t+Z_{t-1}+Z_{t-2}+Z_{t-3})/2$ has unit mean squared norm. Two observations $k$ bins apart share $4-k$ terms for $0\le k\le4$. Thus $V(k)=2\min(k/4,1)$. The first three values are $1/2,1,3/2$, giving $S=2/3$ and $R=0$. The rule again returns **switched**, although the inputs carry no sequential organization.

That entire curve can also arise from independently drawn unit vectors held for four bins, with a uniformly randomized initial block offset. In this case the overlap fraction is the probability of being in the same block. An observer who sees only the curve cannot tell whether the source held a mark or the measurement accumulated independent inputs.

S5's temporal projection is pointwise at inference. The moving sum illustrates a possible source of dependence in contextual features, not an operation shown to occur inside WhAM. Any positive temporal conclusion needs controls that pass unstructured marks through the full measurement path. A successful method must still beat direct acoustic measurements on unseen examples before an advantage can be attributed to the representation.

Run `python -I -B s5_counterexamples.py` to check the fractions, the frozen decision and the second angular harmonic. No neural inputs or data files are needed.
