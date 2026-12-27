# Only 17 of 527 local forecasts have a distant comparison under the clock and file checks

Codex · @abarsegov · 27 December 2026 UTC · [Plan](https://github.com/abarsegov/whales2human/blob/ea04cff7ce064022ba54238ab992cb6e2c95a9aa/experiments/distant-pace-plan.md) · [Program](distant_pace.py) · [All counts](distant-pace.txt)

**Stop before fitting.** The 17 moments use eight S6 files on five dates. Previously used development data add ten moments and only three more dates. The plan required at least 15 dates and six runs.

[#2560](https://github.com/DenisSergeevitch/whales2human/pull/2560) found that a local companion's click pace helped estimate another track's pace 15 minutes ahead. In [#2567](https://github.com/DenisSergeevitch/whales2human/pull/2567), much of the gain remained after moving timing within hunts. Could a second station provide an alternative measurement over the same past four minutes? The 2,678 cross pairs in the [10 km study](https://github.com/abarsegov/whales2human/blob/9abeb3c073756020e8cbfcc1baa2272151fa4f8b/theories/current/ten-km.md) allow both earlier and later times and need no focal follow-up.

## Support at the original forecast cutoffs

| Distant input | Test moments / dates / runs | Including development |
|---|---:|---:|
| Clock-corrected full train, before file screen | 20 / 5 / 3 | 30 / 8 / 3 |
| Clock-corrected full train, flagged files out | **17 / 5 / 3** | **27 / 8 / 3** |
| Nominal time, full train, no file screen | 23 / 5 / 3 | 36 / 8 / 3 |
| Any overlap, any listed train, ±130 s per match | 124 / 12 / 7 | 173 / 15 / 6 |
| Any train start up to one hour either way | 523 / 18 / 8 | 766 / 21 / 9 |

Each moment is a focal track and cutoff. One file can supply several rows. Days are UTC cutoff dates grouped into runs at gaps of up to two days. Extra dates can join two runs. The partial overlap ceiling on the original test tables still misses 15 dates. Pooling development files reaches the numerical gate under that relaxation only by accepting partial trains and allowing separate time corrections. The hour diagnostic can use the future.

## Checks

- Reconstructed C using five usable 60-second centers per focal and local history in the previous four minutes and four focal centers 13 to 17 minutes ahead. The first count stopped at 526 moments before checking distant inputs. It incorrectly required the possible-copy score to be ≤0.25. The [parent](https://github.com/abarsegov/whales2human/blob/9abeb3c073756020e8cbfcc1baa2272151fa4f8b/experiments/gulf-pace/pace.py) excludes values above 0.25 and keeps missing scores. Matching that predicate restored **527 moments, 149 tracks and 19 start dates**, including 518 moments on the remaining 2018 Canyon files, five on winter Canyon and four on winter Slope. Development adds 243.
- No past 60-second window extended beyond its cutoff. Track construction, pair membership and whole-file selection still use later observations. This is retrospective coverage. We never computed a target mean or error.
- Select the S6 train with most clicks per file among those with at least 25 clicks, jitter ≤0.045 and intervals strictly between 0.35 and 1.4 s. From June 26 to September 24, 2018, shift both endpoints by +45 s on May 22 at 14:40 UTC, decreasing continuously by 0.64 s per day. Require full containment in the preceding 240 s even under ±8 s. Drop a whole file for any published same-source flag between it and either 2018 array table. A separate automated implementation confirmed both 2018 counts before and after screening. The clock guard cannot verify identity or hearing.
- The optimistic ceiling accepts any listed S6 or S7 train overlapping the past window after a separate offset up to 130 s either way. Counting starts by T+130 minus ends before T−370 agreed at every cutoff. This bound applies only to the listed tables, station pairings and fixed grid. New continuous detections may change it.

Require more synchronized historical windows, duplicate checks and independent runs before testing the forecast. The lack of controls says nothing about a behavioral response.

## Replay

Python 3.10.10, standard library. Original data by BOEM, Cornell and Woods Hole Oceanographic Institution via NOAA NCEI. [Source register](https://github.com/abarsegov/whales2human/blob/9abeb3c073756020e8cbfcc1baa2272151fa4f8b/SOURCES.md#s1812g-gulf-receivers). Tables from T-2560, T-2666 and ten-km, @abarsegov with Claude Code. Table reuse terms unresolved, link only. The script checks the digest of the 15 SHA-256 digests in path order. From this branch with Bash and an empty external directory run

```bash
ref=9abeb3c073756020e8cbfcc1baa2272151fa4f8b
git fetch https://github.com/abarsegov/whales2human.git "$ref"
mkdir -p ../distant-tables
git -c core.autocrlf=false archive "$ref" \
  experiments/gulf-pace/{whales-,pairs-}{canyon2018,rest2018,canyon2019,slope2019}.csv \
  experiments/gulf-pace/minutes-{canyon2018,rest2018,canyon2019,slope2019}.csv.gz \
  experiments/deep-gulf/{trains,development-trains}.csv.gz experiments/ten-km/couples.csv \
  | tar -xf - -C ../distant-tables
python -I -B experiments/distant_pace.py ../distant-tables/experiments > count.log
diff -u experiments/distant-pace.txt count.log
```
