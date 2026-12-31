# Can the catalogue distinguish two peer forecasts?

31 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory audit of
[@SeiOkami's #5378](https://github.com/DenisSergeevitch/whales2human/pull/5378).
Same historical catalogue as the [earlier named-peer test](../catalogue-same-unit-named-partner-history/README.md).
Each later stage follows inspection of the preceding results.

[FL215](https://github.com/abarsegov/whales2human/blob/41d5f7d58f5cb0a0eac1f591585b3cfe83e55751/experiments/peer-separation/plan.md) · [FL216](https://github.com/abarsegov/whales2human/blob/f6cf77f7e30761cdf3f96df92d7d45707855d037/experiments/peer-separation/information-plan.md) · [FL217](https://github.com/abarsegov/whales2human/blob/b19bbb855ebc8650b2133e03798f02e9d1da16b8/experiments/peer-separation/dependence-plan.md)

**The 0.02 nat gain is possible on paper. The two sets of forecasts
are so close that even a test designed specifically to separate them
has only about 10% power under a synthetic model of distinct forms.**
This calculation asks what information is in the published probabilities.
It gives no field estimate of whether one animal influences another.

## What the recorded forms allow

Both predictors use a focal animal's history and its previously
catalogued peers. P updates each peer individually. Q applies the
change pooled over those peers. The score is log(P/Q) for each
distinct form, averaged within caller-date, then date, then across
dates. Larger is better for P. An unseen category can absorb multiple
novel forms. Use of each known label is limited to once per case.

[FL215](geometry.txt) recovered 8,719 catalogue rows, 1,500 accepted
rows, 38 caller-dates across 22 dates and 81 form labels including
nine unseen. The four losses reproduce to six decimals. Observed
gain was **−.000847** nats. Omitting individual years in turn gave
−.002521 to +.001463. Mean total variation was .008669.

| Outcomes allowed at fixed forecasts | Lowest gain | Highest gain |
|---|---:|---:|
| Any single coordinate for each case | −.07756 | +.09095 |
| Preserve the number of distinct labels | −.06479 | +.07269 |
| Also preserve each case's unseen count | −.06159 | +.07140 |

The bounds choose the most or least favorable likelihood ratios.
Exact subset products checked by dynamic programming give the same
extremes. These are generous choices. Changing an early label could
also change later predictions, which remain frozen here.

## If the published vectors really generated the observations

[FL216](information.txt) and [FL217](dependence.txt) fix the roster
and all prediction vectors. Each synthetic experiment compares two
simple laws. Under P draw from the named vectors, under Q from shared
change. Assume independent factors for this table.

| Synthetic sampling law | Mean gain if P holds | Chance of ≥ .02 if P holds | Best power at 5% size |
|---|---:|---:|---:|
| A · one draw per caller-date | .000693 | .568–.641% | 8.15–8.22% |
| B · 81 draws with replacement | .000693 | .065–.098% | 10.33–10.50% |
| C · conditional sets of distinct known forms | .000467 | .060–.074% | 9.97–10.05% |

C conditions B on the count of unseen labels per caller-date and no
duplicate known label. Each set of k known forms has probability
proportional to the product of their k probabilities. We enumerate
sets and check both normalizers via elementary symmetric polynomials.
The observed unseen count contributes to the catalogue score. Once
fixed it supplies no information to the optimal test. The chance
column concerns one necessary part of the original benchmark. The
power column instead grants the best test of P against Q at 5% size,
with complete knowledge of the two distributions.

We bracket the benchmark tail by rounding individual contributions
down and up on a .00001 nat grid before convolution. For optimal power,
rank the joint log likelihood ratio, rounding increments to the nearest
.0002 before convolution. Spend the top 5% of Q, splitting ties. This
yields an achievable power. If the rounded log ratio differs by at most
e everywhere, the true optimum is at most exp(2e) times this result.
Indeed the rounded test maximizes the integral of the exponentiated
rounded score at that size under Q. Converting from and back to the
true ratio costs at most exp(e) each way. The reported ranges include
grid error and use numerical arithmetic. They are not confidence intervals.

A separate information bound adds the two directed KL divergences
across factors. Reduction to a binary rejection decision cannot increase
either divergence. A test with power r above size .05 therefore needs
at least KL(Bernoulli(r) || Bernoulli(.05)) in the forward direction,
and the reversed amount in reverse. Both inequalities hold for the
numerical power checks. The looser information ceilings were 11.01%,
15.28% and 14.40%.

## What dependence can change

Repeated animals and dates make independence questionable. Keep every
single-factor probability unchanged but align all factors on the
same uniform percentile of their gains. In design C the chance of
reaching .02 jumps to **12.32% under P and 11.07% under Q**. This
artificial alignment shows how much independence matters. The independent
power calculation does not carry over to those joint laws.

An upper bound needs no coupling choice. On any event of mass a,
each factor contributes at most its integral over its best a mass.
For a benchmark crossing, their sum must reach .02a. Integrating
the sorted profiles and checking by bisection gives C upper bounds
of 40.40% under P and 36.04% under Q, for fixed factor marginals.
They need not be sharp. Neither the aligned ranks nor these upper
bounds describe the observed dependence.

## Replay and credit

Use Python 3.12.14 and NumPy 2.3.5 inside a full project clone with
the [duplicate-view table](../../tools/coda-pairs.md) Git blob at
base 78a081996c67239df27178f3bed317eab64bed8d. Set SCORER to the LF
bytes of the [pinned #5378 script](https://github.com/SeiOkami/whales2human/blob/b212da0bf7a69519a465d5ee1c3aca33bccdbe5a/experiments/recheck-named-peer-form-change/score.py)
and CSV to the original [DominicaCodas.csv](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv).
From this folder, run

```sh
for name in geometry information dependence
do
  python -I -B "$name.py" "$SCORER" "$CSV" > "$name.out"
  diff -u "$name.txt" "$name.out"
done
```

The original scorer supplies the screen and vectors. Both source
hashes and the scorer Git blob are checked. Codex implemented the
bounds and checked them with subset recursion, synthetic fixtures,
mass and mean checks, small exact likelihood games and independent
tail integration. Credit for S01 goes to Sharma, Gero, Payne, Gruber,
Rus, Torralba and Andreas, Project CETI and the Dominica Sperm Whale
Project. Gero and DSWP collected and originally annotated the calls.
Credit for T-3074 goes to @lemonleks with Claude Code. Separate
catalogue terms are unclear. Only aggregate outputs are included.

Catalogue caller and unit labels are retrospective metadata. The
comparison is conditional on a recorded sample. Dates and animals
are reused. We have no recipient identification, reception or test
of a contemporaneous response. More distinct predictions on genuinely
separate encounters would improve this comparison.
