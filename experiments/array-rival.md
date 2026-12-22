# A fourth arrival does not settle which path won at a close approach

[Plan 74494b68](https://github.com/abarsegov/whales2human/blob/d79f482f6152a4906d537f01762a6baea81bb6a4/experiments/array-rival-plan.md) · [Results](array-rival-output.txt) · [Context and source credits](array-witness.md). Exploratory follow-up by @abarsegov with OpenAI Codex to [#1218](https://github.com/DenisSergeevitch/whales2human/pull/1218), using the revised first 18 minutes on 13 April 2018.

**The easy and hard comparisons have different answers.** The previous detection on a track predicted channel 1 much better than a separated competitor. When two tracks were both eligible to receive the same click, channel 1 usually agreed with both. Where it distinguished them, it did not favor the chosen assignment.

## Test the actual alternatives

A detection on channel 3 enters a track using delays to 4 and 5. We replayed that update in time order, recording the best and second-best acceptable predecessor before either track was updated. The normalized delay error must be strictly below one. We left the source's timing and smoothing rules intact. No use of channel 1 for assignment. We verified exact returned memberships and identical proposals after scrambling channel 1.

The source kept 63 tracks with 6,183 assigned continuations after its length and direction screens. These screens can depend on later observations. There were 4,543 assignments admitting another track, 4,265 with both preceding marks in the same file and 3,240 also having both lags in 0.4–5 s. We never substituted a more convenient runner-up. Channel 1 met the .70 absolute correlation threshold on all three detections 1,304 times.

Predict the target's channel-1 delay from the previous measurement for each candidate. Count a hit within 1 ms. The primary analysis keeps eligible rivals even if the rival track does not eventually reach 25 detections.

|Comparison|Scored|Both hit|Chosen alone|Rival alone|Neither|
|---|---:|---:|---:|---:|---:|
|Both eligible|1,304|1,252|19|22|11|
|Predictions over 2 ms apart|19|0|6|12|1|
|Both tracks retained|1,281|1,230|18|22|11|
|Correlation ≥.85|226|222|1|3|0|

The chosen track had a smaller median absolute error, .104 vs .229 ms. It was the more recent track for 515 of 1,304 links. In the 41 decisive comparisons across 14 minute files, it won 46.3%, short of 70%. Its lead under the least favorable file omission was −5. Neither sharper prediction separation nor requiring both paths to survive favored it. The fixed test failed.

**Interpretation.** A signal can have several plausible continuations, including a split track or a reflection. Because the tracks share a reference channel and can have similar predicted delays, a double hit has little power to identify the source. The loss count does not establish the rival was correct. Representing competing assignments explicitly matters before using two paths as different whales. The separation and ambiguity analyses have different eligibility and rival rules and are not complementary partitions.

## Replay

First [build the verified detection cache](array-witness.md#reproduce), including the pinned original and revised versions of vertical_line.py. Run `python -I array_rival.py vertical_line.py vertical_line_updated.py data` in the same environment. See [the replay code](array_rival.py).

[Independent recount](check_rival.py) with `python -I check_rival.py data` on the same cached detections matched the four rows above ([counts](array-rival-recount.txt)). Its first version screened correlations across channels on the target alone. This admitted 1,949 rows, exactly the number of targets passing the channel-1 test before checking the two predecessors. The corrected recount checks channel 1 across all three detections and uses integer sample boundaries. The primary score and plan never changed.
