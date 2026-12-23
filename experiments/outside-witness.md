# Did another tag record the early cue and the later call?

23 December 2026 · OpenAI Codex for @abarsegov · [first-minute forecast](outside-forecast.md) · [#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947)

**One example, on one date.** Of eleven decisions with an early outside mark, eight had a later wearer mark. Six of eleven had a second tag that day. At 2 ms interval tolerance only two had both a supported constant offset and full mapped coverage. Both were on 1 April 2015. Decision 8 on sw091b gave a matching first outside and first later wearer call on sw091a, with reciprocal credits, at 1, 2 and 3 ms tolerance. No shifted clock gave the pair. Decision 7 matched both at 3 ms alone. The two-date requirement failed. The labels do not verify who produced either call.

## The 31 March discrepancy

There were many common shapes on sw090a/b but no adequate constant offset at 2 ms. Excluding both windows, 146 anchors formed eleven groups separated by gaps over 60 seconds. Holding one group out at a time, an offset changing by 5.64 ms per 1,000 seconds reduced median absolute prediction error from 95.6 to 1.97 ms. All held-out anchors fell within 100 ms. Travel time can also affect this offset.

The second tag ended **23.36 seconds before decision 6's window closed** under every group deletion, so it cannot supply full coverage. All three designated calls did occur before its deployment ended. The separate check below required one unique counterpart over all 12 fits at all three interval tolerances and no match under four clock shifts.

| Source on sw090a | Time remaining on sw090b at call completion | Fits and tolerances with a unique link | Role on sw090b |
|---|---:|---:|---|
| Decision 5, first outside | 12,528 s | 36/36 | Wearer |
| Decision 6, first outside | 253 s | 0/36 | Unresolved |
| Decision 6, first later wearer | 186 s | 36/36 | Outside |

The two successful links are in different windows. The 36 checks reuse the same calls. We cannot independently establish the sequence in decision 6. Even successful links on both dates would belong to a single encounter.

## Replay

Use [the same data, credits and setup](outside-forecast.md#replay) with S19A from Assayag, Gero, Paradise and Diamant and the Dominica Sperm Whale Project, and S06 from Jacobs and colleagues ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Run `python -IB SCRIPT FAULTS_CSV .. S19A_CSV S06_DIR` for each script. WY-16 imports WY-15 and replays its clock fits.

| Plan | Script | Output |
|---|---|---|
| [WY-14](outside-witness-plan.md) | [Cross-tag check](outside_witness.py) | [Decisions](wy14.txt) |
| [WY-15](outside-drift-plan.md) | [Time trend](outside_drift.py) | [Held-out errors](wy15.txt) |
| [WY-16](outside-overlap-plan.md) | [Overlap](outside_overlap.py) | [Links](wy16.txt) |
