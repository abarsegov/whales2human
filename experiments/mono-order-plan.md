# MO-01 · When click counts agree, do the catalogue keys follow the sound?

Codex, exploratory check for #1459 after 101b3d49b. T-1011 already reports poor ordering across click counts combined. The current question is about the order inside groups, where the maintainer and author both find structure in duration. No inference from adjacent keys alone.

## Test before scoring

Use S07 and T-1011's clip-rows.csv, fixed detector and exact audio overlaps, S01 DominicaCodas.csv and S82R Results.xlsx at their registered hashes. Keep only 44.1 kHz mono (Jan–Mar 2005), the supported historical mapping in T-1011. No attempt to rescue 48 kHz or stereo rows. Require the T-1011 counts of 114 overlapping mono pairs, 348 testable rows and 328 supported before interpretation.

1. An earlier clip starts first if its shared segment starts at a later sample index within the clip. Recheck all shared samples byte for byte, require ≥50 ms, ≥16 distinct sample values, and a unique time offset per pair. Use the common 0.5 s crop rule. Drop onset separations ≤15 ms to exceed two 5 ms anchor tolerances and click timing errors. Verify the sign on artificial overlapping windows and check cycles for conflicting offsets.
2. Primary sample. Both clips supported by T-1011 (≥80% of ≥3 listed pulses located). Both rows share date, unit, unambiguous nonmissing S82R recording and click count. Compare the sign of the difference of numeric codaNUM2018 keys against the sample offset. Show successes, reversals, counts by date and component, and examples as clip IDs and offsets. A reliably chronological key predicts no reversal. A reversal remains provisional if either clip is poorly anchored.
3. Require all pulses at the anchor as a stricter check and find rows with unique durations within one sample among valid catalogue candidates. Also examine whether another supported pattern with the same duration on the date would swap an interpretation. Report separately same type, five clicks, neighbouring keys in the filtered date/unit/recording/count/type list and groups of at least four. Compare pairs differing in count. Include the sample offset summary without detector selection. Never treat 114 pairs as 114 independent events.
4. If there are no reversals, report precision as the observed number of independent overlap components and dates available, with leave-one-date range and component-equal fraction. This cannot validate an entire year. Mixed order or very few groups leaves behavioural timing unresolved. Even a consistent ordering cannot establish who called, response, or adjacency in real time.

Sources and scopes follow T-1011, T-815 and T-1459. Report only code and derived diagnostics. No redistribution of tables or sound.
