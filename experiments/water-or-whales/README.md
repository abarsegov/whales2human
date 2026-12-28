# Water or whales? Clayoquot Slope in other years

**Plan, nothing scored.** In 2024 whales heard at once at Clayoquot Slope [tended to swim one way](../../discoveries/shared-course-pacific.md), and they also went with the current that a meter near by measured. This test asks in other years whether their likeness is more than the water that carries them all.

- [Plan](plan.md), written before any sound of these years was opened.
- [`beyond.py`](beyond.py) takes the water out and scores the rest, [`lone.py`](lone.py) asks whales without company, [`read.py`](read.py) reads the years. [What it can find](power.txt), [what lone whales would show](lone-expect.txt), [how often they clear the water](lone-power.txt), [what the question about the angle can find](angle-power.txt), [the verdict when lone whales are faster](stress.txt).
- [`distance.py`](distance.py) tells from the echo off the surface how far away and how fast the whales are: [2024](distance-2024.txt), [what water makes of such whales](made-2024.txt), [heights and delays](heights-2024.csv.gz).
- [`layers.py`](layers.py) asks whether the water gets stronger towards the whales: [2024](layers-2024.txt).
- [`company.py`](company.py) compares the speeds of lone whales and of those in company, with [the loudness of their clicks in 2024](levels-2024.csv.gz).

**What the final rule cannot see, worked out on 28 December 2026 before any score.** @sergey-nechaev's agent asked what happens if the water at the whales is stronger than at the meter ([table](https://github.com/DenisSergeevitch/whales2human/pull/4259#issuecomment-8135954837)). [`strong.py`](strong.py) is our own program for it, in which the same made-up whales give the pairs and the speed. How often water alone ends as "more than water", in brackets under the rule that this table was made for ([output](strong.txt), 100 tries each, good to 10 points):

| Own speed of the whales | Water as strong as at the meter | 2 times | 3 times | 4 times |
| --- | ---: | ---: | ---: | ---: |
| 0.10 m/s | 0% (0%) | 0% (0%) | 0% (14%) | 10% (81%) |
| 0.20 m/s | 0% (0%) | 0% (0%) | 1% (43%) | 21% (92%) |
| 0.30 m/s | 0% (0%) | 0% (26%) | 2% (66%) | 54% (97%) |
| 0.50 m/s | 2% (5%) | 13% (14%) | 35% (37%) | 69% (69%) |
| 0.65 m/s | 5% (5%) | 7% (7%) | 21% (21%) | 54% (54%) |

In brackets the two programs agree. Asking for the bar at 800 m too closes the gap for slow whales up to three times. **For whales of 0.5 m/s and more it does not:** water three times as strong makes them alike by itself in 21 to 35% of the tries. So the answer "more than water" will mean water up to about twice as strong as at the meter, not any water.

```sh
export ONC_TOKEN=...                                               # free personal key of Ocean Networks Canada
cd ../pacific-boxes
python3 hear.py index CQSH 2021-01-01 2022-01-01 work/cq/2021/CQSH
cd ../water-or-whales
python3 beyond.py power ../pacific-boxes/tracks-2024.csv.gz work/current-2024 > power.txt
python3 lone.py expect ../pacific-boxes/tracks-2024.csv.gz work/current-2024 > lone-expect.txt
python3 lone.py power ../pacific-boxes/tracks-2024.csv.gz work/current-2024 > lone-power.txt
python3 angle_power.py ../pacific-boxes/tracks-2024.csv.gz > angle-power.txt
python3 company.py look levels-2024.csv.gz work/t24/CQSH           # needs the clicks of 2024, see ../pacific-boxes
python3 company.py compare ../pacific-boxes/tracks-2024.csv.gz levels-2024.csv.gz > company-2024.txt
python3 distance.py look heights-2024.csv.gz work/t24/CQSH
python3 distance.py speed ../pacific-boxes/tracks-2024.csv.gz heights-2024.csv.gz work/current-2024 > distance-2024.txt
python3 layers.py ../pacific-boxes/tracks-2024.csv.gz work/current-2024 > layers-2024.txt
python3 distance.py made ../pacific-boxes/tracks-2024.csv.gz heights-2024.csv.gz work/current-2024 > made-2024.txt
python3 stress.py ../pacific-boxes/tracks-2024.csv.gz work/current-2024 > stress.txt
python3 strong.py ../pacific-boxes/tracks-2024.csv.gz heights-2024.csv.gz work/current-2024 100 > strong.txt        # 45 minutes
python3 reach.py ../pacific-boxes/tracks-2024.csv.gz heights-2024.csv.gz > reach-2024.txt         # nearer pairs more alike? no part of the plan, not asked of the new years
python3 reach.py --power ../pacific-boxes/tracks-2024.csv.gz heights-2024.csv.gz > reach-power.txt
python3 read.py work/cq work/current 8 2021 ...                    # counts only, years in the order of the plan. Fetches the current of dates with pairs, needs xarray and h5netcdf
python3 beyond.py score work/cq/*/tracks.csv.gz work/current       # once
python3 distance.py look work/cq/2021/heights.csv.gz work/cq/2021/CQSH      # each year
python3 distance.py vote work/current work/cq/2021/tracks.csv.gz work/cq/2021/heights.csv.gz ...      # once
python3 lone.py score work/cq/*/tracks.csv.gz work/current         # no vote
```

Owner @abarsegov, with a Claude Code agent. Recordings and current: [Ocean Networks Canada](../../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays).
