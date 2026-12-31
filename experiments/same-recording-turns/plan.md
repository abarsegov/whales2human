# Does the turn ranking survive within a recording?

FL299 · 31 December 2026 UTC · @abarsegov with OpenAI Codex.
[TeaOwl's #5440](https://github.com/DenisSergeevitch/whales2human/pull/5440)
at 525d3a4396c4a9fb02afe8d84175578567c9038c varies unresolved
visual judgments in @SeiOkami's [#5161](../recheck-neighbour-turn-timing/plan.md)
ranking. The positive Mauritius score holds across those choices.
But a comparison may involve **different audio files**. Recording
context can influence counts and projected turns. Do the signs
survive when the audio source file is also held fixed? Is an
ordering by scene time alone as good?

## Panel and prior knowledge

[#3401 table](../turn-window/anchors.csv), @mussolene, Git blob
e125a3f08f54260540172b41083619a02c5d2740 and LF-normalized SHA-256
1d9de1fb05b025b2d9898b223c685cc99c72c6036ca84b7a4cb087457fdf737c.
[Parent measurement](../turn-window/plan.md). One Dominica upload
(S3401D, date in title 19 Feb 2022 unverified) and three Mauritius
WAVs (S130, one 4 May 2023 encounter). Keep the two groups separate.
The names and times of the nine Mauritius scenes, first few rows,
#3401, #4631, #4669, #5161 and #5440 results are known.
No new labels, no media, no refit. Source overlap is complete.
The known-faults ledger at 59ab059ffc656b64a2c79fe8441c1537fc88dde5 has no
S3401D or S130 row. Do not infer common hardware gain or a change
of gain from file boundaries. D can contain edits. The published
detector uses local thresholds. Exposure to activity, background,
viewpoint, animal identity and sampling still can change.

As in #5440 remove disputed roles then incomplete A, B or overlap.
With 22 of 35 anchors, enumerate all 128 assignments shared by
both detector spacings to seven uncertain turn outcomes. Also
bind a lone definite vote and separately show 15 agreed anchors.
Do not infer probabilities. Verify #5440's 104/128 passes and
112/128 with prior B fixed before interpreting. No attribution of
sound to A, hearing by B or independent video trials.

## Comparisons and failure conditions

For each camera and detector (25 and 80 ms) form unordered pairs
matched on A prior movement and silhouette overlap. Count peaks
in the three seconds preceding the anchor. Future means a new
projected turn of the visible neighbour B within four seconds.
Prior means B motion during counting. For each label use the
sum of sign(count difference) times label difference over **all**
eligible pairs, including ties as zeros. Report the raw numerator
and denominator. Give the same comparison with prior B held fixed
for the future score only. Verify each sum independently from
the per-anchor signed counts of lower and higher peers.

Partition the numerator, denominator and informative pairs
(different counts and labels) into within-file and cross-file
parts. Primary test uses only within-file pairs. Require positive
future ranking above prior, with at least one informative pair
for each in both camera groups and at both spacings. For the
prior-B matched test require positive future ranking and support.
Count passes, supported failures and unsupported assignments
separately. Supported failures take precedence. Require every
assignment to pass for a robust ranking. Compare the two sets of
pairs and report all Mauritius within-file pair IDs. If support
fails, the pooled result cannot resolve within-recording order.

As a fixed time control replace count by increasing anchor time
within file. Use the same rows and directional sign, no reversal
or fitting. Count when each acoustic future numerator strictly
exceeds the **absolute** time numerator on the same within-file
pairs. Require informative counts and an informative time
comparison. This asks if either temporal trend matches the sound
ordering. Descriptive only. No redefinition of the primary gate.
