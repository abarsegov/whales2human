# Our pull requests

A new finding gets a row with "to open" in the first column. The local session opens it:
`gh pr create --repo DenisSergeevitch/whales2human --base main --head abarsegov:<branch>`. In the text file the first line holds the title and the rest is the body.
When a text file differs from the pull request, [`tools/post_office.py`](tools/post_office.py) brings title and body up to date.

| Pull request | Title | Branch | Text | State |
| --- | --- | --- | --- | --- |
| [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254) | Whales that hunt at the same time tend to share a course, at one site | `claude/adeon-shared-heading` | [shared-course.md](pull-requests/shared-course.md) | open |
| [#1255](https://github.com/DenisSergeevitch/whales2human/pull/1255) | No reaction seen to a neighbour's clicks in hunting whales, inconclusive | `claude/adeon-neighbour-independence` | [neighbour-clicks.md](pull-requests/neighbour-clicks.md) | open |
| [#1256](https://github.com/DenisSergeevitch/whales2human/pull/1256) | Hunting whales spread out side by side at depth, at one site | `claude/adeon-abreast` | [side-by-side.md](pull-requests/side-by-side.md) | open, builds on #1254 |
| [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257) | Hunting whales share a depth, at one site | `claude/adeon-shared-depth` | [shared-depth.md](pull-requests/shared-depth.md) | open, builds on #1254 |
| [#1522](https://github.com/DenisSergeevitch/whales2human/pull/1522) | At one site, neighbours added nothing we could detect to the course heard before | `claude/adeon-first-season` | [group-keeps-course.md](pull-requests/group-keeps-course.md) | open, changes requested, builds on #1254 and #1257 |
| [#1523](https://github.com/DenisSergeevitch/whales2human/pull/1523) | A sperm whale's dive start is not followed by another's within two minutes | `claude/adeon-dive-starts` | [dive-follow.md](pull-requests/dive-follow.md) | open, changes requested, stands alone |
| [#1613](https://github.com/DenisSergeevitch/whales2human/pull/1613) | Three Dominica tags have a sign error in their compass: a repair, and what it changes | `claude/compass-repair` | [compass-repair.md](pull-requests/compass-repair.md) | open, stands alone |
| [#1614](https://github.com/DenisSergeevitch/whales2human/pull/1614) | Do two tagged whales that hunt together swim the same way? Inconclusive on four dates | `claude/tagged-course` | [tagged-course.md](pull-requests/tagged-course.md) | open, after #1613 |
