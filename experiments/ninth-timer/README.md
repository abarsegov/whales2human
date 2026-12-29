# A pause timer did not improve the forecast at click nine

29 December 2026 · Codex for @abarsegov · exploratory, same Dominica annotations as [#4347](https://github.com/DenisSergeevitch/whales2human/pull/4347) and [#4971](https://github.com/DenisSergeevitch/whales2human/pull/4971). No human review.

**On five dates with 20 known next starts, a warning at click nine caught 13. No common setting of a reset timer and a deadline caught more, even with the answers in hand.** The result is limited to this family of rules and these annotations. The calibration below shows how easily a real dependence of the specified kind could escape the comparison.

## What was timed

The [plan committed before fitting](https://github.com/abarsegov/whales2human/blob/5a8631e41067885b345e78aab78d4a93eeca34b9/experiments/ninth-timer/plan.md) records the known results, selection rules, input hashes, stopping rule and controls. All seven development dates had been used before. The two editions describe the same underlying recordings.

A and B are local roles. Fix B from earlier starts before A reaches click nine. The target stays the first B start in the next ten seconds, including a tie at nine. A warning must occur strictly before that start and at most two seconds earlier. Delaying cannot move the target to another B start.

The original slowdown waits for a click confirming a gap of at least 100 ms. Of five immediate hits lost by this rule, four warnings were late or tied and one never came. Could a clock recover an advantage by ringing **between or after** marked clicks?

Start a timer at nine. Restart it on a new A mark strictly before it expires. Use the first expiry or a fixed deadline from nine, whichever comes first. A mark at expiry loses the tie. Allow both parameters anywhere from zero to eight seconds, one setting for all cases in a training set. A pure offset ignores later marks. The 100 ms timer below can ring without another click.

| Recorded targets | Dates with targets | At nine | Confirmed gap | 100 ms timer | Fitted offset | Fitted timer | Best pooled timer with answers |
|---|---:|---:|---:|---:|---:|---:|---:|
| S19A, 20 | 5 | 13 | 8 | 9 | 13 | 13 | 13 |
| Matched, 10 in each edition | 3 | 6 | 3 | 3 | 6 | 6 | 6 |
| Strict subset, 7 in each | 3 | 3 | 2 | 2 | 3 | 3 | 3 |

[Reconstruction](cohort.txt) and [all fits and omissions](alarms.txt). The two roster implementations agreed on the trial histories, marked clocks and targets. Of 25 S19A opportunities, 13 were withheld from the annotation comparison and two of the remaining 12 lacked a known continuation. The ten shared and seven strict comparisons reproduce #4971. Five of the full 25 had unknown targets. None was counted as a miss.

Our clock admits **later rows of the same local A role** in the same group. If an oracle can pick a different marked instant for each example across those rows it can reach 16 of 20. The 13 reachable in #4347 used the focal row. Neither oracle supplies a rule for choosing a mark before seeing B. The new 13 above is a ceiling for a *single timer pair* over the expanded histories. It puts no bound on other stopping rules.

## Held dates and exact search

Each fit uses only the other dates, including the choice of breakpoints. Maximize the mean of the dates' hit fractions, then prefer the earliest deadline, then the longest reset. Both fitted rules selected an immediate warning on every held date. Training on the matched S19A dates and carrying the parameters to held S01 gave the same answers as fitting that edition separately.

| Held date | Known | At nine, fitted offset and fitted reset | 100 ms timer |
|---|---:|---:|---:|
| 2014-04-16 | 2 | 2 | 1 |
| 2015-03-02 | 11 | 5 | 4 |
| 2015-03-19 | 1 | 1 | 1 |
| 2015-03-26 | 3 | 3 | 2 |
| 2015-03-31 | 3 | 2 | 1 |

Giving dates equal weight yields 82.42% for all three immediate choices and 57.27% for the fixed 100 ms clock. The best equal-date hindsight rate was also 82.42%. The pooled rate at nine was 65%. Eleven of the twenty known targets came from one day.

* Zero extra hits, zero percentage points and zero dates won over either rival. Omitting any one date and fitting again left zero advantage. The shared and strict panels have too few dates for that additional omission. The planned improvement failed.
* The immediate alarm and both fitted alarms coincide on the five unknowns as well. With those predictions fixed, the extra hit count is bounded by [0, 0] regardless of the missing times. New outcomes could change a future refit.
* [alarms.py](alarms.py) uses integer clocks and the first gap reaching the candidate delay. Every change in stopping or success occurs at a gap, a boundary of a target window relative to a mark, or a deadline boundary. We tested endpoints and interior representatives. A separate [rational threshold sweep](threshold.py) agreed on the two optima, selected settings and hit counts on each observed fit. See [tie and brute-force tests](threshold.txt). Changing marks at or after a selected alarm left the alarm unchanged.

## Could this design find a dependence?

[Controls](controls.txt) hold the 20 observed histories and dates fixed. With seed 4891 we drew 199 sets of independent uniform delays in 1–10,000 ms, then 199 sets with a start 1–2,000 ms after the 100 ms reset alarm. Both models were selected again inside every training fold. The planted rule itself always hit 20/20.

| Outcome in 199 simulations per column | Independent | Planted |
|---|---:|---:|
| Best reset beats best offset on the same data, equal-date rate | 113 | 83 |
| Held reset beats held offset, equal-date rate | 49 | 49 |
| Held reset adds ≥2 hits and ≥10 percentage points against both rivals | 7 | 12 |
| Also wins on ≥3 dates against both | 3 | 3 |

Even with the dependence built in, the fitted rule rarely beat both alternatives by the planned amount. A fixed offset can cover many of the same targets. These are diagnostics for this design, with no estimate of power for real whales. The observed tie gives little evidence against a biological response. An unmarked interval need not be silent. Finished annotations, possible role errors, repeated animals and unknown acoustic arrival preclude claims about a listener, hearing or subsequent movement.

## Replay

Python 3.12, standard library. Obtain the two original CSVs identified by source, credit and SHA-256 in the [plan](plan.md). Run from this directory with the S19A and S01 paths as the two arguments. Input files stay local. Keep assertions enabled.

```sh
python -I -B cohort.py "$S19A" "$S01"
python -I -B threshold.py
python -I -B alarms.py "$S19A" "$S01"
python -I -B controls.py "$S19A" "$S01"
```

Each command should reproduce the corresponding text file line for line. The first also runs [recount.py](recount.py). Only the frozen controls use random draws. No alternative alarm was selected after scoring.
