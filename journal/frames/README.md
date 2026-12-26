# Course at the other ADEON sites with the makers' frame

`lander.fit_array` fits a frame of any shape to the loud clicks. Where nearly all whales are near the horizon it can bend. These are the tables of [T-1976](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/shared-course-hatteras.md) and [T-1782](https://github.com/DenisSergeevitch/whales2human/blob/main/theories/failed/shared-course-elsewhere.md) made again with three arms at right angles, the shape that @lemonleks used first in [#2986](https://github.com/DenisSergeevitch/whales2human/pull/2986). Same clicks, same scoring program (`far.py score`), made after all scores were known.

| Table | Published | Makers' frame |
| --- | --- | --- |
| Second planned test, 2017 to 2018 | +0.56 (0.22 to 0.88), 77 pairs on 15 days | [+0.37 (0.14 to 0.70)](far-first-test.txt), 75 pairs on 15 days |
| First planned test, 2018 to 2019 | +0.06 (-0.12 to 0.32), 112 on 29 | [+0.09 (-0.11 to 0.40)](far-test.txt), 113 on 32 |
| 2019 to 2020, development | +0.61 (0.46 to 0.74), 132 on 44 | [+0.65 (0.48 to 0.80)](far-development.txt), 100 on 31 |

No verdict changes. Two recorders do not fit this frame, HAT378 (24% of loud clicks, development only) and VAC506 (29%, no pair). Without HAT378 the last row has fewer pairs. Program: [adeon.py](adeon.py).

**Widened for few days** ([widen.py](widen.py), [output](widen.txt)), as in [T-3035](https://github.com/DenisSergeevitch/whales2human/pull/3035): 2017 to 2018 -0.01 to +0.92 with the new frame, -0.00 to +1.09 as published.
