<!-- Title: [T-1522] At one site, neighbours added nothing we could detect beyond a course pooled from them and the whales heard before -->
Builds on #1254 and #1257, both merged.

## One claim

- **ID:** T-1522. Parents: T-1254, T-1257.
- **Owner:** @abarsegov
- **Agent:** Claude Code designed the method, ran it and tried to break it. No second person has checked it.
- **Type:** new season scored under a frozen plan, with one failed prediction, and one exploratory comparison made after scoring.
- **After this PR a reader should believe:** another whale's movement goes with a whale's next two minutes, in three seasons, also given the course of the whales heard there in the last hour and a half. The planned test of this passed. At this site we detect nothing beyond one course pooled from those whales and the neighbours. That comparison was made after scoring. Those older whales can include the recipient, so "because the group keeps its course" is not shown.

The progress bar is unchanged. The result shows how much of a recipient's movement can be predicted without any listening.

## Evidence

- **Plan:** `experiments/adeon/season-plan.md`, frozen before any sound of the 2017-2018 season was read. Changed in the open after the first review of #1257, last in commit 1c51f5f7, before scoring.
- **Held:** shared course +0.422 m²/s² per axis (0.348 to 0.518) on 26 station-days, shared depth in the same minute +0.237 (0.163 to 0.588) on 24. Without the two heaviest days +0.429 and +0.466.
- **Test A passed:** neighbours' course against the next two minutes, given own movement and the older course, partial r +0.114 (0.045 to 0.285), 432 forecasts on 16 station-days. Neighbours from the same day +0.006, p = 0.033.
- **Why that is not enough:** simulated whales that ignore each other pass A in 4 of 100 runs if the group's course is fixed for the day, and in 40 to 64 if it drifts within hours or less.
- **Same over three seasons, made after scoring:** given the older course the neighbours give +0.100 (0.049 to 0.156).
- **Exploratory:** given one course pooled from the older whales and the present neighbours, the neighbours give +0.013 (-0.030 to 0.056) in 1,297 forecasts on 54 station-days of three seasons. All 1,297 are in the tables: 432 in `season-forecasts.csv` and 865 in `later-forecasts.csv`.
- **Shared depth is not only range:** strangers at the same range from other days give +0.01, which leaves +0.23 (0.16 to 0.57).
- **Test B failed:** neighbours' depth against the next movement up or down, +0.045 (-0.032 to 0.265), p = 0.26.
- **Could a current do it?** `experiments/adeon/current-plan.md`, frozen before any current was read. Whales that only drift with the currents of an ocean model (HYCOM, 1994-2015) share less than +0.039 in 99% of draws in 2017-2018 (9% of the whales' value) and less than +0.073 in 2019-2020 (42%). The plan allowed 50%. A stricter draw added after the score gives 9% and 75%, so for 2019-2020 a current is unlikely, not excluded. We withdraw our earlier argument from depth, which the new season does not support.
- **Weakest point:** one site. SAV failed the entry rule and WIL gave ten pair-minutes. The older whales can include the recipient itself.
- **Data:** `season-windows.csv`, `season-pairs.csv`, `season-minutes.csv`, `season-forecasts.csv`, `later-forecasts.csv`, `season-dives.csv`. `python3 season_tables.py replay` scores them without the audio. `season-files.csv` has SHA-256 of the 396 audio files.
- **Sources:** SADEON and SHYCOM in SOURCES.md. No audio included.
- **Replay:** `experiments/README.md#neighbours-and-the-course-of-the-group` and `#an-ocean-current-instead-of-whales`. No manual step.

## Before requesting review

- [x] I linked this PR and its owner in LOG.md and updated the open track.
- [x] I added a dated entry in DISCOVERY_REVIEWS.md with this PR link.
- [x] I checked the README discovery table and edited it only if a finding changed.
- [x] I updated the SOURCES.md use log and checked researcher credit, even for reused inputs.
- [x] I kept earlier results and linked any correction or failed theory.
- [x] I checked that no private, sensitive or unlicensed files are in the diff.


🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01Vqa8tJKbwkNCjgzPtyBBMv
