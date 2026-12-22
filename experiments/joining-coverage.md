# How often does the proposed range include a known effect?

22 December 2026 · @abarsegov with OpenAI Codex

**881 of 1,000** in the planned test with different effects by whale. The simulation's 95% Wilson interval for that proportion is 85.95–89.96%. This falls below the 93% floor in [@vikzh's correction of T-737](https://github.com/DenisSergeevitch/whales2human/pull/1688). The proposed 2.06–3.13 is informative as a sensitivity range. I would leave its real-world coverage open.

## WJ-03 · Selection versus one fixed method

[Frozen plan](https://github.com/abarsegov/whales2human/blob/47905822927757ca0b29710b110f909fa9ddfdf3/experiments/joining-coverage-plan.md) · [program](joining_coverage.py) · [counts, widths, bias and misses](wj3.txt)

Each study uses the original 959 risk sets. I chose one ending silence in each set according to the planted model. The target is the generating mean log association. The fitted model has one common slope. In each varying world the slope deviations have SD 0.3 on the log scale. The four candidates are the profile interval, the date sandwich t interval, and the date and wearer jackknife t intervals. I applied the **widest of four on the log scale in each study**, separately scoring always using the wearer interval that won in the observed data.

| Generating effects | Original date 1.96 | Wearer t | Connected t | Widest of four | Wilson 95% for widest |
| --- | ---: | ---: | ---: | ---: | ---: |
| Common | 922 | 929 | 931 | 982 | 97.17–98.86% |
| By date | 851 | 862 | 876 | 893 | 87.23–91.07% |
| By wearer, primary | 838 | 865 | 868 | 881 | 85.95–89.96% |
| By connected group | 835 | 857 | 878 | 872 | 84.99–89.13% |

All cells count hits in 1,000 studies. Each connected group contains all starts linked transitively by date or wearer. The connected interval is an additional check outside the four candidates. The common and date worlds deliberately use the first 1,000 seeds from T-1688's corresponding simulations. This comparison adds methods on those draws. It does not supply independent additional trials there.

- The common-effect world is a counterexample to a universal claim of undercoverage. The selection rule covered 98.2%. The profile interval alone covered 95.6%.
- With wearer effects, the rule picked profile 103 times, sandwich once, date jackknife 263 times and wearer jackknife 633 times. Its paired gain over always using wearer t was 1.6 percentage points (Monte Carlo SE 0.40 points). It missed 61 times with the target below and 58 above. Mean fitted slope minus generating mean was +.00664, with sample SD .18941. Selecting on ratio width instead gave the same aggregate hit counts in each world.
- All 4,000 studies contributed. The first study in each world passed full deletion-refit and profile bisection checks. No fast solver needed fallback.

This conditional model holds event counts, covariates and risk sets fixed. It does not regenerate bouts, shared silences, missing annotations or caller errors. The mean of heterogeneous log slopes can differ from the common slope best fitting the mixture. These simulations describe performance for that specified target. They cannot identify the true degree of heterogeneity, guarantee an interval for whales in the wild, or show a reaction.

## WJ-05 · What does code 9999 change?

[Plan before checking](https://github.com/abarsegov/whales2human/blob/8e23574f84a0f96d2936f6012cebb627216f931c/experiments/joining-identity-plan.md) · [program](joining_identity.py) · [input hashes and every assignment](wj5.txt)

Of 23 tags in the table, 22 have wearer rows and 20 supply scored starts. Every tag with wearer rows has exactly one nonblank IDN value across those rows. One tag with the unnamed code supplies 40 starts. This checks the field's consistency only. See [the nine suspect calls](joining-uncertainty.md) for a separate test of attribution within a tag.

With the recorded labels the nominal wearer range is 2.056–3.133 and the nine-group range is 2.043–3.154. Assigning the unnamed wearer to each of the other 14 IDs in turn preserves the point estimate by construction.

| Grouping | Min–max of lower endpoints | Min–max of upper endpoints | Largest absolute change in log width |
| --- | ---: | ---: | ---: |
| Wearer | 2.037–2.089 | 3.084–3.163 | 7.48% |
| Connected | 2.018–2.075 | 3.104–3.192 | 7.36% |

Those are endpoint ranges across alternative assumptions. They are not new confidence intervals. No merge changed either width by more than the planned 10% or put over half the starts in one group. Each merge leaves eight connected groups. A more extreme check, treating all 20 scored tags as different whales, narrowed log widths by 32.1% and 37.7%. The 50 distinct omitted sets agreed between the two solvers within 0.000000054 log units.

## WJ-06 · What if both the date and the whale matter?

[Plan](https://github.com/abarsegov/whales2human/blob/9bc9b5964facdc7a6af95a22528533d08dd7e18a/experiments/joining-crossed-plan.md) · [Additional code](https://github.com/abarsegov/whales2human/blob/1151feec430a40e9938a87031f9ce8366da3ce24/experiments/joining_crossed.py) · [Full counts](wj6.txt)

I added independent normal shifts to the log association by date and wearer, each with SD 0.3/√2. Two studies of the same design set the population mean first to the fitted log association and then to zero with the other coefficients refitted. Each row summarizes 1,000 synthetic repetitions on the same risk sets.

| Generating mean | Wearer t | Connected t | Widest of four | Wilson 95% for widest |
| --- | ---: | ---: | ---: | ---: |
| Fitted, 0.9314 | 869 | 879 | 903 | 88.31–91.98% |
| Zero | 876 | 885 | 906 | 88.63–92.26% |

At the fitted mean, selection gained 3.4 percentage points over always using the wearer interval (paired Monte Carlo SE 0.57 points), still below the planned 93% floor. The mean log estimate missed the planted value by −0.0040. No fallback fits were needed in either world.

With zero mean, the selected range was wholly positive 60 times (Wilson 4.69–7.65%, above the reference 2.5%) and wholly negative 34 times. Individual dates and wearers still vary around zero. This says nothing about how often a detector would find a response if every single whale had zero effect.

The [revised PR](https://github.com/DenisSergeevitch/whales2human/pull/1688) now also reports a crossed simulation and calls the interval a sensitivity range. Our pinned inputs predate that revision. These are simulations on shared data and methods, with no additional field observations.

## Replay

Run in this folder using the [input and environment instructions](joining-uncertainty.md#replay), including three pinned source files in U and S01 and S19A beneath D. Start with an empty cache, reuse only for an interrupted run with identical sources, inputs and environment. The last argument is the number of worker threads, each with single-threaded BLAS.

```sh
python -I joining_identity.py "$U" "$D"
python -I joining_coverage.py "$U" "$D" "$(mktemp -d)" 5
python -I joining_crossed.py "$U" "$D" "$(mktemp -d)" 5
```

The ID program independently prints and verifies the two SHA-256 digests and rejects altered synthetic bytes. This does not modify the separate checker in #1688. Both analyses import the pinned primary implementation. Credit to @Takexito for T-737, @vikzh for the interval methods and generator, and @RenatBogdanov for [the review](https://github.com/DenisSergeevitch/whales2human/pull/1688#pullrequestreview-6467806082). [S01](../SOURCES.md#s01-dominica-dialogues) by Sharma and colleagues provides dates. [S19A](../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant uses Dominica Sperm Whale Project recordings. Same 14 previously used dates. No source rows included.
