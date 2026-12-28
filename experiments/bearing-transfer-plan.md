# Can the Atlantic bearing tables support a separate next-block test?

BBX-01 and 02 · [Earlier Pacific forecast](https://github.com/abarsegov/whales2human/blob/7380b309a148e86ce48fc26ec3d52e0eea151216/experiments/next-bearing.md). Fixed before the new count. The Atlantic tables have been used for other questions. Recordings are screened as files with different durations and retrospective calibration. This is a feasibility check on their released rows.

## BBX-01. Count the available clocks

Use [these files](https://github.com/DenisSergeevitch/whales2human/tree/729af985a91b1c223919adc305cbde1bedac50b6/experiments/adeon) at the pinned main revision. Take tilt zero only in far-first-test.csv.gz, far-development.csv.gz and far-test.csv.gz. Keep the three releases separate, use the recorded instrument prefix plus UTC start, and check for shared recordings or station-dates across releases. Verify the station-day date against the timestamp. Within a table count distinct recordings, stations, dates, tracks, consecutive occupied date runs per station and files containing a centre beyond 570 s. Do not split long recordings or use a tilt variant as another observation. Do not read drift signs.

## BBX-02. Bound what any linkage can recover

Primary horizon is an exact 600 s start separation. Count all such file edges on the same instrument and station within each table. Also count 540–660 s as a deliberately permissive clock sensitivity, and up to 20 minutes for context. For each edge bound the number scorable by the minimum of (1) the number of source tracks extending through 450 s with a possible temporal partner sharing 120 s and at least four points each, ignoring angular separation, and (2) the number of target tracks beginning by 90 s with at least four centres from 60 s after the first spanning at least 120 s. Ignore ambiguity, direction, machine exclusions beyond those already applied and unknown file length. Sum capacities even if sources repeat. This intentionally overcounts. Compare with a direct second implementation.

Fewer than 40 possible forecasts or fewer than two sites rejects the support gate even before run and outcome checks. Report the number of occupied source dates as an upper bound on date runs. Check for cross-release clock neighbours separately as a sensitivity, without counting the same input twice. No alternative forecast horizon or scoring here. If exact coverage might suffice, a separate test still needs verified full file lengths, independent windows and a new plan. A missing track table row cannot establish acoustic silence.
