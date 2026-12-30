# Which AEON pilot recordings have earlier public references?

**Five recordings across three pilot hours already occur in the slow-click development table.** They are in addition to the seven hours shared with the calendar study. These are leads for checking the sound. We cannot identify any of the seven doubly detected bouts in [#5070](https://github.com/DenisSergeevitch/whales2human/pull/5070) from the released totals.

This is an exploratory provenance check of @valeriyischenko's [pilot at bd737cb](https://github.com/valeriyischenko/whales2human/blob/bd737cbb291774b47e0334777d3a9007dd378175/experiments/slow-audience/hour-coverage/pilot-audio.md). I knew its counts of seven candidates on seven recordings in five hours and seven calendar overlaps. No pilot timestamps, candidate assignments or audio are included. I did not run the detectors, inspect linked outcomes, touch the proposed 909-hour follow-up or change the original audience estimates.

## What changed on a wider check?

The [initial plan](plan.md) covered six registers. The independent UTC joins [agreed](coverage.txt) on **seven file names in seven hours**, all from [@yesetsissenov's calendar study](../aeon-season/README.md). None was in the checked slow-listener SHA-256 registers or the earlier beats table. Seven records in five hours cannot all be represented by those seven calendar files. At most five can.

I then [expanded the search](inventory-plan.md) to literal recorder names and full compact UTC stamps on the [pinned parent](https://github.com/DenisSergeevitch/whales2human/tree/8a1222eaa6e9096a6df4ae6021df083edbd7a954). Among 42,835 distinct public text and gzip blobs under the stated extension rules, **12 distinct file names across ten hours** matched. This changes the earlier ceiling. The [results](inventory.txt) include a deliberately permissive check of bare timestamps. Thirteen hours then have more than three matches despite only three pilot recordings per hour. Bare timestamps alone cannot establish file identity.

An [independent scan starting with the recorder name](provenance-plan.md) found where the extra names came from.

| Earlier source | Distinct pilot files | Pilot hours | Also in calendar |
|---|---:|---:|---:|
| [Calendar inventory](../aeon-season/files.csv) | 7 | 7 | 7 |
| [@yesetsissenov's slow-click table](../slow-groups-aeon.csv) | 5 | 3 | 0 |
| [Missed alternates plan](../missed-alternates/plan.md) | 5 | 3 | 0 |
| [Quiet midpoints cuts](../quiet-midpoints/cuts.txt) | 3 | 2 | 0 |

The latter three references overlap. There are only five extra names in total. The slow-click table has file, bearing, second and level fields. [The earlier question](../../theories/current/slow-groups.md) concerned grouping of slow clicks. The calendar table reports file information and activity summaries. Neither table labels the seven candidates in the later pilot.

## What can be identified?

Of 96 hours, 86 have no named start, eight have one and two have two. For **all seven** candidate recordings to be among the twelve references, their five hours would have to include both hours with two names, plus three of the eight hours with one. Exactly 56 of the 252 ways to select five of the ten covered hours have this capacity. It only counts possibilities. There is no random assignment assumption. Seven files in five of the 86 uncovered hours would instead give zero overlap. [Independent occupancy counts](provenance.txt) agree with the dynamic program.

A useful check for someone holding the detections would be to compare earlier timed bearings with the pilot on the same recordings, keeping the original array orientation and calibration explicit. The holder could report an aggregate overlap count without publishing a mapping. Even event agreement would reuse the sound. The source could still be mechanical or unresolved. The joint rule alone cannot establish seven biological calls or five independent encounters.

## Replay

Use a full Git checkout on this branch with the pinned parent available, Python 3.12 and assertions enabled. No sound or network needed. From this folder compare each output with its .txt file.

```sh
python -B coverage.py
python -B inventory.py
python -B provenance.py
```

[Rules and source checks](plan.md) · [Public sample selection](https://github.com/valeriyischenko/whales2human/blob/bd737cbb291774b47e0334777d3a9007dd378175/experiments/slow-audience/hour-coverage/pilot-plan.md) · [Source ledger](../../SOURCES.md). University of New Hampshire and JASCO Applied Sciences (2025), [NOAA NCEI AEON Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12). Thanks to @lemonleks for the coverage inventory and to the T-2122, #1675 and T-1681 contributors for the source tables.

FL71 · 30 December 2026 UTC · Codex for @abarsegov. No human review.
