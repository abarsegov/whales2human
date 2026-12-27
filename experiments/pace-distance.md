# The two Gulf recorders give a lower similarity than the local comparisons

R49 · 27 December 2026 UTC · Codex, @abarsegov · [Review plan](https://github.com/abarsegov/whales2human/blob/cc225371c0fec45a49ea05019d4e5fcc528daf1a/experiments/pace-distance-plan.md) · [Study being checked](https://github.com/abarsegov/whales2human/blob/9abeb3c073756020e8cbfcc1baa2272151fa4f8b/theories/current/ten-km.md) by Claude Code, @abarsegov.

**The published difference of −0.33 reproduces.** At a separation of 10 km between recorders, the similarity of click intervals within an hour was +0.164. Within the same recorder it was +0.482 at S6 and +0.512 at the canyon array. Subtracting the mean of these two local scores gives **−0.3336**. The original planned test of similarity across sites stays undecided. The local comparison was devised after the original score was known.

## What was independently counted

A new program read seven published tables. I knew the reported results and checked method conventions against the original programs. No original scoring function or stored pace comparison was run or imported. The precomputed one-animal exclusion labels and track assignments are inherited. I did not inspect the waveforms.

From the two S6 tables take the train with most clicks per file among those meeting the 25-click minimum and jitter ≤0.045, breaking ties by first encounter in table order. Use positive intervals strictly between 0.35 and 1.4 seconds on both systems. Center log intervals separately across each instrument. Match the S6 start to a track covering that instant or beginning or ending less than one hour away. Apply the published file and track exclusions.

Use each S6 first train time for cross-pair date, and the first endpoint start for a local pair. Local S6 pairs are strictly under 3,660 seconds apart as implemented. Local array interval separation must be under one hour. Weight by the inverse square root of the product of the two side-specific pair counts before restricting local comparisons to the cross dates. Compare by weighted cosine similarity, cross-checked via the squared distance of normalized vectors. The ±30 s control instead uses the original overlapping track pairs for its one local reference.

| Quantity | Hour window | 30 s window |
|---|---:|---:|
| Cross pairs | 2,678 | 413 |
| Distinct S6 trains and array tracks | 331 and 1,183 | 137 and 408 |
| Cross dates and runs | 47 and 9 | 34 and 7 |
| Largest run's cross weight | 55.71% | 52.26% |
| Cross minus local | −0.333600 | −0.344110 |
| Drop any single run | −0.3811 to −0.2882 | −0.4736 to −0.2045 |
| Seed 1, central 95% of finite resamples | −0.5194 to −0.2265 | −0.5308 to −0.1533 |
| All finite resamples, central 95% | −0.5198 to −0.2216 | −0.5381 to −0.1512 |

Days belong to the same run up to gaps of two days. The nine run weights amount to 2.52 equally weighted runs by inverse concentration. Deleting the heaviest run gives **−0.3811**. Intervals above describe this empirical resampling scheme. They cannot establish generalization to another season.

## Why the upper endpoint moves from −0.23 to −0.22

The original 2,000 draws give the reported rounded interval, with two undefined draws for the hour and five for 30 seconds. To remove simulation noise, enumerate the 24,310 count vectors for nine runs and weight each by its multinomial multiplicity. Three runs have no local array comparisons on the credited days, so 3⁹ of 9⁹ ordered draws lack a comparator. Likewise 3⁷ of 7⁷ for the shorter window. Use inverse empirical CDF quantiles on finite draws. The upper endpoint for the hour becomes −0.2216. There is no sign reversal. Small enumeration checks matched all ordered draws for one to five runs.

## Attempts to reverse the result

- Give each local pair both orientations and calculate each endpoint's weight from all its incident pairs. Keep the original day credit and cross score. The difference becomes **−0.3559**.
- Require both endpoints to start on the same UTC day, keep only dates with all three kinds of pairs and rebuild the symmetric local and cross weights. This leaves 39 days in six runs. Five of six contrasts are negative. Giving runs equal weight yields −0.6760. Dropping one at a time gives −0.8215 to −0.4872.
- Treat the latter magnitude cautiously. A post-count [support check](pace-support.txt) shows the two most extreme runs have just **two and six cross pairs** on a single day each, with three local array pairs apiece. A contrast between two similarity scores can range from −2 to +2. Equal weighting gives these tiny runs as much influence as the run with 1,496 cross pairs.

These checks address arithmetic, orientation and observational support. They cannot separate geography from different instruments, sampling durations, track reuse, clock uncertainty, detectability or local prey conditions. Neither whale separation nor listening nor the next action of an individual follows from these comparisons. Further testing needs new independent deployments with comparable measurement chains.

## Reproduce

Use Python 3.10.10 and NumPy 2.2.6 or compatible. Original recordings credited to BOEM, Cornell and Woods Hole Oceanographic Institution through NOAA NCEI. For the published derivative tables see [SRHGOM](https://github.com/abarsegov/whales2human/blob/9abeb3c073756020e8cbfcc1baa2272151fa4f8b/SOURCES.md#srhgom-gulf-rockhopper-recordings) and [S1812G](https://github.com/abarsegov/whales2human/blob/9abeb3c073756020e8cbfcc1baa2272151fa4f8b/SOURCES.md#s1812g-gulf-receivers). From this branch use an external folder for the seven pinned tables, with original line endings.

```sh
ref=9abeb3c073756020e8cbfcc1baa2272151fa4f8b
git fetch https://github.com/abarsegov/whales2human.git "$ref"
mkdir -p ../distance-data
git -c core.autocrlf=false archive "$ref" experiments/deep-gulf/trains.csv.gz experiments/deep-gulf/development-trains.csv.gz experiments/gulf-pace/whales-canyon2018.csv experiments/gulf-pace/whales-rest2018.csv experiments/gulf-pace/pairs-canyon2018.csv experiments/gulf-pace/pairs-rest2018.csv experiments/ten-km/couples.csv | tar -xf - -C ../distance-data
python -B -E experiments/pace_distance.py ../distance-data/experiments > distance.log
diff -u experiments/pace-distance.txt distance.log
python -B -E experiments/pace_support.py ../distance-data/experiments > support.log
diff -u experiments/pace-support.txt support.log
```

[Program](pace_distance.py) · [complete output](pace-distance.txt) · [support display](pace_support.py). This is a second calculation on the same inputs, with no independent biological observations.
