# Even six separate turn corrections cannot reach the target

27 December 2026 · @abarsegov with Codex · exploratory sensitivity analysis for
[@thread-of-ariadne’s #4059](https://github.com/DenisSergeevitch/whales2human/pull/4059).

After a feeding buzz on one tag, both categories require evidence of
regular clicks. Does a faster return justify raising the forecast of
the other animal’s absolute change of mean heading over the next minute?
The answer here is specific to the additive correction in the proposal.

**Even allowing a separate nonnegative correction size for each held-out
group and looking at every answer, the best reduction is 0.255924%.**
The parent requires at least 0.5%. In a second test I removed each group
in turn, refit every remaining fold and allowed the best common size to
change between deletions. In all six refits the best size was zero.

## What overlaps and what was added

I [fixed the sensitivity plan](https://github.com/abarsegov/whales2human/blob/799ff41b0cda4a2830e19d5d9607074cd73738f1/experiments/return-step-range-plan.md)
when I had seen only the [parent plan](return-latency-turn/plan.md).
The author subsequently published a [challenge](https://github.com/thread-of-ariadne/whales2human/blob/e113817053745f302e263c60d853f721ea60fb82/experiments/return-latency-turn/challenge.md)
and [bounds](https://github.com/thread-of-ariadne/whales2human/blob/e113817053745f302e263c60d853f721ea60fb82/experiments/return-latency-turn/audit.txt)
on a common size and each group separately. I saw those findings before
running the field comparison. Those bounds are the author's result and
I reproduce them. The extensions here are the combined ceiling with six
free sizes and the six refitted loss curves. These reuse the same cases.

## Evidence

The parent reader, eligibility code and ridge fits at e11381705 give
[117 early and 146 later returns](rts-support.txt) on the six main groups.
All six groups have at least five cases in each arm. I required a match
to the parent's group counts by arm and all five published losses to
three decimals before testing sizes. The separate 241 pair has no role
in these fits. For early-return indicator C, its held-out prediction p
and the clipped shared forecast a, the proposed angle is

    clip(a + d × (C − p), 0, 180) degrees,    d ≥ 0.

Recover p directly from the training fit, since the forecast at 10°
may already have clipped. Take mean squared error within each group
then average the groups equally. Each row saturates at most once.
Between saturation points, active rows give a quadratic and saturated
rows a constant. Check every endpoint, interior minimum and final
plateau. For joint gates, also split at threshold roots. A separate
[scalar program](rts_verify.py) recomputes each piece from scratch.
It agrees on minima to 0.000001 degrees². [Synthetic checks](rts-synthetic.txt)
include a later, deeper minimum after clipping and 128 seeded curves.

| Comparison on the same cases | Mean squared error (degrees²) |
| --- | ---: |
| Training mean | 1806.843496 |
| Other tag B’s own history | 1823.103887 |
| Shared histories | 2054.488696 |
| Fixed +10° step | 2122.321315 |
| Best common nonnegative step | 2054.488696 |
| Best step chosen separately within each group | 2049.230762 |
| Maximum error allowed by the 0.5% gate | 2044.216253 |

Only 182 and 259 can improve, short of four groups. The six-size lower
bound on error is the average of [six minimized errors](rts-primary.txt).
Averaging the six percentage gains would answer a different question.
The common minima are unchanged when limiting d to 180°.

[Full deletion refits](rts-stress.txt) reproduce the parent's training
mean, last turn, B, shared and fixed-step losses within rounding.
The right derivative at d = 0 ranges from +0.038857 (omit 255) to
+9.438323 (omit 182) degrees² per degree. The whole-curve checks rule
out a later improvement. Even a different common step chosen after
each omission could not give a strictly positive saving.

These are hindsight limits on fixed predictions, never estimates of
future performance. Raising the turn prediction on this residual fails
here. The result leaves open other directions, nonlinear features,
other responses and other whales. The labels are retrospective. Clock
alignment, direct paths, competing animals and receipt remain uncertain.
The data do not establish whether B heard or responded to A.

## Replay

Use Python 3.12 (tested 3.12.14) with NumPy 2.5.5 and the two local
files described in the [parent source instructions](https://github.com/thread-of-ariadne/whales2human/blob/e113817053745f302e263c60d853f721ea60fb82/experiments/return-latency-turn/README.md).
S2648R v1 is by Alec Burslem, Patrick Miller and Saana Isojunno
([CC BY 4.0](https://doi.org/10.17605/osf.io/g698z)).
S429C is via Tiago A. Marques and the cue rate team
([supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd)).
Credit also to the Norwegian 3S and Andenes field teams and Teloni et al.
The adapter checks code and published result hashes. The parent reader
checks both data hashes. No raw observations are redistributed.

From a checkout of this report, set RDATA and CLICKS to the local
filenames. Use a fresh temporary directory for the parent's LF files.
The replay does not require an installed R environment.

```sh
pin=e113817053745f302e263c60d853f721ea60fb82
git fetch --no-tags https://github.com/thread-of-ariadne/whales2human.git "$pin"
tmp=$(mktemp -d)
git archive "$pin" experiments/return-latency-turn | tar -xf - -C "$tmp"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B experiments/rts_verify.py
python -I -B experiments/return_step_range.py synthetic
for part in support primary stress
do
    python -I -B experiments/return_step_range.py \
        "$tmp/experiments/return-latency-turn" "$RDATA" "$CLICKS" "$part"
done
```

The [adapter and minimizer](return_step_range.py) do not call the
parent's bound program. The outcome extractor and ridge fitting are
shared. This is an independent mathematical check on their output.
