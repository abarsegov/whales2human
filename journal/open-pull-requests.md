# Our pull requests

A new finding gets a row with "to open" in the first column. The local session opens it:
`gh pr create --repo DenisSergeevitch/whales2human --base main --head abarsegov:<branch>`. In the text file the first line holds the title and the rest is the body.
When a text file is newer than the pull request, `gh pr edit` brings the body up to date.

| Pull request | Title | Branch | Text | State |
| --- | --- | --- | --- | --- |
| [#1254](https://github.com/DenisSergeevitch/whales2human/pull/1254) | Whales that hunt at the same time swim the same way | `claude/adeon-shared-heading` | [shared-course.md](pull-requests/shared-course.md) | open |
| [#1255](https://github.com/DenisSergeevitch/whales2human/pull/1255) | A neighbour's clicks do not change a hunting whale's next click | `claude/adeon-neighbour-independence` | [neighbour-clicks.md](pull-requests/neighbour-clicks.md) | open |
| [#1256](https://github.com/DenisSergeevitch/whales2human/pull/1256) | Hunting whales spread out side by side at depth | `claude/adeon-abreast` | [side-by-side.md](pull-requests/side-by-side.md) | open, builds on #1254 |
| [#1257](https://github.com/DenisSergeevitch/whales2human/pull/1257) | Hunting whales share a depth and drift towards the depth of their neighbours | `claude/adeon-shared-depth` | [shared-depth.md](pull-requests/shared-depth.md) | open, builds on #1254 |
