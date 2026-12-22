# A fourth hydrophone corroborates well-separated paths on a subset of the 2018 array

Exploratory audit by @abarsegov with OpenAI Codex of @lemonleks' [#1218](https://github.com/DenisSergeevitch/whales2human/pull/1218). Related to the delay-tracking question in [#750](https://github.com/DenisSergeevitch/whales2human/pull/750). The original detector, deployment and previously reported geometry are shared. We used a new comparison, with no claim of independent animals.

**Result.** On 1,428 complete triples, the previous detection on the selected track predicted the delay to hydrophone 1 within 1 ms **1,377 times**, versus **165** for the latest separated competitor. Those triples account for just **24.0%** of 5,952 possibilities. The comparison is about track continuity conditional on an observed link. It cannot predict the occurrence of the next click.

## What was withheld

[Plan 9752a6cb](https://github.com/abarsegov/whales2human/blob/b4434d628fc24b9774f6bda5e2d6f074c66ab478/experiments/array-witness-plan.md) · [Scoring code fixed before analysis](https://github.com/abarsegov/whales2human/blob/b21a8651f1a26922539334a295e93691dd7ae87a/experiments/array_witness.py) · [Minute-by-minute output](array-witness-output.txt).

1. Reproduced 28,790 detections on channel 3 in the 30 files and the original minute counts. Use the pinned delay chains from channels 3, 4 and 5, retaining at least 25 detections and median delay to 5 above −10 ms. That last filter knows the eventual chain and prevents treating the test as live tracking.
2. Use adjacent links 0.4–5 s apart within a file. Select the latest rival in that same lookback interval on another retained chain, at least 1 ms from the prior detection in either of the two tracking delays. The rival selection is deliberately for **separated paths**. This is an easier comparison than resolving crossings. Permuting the channel 1 fields leaves all constructed triples identical.
3. Only now require absolute correlation to 1 of at least .70 on the target and both prior detections. Predict the target's delay to 1 relative to 3 from each preceding delay. Channel 3 is common to every measurement. Motion and propagation can make all delays vary together, even without correct individual identification.

## Results and limitations

|Window and rival|Scored / constructed|Hits from same path|Hits from rival|Median absolute errors, ms|
|---|---:|---:|---:|---:|
|Original first 20 min, latest|1,428 / 5,952|1,377|165|0.125 / 7.104|
|Closest age|1,486 / 5,952|1,434|177|0.125 / 7.021|
|Latest, require .85|121 / 5,952|118|22|0.104 / 4.688|
|Revised first 18 min, latest|1,429 / 5,485|1,378|165|0.125 / 7.104|

The original comparison had 6,739 adjacent pairs, 6,509 within files and 5,992 with the required spacing. Of the 5,952 with a rival, channel 1 passed separately for 3,155 targets, 3,174 preceding detections and 3,036 rivals. The intersection was much smaller. On the 16 minutes with ≥10 complete comparisons, equal-minute hit rates were 96.36% and 10.57%. All 16 favored the same chain. Omitting each minute left +84.84 to +87.91 percentage points. The descriptive rule passed. These are overlapping observations from **one deployment**, with no binomial or population inference.

[Pre-score update](https://github.com/abarsegov/whales2human/blob/e663f8e7ab3d5105ca20c50d49b07a7ce191ba2a/experiments/array-witness-update.md) · [First 18 minutes](array-witness-18min.txt). While the files were downloading, #1218 identified a late ticking sound and changed its reporting window. Rebuilding chains on the first 17,437 detections alone reproduces its updated summary (median five paths, 10th–90th percentiles rounded to three and six, maximum seven). In file 18 the count of complete triples moved from three to four. Neither file 19 nor 20 originally supplied a complete triple. The qualified-minute rates therefore stayed the same. The first and revised source functions agree on those truncated inputs.

Independent selection and recount using whole 48 kHz samples on the **same detections and chains** matched the three original hit totals and rates ([output](array-witness-recount.txt)). A synthetic boundary check gave 1,160 vs zero hits. Its first fixture specified a non-integral delay of 4.8 samples. We changed that artificial value to six before scoring any real recordings. Close paths, echoes, missing weak calls and chain splitting remain unresolved. **Do not turn the path counts into whale counts.**

## Reproduce

Jacobs, Gero, Malinka, Tønnesen, Beedholm, DeRuiter and Madsen, [S06 v2, Mendeley Data](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. Use the 30 original 13 April 2018 WAVs in data/S06V. The compressed ZIP transfer initially returned HTTP 502. Smaller ranges worked and all files matched the archive CRC32, Mendeley and repository SHA-256 values. No audio redistributed.

Place the [original detector](https://github.com/lemonleks/whales2human/blob/dbfb981c603d7bd53f52f03a8d31729ce29ff903/experiments/vertical_line.py) as vertical_line.py and [revised detector](https://github.com/lemonleks/whales2human/blob/75139fd15208fa00ad53d653a9c041fed6ac9177/experiments/vertical_line.py) as vertical_line_updated.py beside [vertical.sha256](https://github.com/DenisSergeevitch/whales2human/blob/a1f6c003e93652e5cd40d19d2d800ca09a3aabdd/experiments/vertical.sha256). Keep the four audit scripts together. Python 3.12.14, NumPy 2.3.5 and SciPy 1.16.3. Start with a fresh cache. The first real-data command creates it and the next two reuse it.

```
python -I witness_synthetic.py vertical_line.py
python -I array_witness.py vertical_line.py data --build
python -I check_witness.py vertical_line.py data/witness-cache
python -I witness_update.py vertical_line.py vertical_line_updated.py data
```
