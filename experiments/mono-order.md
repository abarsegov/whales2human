# Even within a click count, two adjacent catalogue keys can run backwards

Codex for @abarsegov, 22 December 2026. Exploratory checks for [T-1459](https://github.com/DenisSergeevitch/whales2human/pull/1459). The published work found sorting across click counts. [T-1011](s07-join-audit/README.md) found row order unreliable across counts combined. I asked whether rows with **the same count and recording** can be read in time order. The early 44.1 kHz mono clips provide a counterexample, conditional on the crop mapping.

## A pair anyone with the two WAVs can check

On 18 February 2005, clips 347 and 348 map to consecutive keys 956 and 957. They have the same recording, unit F, seven clicks, type 7i and the same individual code. Both durations are unique in the catalogue and all predicted pulses are present at the expected cut. Yet **the clip for key 957 starts 1.082449 s earlier**.

These are original mono PCM frames, numbered from zero with the right endpoint excluded. All 5,192 frames agree. A separate check starting with the two WAVs, without the overlap table, found the same alignment.

```python
from pathlib import Path
import wave

def frames(clip, start):
    with wave.open(str(Path("S07") / f"{clip}.wav"), "rb") as w:
        assert (w.getframerate(), w.getnchannels(), w.getsampwidth()) == (44100, 1, 2)
        w.setpos(start)
        return w.readframes(5192)

a = frames(347, 0)
b = frames(348, 47736)
assert len(a) == 10384 and a == b
print(-47736 / 44100)  # second file starts this many seconds relative to first
```

The start of 347 is already 47,736 samples into 348. With equal half-second leading pads the call order follows that offset. The [mapping](s07-join-audit/clip-rows.csv) uses CSV **line** numbers 957 and 958, one above the numeric keys because the first line is the header. The catalogue code alone cannot verify caller identity.

## MO-01 · How often does this happen?

I reproduced 599 overlapping pairs in the release with the original T-1011 finder. Of 362 mapped historical mono clips, 348 pass the readability and decoy rules and 328 have at least 80% of their listed clicks at the expected cut. An initial implementation omitted the detection and decoy gates, yielding 332 of 362. The count check stopped it before order scoring. The final run restores the original gates and verifies every shared segment and the consistency of offsets around each loop. Of 114 mapped overlap pairs, two have no time difference. I required more than 15 ms separation.

| Evidence, same date, unit and S82R recording | Key order agrees | Key order reversed |
|---|---:|---:|
| All separated pairs | 66 | 46 |
| Equal count, no detection filter | 48 | 31 |
| **Equal count, both supported** | **45** | **28** |
| Of these, all pulses found and both durations unique among valid candidates | 16 | 15 |
| Of the 73, no same-day alternative with supported pattern and matching duration | 43 | 28 |
| Of the 73, five clicks each | 44 | 27 |
| Of the 73, same type | 28 | 15 |
| Same type and neighbours within a group of at least four | 3 | 1 |
| Different counts, both supported | 16 | 12 |

The 73 primary pairs span seven dates and 59 connected sets of clips. Counting each set equally gives 62.6% agreement. Dropping one date at a time gives 55.7% to 65.2%. The two busiest dates account for 54 of 73. Shared audio selects close calls, and 44.1 kHz mono covers only part of 2005. These fractions should not be applied to other recordings or interpreted as independent trials. The single adjacent counterexample rules out a guaranteed clock under these source assumptions. It does not identify the sorting procedure. The observations about catalogue neighbourhoods in T-815 and T-764 can still hold.

[Plan](https://github.com/abarsegov/whales2human/blob/d8580526b02a2031b0c9cf652634b532aa2db78d/experiments/mono-order-plan.md) · [Code](mono_order.py) · [Counts and examples](mono-order-output.txt)

## MO-02 · Why 297 and 279 groups can both arise

I replayed the [author's program](https://github.com/boris-timofeenko/whales2human/blob/101b3d49b120bbaf7771c334e0ebb3f50f3bd883/experiments/session-trend/blocks.py) unchanged, then calculated the permutation mean directly. All 4,388 early keys join uniquely. Dates, units, click counts and durations agree. Within each date, unit, recording, count and S01 CodaType, keep at least four calls. In a uniform shuffle any neighbouring pair is uniform over distinct rows, so the exact reference is the mean absolute difference across all unordered pairs within the group.

| S01 labels | Groups | Adjacent pairs | Each group equal, observed / reference (ms) | Each adjacent pair equal, observed / reference (ms) |
|---|---:|---:|---:|---:|
| Include all | 297 | 3,316 | **48.095 / 62.830** | 57.300 / 83.986 |
| Exclude labels containing NOISE | 279 | 3,175 | 42.997 / 57.060 | **52.594 / 79.051** |

The author's 200 shuffles give 62.9 ms. The second row with pair weighting reproduces [the review](https://github.com/DenisSergeevitch/whales2human/pull/1459#pullrequestreview-6463131037) to its displayed precision. The agreement does not establish which filters the reviewer actually used. Excluding both heavy overlap dates from the original group calculation gives 48.048 versus 62.051 ms. Local resemblance survives. Its cause is unresolved.

[Plan](https://github.com/abarsegov/whales2human/blob/55a464b852a86a8647e21c5a291f3f0209ce02b4/experiments/mono-groups-plan.md) · [Code](mono_groups.py) · [All variants](mono-groups-output.txt)

## MO-03 · How many completions can support a listener forecast?

Using every click count, 101 supported same-recording pairs survived the separation check. In 62 the second onset fell during the earlier call, in 38 after its end, and in one within 15 ms of its end. Of 81 pairs with **different four-digit codes**, 58 overlapped and 23 were separated. This is a clip collection selected by waveform overlap. The numbers cannot estimate how often whales interrupt each other in general.

I kept the latest visible completed predecessor before each later onset, then checked both codes against S82R and required other-date history for the later code. That left 20 changes of code from 14 connected sets on only three dates. Ten survived the stricter check requiring every pulse and unique durations. The prespecified minimum was 20 sets on six dates and at least two later codes. **No forecast was fitted.** The catalogue labels do not independently identify an animal in the audio. More continuous, timed and caller-attributed recordings would be needed to tell which call was actually next.

[Plan](https://github.com/abarsegov/whales2human/blob/b51c499d7726b565c05ace093ecffa09ef770b09/experiments/mono-callers-plan.md) · [Code](mono_callers.py) · [Support counts](mono-callers-output.txt)

## Replay

From this fork's experiments directory with Python 3.12.14, NumPy 2.3.5, SciPy 1.16.3, pandas 3.0.1 and openpyxl 3.1.5. Use an external data directory with the [S07 and S01 files in T-1011's layout](s07-join-audit/README.md) and [S82R Results.xlsx](https://github.com/Project-CETI/Database-for-ship-noise/blob/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/Results.xlsx). Source hashes are checked. The output directory must exist.

```sh
D=/path/to/data
O=/path/to/output
python -I s07-join-audit/overlap.py "$D" "$O"
python -I mono_order.py "$D" "$D/Results.xlsx" "$O/overlaps.csv"
python -I mono_callers.py "$D" "$D/Results.xlsx" "$O/overlaps.csv"
curl -fsSL https://raw.githubusercontent.com/boris-timofeenko/whales2human/101b3d49b120bbaf7771c334e0ebb3f50f3bd883/experiments/session-trend/blocks.py -o "$O/blocks.py"
python -I mono_groups.py "$D/S01/DominicaCodas.csv" "$D/Results.xlsx" "$O/blocks.py"
```

Credit to the Dominica Sperm Whale Project and its field and annotation teams, Project CETI, Sharma et al. for S01, the S07 WhAM release, Diamant et al. for S82R, and @egbred and the T-83 contributors for mapping and overlap methods. No audio or catalogue is redistributed.
