# Too little independent audio coverage on March 2

22 December 2026 UTC · @abarsegov with Codex · exploratory
[plan 05915f22](risk-visibility-plan.md) and [coverage code 1f364d53](risk_visibility.py).
Follow-up to the [paired coverage check](mark-coverage.md) in #1083.

**Only three matched comparisons, on two recording groups.** The
minimum was 20 comparisons and ten distinct audio sites on each
side. I stopped before injecting sound. There is no detector result.

## What audio is available for this check?

The 218 mapped [WhAM S07](https://huggingface.co/datasets/orrp/DSWP)
clips on sw061b have been used for pulse measurements. For a test of
whether another voice could be missed, choosing a clip because its
call was annotated would build detection into the sample. Instead I
asked where **wearer-selected** clips cover the full detector window,
from 75 ms and one sample before the candidate start to 25 ms after.
The clip must come from the same recording group. This still selects
times near wearer calls and does not sample the deployment uniformly.

| March 2 moment | Covered / total after an eligible wearer end | Covered / total otherwise |
| --- | ---: | ---: |
| Actual listener start | 1 / 65 | 16 / 458 |
| Alternative moment in the same listener's risk set | 9 / 8,078 | 63 / 37,626 |

The first row counts starts. The second counts alternative moments
over all risk sets. Those alternatives are possible comparisons,
not independent observations. All cue counts were checked against
the model's stored risk-set covariates.

For a given event, both kinds of alternative must have usable audio
at the same elapsed time since the listener's last coda. Seven events
had both. Requiring the same indicator of a wearer onset in the past
second left three, each with no recent onset, on two recording groups
(two and one). Only three distinct sample positions per side. This
support gap cannot tell us whether missing marks explain the timing
difference. It could be addressed by continuous audio or windows
sampled independently of receiver annotations.

## Replay

Use [the parent inputs](other-audio.md#reproduce), original bytes of
[sw061b_visibility.py](https://github.com/abarsegov/whales2human/blob/17d945c287c2fafe4716bf190def67a4c7fbf18f/experiments/sw061b_visibility.py)
as V and private S07 audio directory as W. No pulse estimates needed.

```sh
python -IB "$P/risk_visibility.py" "$L" "$D" "$D" "$V" "$W"
```

Python 3.12, NumPy and SciPy. Requires the same S19A, S01 and parent
code as [the audio test](other-audio.md). The reader verifies the
assembled list of all 218 audio hashes, sample formats and durations.
[Earlier measurement and credits](https://github.com/abarsegov/whales2human/blob/17d945c287c2fafe4716bf190def67a4c7fbf18f/experiments/sw061b-visibility-results.md).
Same March 2, 2015 recording. No independent replication or raw data
release. The [#908](https://github.com/DenisSergeevitch/whales2human/pull/908)
detector window defines support only.
