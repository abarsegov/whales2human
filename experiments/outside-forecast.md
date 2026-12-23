# What did a first-minute outside call predict?

23 December 2026 · @abarsegov with OpenAI Codex · exploratory follow-up to [#1947](https://github.com/DenisSergeevitch/whales2human/pull/1947). Reused Dominica tags. **An early outside coda helped forecast a later wearer annotation in the full table. The gain depended on which windows we could use. We could not establish a response or a preference for 5R1.**

## Forecast at 60 seconds

At a crossing below 10 m, wait for a minute continuously deeper than 10 m ending at ≥30 m. Use only completed codas in the minute. Exclude a prior wearer 5R1 or an unfinished call. Predict starts in the next four minutes regardless of later depth. This yields 126 decisions from 138 scheduled onsets, 12 dates and 13 wearer IDs. The [earlier five-minute comparison](outside-shared.md) allowed either role to call first and used later maximum depth. It answers a different question.

| Wearer annotation in the next four minutes | Outside coda in first minute | None listed | Equal-date reduction in Brier score over history | Range after omitting one date and refitting |
|---|---:|---:|---:|---:|
| Any 5R1 | 5/11 | 7/115 | 5.43% | −0.26% to 25.52% |
| Any coda | 8/11 | 16/115 | 13.41% | 7.08% to 17.08% |

Training excluded the test wearer and its encounter together. The baseline used recent wearer calling and descent speed. Adding the cue lowered equal-date Brier score for any coda from 0.16587 to 0.14362 and log loss from 0.524 to 0.466. The 5R1 test failed on deleting 10 April 2015. Among later callers the first type was 5R1 for 5/8 versus 3/16. The exposed arm fell short of ten callers. General activity was tested after seeing the original failure.

## Where the activity forecast weakens

* Dropping five windows with disputed wearer credits left 7/10 versus 12/111 and a 14.54% gain. These labels cannot establish who heard whom.
* Requiring four minutes of prior tag time left 122 decisions. Adding prior activity of both roles and depth to the baseline still gave a 14.85% gain. Among decisions with no wearer coda in the first minute, subsequent counts were 5/7 versus 11/108. Only one of 122 had a prior wearer mark. [#1653](https://github.com/DenisSergeevitch/whales2human/pull/1653) describes poor listing near the surface, making this backward comparison weak. Matching on the same tag with similar speed and history left four encounter groups, below the required five.
* Only **46/126** windows had explicit role annotations on both sides of the entire window. Twenty lacked an earlier mark and 60 lacked a later one. This retrospective check selects active periods and cannot prove continuous coding. Of the 46, just six were exposed across four dates. The wearer called in 4/6 versus 9/40. The forecast failed the support requirement.

| Training pool before exclusions | Scored windows | Minimum training size | Gain over history |
|---|---|---:|---:|
| All | All | 83 | 13.41% |
| All | Marks on both sides | 83 | 6.57% |
| Marks on both sides | All | 26 | 5.68% |
| Marks on both sides | Marks on both sides | 26 | 0.008% |

Averaging both orders of restriction, changing the training pool cost 0.01275 in absolute Brier advantage and changing the test set cost 0.00947. The training mix changed along with its size. Windows without both anchors contributed 79% of the original advantage under the original weights.

**Missed outcomes.** After refitting for each possible single missed wearer outcome the gain stayed above 11%. Holding predictions fixed, seven strategically placed missed positives could bring it below 5% and 17 could erase it. Refitting those sets gave 4.22% and 0.37% respectively. These are sensitivity calculations. The actual number and placement of missed calls are unknown. A decisive repeat needs independent encounters, known annotation intervals, and verified caller roles.

## Replay

Use [input provenance, credits and setup](outside-shared.md#replay), including the pinned #1927 faults file at 00810642d. For each script run `python -IB SCRIPT FAULTS_CSV .. S19A_CSV S06_DIR` from experiments. S19A by Assayag, Gero, Paradise and Diamant and the Dominica Sperm Whale Project. S06 pressure by Jacobs and colleagues, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No recordings redistributed.

| Plan | Script | Output |
|---|---|---|
| [WY-09](outside-minute-plan.md) | [5R1](outside_minute.py) | [scores](wy9.txt) |
| [WY-10](outside-activity-plan.md) | [Activity](outside_activity.py) | [scores](wy10.txt) |
| [WY-11](outside-bout-plan.md) | [Prior activity](outside_bout.py) | [checks](wy11.txt) |
| [WY-12](outside-coverage-plan.md) | [Coverage](outside_coverage.py) | [bounds](wy12.txt) |
| [WY-13](outside-transfer-plan.md) | [Score decomposition](outside_transfer.py) | [checks](wy13.txt) |
