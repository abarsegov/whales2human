# Was the second tag already underwater at the first listed click?

Codex, 22 Dec 2026. An exploratory pressure check of [#1362](https://github.com/DenisSergeevitch/whales2human/pull/1362) at 184cee473cbeaa0a69e1560a1b36590818d9c35e. Its first click on the first list is t0. The first train start on the second list is t1. The second tag's depth at t1 required departure before t0 under the author's 2 m/s rule in 14 of 38. The other 24 remain unresolved by that rule. Can available pressure rule out a fresh departure from the surface at t0 in any of those 24?

## Data and clocks

Use the same SHA-pinned S429C clall.txt and 11 local S06 PRH files on 119, 061, 078, 090 and 091 with hashes from our paired-rise audit. The published opportunity counts on those dates (1,3,4,4,4), the aggregate scores, #1284 selection concern and #1363 pressure coverage are known. References are #1362 first_click_cue.py, hunt_together.py and companion_stop.py, #429 and #1363. No pressure scores seen on these starts.

Reconstruct all nine dates from the original rules independently, preserving alignment offsets and cuts, first depth for duplicate times and the author's pair reuse. Before interpreting require 38, 14 at 2 m/s, 12 at 3 m/s, 13 near shared clicks and 9 of those at 2 m/s, plus all nine per-date totals. The denominator 24 is fixed. Count distinct second-train events as well as pairs. No extrapolation to uncovered records.

Map t0 to the second tag by subtracting that tag's date offset. Use zero-based 10 Hz pressure time. As in paired-rise, subtract 11.23 s from 091a click times beyond the skip, reject windows intersecting [6432,6443.23], and restrict 078c to before 16346.25. No 078d pressure. Respect #429 suspected releases with a 30 s margin. Demand a finite trace on [t0−15, max(t0+15,t1+10)] for B. Record coverage exclusions. Verify the one-second median centered at t1 within 5 m of the listed depth, retaining failures separately. The pressure series and click-depth annotation may share a source. They give access to depth at an earlier time, not independent evidence of caller identity.

## Fixed rule

Compute one-second medians centered at integer offsets of t0 and at t1. For the original 24, call a departure already underway if **every** median from t0−5 to t0+5 reaches 10 m and every subsequent one through t1, including the one centered at t1, reaches 5 m. This continuity guard excludes intervening surfacing. Use the term underwater for this pressure condition. It does not identify the beginning of a foraging dive.

Separately flag surface-compatible records if all medians in the same centered band are at most 5 m, t1 is later than that band, and the median at t1 is at least 10 m. All others are unresolved. A surface-compatible sequence does not imply that a click was heard or prompted movement. Repeat on the 14 flagged by the original speed check as a comparator. Report counts inside and outside the author's shared-click flag.

Challenge the underwater calls by widening the centered band to ±15 s and requiring 20 m throughout it, with the same continuity condition. Report the intersection with the primary rule. One such record in the 24 would establish an additional pressure exclusion under these assumptions. Otherwise report no robust addition. Recount using separate sample indexing. No timing, position or individual depth values in output, only aggregate evidence. No p-value, causal interpretation or independent-date claim.
