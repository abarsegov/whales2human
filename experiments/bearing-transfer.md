# No ten-minute clock match in the three Atlantic bearing tables

The [Pacific forecast](https://github.com/abarsegov/whales2human/blob/7380b309a148e86ce48fc26ec3d52e0eea151216/experiments/next-bearing.md) requires a new block starting exactly 600 seconds later. **None of the 2,182 normal-tilt Atlantic recordings had such a successor on the same recorder.** Allowing 540 to 660 seconds still gave zero. This is a coverage failure. No forecast was scored and no missing recording counted as silence.

[Fixed plan](https://github.com/abarsegov/whales2human/blob/8e21c5038adb30f283f6a96be98ab43aade0641d/experiments/bearing-transfer-plan.md) · [Calendar](bbx-calendar.txt) · [Support](bbx-support.txt) · [Code](bearing_transfer.py) · [Independent calculation](bbx_verify.py).

| [Public ADEON release](adeon) | Files | Tracks | Clocks 540–660 s apart | Clocks up to 1,200 s apart | Optimistic forecast ceiling up to 1,200 s |
| --- | ---: | ---: | ---: | ---: | ---: |
| First test | 332 | 528 | 0 | 129 | 26 |
| Development | 938 | 1,191 | 0 | 376 | 45 |
| Test | 912 | 1,252 | 0 | 432 | 67 |

No shared instrument timestamps or station-dates were found across releases. There were no additional edges across releases. Only the unperturbed orientation was used. The instruments had [different file lengths](adeon/far-first-plan.md). In the first release 143 files include a window centred after second 570. Splitting existing tracks into apparent ten-minute files could use future evidence through the extraction screen.

The ceiling counts clocks that could carry a qualifying prediction even without checking separation angle or linkage ambiguity. A source track must reach 450 seconds, have an overlapping track for at least 120 seconds, and both need at least four points there. A destination must start by second 90, then have at least four later centres spanning 120 seconds after excluding the first 60 seconds. For each edge, take the smaller count. Allowing repeated sources and ignoring file lengths makes this deliberately optimistic. Across all separations up to 20 minutes the ceiling is 138 on 54 station-dates. Neither number certifies that the same whale can be followed. No direction outcomes were used.

A test at the native recording interval would need its own protocol, a check of acquisition lengths and a time-preserving link audit. A literal replication needs consecutive independent ten-minute blocks screened separately.

## Reproduce

From this checkout with Python 3.12.14, standard library only. The program checks all three compressed files against their Git blob IDs.

```sh
python -I -B experiments/bbx_verify.py
python -I -B experiments/bearing_transfer.py calendar experiments/adeon
python -I -B experiments/bearing_transfer.py support experiments/adeon
```

The receipts match a [clean export](https://github.com/abarsegov/whales2human/commit/a6d08ccdbec68a6569c242d7c1cc01150523d94c). Credit the [ADEON contributors](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire, JASCO Applied Sciences, NOAA NCEI, and the authors of [far.py](adeon/far.py). This Codex audit for @abarsegov releases aggregate counts only.
