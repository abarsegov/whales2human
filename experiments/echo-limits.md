# How tightly do two replies constrain the echo share?

26 December 2026 · @abarsegov with OpenAI Codex. Independent count reconstruction and exploratory sensitivity analysis of [@aklto's #3280](https://github.com/DenisSergeevitch/whales2human/pull/3280). [Plan](echo-limits-plan.md) · [graded dependence plan](echo-clusters-plan.md). The published observations were known. No new encounters or model fit.

**The count excludes 20% if the 27 REC groups are independent with the same expected share. It need not exclude 20% if dependence extends across recordings on the same date.** Neither independence assumption is established. The original abstention stands. This addresses the post hoc upper limit on a marked target after a marked cue, not the size of an effect beyond baseline, the power of all five gates or the chance of a deliberate reply.

## What was counted

[Independent reconstruction](el01.txt) from the supplied labels and times matches all 13 rows of [the score table](https://github.com/aklto/whales2human/blob/d7e9b1cf7b8974a1dc3c6e14f9bee4dd3d5d8ed7/experiments/ornament-echo-score.txt). Of 1,177 accepted turns, 40 have a marked target and 46 have a marked cue. Two have both. Those are 1 of 26 cue turns on 2 March 2015 and 1 of 2 on 24 April 2016. The 46 cue rows are distinct, but 17 also act as eligible targets. Nine dates have at least one cue. Four provide no information for this conditional count.

| Model for those 46 opportunities | Probability of at most two at 20% | One-sided 95% upper by total count |
|---|---:|---:|
| Independent Bernoulli turns | 0.00269 | 13.06% |
| Independent REC groups, all turns in each move together | 0.04503 | 19.56% |
| Independent dates, within-date correlation 0.10, beta-binomial | 0.02739 | 17.71% |
| Same, correlation 0.20 | 0.06034 | 20.90% |
| Independent dates, arbitrary internal dependence, worst case | 0.33384 | 39.67% |

[Graded check](el03.txt). In the beta-binomial model the lower tail crosses 0.05 at correlation **0.16962**. This is a sensitivity parameter. Nine dates do not tell us that the actual dependence is this strong. With REC as cluster there are 20 singletons and a largest group of eight. Even maximizing the tail under arbitrary dependence inside each REC gives only 0.04503 at 20%. Nine of the REC groups occur on the same March date. Treating them as independent could be optimistic.

## What makes these limits valid under their assumptions?

Fix the number of eligible cue turns on each date. Let X be the number with marked targets among n turns. In the common-mean calculation E[X] = np for each date, and date counts are independent. The probability that their sum is at most two is multilinear in the date distributions. Holding the others fixed, a maximum is attained at a vertex of the probability simplex under the mean constraint. Each vertex has at most two support points. When the upper point exceeds two it can move to n, keeping the mean and adding probability to the lower point. Thus it suffices to enumerate low counts 0, 1, 2 and the endpoint n. We retain each distribution separately through convolution. Thinning counts shows the optimized tail cannot increase with p. Inverting at 0.05 gives a conservative upper bound based on the total.

[Checks](el02.txt) include 16 exact rational cases without that pruning, an achievable synchronized-date lower check and a binomial upper check using dates with any echo. Dropping the date with 26 cues leaves 1 of 20, upper 21.61% independent or 37.73% with arbitrary within-date dependence. A whole-date synchronized model cannot generate the observed partial counts on those two dates. It is only a check on the tail of the total. The beta-binomial alternative gives every count positive probability for correlations strictly between zero and one. It mixes a binomial over Beta(p s, (1−p)s), s = 1/rho − 1.

**A different statistic uses the split across dates.** If expected fractions pᵢ vary, the expected product of the observed non-echo fractions is ∏(1−pᵢ) under date independence. The observed product is (25/26)(1/2) = 0.48077. By Markov's inequality a one-sided 95% confidence set retains products at least 0.05 times that value. AM–GM gives an upper of **33.92% for the equal-date average**. Weighting by opportunities instead gives **61.09%**. To obtain the latter minimize ∑nᵢqᵢ subject to the product constraint, qᵢ = 1−pᵢ. Convex optimization in log q gives qᵢ = min(1,c/nᵢ) with c chosen for equality. A concrete example fixes all smaller dates at their observed counts and gives the largest date one echo with probability 0.0501 or 26 otherwise. It reproduces the entire observation with probability above 5% despite an expected opportunity-weighted share of 55.97%. This is an extreme construction, not a biological model.

These are separate sensitivity calculations, not simultaneous confidence statements. Eligibility can depend on previous outcomes, the supplied labels can use later calls, a REC-role pair need not be a unique individual, and dates can share animals. The fixed-size conditional model is an assumption. No test here verifies receipt or causal influence. The risk after unmarked cues is a different estimand.

## Reproduce

Python 3.12 standard library. Put the unmodified [S01](../SOURCES.md#s01-dominica-dialogues) files `sperm-whale-dialogues.csv` and `ornaments.p` together in S01. Data credit Sharma et al., Project CETI and the Dominica Sperm Whale Project, [version 7228c8e](https://github.com/Project-CETI/sw-combinatoriality/tree/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data). SHA-256 checks precede parsing. The label reader walks opcodes without deserializing objects. No audio or source rows included.

```sh
python experiments/echo_recount.py S01
python experiments/echo_bound.py S01
python experiments/echo_clusters.py S01
```

[Eligibility](echo_recount.py) · [extreme distributions](echo_bound.py) · [cluster scales](echo_clusters.py).
