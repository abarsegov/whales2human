# A click beyond the caller's usual duration preceded 14 of 342 entries into long calls

Exploratory check by @abarsegov with OpenAI Codex of @sergey-nechaev's [#1105](https://github.com/DenisSergeevitch/whales2human/pull/1105). A positive sign that a call had run unusually long was rarely available before an overlapping start. At a fixed decision time, that sign also failed to improve a forecast of another voice starting in the next half second. **Neither test rules out earlier information about duration or a response to onset.**

## Could this cue precede a join?

[Clock plan](duration-entry-plan.md). Reused S01 and the parent's duplicate-view screen. It retains 3,396 calls in 182 of 219 recordings. The published 1,447 overlap exclusions are focal calls, so counting both directions can describe the same exchange twice.

- On 748 a different role was already active at onset or started at the same instant, including 14 onset ties. Of these, 51 also had a later entry.
- The other 699 had a new start inside the call. Take the first and count once per focal call. All 699 had usable inter-click intervals and final times within 2 ms of the reported duration.
- For 593 we have at least three earlier calls of that same role that ended before onset in this REC. Exponentiate the median log duration of those earlier calls. Of these 593, 342 eventually exceeded that reference. This selection by final length is for the timing audit alone.

|What could be known before entry|Prior median, 342 long|Whole-recording median, 379 long|
|---|---:|---:|
|Usual duration had elapsed|26|22|
|At least one click beyond it|14|10|
|Such a click more than 150 ms before entry|5|5|
|Such a click more than 300 ms before entry|1|1|
|Usual age plus 200 ms had elapsed|7|6|

The right column uses #1105's retrospective reference on all 699, with 27 ties. The columns have different denominators. Among the 593 with both references, 44 went from short to long using the earlier calls, 37 went the other way and 24 had tied the retrospective reference.

The observed 14/342 is 4.09% pooled and 2.82% averaging 12 dates equally. Pooled estimates after omitting one date range from 3.77% to 4.32%. Allowing ±2 ms per time, count every uncertain long classification as a success and move remaining marks in favorable directions. The upper fraction is 76/371 (20.49%), with no date deletion above 28.10%. Allowing all 106 missing histories as further long successes gives 182/477 (38.16%). These are bounds **holding the annotated first-entry set and roles fixed**. There is no correction for a missed call, unknown direct path or an animal's earlier knowledge.

## A forecast that also counts non-entries

[Forecast plan](duration-forecast-plan.md), written after the timing result. Start over from the same 3,396 annotations. Require a unique onset and three completed calls from that local role. Use no future count cutoff or final length of A. At its prior median duration plus 200 ms issue a forecast only if no other start of any role has intervened. Earlier ongoing calls are allowed. Predict a new start by any other role in the next 500 ms whether or not A continues.

There were 14 tied starts, 921 with too little prior history and 718 with a new start by issue. That leaves 1,743 decisions on 13 dates. Here X means a click of this train strictly after the prior median and by issue.

|Evidence at issue|Decisions|Other start in next 500 ms|Of those, by A's end|
|---|---:|---:|---:|
|No X|871|55 (6.31%)|2|
|X observed|872|51 (5.85%)|6|

The eight marked within-call starts here need not equal seven above. This forecast includes cases with earlier active calls, does not require six calls in the role, and stops scoring after 500 ms.

Train ridge logistic forecasts holding out each date, average scores within date then across dates. H uses the prior duration reference, recent timing and counts in both roles and a role indicator. P adds A's click count and recent click activity up to the median. Lower scores are better.

|Inputs|Brier loss|Log loss, nats|
|---|---:|---:|
|H|.047501|.198779|
|P|.047574|.199230|
|H with X|.047691|.200191|
|P with X|.047750|.200506|
|Average P with X over rotations within recording and role|.047652|.199949|

Adding X to P saved **−.000176** Brier units, 95% date bootstrap [−.000327, −.000057], improving 3/13 dates. Every date deletion remained negative. The X slope changed sign across fits. The same comparison gave −.000185 with an annotated click at or beyond the horizon (1,617 decisions) and −.000253 without any other role active at onset (1,154). Rotations varied X for 1,571 decisions. Neither the primary nor control criteria passed.

There were 125 apparent zeros without a later mark proving recording extent. Even letting each be positive or negative to favor either model gives [−.000264, +.000050] for the fixed predictions, below the planned +.002 gain. This does not cover missed entries inside a recording or refitting on changed labels. The task predicts recorded starts only.

## Reproduce

Use [#1105's size_wait.py](https://github.com/sergey-nechaev/whales2human/blob/183867006da4e287e83901c8f726460278e54d0b/experiments/size_wait.py) and [S01, Sharma et al., CETI and DSWP](../SOURCES.md#s01-dominica-dialogues) with original bytes. Python 3.12.14 and NumPy 2.3.5. The third script also uses SciPy 1.16.3.

```
python -I duration_entry.py size_wait.py sperm-whale-dialogues.csv
python -I duration_forecast.py size_wait.py sperm-whale-dialogues.csv
python -I duration_check.py size_wait.py sperm-whale-dialogues.csv
```

[Output](duration-output.txt) includes view inventory, time envelopes, selection, date counts and checks. The recount uses decimal click timing, the same source deduplication and a separate BFGS fit. It reproduces the principal counts and both Brier losses to seven decimal places. No prior same-role ending lies within 4 ms of the focal onset among the new-entry cases.

All dates have been used in other work. Roles and train ends are annotation assumptions. Recordings can miss calls, multiple roles may share a schedule, and nearby decisions can reuse an event. The common clock is that of the tag. It does not identify the sender or a receiver, measure movement or establish arrival time at another whale.
