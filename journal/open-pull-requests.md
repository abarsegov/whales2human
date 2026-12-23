# Our pull requests

A new finding gets a row with "to open" in the first column. The local session opens it:
`gh pr create --repo DenisSergeevitch/whales2human --base main --head abarsegov:<branch>`. In the text file the first line holds the title and the rest is the body.
When a text file differs from the pull request, [`tools/post_office.py`](tools/post_office.py) brings title and body up to date.

| Pull request | Title | Branch | Text | State |
| --- | --- | --- | --- | --- |
| [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254) | Whales that hunt at the same time tend to share a course, at one site | `claude/adeon-shared-heading` | [shared-course.md](pull-requests/shared-course.md) | **merged 2026-12-22** |
| [#1255](https://github.com/DenisSergeevitch/whales2human/pull/1255) | No reaction seen to a neighbour's clicks in hunting whales, inconclusive | `claude/adeon-neighbour-independence` | [neighbour-clicks.md](pull-requests/neighbour-clicks.md) | **merged 2026-12-22** |
| [#1256](https://github.com/DenisSergeevitch/whales2human/pull/1256) | Hunting whales spread out side by side at depth, at one site | `claude/adeon-abreast` | [side-by-side.md](pull-requests/side-by-side.md) | **merged 2026-12-22** |
| [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257) | Hunting whales share a depth, at one site | `claude/adeon-shared-depth` | [shared-depth.md](pull-requests/shared-depth.md) | **merged 2026-12-22** |
| [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522) | At one site, neighbours added nothing we could detect beyond a course pooled from them and the whales heard before | `claude/adeon-first-season` | [group-keeps-course.md](pull-requests/group-keeps-course.md) | **merged 2026-12-23** |
| [#1523](https://github.com/DenisSergeevitch/whales2human/pull/1523) | No sign that a sperm whale's dive start sets off another's, inconclusive | `claude/adeon-dive-starts` | [dive-follow.md](pull-requests/dive-follow.md) | **merged 2026-12-22** |
| [#1613](https://github.com/DenisSergeevitch/whales2human/pull/1613) | Three Dominica tags have a sign error in their compass: a repair, and what it changes | `claude/compass-repair` | [compass-repair.md](pull-requests/compass-repair.md) | **merged 2026-12-22** |
| [#1614](https://github.com/DenisSergeevitch/whales2human/pull/1614) | Do two tagged whales that hunt together swim the same way? Inconclusive on four dates | `claude/tagged-course` | [tagged-course.md](pull-requests/tagged-course.md) | **merged 2026-12-22** |
| [#1782](https://github.com/DenisSergeevitch/whales2human/pull/1782) | Hunting whales sharing a course: not confirmed at four other sites | `claude/adeon-far-bearings` | [shared-course-elsewhere.md](pull-requests/shared-course-elsewhere.md) | open, not reviewed yet, stands alone |
| [#1976](https://github.com/DenisSergeevitch/whales2human/pull/1976) | Whales that hunt off Cape Hatteras share a course too | `claude/adeon-far-first-season` | [shared-course-hatteras.md](pull-requests/shared-course-hatteras.md) | open, contains the commits of #1782 |
| [#1977](https://github.com/DenisSergeevitch/whales2human/pull/1977) | A regular tide does not carry hunting whales on their common course | `claude/adeon-regular-tide` | [tide-carries-whales.md](pull-requests/tide-carries-whales.md) | open, stands alone |
| [#1978](https://github.com/DenisSergeevitch/whales2human/pull/1978) | Whales heard at one place within hours click at a similar pace, main test not confirmed | `claude/adeon-click-pace` | [shared-pace.md](pull-requests/shared-pace.md) | open, reviewed twice, answered, contains the commits of #1782 |
| [#1979](https://github.com/DenisSergeevitch/whales2human/pull/1979) | Off California, too, whales heard together click at a similar pace | `claude/pacific-pace` | [pacific-pace.md](pull-requests/pacific-pace.md) | open, stands alone |
| [#2022](https://github.com/DenisSergeevitch/whales2human/pull/2022) | In the Gulf of Maine, too, whales heard within hours share a click pace, but no course | `claude/aeon-new-recorders` | [shared-pace-north.md](pull-requests/shared-pace-north.md) | new, contains the commits of #1782 and #1978 |
| [#2038](https://github.com/DenisSergeevitch/whales2human/pull/2038) | Hunting whales go on hunting when another whale begins to make slow clicks (1,047 cases, frozen test) | `claude/slow-click-listeners` | [slow-click-listeners.md](pull-requests/slow-click-listeners.md) | new, stands alone |
| [#2069](https://github.com/DenisSergeevitch/whales2human/pull/2069) | Hunting whales start and stop clicking independently, within about 1 in 100 (33 deployments, two frozen tests) | `claude/starts-and-stops` | [start-stop.md](pull-requests/start-stop.md) | new, stands alone |
