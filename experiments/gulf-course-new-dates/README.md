# Same way on new dates, and the test against water

[Plan](plan.md), public before the new whales were.

```sh
python3 rho.py M01-currents.csv.gz                      # rho.csv
python3 same_way.py known distances.csv                 # known.txt, whales already seen
python3 same_way.py power distances.csv                 # power.txt
python3 same_way.py water distances.csv M01-currents.csv.gz    # made-up.txt
python3 entrance.py distances.csv                       # entrance.txt, whales already seen where the tide carries them
```

Python 3.11 or later with numpy and scipy. Every draw has a fixed seed.

| File | From |
| --- | --- |
| `distances.csv`, SHA-256 `6820c3f0ce14` | @lemonleks, [whales with bearing, change of bearing and distance](https://github.com/lemonleks/whales2human/tree/d7ea1061d3a/experiments/whale-distances), made from [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings). Not copied here |
| `M01-currents.csv.gz`, SHA-256 `521e2b41ddf7` | Currents of every hour at buoy M01, Jordan Basin. Measured by the Physical Oceanography Group, University of Maine, given out by [NERACOOS](https://data.neracoos.org/erddap/tabledap/M01_doppler_currents.html), table made by @lemonleks in the same folder. Not copied here |
| `rho.csv` | made from it by `rho.py`: how much the current is like itself hours later, mean of 100 to 200 m, strongest level, 50 m, 200 m |
| `tides.json`, `known-dates.csv` | copied from [the test of the tide](https://github.com/abarsegov/whales2human/tree/bd09ea75eda/experiments/tide-inside): tide of the model GoMOFS (NOAA) at both places, and all dates with a whale known by 26 December 2026 |
