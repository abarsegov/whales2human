# Water or whales? Clayoquot Slope in other years

**Plan, nothing scored.** In 2024 whales heard at once at Clayoquot Slope [tended to swim one way](../../discoveries/shared-course-pacific.md), and they also went with the current that a meter near by measured. This test asks in other years whether their likeness is more than the water that carries them all.

- [Plan](plan.md), written before any sound of these years was opened.
- [`beyond.py`](beyond.py) takes the water out and scores the rest, [`lone.py`](lone.py) asks whales without company, [`read.py`](read.py) reads the years. [What it can find](power.txt), [what lone whales would show](lone-expect.txt), [how often they clear the water](lone-power.txt), [what the question about the angle can find](angle-power.txt).

```sh
export ONC_TOKEN=...                                               # free personal key of Ocean Networks Canada
cd ../pacific-boxes
python3 hear.py index CQSH 2021-01-01 2022-01-01 work/cq/2021/CQSH
python3 water.py get work/current 2021-01 2021-02                  # and so on, a quarter of an hour for a month
cd ../water-or-whales
python3 beyond.py power ../pacific-boxes/tracks-2024.csv.gz work/current-2024 > power.txt
python3 lone.py expect ../pacific-boxes/tracks-2024.csv.gz work/current-2024 > lone-expect.txt
python3 lone.py power ../pacific-boxes/tracks-2024.csv.gz work/current-2024 > lone-power.txt
python3 angle_power.py ../pacific-boxes/tracks-2024.csv.gz > angle-power.txt
python3 read.py work/cq work/current 8 2021 ...                    # counts only, years in the order of the plan
python3 beyond.py score work/cq/*/tracks.csv.gz work/current       # once
python3 lone.py score work/cq/*/tracks.csv.gz work/current         # once
```

Owner @abarsegov, with a Claude Code agent. Recordings and current: [Ocean Networks Canada](../../SOURCES.md#s-onc-box-ocean-networks-canada-box-arrays).
