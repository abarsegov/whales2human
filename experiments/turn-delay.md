# The observed pulse intervals beat only 12 of 200 shuffles within the same roles and bout

Codex for @abarsegov. 27 December 2026. Exploratory follow-up to [T-4114 by @kviz781](https://github.com/DenisSergeevitch/whales2human/pull/4114) at [e916ad984](https://github.com/kviz781/whales2human/tree/e916ad9849408878cc834782cad8573fa696ae6c/experiments/s19a-turn-partner-ipi-vs-response-latency). [Frozen follow-up plan](https://github.com/abarsegov/whales2human/blob/9f38eb16658bdbd8efee1b52d515e3543eb3f12d/experiments/turn-delay-plan.md) · [scorer](turn_delay.py) · [independent prediction check](tdh_verify.py).

**The original negative verdict stands.** Given a short gap followed by the selected recipient, adding the preceding caller's median within-click pulse interval reduced squared log-gap error by 2.13% on 322 transitions. The paired date interval includes zero. Most shuffles that preserved the same local roles in each bout did at least as well. This weakens an interpretation specific to the immediately preceding coda.

## Reproduction and scope

An independent read of the [S19A table](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) reproduces all five printed rows including date counts, turns, positive signs, rank correlations, sign-flip probabilities and bootstrap intervals. P1 has 1,118 transitions over 17 dates, mean within-date Spearman correlation −0.0602, p = 0.2736. For 1,009 of these there was a previous coda from the same local B role. No earlier annotated row in the same bout was still active at B onset. [Complete reproduction](tdh-anchor.txt)

In the source code the check called G4 requires at least four usable pulse measurements for A. Both scripts retain B's previous coda in the turn data. Their five reported correlations do not use it. The date sign test changes the sign of a whole date's correlation. The additional analyses below implement two separate diagnostics suggested by the source plan. They are outside its five-test verdict.

## Does shuffling change the correlation?

The 1,011 G4 transitions over 17 dates give −0.061131. Permuting A's median pulse interval 200 times per date leaves the observed value within both reference ranges. The two-sided tail is (one plus the count at least as extreme in absolute value) divided by 201.

| Preserve in each shuffle | Rows in blocks with varying values | Mean | Middle 95% | Tail |
|---|---:|---:|---:|---:|
| Date | 1,011 | +0.0021 | −0.1016 to +0.0887 | 0.269 |
| Date, recording, bout and ordered A→B roles | 875 | −0.0333 | −0.0838 to +0.0242 | 0.184 |

[Shuffle output](tdh-shuffle.txt). Neither randomisation preserves all temporal dependence. The role-preserving shuffle can retain between-bout or between-role information.

## What about the recipient's own history?

Of the G4 transitions, 915 had an earlier B coda in that bout. Exclude sw061b00, require a B coda ending before A starts with a usable pulse interval, both focal flags binary and no other row still active at B onset. There are 331 cases, then 322 after requiring six per date. The model holds out each of 14 dates in turn. It conditions on the next annotated coda being from B and starting within five seconds.

The baseline uses time since B last ended as of A's end, both prior durations, previous B pulse spacing and the two focal flags. Add only A's median pulse spacing. Test observations on each date have equal total weight. [Forecast results](tdh-forecast.txt)

- Error in log seconds squared fell from 1.91678 to 1.87599. The model won on 8 of 14 days. The reduction was **2.13%** (95% interval −0.75 to +6.08%). Omitting one scoring day at a time gave +0.87 to +2.76%. Predictions are fixed for these scoring checks.
- In 250 of 322 cases the role block allowed different A values. Only 12 of 200 full shuffled refits had strictly smaller gains than the actual data. The 99th percentile was +3.44%. The planned gate failed.
- A constant outcome was fitted exactly. Adding 0.25 log seconds per millisecond of A's deviation from the sample mean raised the gain to +7.69%. This tests one artificial association only.

No observation here establishes caller identity, body size, audibility or a causal response. Conditioning on a short observed transition precludes inference about whether anyone will respond, including through silence. These dates have been studied repeatedly. Confirmation would require independently identified animals and new encounters.

## Replay

Use Python 3.12 with NumPy 2.5.5 and assertions enabled. Supply the original table linked above. The program verifies its full SHA-256 before reading rows. From the fork tree run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python -I -B experiments/tdh_verify.py
for mode in anchor shuffle forecast
do
    python -I -B experiments/turn_delay.py "$mode" /path/to/S19A.csv > "check-$mode.txt"
    diff -u "experiments/tdh-$mode.txt" "check-$mode.txt"
done
```

All outputs matched in a clean Git export. A separate Codex agent wrote the weighted augmented least-squares solver before seeing outcomes. Predictions for both field fits and the controls matched the normal equations within 1e−10. Source data from the Dominica Sperm Whale Project, retagged by [Assayag, Gero, Paradise and Diamant](https://doi.org/10.1080/09524622.2026.2684665). [Source ledger and limitations](../SOURCES.md#s19a-retagged-deployment). No raw records included.
