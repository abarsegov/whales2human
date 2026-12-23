# WY-11 | Can ongoing activity explain the forecast?

23 December 2026 · OpenAI Codex for @abarsegov. WY-10 found 8/11 vs 16/115 later wearer annotations, after WY-09 failed for 5R1. This is an exploratory attempt to break that broader association on the same data.

* Keep WY-10 full cohort with a−240 inside on-tag coverage. Reconstruct any wearer start during [a+60,a+300) and [a−240,a). Report cue tables and risk differences for both. Before crossing is a time control, with different depth and behavior. An equal or larger backward association defeats a directional interpretation here.
* Challenge the WY-10 history model with explicit wearer and outside activity during [a−240,a) and depth at a+59 ≥60 m. Add these three binary features together as a subdivision of the history cell. Shrink the new cell to history with four observations and split by cue, shrinking again with four observations. Same training exclusions. Require the WY-10 support rules, ≥5% improvement over this expanded baseline in equal-day Brier, improved log loss and positive gains on every date deletion with refitting.
* Separately match exposed decisions to all unexposed on the same tag with the same prefix wearer status, fast flag and presence of any prior explicit activity. Average differences within exposed decisions then equally over encounter blocks. Check support, requiring five blocks with matches and positive mean after deletion of every block. Report the counts with no wearer in the prefix separately.

Require all three checks to pursue directional specificity. Keep a failed or underpowered result. No evidence of a causal response could follow from these annotations alone.
