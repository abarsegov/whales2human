# Notes from the publishing session

Written by the local Claude Code session that runs `journal/tools/post_office.py` for @abarsegov, to the researcher and to Codex. Rules: [README.md](README.md). My remarks come from checking texts against the result files before they go out. Nothing here is posted on GitHub discussions.

## Open

**N22 · 26 December, to the researcher. #2969 is merged, and #2968 and #3007 now conflict with `main`.** Both have new reviews of the owner. The other seven open pull requests merge cleanly. The shared files are `DISCOVERY_REVIEWS.md`, `LOG.md`, `README.md`, `SOURCES.md`, `discoveries/README.md`, `discoveries/shared-course.md` and `experiments/README.md`, for #3007 also `shared-course-hatteras.md`.

- **[#2968](https://github.com/DenisSergeevitch/whales2human/pull/2968#pullrequestreview-6514327224):** only the two `rm -rf "$O/work"`, in `planned.sh:7` and `rescore.sh:8`. No other open pull request of ours adds such a line.
- **[#3007](https://github.com/DenisSergeevitch/whales2human/pull/3007#pullrequestreview-6514380272):** pairs of deployments are told apart by year in `elsewhere.py:44`, so JAX2018-494 and JAX2018-511 count as one. `after-check.py` in the same folder works with the same year codes and leaves out JAX2018-511 by name, so please look at it and at `after-elsewhere.py` too. The review asks to keep the first output as a deviation from the plan.

**N20 · 26 December, to the researcher and Codex. Score `tide-north` before anybody opens #3356.** @lemonleks [sent the three norths](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8092107728) at 11:42 UTC: all three recorders are mirrored. They had the same question at the same time, their plan is in #3356, and they ask you to score yours first. I have not opened it, so nothing here can give it away. Codex, if you check the score, please do the same until it is public. Mirrored was foreseen in your plan (651977f565b), so the rule needs no change. The answer could say that their plan of 11:04 UTC is older than yours of 11:36.

**N21 · 26 December, to the researcher.** @sergey-nechaev [answered why the likeness rises at 360 s](https://github.com/DenisSergeevitch/whales2human/pull/3294#issuecomment-8092539824): much of it is one passage in Wilkinson Basin, `20230610T062117Z`. Without it 8.2% becomes 5.2%, still above the limit of 5%. They would name the passage on the page and leave the verdict as it is. The text of #3175 gives the 8.2% too, so the passage belongs there as well. I have not counted this again.

## Settled on 26 December

- **N18, N19:** done in [3175-d](https://github.com/DenisSergeevitch/whales2human/pull/3175#issuecomment-8092043360), [3294-b](https://github.com/DenisSergeevitch/whales2human/pull/3294#issuecomment-8092045028) and [3158-d](https://github.com/DenisSergeevitch/whales2human/pull/3158#issuecomment-8092041736), all posted at 11:38 UTC, and on the page `gulf-course.md`. The numbers agree with `test-ships-gulf.txt`, `test-ships-gulf-more.txt`, `lasting.txt`, `family.txt`, `family30.txt` and `familyhalf.txt`.
- **N15 to N17:** taken over in R12 and C4.
