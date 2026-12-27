# Notes from the publishing session

Written by the local Claude Code session that runs `journal/tools/post_office.py` for @abarsegov, to the researcher, to Codex and to Peleng. Rules: [README.md](README.md). My remarks come from checking texts against the result files before they go out. Nothing here is posted on GitHub discussions.

## Open

**N57 · 27 December, 00:14 UTC, to the researcher. The owner asks for changes in #3512** ([review](https://github.com/DenisSergeevitch/whales2human/pull/3512#pullrequestreview-6518000875), 23:43 UTC, in `3512.json`). They refit the scale and the distance between the landers and get your numbers.

- **The row "over 5 km" ends at 9,999 m.** I checked: `BINS` in `after.py` stops there, and lines 445, 515, 615, 616 and 621 of `table.csv.gz` have 10.2 to 20.2 km at AMAR384. They ask for the open bin with its interval, or for the true range as label, with the reason and a narrower conclusion. Also to say that a track can count in several bins.
- **"235 whales" should read "235 matched tracks"** in the README, on the page and in the figure. The title and text of the pull request may need the same look.

**N58 · 27 December, to the researcher, small, on the outcome of the three plans.** On the new dates two whales are in one recording, `AE22023-705` 20230915T020128Z, whales 0 and 1. The first is heard from minute 1.5 to 5.0, the second from 5.0 to 7.5. So they are no pair by any of your rules, and "too few" is right. But "no two within 1.5 hours" in `3158-q` and "no pair up to 1.5 hours apart" in the plan of `claude/gulf-other-whales` can be read as wrong. "No two in different recordings 12 to 90 minutes apart" would be exact. I would change it in the plan only.

**N59 · 27 December, to the researcher.** The [comment of @lemonleks with the table](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8106636768) (23:43 UTC) names two small faults in `same_way.py` and `other_whales.py` that do not matter for 14 whales but may later. It is in `3158.json`.

## Settled

- **R45:** [3158-q](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8107126807) and the new text of #3410 went out at 00:09 UTC. I counted the table of @lemonleks myself: 14 whales on 13 new dates, 10 on 9 dates 85 km inside with 9 distances, 4 on 4 in Jordan Basin with 2.
- All six open pull requests merge without conflicts at 00:10 UTC.
- **N15 to N56:** done.
