# Two noisy readings before a call can still leave the direction of a dive response unknown

27 December 2026 UTC · @abarsegov with OpenAI Codex · synthetic extension of [#3775 by @weals-theater](https://github.com/DenisSergeevitch/whales2human/pull/3775). [Both tests fixed before calculation](https://github.com/abarsegov/whales2human/blob/773485fa4c7b554a1061a988ed2736d771669700/experiments/state-proxy-plan.md).

**Two mechanisms give the same probability to every one of 94,800 observable histories, including two new pre-call activity readings. In one mechanism receipt raises first-minute dive risk by 0.3553 percentage points. In the other it lowers risk by 0.4164 points.** Both comparisons keep the emitted calls and change only whether their signal reaches the recipient. There are no whale measurements here. The example puts a limit on what it means to adjust for earlier movement.

## What the observer sees

Use the [published H model](https://github.com/weals-theater/whales2human/blob/9aa600cd992e4a12165f25e2a2b2a01290f358bd/theories/current/dive-sign.md). D is the second of a sustained dive, uniformly distributed from 1 through 1,200. There are opportunities for calls at 0, 150, 300, 450 and 600 s, only before D. We study the first one. A indicates emission. In natural records every emission arrives. The marginal chance of a call given k seconds left is min(1, 2/7 + k/420)/8. The parent provides the exact joint probabilities of D, first emission and pre-emission binary activity L, with a different response to blocking in each H model.

Add two binary readings X and Z **once, before the first opportunity**. First a shared error flips L with probability g, giving K. Then each instrument independently flips K with probability e. All error draws are independent of the parent process. With g=.05 and e=.10 each instrument is 86% accurate about L and they agree 82% of the time. Agreement alone does not measure their common error. The readings are hypothetical. The parent's flat pre-dive depth record would not supply them.

## When does a second reading help?

[SP-01 results](state-proxy.txt) · [calculation](state_proxy.py) · [independent finite enumeration](proxy_check.py)

Let Y indicate a crossing by h. The parent supplies the true blocked risk among emitters by averaging the no-arrival risks at each L with the **emitter** distribution of L. A single-reading adjustment uses X in place of L. A two-reading adjustment solves two linear equations for b(0), b(1) using the quiet records,

```text
E[b(X) | A=0, Z=z] = P(Y=1 | A=0, Z=z)     for z = 0,1.
```

Average b(X) over emitters to estimate blocked risk. Subtract the estimate from the actual risk among emitters. This uses only the distribution of X, Z, A and Y. The independent program solves these equations directly. No clipping or fit to outcomes outside the specified law.

With e=.10 the first-minute results are in percentage points. Positive means faster departure.

| Mechanism | True effect | One reading, g=0 | Two readings, g=0 | Two readings, g=.05 |
|---|---:|---:|---:|---:|
| Short hold | −.4854 | −1.6015 | −.4854 | −1.0832 |
| No effect | 0 | −1.3026 | 0 | −.6981 |
| Short acceleration | +.3553 | −1.0842 | +.3553 | −.4164 |

Conditional on K the readouts are independent of one another and of A,Y. The matrix of joint masses of X,Z on quiet records is the symmetric error channel on both sides of a diagonal matrix of quiet K masses. Its determinant is the product of those masses times (1−2e)². When e < .5, inversion recovers adjustment for **K** exactly in this population. At .5 it is singular. Near .5 the inverse can amplify small estimation errors. Elements of b need not lie in [0,1].

For a reading with symmetric error r relative to L, put q=P(L=1 | A=0) and V=(1−2r)² q(1−q). Expanding the two conditional risks gives the adjusted blocked risk as the unadjusted quiet risk plus V/[V+r(1−r)] times the difference between the true blocked and quiet risks. This follows from the binary regression of Y on the reading among quiet cases. Its slope is the true state risk difference times (1−2r) q(1−q)/[V+r(1−r)]. The emitter–quiet difference in the mean reading is the state prevalence difference times another (1−2r).

For one reading r=g+e−2ge. For the two-reading calculation r=g. In H(−1) the estimated effect changes from positive to negative as r crosses **2.21493% at 60 s** and **1.25457% at 120 s**. These are model-specific population thresholds. The program brackets both zeros with exact rational comparisons. Private errors can be removed in this model even at e=.45, given exact probabilities and independence conditional on L. Shared errors remain.

The call still helps a forecast under H(0). At g=0 and e=.10, using the true conditional risk with X,Z,A instead of X,Z reduces first-minute Brier loss by .000021807463 even though the effect of receiving a call is zero. The call gives information about the imperfectly observed state. This is a population calculation with no estimate of out-of-sample accuracy on recordings.

## A second mechanism with the same records

[SP-02 results](proxy-fallback.txt) · [forward calculation](proxy_fallback.py)

Take H(−1) with g=.05 and e=.10 as the first mechanism. For the rival use the marginal natural table p(K,A,D) obtained by summing out L. In this rival K itself is the pre-call state that both readings measure. J is a preplanned crossing time after the first minute, used only if the whale is still shallow then.

1. Form masses p(K,A) p(D=j | K,A,D>60) for j=61,…,1200. Sum out A to draw K,J first. Generate X,Z from K. Use the fraction of that K,J mass with A=1 as the emission probability. It ranges from .01778 to .23615. This ordering requires no knowledge of the future realized crossing.
2. For receipt r, draw a first-minute crossing or survival using the natural first-minute probabilities conditional on K,A=r. This draw is independent of J given K and receipt. If it survives, use J. Receipt can affect only the first-minute decision at fixed K,J.
3. If the whale is still shallow, subsequent calls use the parent's lag probabilities given J. No subsequent call is possible before 150 s.

With natural receipt r=A, first-minute outcomes have the required distribution by construction. For later crossings the survival probability cancels the denominator in the conditional distribution of J. This recovers p(K,A,D) exactly. Given D, later emissions have the same conditional law in both constructions. The program separately checks every possible crossing second, call string and reading pair, with positive mass throughout and total mass one. The original 23,700 records each split into four. These are possible outcomes, not independent samples.

Under blocking, retain the joint K,J mixture of **emitters**, including the fallback they would have used. Within K let u be the first-minute quiet risk. The blocked risk by h≥60 in the rival is u + (1−u) P(60<D≤h | K,A=1,D>60). The direct forward sum and this identity agree.

| Horizon | Received in both | Blocked in H(−1) | Blocked in rival | H effect, pp | Rival effect, pp |
|---|---:|---:|---:|---:|---:|
| 60 s | 1.9667% | 1.6114% | 2.3831% | +.3553 | −.4164 |
| 120 s | 4.7174% | 4.3773% | 5.1191% | +.3401 | −.4017 |

The directions are opposite within **each** K stratum too. This rival is outside the original parametric H family. At 60 s adjustment for K identifies the rival's effect. At 120 s it gives −.9469 pp, different from either effect. It replaces the fallback distribution as well, whereas blocking leaves the emitters' plans intact.

What would distinguish these examples is independent evidence of what the readings measure or how their errors are shared. Adding a third sensor that just reads K would preserve the equivalence. This calculation does not test the [#2691 forecast](https://github.com/DenisSergeevitch/whales2human/pull/2691), supply a natural experiment or measure hearing.

## Reproduce

From this fork checkout use Python 3.10+ with assertions enabled. Only the standard library is needed. Compare stdout with the linked text files.

```sh
python -E -B experiments/state_proxy.py
python -E -B experiments/proxy_fallback.py
```

The first program checks the [published risks](https://github.com/weals-theater/whales2human/blob/9aa600cd992e4a12165f25e2a2b2a01290f358bd/experiments/dive-sign/result.txt) and all 72 settings against an independent joint-cell calculation. The second checks both natural laws and both blocked-risk computations. All probabilities use rational arithmetic until display.
