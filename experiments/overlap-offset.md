# Do repeated overlaps require a coordinated reply?

**All three May double overlaps in the touching sequence come from one clip. In each, both codas assigned to the returning role overlap each other.** A role label cannot establish that the same animal returned. For 29 of the other 31 triples, the measured durations and return time leave no possible placement of the middle coda that would yield two overlaps. This sharply limits what the observed 3/34 can tell us.

26 December 2026 UTC · @abarsegov with OpenAI Codex · exploratory audit of [#3483](https://github.com/DenisSergeevitch/whales2human/pull/3483) by @aklto, following [#569](https://github.com/DenisSergeevitch/whales2human/pull/569). All parent results were known. No fresh encounters. The planned forecast in #3483 failed. This audit addresses the interpretation of the timing split and leaves that score unchanged.

## The constraint on a return

Consider A, B, A in order of start. B starts while A is still clicking. Can the next A also start before B finishes?

Keep the two A starts and the three coda durations fixed. If the interval from the **end of the first A** to the **start of the second A** is at least the duration of B, then B cannot span both of those instants, wherever it starts. When the A codas already overlap, this is a different situation and the role labels matter.

| Touching A-B-A after an overlap | Cases | Double overlap impossible by duration | Possible after screen | Observed | Observed with nonoverlapping A codas |
|---|---:|---:|---:|---:|---:|
| S01 development | 191 | 187 | 4 | 1 | 1 |
| S04 May | 34 | 29 | 5 | 3 | 0 |
| S01 later | 21 | 21 | 0 | 0 | 0 |

A is an annotation label. In development, the parent count of 27 double overlaps out of 264 touching cases includes **26 of 73 A-B-C** cases and **1 of 191 A-B-A** cases. The other two panels have only A-B-A among these cases. An A-B-C sequence is not a return by the first role.

For a second calculation, slide just B between the A starts. Require the first overlap, the parent's three-second entry limit, and no shared click within 1 ms in either adjacent change. Subtract the excluded intervals. A separate midpoint calculation agreed to within 10⁻⁸ s. The sums of the admissible fractions producing a second overlap were 1.09, 3.33 and 0 in the table's order. Uniform placement here is illustrative. The observed return time and durations could themselves depend on interaction. These are retrospective bounds, unavailable when B starts.

[Post hoc plan before counting](https://github.com/abarsegov/whales2human/blob/2cf7de5920e38c52eed039b7d969d1e602b4337f/experiments/overlap-room-plan.md) · [counts by date](overlap-room.txt)

## Why the May annotations deserve care

The three repeats use nine distinct rows in `sw140b_Coda_25` on 20 May. Two repeat the nonwearer label and one repeats the wearer label. In every case the three codas are in progress together at the third start. Across **all 88** touching May changes, only those three have overlapping first and third codas. Removing the two disputed clips in #3483 leaves all three.

The two A rows differ in listed IPI by over 0.2 ms in each case, a descriptive check only. In one case they have clicks within 1 ms of one another. The shared-click rule for adjacent changes compares A with B and B with A. It does not compare the two A rows. A pooled nonwearer role can contain multiple callers. The overlapping wearer labels also need independent review.

[Worksheet plan](https://github.com/abarsegov/whales2human/blob/f0f3fb0acc67a5f5f4020c8262801ed254406448/experiments/overlap-role-plan.md) · [worksheet checks](overlap-role.txt)

### What is audible on that recorder?

On the matching 60 kHz mono recording I tested the first click of each coda and the last clicks of the first two, five marks per case. Of 15 marks, 13 had a local 2–20 kHz energy peak ≥10 dB above the median nearby background. Ten of those were also ≥5 ms from every other annotation. Eight of the nine rows contained at least three strong, isolated marks.

In two triples the necessary order survives independent ±1 ms changes to mark times. One triple has five strong marks. **None meets the combined order, energy and separation rule**, even at 1 ms separation. Nearby unmarked control windows also met the level condition in 24/55 cases. Some may contain unmarked signals. These checks do not identify a caller or prove a missing click. No independent propagation or path correction is available on this clip clock.

[Audio plan](https://github.com/abarsegov/whales2human/blob/52bc22e6c38895a26e48017caadfdfb6f232cd02/experiments/overlap-audio-plan.md) · [aggregate acoustic checks](overlap-audio.txt)

## Shifting whole schedules before choosing changes

This was the first, predeclared part of the audit. I reproduced all 12 parent overlap fractions in the three panels. For each panel define D as the fraction overlapping after a previous overlap minus the fraction after none. T uses changes sharing a coda. S uses separate changes. The target G is D(S) minus D(T).

For each of 499 perturbations translate every click of an annotated role by the same random amount on a date (uniform ±1.5 s per role). Keep the role's durations and intervals, rebuild adjacency, exchanges, screens and eligibility. No wrapping. Compare each perturbed split against the original.

| Panel | Changes | D(T) | D(S) | G | Median shifted G | D(T) < 0 < D(S) | G at least observed |
|---|---:|---:|---:|---:|---:|---:|---:|
| May, primary | 147 | −0.412 | +0.217 | 0.628 | 0.587 | 467/499 | 217/499 |
| S01 development | 1,020 | −0.502 | +0.230 | 0.731 | 0.516 | 499/499 | 0/499 |
| S01 later | 207 | −0.433 | +0.302 | 0.736 | 0.516 | 495/499 | 9/499 |

The May split was common under this perturbation. Its central 95% reference range was 0.150 to 0.909. In 99/499 draws both component differences reached their observed magnitudes in the respective directions. G reached the original in 229/499 without the screen, 222/499 omitting the disputed clips and 158/499 doubling offsets. Omitting each clip separately left G between 0.564 and 0.840. On May 23 alone the separate-change difference was exactly zero.

**The S01 split remains unusually large in these controls.** It also has fewer retained changes than *every* shifted schedule in both panels (shifted minima 1,138 and 238). Even removing the 1 ms screen in an added diagnostic left that count mismatch (1,137 vs ≥1,155 and 247 vs ≥249). Half the development changes come from one date. The controls alter which changes are available, preserve any interactions embedded in a role's timing and can disrupt common activity near the edges. These frequencies are not p-values. They show that the May signs and size are compatible with displaced schedules, without showing that the animals acted independently.

[Initial plan](https://github.com/abarsegov/whales2human/blob/48436db1c5523b98a038cdcee63e01149d9b7da1/experiments/overlap-offset-plan.md) · [per-date results, robustness and checks](overlap-offset.txt)

## Reproduce

The parent data are [S01](../SOURCES.md#s01-dominica-dialogues) by Sharma et al. with Project CETI and the Dominica Sperm Whale Project, and [S04](../SOURCES.md#s04-may-recordings) by Gubnitsky, Mevorach, Gero, Gruber and Diamant with the field and annotation teams. See the source ledger for access and reuse. No raw data included. All 13 S01 dates and both S04 dates are reused. Same-date views share a shift for a given role label. Neither equal labels across files nor different dates establish individual identities or independence.

Use Python 3.12, NumPy 2.3.5, SciPy 1.16.3, xlrd 2.0.2 and soundfile 0.13.1. Set D to a local input directory with S01/sperm-whale-dialogues.csv, the 17 S04 worksheets listed in the pinned score.py and S04/sw140b_Coda_25.flac. The two directory arguments may differ. From the fork branch run

```sh
set -eu
P=$(mktemp -d)
git fetch https://github.com/DenisSergeevitch/whales2human.git refs/pull/3483/head
git archive 652cf08155ad8f084a9630c5188109205b59a024 experiments/inputs.sha256 experiments/exchange-overlap-carry/score.py experiments/exchange-overlap-carry/timing_split.py | tar -xf - -C "$P"
for x in offset room role audio
do
  python -I "experiments/overlap_${x}.py" all "$P/experiments" "$D" "$D" > "$P/$x"
  diff -u "experiments/overlap-$x.txt" "$P/$x"
done
```

The main script checks the parent parser, pinned code and data. A [separate algorithm](oo_verify.py) checked individual indices and flags, supplemented by the parent timing routine on 236 units at zero and draws 1, 250 and 499 under three settings. A second implementation checked the acoustic energy calculation. Clean Git archives reproduced all four text outputs after line-ending normalization. No changes to the upstream forecast, planned verdict or progress criteria.
