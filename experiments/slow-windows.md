# Slow clicks on two tags, with each first mark counted at most once

**Counting two uncertain targets differently can erase the advantage.** In the closest matches with no overlapping windows, one disputed mark was always a cue hit and another was always a control hit. Counting both or neither cancels them. Counting only the second one can produce a tie.

26 December 2026 UTC · @abarsegov with OpenAI Codex. This follows @Waland2's [#3338](https://github.com/DenisSergeevitch/whales2human/pull/3338) on sw19_241a/b in Norway on 29–30 August 2019. [Plan before matching](https://github.com/abarsegov/whales2human/blob/adc26ad0159729af1502ec553a751bb352a65dec/experiments/slow-windows-plan.md) · [additional check after finding the zero bound](https://github.com/abarsegov/whales2human/blob/ac37acb2ffefb6263b7c00d6bc19d2d4cf12bec1/experiments/slow-windows-count-plan.md). One previously studied deployment. No new listener identification or biological replication.

## Why the weighting matters

[Original replay](sw01.txt). Every two seconds a slow click recorded on the sending tag two to four seconds earlier is used to forecast a first slow click on the other list in the next ten seconds, following the [history screens and matching rules](slow-reply-copies/README.md). The 86 original matched cues yielded eight hits from four marks. The combined cue and control arms had **five** distinct positive targets. Two appeared on both arms. The original analysis gave one vote to each cue and divided its control vote among its matches. The difference reproduces at +5.890 percentage points raw and +2.983 after excluding possible copies.

Here every cue gets one control from its original set. Within each recipient list, every selected ten-second window must be disjoint from every other selected window, including controls across minute boundaries. Thus the same first mark cannot score twice. The two directions may still share a physical sound. Maximize the number of pairs before looking at outcomes, then bound the difference over **all** such designs. This measures sensitivity to the assignment of windows. It changes the comparison and leaves the original calculation intact.

## Nominal clock

[Exact ranges](sw02.txt) · [independent integer program](sw02b.txt). Each entry below is the number of cue hits minus control hits. Partial credit here means deciding separately for each disputed first mark if it counts. Keep all other labels fixed.

| Sender to receiver | Pairs | Count all | Remove all disputed | Allow either decision per disputed mark |
| --- | ---: | ---: | ---: | ---: |
| a to b | 29 | −1 to 0 | −1 to 0 | −1 to 0 |
| b to a | 23 | +2 | +2 | +1 to +3 |
| Combined | 52 | +1 to +2 | +1 to +2 | **0 to +3** |

The pooled ranges are +1.92 to +3.85 points with either uniform rule and 0 to +5.77 with separate decisions. Requiring the shortest total cue-to-control distance among maximum designs (662 seconds) leaves the ranges unchanged.

[Why zero is attainable](sw05.txt). The numbers are the original [target ranks](../theories/current/slow-reply-copies.md), with the receiving tag first. Among the 27,648 closest schedules, a17, a23 and a54 always count on the cue arm before screening. **a26 always counts on the control arm.** b21 is a control hit in 13,824 schedules and unused in the others.

| Count a23 | Count a26 | Pooled extra hits in the closest schedules |
| --- | --- | ---: |
| No | No | 1 to 2 |
| No | Yes | 0 to 1 |
| Yes | No | 2 to 3 |
| Yes | Yes | 1 to 2 |

For example, set a23 aside and keep a26. Whenever b21 is selected, two cue hits (a17 and a54) meet two control hits (a26 and b21). This is an admissible credit pattern. The counts provide no odds that one schedule or credit decision is true.

## Attempts to break the result

- [Other clocks](sw03.txt). Shifting b by −1 s gives −1 to +2 extra hits in 54 pairs. At +1 s the range is −1 to +3 in 55. The two ship-based adjustments give 0 to +3 and −2 to +3, both in 53 pairs. These ranges use separate credit decisions for disputed marks. The nominal minimum also fails to beat the upper raw differences at the two one-minute shifts.
- [Earlier controls](sw03.txt). Restricting controls to earlier times leaves 29 maximum pairs and +1 to +2 extra hits. A maximum matching can still use later eligibility to decide which earlier pairs to keep.
- [Forward matching](sw04.txt). Instead, at each cue use the most recent unused eligible earlier control at the same offset on a ten-second grid. At offsets 0, 2, 4, 6 and 8 seconds, 5, 8, 6, 4 and 7 pairs remain. Screened excesses are **1, 0, 0, 0 and 1 hits**. Both directions have a match on every grid. Three grids give a tie. These are overlapping views of one record.

No positive lower margin survives the required checks. This does not show that whales failed to answer. Missing detections, shared activity, uncertain clocks and the inability to assign sources from two lists alone all remain. The most useful clarification for this example would be independent source evidence for **both** a23 and a26.

## How to check the bounds

[The schedule program](slow_windows.py) lists compatible pairs within each minute, retaining the first and last occupied starts, then combines minutes with a ten-second exclusion across boundaries. For each last start it retains the best count and optionally least distance, summing ties and keeping extreme scores. [The integer program](slow_windows_milp.py) instead puts one binary variable on each admissible link. At most one selected endpoint can lie in each ten-second interval beginning at a candidate start. It checks the optimum and bounds in both directions. [The endpoint enumeration](slow_windows_count.py) removes or pairs the earliest available start and memoizes the remaining set. It verifies counts and signed contributions.

During verification the second reader initially treated the matching grid as starting at clock zero. It stopped before optimization. The [original sampler](slow-reply-copies/score.py) starts the grid at 4,230 + 3 × 60 seconds, 30 seconds out of phase. Restoring that origin made the two computations agree. Use LF checkouts because the upstream sampler verifies source hashes.

## Replay

Follow the [source and installation steps](slow-reply-copies/README.md). Use Python 3.12, NumPy, rdata 1.1.0 and SciPy with milp (tested with 1.16.3). Keep data and the new locator CSV outside the repository. D contains both original data files. From the repository root run

```sh
python3 -IB experiments/slow-reply-copies/score.py "$D" --details "$D/locators.csv" > "$D/replay.txt"
diff -u experiments/slow-reply-copies/score.txt "$D/replay.txt"
python3 experiments/slow_windows_read.py "$D/locators.csv"
python3 experiments/slow_windows.py "$D/locators.csv" nominal
python3 experiments/slow_windows_milp.py "$D/locators.csv"
python3 experiments/slow_windows.py "$D/locators.csv" clock
python3 experiments/slow_windows.py "$D/locators.csv" phase
python3 experiments/slow_windows_count.py "$D/locators.csv"
```

Expected audit outputs in order are [SW-01](sw01.txt), [SW-02](sw02.txt), [solver](sw02b.txt), [SW-03](sw03.txt), [SW-04](sw04.txt) and [SW-05](sw05.txt). No individual data files or local locators are included.

[Acoustic marks S2648R](../SOURCES.md#s2648r-norwegian-sound-intervals) from Alec Burslem, Patrick Miller and Saana Isojunno, [OSF g698z](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0. [S160W](../SOURCES.md#s160w-norway-2019-paired-tags) from Paul J. Wensveen and colleagues, [pressure source](https://github.com/PaulWens/sperm-whale-RL-v-Distance/tree/0a36e4c7cccc514bf19796b3ae5f087bda9d4904), local use only. Credit to the 3S-2019-OPS field, audit and depth teams.
