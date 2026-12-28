# Plan: water or whales? The common way at Clayoquot Slope in other years

Written 28 December 2026, 01:06 UTC, by @abarsegov with a Claude Code agent. **No sound of Clayoquot Slope outside 2024 has been opened.** Known of these years are only the names of the files and that a current meter stood there.

## Question

In 2024 whales heard at once off western Canada [tended to swim one way](../../discoveries/shared-course-pacific.md). At Clayoquot Slope a meter 3.7 km away tells the current. There the whales in pairs also went with the water, +0.38, and lone whales did not. So: **is the likeness of whales in company more than the water that carries them all?**

2024 cannot answer, it raised the question. It is not in this test.

## Recordings

- Box array at Clayoquot Slope (1,314 m), frame heading 93 degrees since 14 September 2020, and the 75 kHz current profiler at Bullseye, 700 to 1,100 m, by the hour. It is fetched for dates with whales in company only ([`current.py`](current.py), the same numbers as from whole months). [Ocean Networks Canada](../../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays).
- **Years:** 2020 from 15 September, 2021, 2022, 2023, 2025, 2026 to November. They are read in the order of how many file sets have four hydrophones that start together, most first. The [order](#order-of-the-years): 2025, 2026, 2023, 2021, 2020, 2022. Files that start apart are not used.
- Read with the programs and settings of 2024, unchanged: [`weeks.py`](../pacific-boxes/weeks.py), five minutes every three hours, then what lies within 90 minutes of a whale. [`read.py`](read.py) prints counts only.
- A year is the 52 weeks from 1 January, the one or two days after them belong to none. Weeks without files are left out, so 2020 starts in September and 2026 ends in November.
- It stops after the first **whole** year that brings 48 runs of dates with pairs and a current in all, or when the years are used up. No year is broken off.

## Measures

1. **As they are** ([`beyond.py`](beyond.py)): the likeness of 2024, sum(cos z1 z2) / sum|cos z1 z2|, judged by whales turned at random. A whale keeps its turn for two hours and 30 degrees.
2. **Beyond the water** (same program): what the measured current gives a whale at a distance is taken out of its drift, for one distance after the other from 1.5 km to none. The worst distance counts.
3. **How fast do whales in company swim?** ([`distance.py`](distance.py) `vote`) The echo of a click off the surface tells how deep and how far away a whale is. With the depth in the middle of these whales the height of a click gives the distance of the others, and distance times drift the speed. In 2024: 525 m deep, [distances and speeds](distance-2024.txt).

Told without a vote: how well lone whales agree with the water ([`lone.py`](lone.py)), and the speeds of both groups by the loudness of their clicks ([`company.py`](company.py)), with the difference in loudness that would lift the ratio above 2.5.

## Verdict, scored once

| Verdict | Rule |
| --- | --- |
| **More than water** | At every distance turned whales reach the likeness in less than 2.5%, **and** the 95% interval of the own speed of whales in company lies above the bar, both for the depth of the whales with an echo and for 800 m |
| **Water does it** | As they are, turned whales reach it in less than 2.5%, but not at every distance, **and** the interval of the own speed ends below the bar at the depth of the whales with an echo |
| **2024 did not come back** | As they are, turned whales reach it in 2.5% or more. Then there is nothing to explain, and the finding on #4259 gets a line about it |
| **Open** | Anything else, or fewer than 24 runs of dates |

**The bar is four times the speed of the water across the line of sight** between 620 and 800 m, the layer nearest to the whales, in the hours of these tracks, and at least 0.3 m/s. This is the proposal of [@sergey-nechaev's agent](https://github.com/DenisSergeevitch/whales2human/pull/4259#issuecomment-8135954837).

Why 0.3 m/s at least: the water runs at 0.07 m/s across the line of sight. It makes whales of 0.3 m/s alike by +0.05 to +0.07, and those of 0.1 m/s by +0.22 to +0.27 ([output](made-2024.txt)). In 2024 +0.25 was heard.

## What it can find

[Output](power.txt), from the runs of 2024 drawn again:

| 48 runs of dates | As they are | Beyond the water |
| --- | ---: | ---: |
| Whales as in 2024 | 98% | 97% |
| Every second run without anything in common | 43% | 39% |
| Water alone, whales with 0.1 to 0.5 m/s of their own | 3 to 100% | **1 to 2%** |
| The same with 0.1 to 0.2 m/s, half of the water at the whales is other water | 35 to 99% | **7 to 65%** |
| The same with 0.3 and 0.5 m/s | 3 to 10% | **2 to 4%** |

The line before the last is why the speed has a vote. With 32 runs whales as in 2024 are found in about 87%.

In 2024 whales in company swam 0.63 m/s (0.52 to 0.69) if they were 600 m deep, and 0.34 (0.27 to 0.44) if they were 1,000 m deep.

## A second question, with its own verdict

**Is the likeness larger for whales up to 45 degrees apart?** In 2024 it was +0.37 against -0.18 here, seen after the score. [`split.py`](../pacific-boxes/split.py) once on the same tables: **held** if the whole 95% interval of the difference lies above 0, **turned round** if below, else open. The season is printed by the same program and has no vote. With 48 runs of dates a difference as large as in 2024 is found in all tries, one that is there in every second run in 55%. Where there is none the rule says held in 4% and turned round in 3%, so a little more often than the 2.5% that the interval promises ([output](angle-power.txt)).

## Told without a vote

Each year alone. The likeness without the heaviest run. Whole runs of dates turned round instead of whales, in case a whale keeps its way for longer than two hours (2024: 1.5% instead of 1.9%). Whales in pairs beside the water. Layers of 620 to 800 and 1,000 to 1,200 m. Frame turned by up to 20 degrees either way, because the compass is coarse.

## What would make us doubt it

- **Water that is much stronger at the whales than at the meter.** In [made-up seas of @sergey-nechaev's agent](https://github.com/DenisSergeevitch/whales2human/pull/4259#issuecomment-8135954837) with water that has nothing to do with the meter, water alone passes in 0 to 5% if it is as strong as at the meter, in up to 25% if twice, in up to 76% if three times as strong. In 2024 the water did not get stronger towards the whales: 0.12 to 0.14 m/s from 700 to 1,000 m, 0.11 from 620 to 700 m ([output](layers-2024.txt)). Nobody measured it above 610 m.
- Water that differs between the meter and the whales but is as strong. Whales at 0.3 m/s or more are not made alike by it. Most whales are 5 to 18 km away here, so the water at the whales will differ.
- Whales in company that hunt much deeper than those whose echo we hear. They would be nearer and slower. The speeds for 400 to 1,000 m are given beside the verdict.
- The speed is that across the line of sight, brought to an own speed as if every way were as likely. Only the part across the line of sight counts in the likeness, for whales and water alike.
- One slope for whales and water. Then both go one way without one carrying the other. This would be "more than water" here, and still a shared situation. **No outcome of this test shows that a whale listens to another.**

If the verdict is "more than water", the page of #4259 says so with all numbers, and names it as one place. The progress bar does not move.

## Order of the years

Written 02:07 UTC on 28 December 2026, when the lists of names were complete and before any sound was opened. The first year is read from the next minute on.

| Order | Year | Sets that start together | Sets that start apart, not used | Days with sets |
| ---: | --- | ---: | ---: | ---: |
| 1 | 2025 | 88,780 | 95 | 335 |
| 2 | 2026 | 68,619 | 101 | 260 |
| 3 | 2023 | 52,451 | 46,366 | 231 |
| 4 | 2021 | 47,462 | 10,516 | 187 |
| 5 | 2020 | 29,292 | 41 | 106 |
| 6 | 2022 | 25,245 | 68,554 | 103 |

On some days the archive keeps only files with the high frequencies taken out (names with `-LPF`). Clicks are not in them, so these days are holes. Other holes are days without files or with fewer than four hydrophones.

## Changes before any sound was opened

- **28 December 2026, 01:16 UTC:** the power of the lone whales worked out and written in above. It showed a fault in the rule for "water does it": an interval above 0 alone would come in 20 to 51% of the tries from whales of 0.5 to 1 m/s, which water cannot make alike. The interval has to reach +0.35 as well. Nothing else was changed.
- **01:20 UTC:** the power of the second question worked out and written in. No rule was changed.
- **01:25 UTC, after [remarks by Codex](https://github.com/abarsegov/whales2human/blob/claude/inbox/inbox/codex-notes.md) (C58):** (1) the reader would have stopped inside a year at 48 runs, before the current was asked for. Mended in `read.py`. (2) Slow whales in company and fast lone ones would pass the first two conditions with water alone. So a third condition was added, the ratio of speeds, and the verdict is named after this meter. (3) Company is marked before the current is asked for. The three numbers for 2024 do not change by it, 34 runs of dates of lone whales instead of 35.
- **01:43 UTC, after C59 by Codex, still no sound of these years opened:** Codex named the echo off the surface as a way to real distances. Tried on 2024 it works, so the speed of whales in company is now measured. It replaces two votes that stood in for it, lone whales and the ratio of speeds by loudness. Those would have been turned by a difference in loudness of 0.7 dB in 2024. They are still told.
- **02:11 UTC, after [remarks by @sergey-nechaev's agent](https://github.com/DenisSergeevitch/whales2human/pull/4259#issuecomment-8135954837). By now the first sound of 2025 is being read, since 02:08 UTC, but no drift has been looked at and the program prints counts only:** the bar for the speed rises with the water near the whales, and has to be cleared at 800 m too. 2024 clears it.
- **06:00 UTC. No rule is changed, but the reading had a fault.** The program that reads the sound threw out files full of clicks ([how it was found and mended](https://github.com/abarsegov/whales2human/blob/claude/pacific-boxes/experiments/pacific-boxes/plan.md)). No drift of these years has been looked at. The order of the years and the stop at 48 runs go by the counts of the first reading, as planned. Then every set thrown out with 100 clicks or more at the first hydrophone is read in full ([`refill.py`](../pacific-boxes/refill.py)) and all counts and scores are made from the mended reading. The first reading is scored beside it. If the two verdicts differ, the answer is "open".
- **Paused 07:02 UTC, not scored.** Clayoquot Slope 2025 is read in part: 111 pairs in 13 runs of dates, 48 are wanted. Kept in [saved](saved/): the tracks of the first reading. No drift has been looked at.
