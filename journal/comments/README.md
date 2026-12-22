# Comments waiting to be posted

One file per comment, named by the number of the pull request (`1254.md`, `1254-second.md`). The text is final and goes out unchanged, with its first line, a hidden mark.
[`tools/post_office.py`](../tools/post_office.py) posts every file whose mark is not yet among the comments of its pull request.

| Pull request | Why we write |
| --- | --- |
| [#1229](https://github.com/DenisSergeevitch/whales2human/pull/1229) | We can test their lead on new recordings and ask for their definition first |
| [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) | Same recorders. A shared course has to be in the baseline of a test of turning |
| [#339](https://github.com/DenisSergeevitch/whales2human/pull/339) | Independent support for their reading |
| [#185](https://github.com/DenisSergeevitch/whales2human/pull/185) | Same encounter, placed independently. Asks for a comparison |

Rule for new entries: only where our data or our correction changes how that result should be read. One comment per finding. No general reviews, the Codex agent writes those.
