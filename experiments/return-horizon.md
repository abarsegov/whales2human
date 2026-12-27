# Does matching the order of opening gaps improve the next 30 seconds of forecasts?

RH-01 and RH-02 · 27 December 2026 UTC · @abarsegov with OpenAI Codex · [plan before calculation](https://github.com/abarsegov/whales2human/blob/1bea7e7feb89d732e5fa4c1b86423908d6ffd433/experiments/return-horizon-plan.md) · [original analysis by @ivanbaluta](https://github.com/DenisSergeevitch/whales2human/pull/3783)

**The 27 omitted waits cannot reverse the original ranking.** Even assigning them the most favorable waits for alignment leaves that model about 0.153 s worse than the clock. Training on all 209 decisions to predict the full 30-second return curve instead raised error by 8.70% relative to the clock when repeated wearers were held together.

## RH-01 · what could the unscored outcomes change?

At A's fourth click, predict the wait until B's next listed start in the same section. The clock uses recent B timing and activity by role. The base also sees both openings separately and how close their sorted gap shares are. The aligned model adds the extra difference when keeping the three gap shares in their original positions. Each date has equal weight.

I reconstructed all 209 decisions from the three pinned inputs. The original comparison scores only the 182 cases where B was listed again in time. Keeping each original model trained on returns from the other dates, I also predicted the 12 late and 15 absent cases. Capping the wait at 30 s changes the target and lets us score every forecast.

| Mean absolute error (s) | Clock | Base | Aligned |
|---|---:|---:|---:|
| 182 listed returns as in #3783 | 2.38939 | 2.67503 | 2.63045 |
| 209 issued, capped at 30 s | 7.80571 | 8.01431 | 7.98139 |

An absent entry could reflect loss of coverage. Give each uncertain case **any** wait from 0 to 30 s, using the same value for both predictions. For a fixed pair of predictions the difference in absolute errors is piecewise linear. Its extremes occur at 0, 30 or one of the predictions. Summing the individual extrema with the fixed date weights gives attainable bounds under independent label choices. I rebuilt and rescored the full label sets at the extremes.

| Varying cases | Aligned loss above clock | Aligned saving over base |
|---|---:|---:|
| 15 absent, 12 late kept at 30 s | 153.3 to 246.5 ms | 25.9 to 44.4 ms |
| All 27 | 152.6 to 264.3 ms | 24.7 to 46.9 ms |

Even allowing all 27 waits to vary, the best possible value of 0.95 × rival error minus aligned error is −258.0 ms against clock and −68.5 ms against base. Neither 5% hurdle is attainable. These bounds hold the forecasts and 182 listed waits fixed. They allow mutually inconsistent completions. Each contrast has its own extrema. [All errors, counts, contributions and bounds](return-horizon.txt) · [code](return_horizon.py).

## RH-02 · train on every issue

A second analysis changes both the training population and the target. At each second from 1 to 30, predict the probability that B has already been listed again. Both late and absent are all-zero curves. This describes the table, without assuming continuous monitoring. At exactly 30 s a recorded return counts as present. For each forecast take the mean squared probability error across the 30 seconds, then average within dates and give each date equal weight. A smaller Brier score is better.

The [wearer inventory](https://github.com/DenisSergeevitch/whales2human/blob/3289430c3b0058be0a6d883a936d252bcb5b78f3/experiments/labels-use/clock.csv) links 19, 26 and 31 March 2015 to FORK. We hold them together. This leaves five groups on seven previously studied dates. A group excludes its known tag wearer from training as a selected wearer. Other animals could recur. The marginal curve is the weighted return fraction in the training data at each horizon and uses no case features.

| Comparison | Marginal curve | Clock | Base | Aligned |
|---|---:|---:|---:|---:|
| Held wearer, equal dates (primary) | 0.192222 | 0.196138 | 0.213900 | 0.213209 |
| Held date alone | 0.192547 | 0.190201 | 0.196827 | 0.196522 |
| Held wearer, equal wearers | 0.195287 | 0.190403 | 0.203077 | 0.201863 |
| Held wearer, second 30 alone | 0.169704 | 0.168205 | 0.173942 | 0.173331 |

The aligned forecast lost to the clock on six of seven dates and after every full refit leaving out one wearer. Its 0.32% improvement over base fell short of 5% and reversed after removing FRUIT. Four of the five other ways of pairing the gaps scored better than the actual order. These alternatives share measurements and are not independent controls. Even the clock lost to the marginal curve on the primary comparison. Ranking depends on the grouping and weighting.

For an additional challenge, let each of the 27 unscored cases take any of 31 cumulative curves (a first mark by second 1 through 30, or none). Even the highest 5% margin is negative against both clock (−0.016769) and base (−0.006584). These limits keep the fitted probability curves fixed. They do not bound refits on hypothetical altered labels.

Fits used training-only means and scales, equal total weight per training date, a free intercept and ridge penalty 0.1 on slopes. Each test curve was projected onto nondecreasing sequences with equal horizon weights then clipped to [0,1]. A [separate solver](horizon_check.py) used augmented least squares and the interval-mean formula for this projection. Predictions agreed to 1e−10. Changing held labels left predictions unchanged. A separate sweep checked all 209 clocks, features and first returns from the parsed marks. [Code](horizon_curve.py) · [scores, omission checks and bounds](horizon-curve.txt).

The seven dates contain 4 to 123 forecasts each. Date averaging limits the influence of the largest date and gives the small ones substantial weight. No inference of silence, speaker identity, receipt or behavioral response. A decisive next test needs continuous observation, localized sources, synchronized movement and new encounters.

## Replay

Python 3.10.10 and NumPy 2.2.6. Set S to the [Assayag et al. S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), D to the [Sharma et al. S01 CSV](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv), and L to the [pinned S3092L links](https://github.com/lemonleks/whales2human/blob/687b7040b39ddfaafcff44c9f993b8d835f5032b/tools/coda-pairs.csv). The later links in main have a different digest. Both scripts check the two parent scripts and the reader verifies all three inputs. From this branch in Bash use

```bash
ref=eb1599e26dbe82e35fb1cdf04675927b7ad70eac
git fetch --no-auto-maintenance https://github.com/ivanbaluta/whales2human.git "$ref"
mkdir -p ../timing-parent
git -c core.autocrlf=false archive "$ref" \
  experiments/reply-timing/run.py experiments/count-roles/audit.py | tar -xf - -C ../timing-parent
python -E -B experiments/return_horizon.py ../timing-parent "$S" "$D" "$L" > rh1.log
python -E -B experiments/horizon_curve.py ../timing-parent "$S" "$D" "$L" > rh2.log
diff -u experiments/return-horizon.txt rh1.log
diff -u experiments/horizon-curve.txt rh2.log
```

Credit to the Dominica Sperm Whale Project, Maor Assayag, Shane Gero, Orr Paradise, Roee Diamant, Sharma et al. and Project CETI, @lemonleks for links, @Waland2 for the #3092 reader and @ivanbaluta for the original question and clock. Separate table terms unclear. No source rows redistributed.
