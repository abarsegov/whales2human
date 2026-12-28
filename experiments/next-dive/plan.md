# Do another whale's clicks tell how fast a whale will click in its next dive, beside its own last dive?

Frozen on 27 December 2026, 17:41 UTC, before any sound of the test years was opened. By @abarsegov with Claude. **Status: open.**

## The question

A hunting whale clicks for about half an hour, is silent for about ten minutes and dives again. Its pace in the next dive is much like that in the last one. Do the clicks of **other** whales, heard before the next dive begins, make the forecast better? That is the question of this project for one behaviour: another whale's sound, beside the whale's own past.

- **What is foretold:** the median interval between clicks in the next dive of a followed whale.
- **When:** at the first click of that dive. Every click of another whale that is used came before it.
- **Caller:** all other whales heard since the start of the last dive, 5 degrees or more away from the followed whale in both of its dives, with at least 100 clicks and a steady beat. Their mean pace counts.
- **Strongest rival:** a shared hour. Food, depth or the mix of whales set the pace of all. **This test cannot tell that from listening.** If it holds, it says that the forecast gets better and not why.

## Recordings

Four hydrophones on one frame at the Barkley node off Vancouver Island, 641 m, [Ocean Networks Canada](https://doi.org/10.34943/fcce9ecb-e0e2-47f9-ae0b-426302b06d67), read as in [pacific-boxes](../pacific-boxes/README.md).

- **Development, seen:** April to November 2021. 83 cases of 61 whales on 25 dates in 13 runs of dates. Everything here was chosen on it, after looks at pace, drift and length of the dive. Only the pace looked promising.
- **Test, not opened:** whole years at the same place in this order: 2022, 2023, 2025, January to November 2026. After each year cases and runs of dates are counted, nothing else ([`years.sh`](years.sh)). Reading stops after the first year that brings them to **32 runs of dates**, or after the last. 2024 is left out because it is being read in part for another question.
- The first question of [pacific-boxes](../pacific-boxes/plan.md), whether whales drift one way, keeps these years closed. No likeness of drifts is worked out here.

## The rule

Program: [`next_dive.py`](next_dive.py). A whale is followed over a pause of up to 40 minutes by its bearing alone. A dive is a row of 100 clicks or more over 6 minutes or more without a hole of 4 minutes. Both dives must have a steady beat (spread below 0.25).

1. **Two formulas are frozen** in [`formulas.json`](formulas.json), for the logarithm of the pace: from the own last dive alone, -0.0073 + 0.9802 own, and with the others, 0.0016 + 0.9473 own + 0.0674 others. The second goes half of the way from the first to the one fitted on 2021. That finds a weak effect more surely ([`power.txt`](power.txt)).
2. **Score:** by how much the second formula lowers the squared error. A run of dates counts with the root of its number of cases.
3. **Chance:** the gain of every run of dates is turned round or not at random, 10,000 times.
4. **Held** if the gain is above 0 and chance does as well in less than 2.5%. **Failed** otherwise. With fewer than 24 runs of dates after the last year: **undecided**, and the score is not opened.

## What the test can see

From the runs of 2021 drawn again, with a known share of the others in the next pace:

| Share | 24 runs | 36 runs |
| ---: | ---: | ---: |
| 0 | 0% | 0% |
| 0.07 | 16% | 18% |
| 0.14, as in 2021 | 90% | 99% |
| 0.20 | 100% | 100% |

So a failure speaks against a share as large as in 2021 and not against half of it.

## What 2021 shows

Gain 7.0% (2.8 to 13.0%), 11 of 13 runs better ([output](development.txt)). It is the material the formulas come from, so it proves nothing. **A first look gave 15%, because clicks of the others after the start of the dive were used.** Cut at the raw clicks it is what stands here.

## Given with the score, without a vote

- **A mix-up of whales.** If the followed whale is in truth the other one, its next dive looks like the other's. Others 15 degrees or more away, and others heard on their own bearing in both dives, so that two whales are certain. **In 2021 the last group shows no share (-0.01, 38 cases, 6 runs).** If its gain is 0 or less in the test, the text says in its first lines that a mix-up is not excluded.
- **Not listening:** whales first heard after the dive began. They cannot have been heard before it. If they tell as much, the shared hour is enough.
- Whales of other dates in place of the others. Two others or more. Without the largest run of dates.
- **A longer own past:** the share of the others beside the last dive and the mean of all dives before it. In 2021 +0.13 (-0.13 to +0.30), 26 cases. If the interval holds 0, the text says "beside its last dive" and not "beside its past".

## Steps

```sh
python3 next_dive.py cases WORK/bac21 cases-BACNH-2021.csv
python3 next_dive.py learn cases-BACNH-2021.csv > formulas.json
python3 power.py cases-BACNH-2021.csv > power.txt
bash years.sh WORK/next-dive 10                                 # reads the test years, needs a free key of the archive in ONC_TOKEN
python3 next_dive.py score formulas.json WORK/next-dive/*/cases.csv     # once
```

## Added 18:09 UTC on 27 December, while the first test year is being searched

Known by now: names of files, and that the search of 2022 for whales is running since 17:56 UTC. No followed whale and no case of a test year has been made. The table of the search has a column with the pace of the longest rows in each five minutes. It is written to a file that I have not read, and the first version of this paragraph was wrong to say that no pace had been made. Nothing in the rule changes.

- **In 2022 and most of 2023 the four hydrophones did not start their files together.** 6,093 sets of four in 2022 begin at the same millisecond and 89,874 do not. Without that the bearings are not known, so only the first are read, as in 2021. One hour in the middle of each month was looked at for the other years: together in May, November and December 2023, and in every month of 2025 and 2026 that has files.
- So 2022 and 2023 will give few cases, and most of the test will be 2025 and 2026. The order of the years stays.

## Added 20:00 UTC on 27 December, before any case of a test year is opened

Known by now: 2022 gave 1 case in 1 run of dates. 2023 is being read. Nothing in the rule changes.

- **How often is the wrong whale taken after a pause?** Of 26 long stretches of 2021 in which a whale is heard without a hole, a false pause was cut out, with all other whales left in place ([program](mixup.py), [output](mixup.txt)). While others were heard, another whale was taken for the followed one in 0% of false pauses of 6 minutes, 4% of 10, 6% of 15 and 8% of 20. At the surface a whale may turn, so these are **lower limits**.
- **What would that make by itself?** In made-up runs in which the others tell nothing, but 4 or 8% of the next dives are another whale's, the test is passed in 1 to 6%, with a gain of 0 to 2%. With 15% it is passed in 20 to 36%, with 25% in 57 to 88% ([program](mixup_gain.py), [output](mixup-gain.txt)). The share fitted then is as large as the part of wrong dives.
- So a pass with a fitted share near 0.13, as in 2021, could be made by one wrong dive in seven. That is about twice what the false pauses show. **If the test holds, the text says so,** and the rows "15 degrees or more" and "heard in both dives" decide how strongly.
- [`recount.py`](recount.py) is a second program for the score. On 2021 it gives the same gain. The exact chance there, over all 8,192 ways to turn 13 runs, is 0.34%. The two programs draw 0.21 and 0.39%.

## Added 20:47 UTC on 27 December, before any case of a test year is opened

Known by now: counts of 2022 only, 1 case in 1 run of dates. 2023 is being read. The rule stays.

- **More of 2022 and 2023 can be read.** The plan takes sets of four files that start together. In these two years most do not: 480 sets near a whale do in 2022 and 11,447 do not, in 2023 it is 6,934 and 3,730. Their clocks can be set right from the clicks ([how, and how well](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/experiments/pacific-boxes/plan.md)): bearings come back to half a degree or better, and an error stays the same for days.
- They are read by the same programs into folders of their own (`2022a`, `2023a`) and count like the other years. The reading stops as before, after the first year with 32 runs of dates or more in all. That depends on counts only.
- Without a vote: the score with and without these sets.

## Added 21:36 UTC on 27 December, before any case of a test year is opened

- The note above says that a clock error stays the same for days. The clocks do, the bearing does not quite: it moves a little as a whale rises or sinks. Codex found it. Tried on all of 2021, bearings of whales change their drift by 0.002 to 0.005 degrees a minute, so 0.1 degrees in 20 minutes ([measured](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/experiments/pacific-boxes/plan.md)). Whales here are followed within degrees, so the rule stays.
- The sets read for the clocks are now spread evenly over a stretch. The reading of the recovered sets was started again.

## Added 06:00 UTC on 28 December, before any case of a test year is opened

Known by now: counts only, 76 cases in 20 runs of dates from 2022 and 2023. 2025 is being read.

- **A fault in the reading.** The program that reads the sound threw out files full of clicks, 5 to 10% of those with 300 clicks or more, because rows come by chance where many whales click ([how it was found and mended](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/experiments/pacific-boxes/plan.md)). For this question that matters: a file that is thrown out in the middle of a dive looks like a pause of five minutes, and the "next dive" is then the same dive.
- **What is done.** After the reading stops, by the same rule and the same counts as before, every set thrown out with 100 clicks or more at the first hydrophone is read in full ([`refill.py`](../pacific-boxes/refill.py)). `together.py track` and `next_dive.py cases` run again on all years. **The mended reading decides,** by the frozen formulas and the frozen rule: gain above 0 and chance below 2.5%. If it has fewer than 24 runs of dates the test is undecided and not opened.
- **The first reading is scored too and told beside it.** If the two verdicts differ, the text calls the test undecided.
- The formulas were fitted on 2021 with the fault in it. They stay as they are. What the mending does to 2021 is told as well.

## Paused 07:02 UTC on 28 December, not scored

2022 and 2023 are read: 76 cases in 20 runs of dates. 2025 is read in part. 24 runs are needed, and the files full of clicks have to be read again first. Kept in [saved](saved/): cases and tracks of the first reading. No case has been opened.
